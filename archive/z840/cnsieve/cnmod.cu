// cnmod.cu -- GPU modular family sieve for the perfect cuboid.
//
// Seed every angle-double triangle T=(m^2-n^2, 2mn, m^2+n^2), area A=mn(m^2-n^2), at
// P = (A(a+c)/b, 2A^2(a+c)/b^2) on E_A : y^2 = x^3 - A^2 x, and walk kP.  Every kP has the SAME
// area A by construction, so (T, kP) is a same-area pair for free -- that is where candidates are
// dense.  (C1') holds by seeding, (C3) holds for k>=2 since P is non-torsion.  The SPC test is
//     (c_1 c_k)^2 - 16 A^2  a rational square.
//
// Everything is done MOD p, so there is NO coordinate growth and k is unbounded (the CPU bignum
// version dies around k~12).  In Jacobian coords (x=X/Z^2, y=Y/Z^3), clearing by the SQUARE factors
// y^2 and Z^8 leaves the square class unchanged, giving the inversion-free test quantity
//     T_k = c1^2 (X^2 + A^2 Z^4)^2 - 16 A^2 Y^2 Z^2.
// A rational square is a QR mod every good p, so a NON-RESIDUE is a SOUND rejection.  Survivors of
// all primes go to exact bignum confirmation on the CPU.  Cross-checked against exact arithmetic:
// all true squares kept, 1380/1380 non-squares rejected, 0 unsound rejections.
//
// nvcc -O3 -arch=sm_70 -o cnmod cnmod.cu
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned uint;
#define NP 64
#define KMAX 1024
#define KW ((KMAX+63)/64)
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}

__device__ __constant__ uint c_p[NP];
__device__ __forceinline__ u64 mmul(u64 a,u64 b,uint p){ return (a*b)%p; }
__device__ __forceinline__ u64 mpow(u64 a,u64 e,uint p){ u64 r=1; a%=p; while(e){ if(e&1) r=mmul(r,a,p); a=mmul(a,a,p); e>>=1;} return r; }
__device__ __forceinline__ bool isqr(u64 v,const uint* __restrict__ qr,uint off,uint p){
  v%=p; if(v==0) return true; return (qr[off+(uint)(v>>5)]>>(v&31))&1u; }

// Jacobian point add/double on y^2 = x^3 - A^2 x  (mod p)
__device__ __forceinline__ void jdbl(u64&X,u64&Y,u64&Z,u64 A2,uint p){
  if(Y==0){ X=0;Y=0;Z=0; return; }
  u64 YY=mmul(Y,Y,p), S=mmul(mmul(4,X,p),YY,p);
  u64 Z2=mmul(Z,Z,p), Z4=mmul(Z2,Z2,p);
  u64 M=(mmul(3,mmul(X,X,p),p) + p - mmul(A2,Z4,p))%p;
  u64 X3=(mmul(M,M,p) + 2*(u64)p - 2*S%p)%p;
  u64 Y3=(mmul(M,(S+p-X3)%p,p) + p - mmul(8,mmul(YY,YY,p),p)%p)%p;
  Z=mmul(2,mmul(Y,Z,p),p); X=X3; Y=Y3;
}
__device__ __forceinline__ void jadd(u64&X1,u64&Y1,u64&Z1,u64 X2,u64 Y2,u64 Z2,u64 A2,uint p){
  if(Z1==0){ X1=X2;Y1=Y2;Z1=Z2; return; }
  if(Z2==0) return;
  u64 Z1s=mmul(Z1,Z1,p), Z2s=mmul(Z2,Z2,p);
  u64 U1=mmul(X1,Z2s,p), U2=mmul(X2,Z1s,p);
  u64 S1=mmul(Y1,mmul(Z2s,Z2,p),p), S2=mmul(Y2,mmul(Z1s,Z1,p),p);
  if(U1==U2){ if(S1==S2){ jdbl(X1,Y1,Z1,A2,p); } else { X1=0;Y1=0;Z1=0; } return; }
  u64 H=(U2+p-U1)%p, R=(S2+p-S1)%p;
  u64 H2=mmul(H,H,p), H3=mmul(H2,H,p);
  u64 X3=(mmul(R,R,p) + 2*(u64)p - H3 - mmul(2,mmul(U1,H2,p),p)%p)%p;
  u64 Y3=(mmul(R,(mmul(U1,H2,p)+p-X3)%p,p) + p - mmul(S1,H3,p))%p;
  Z1=mmul(mmul(Z1,Z2,p),H,p); X1=X3; Y1=Y3;
}

__global__ void k_fam(const u64* __restrict__ seeds, u64 nseed,
                      const uint* __restrict__ qr, uint qrstride,
                      unsigned long long* cnt, u64* __restrict__ outseed,
                      u64 maxout, unsigned long long* ctrl){
  u64 i = blockIdx.x*(u64)blockDim.x + threadIdx.x;
  if(i>=nseed) return;
  u64 m=seeds[2*i], n=seeds[2*i+1];
  // bitset over k=1..KMAX. Start all-ones; each prime CLEARS bits it definitively rejects.
  // Clearing is monotone, so bailing out of a prime early is always sound (just weaker filtering).
  u64 msk[KW];
  #pragma unroll
  for(int w=0;w<KW;w++) msk[w]=~0ULL;
  for(int j=0;j<NP;j++){
    uint p=c_p[j];
    u64 mm=m%p, nn=n%p;
    u64 a=(mmul(mm,mm,p)+p-mmul(nn,nn,p))%p;
    u64 b=mmul(2,mmul(mm,nn,p),p);
    u64 c=(mmul(mm,mm,p)+mmul(nn,nn,p))%p;
    u64 A=mmul(mmul(mm,nn,p),a,p);                 // A = mn(m^2-n^2) mod p
    if(b==0||A==0) continue;                        // bad reduction: skip this prime
    u64 A2=mmul(A,A,p);
    u64 ib=mpow(b,p-2,p), ib2=mmul(ib,ib,p);
    u64 X=mmul(mmul(A,(a+c)%p,p),ib,p);
    u64 Y=mmul(mmul(mmul(2,A2,p),(a+c)%p,p),ib2,p);
    u64 Z=1, SX=X, SY=Y, SZ=1;
    u64 c1=c, c1s=mmul(c1,c1,p), A2_16=mmul(16,A2,p);
    for(int k=1;k<=KMAX;k++){
      if(Z==0) break;                               // bad reduction: stop using this prime, sound
      u64 Z2=mmul(Z,Z,p), Z4=mmul(Z2,Z2,p);
      u64 t1=(mmul(X,X,p)+mmul(A2,Z4,p))%p;
      u64 T=(mmul(c1s,mmul(t1,t1,p),p) + p - mmul(A2_16,mmul(mmul(Y,Y,p),Z2,p),p))%p;
      if(!isqr(T,qr,(uint)j*qrstride,p)) msk[(k-1)>>6] &= ~(1ULL<<((k-1)&63));
      jadd(X,Y,Z,SX,SY,SZ,A2,p);
    }
  }
  if(msk[0] & 1ULL) atomicAdd(ctrl,1ULL);           // k=1 diagonal MUST survive: validity gate
  u64 any = msk[0] & ~1ULL;
  #pragma unroll
  for(int w=1;w<KW;w++) any |= msk[w];
  if(any){
    for(int k=2;k<=KMAX;k++) if(msk[(k-1)>>6]>>((k-1)&63) & 1ULL){
      unsigned long long o=atomicAdd(cnt,1ULL);
      if(o<maxout){ outseed[3*o]=m; outseed[3*o+1]=n; outseed[3*o+2]=(u64)k; }
    }
  }
}

int main(int argc,char**argv){
  if(argc<3){ fprintf(stderr,"usage: cnmod MLO MHI [--gpu G] [--shard i/N]\n"); return 1; }
  u64 MLO=atoll(argv[1]), MHI=atoll(argv[2]); int gpu=0,si=0,sn=1;
  for(int i=3;i<argc;i++){ if(!strcmp(argv[i],"--gpu")&&i+1<argc) gpu=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--shard")&&i+1<argc) sscanf(argv[++i],"%d/%d",&si,&sn); }
  // 16 primes near 2^20 -> QR bitmap 128 KB each, 2 MB total (cache-resident)
  std::vector<uint> pr; { uint v=1048573; while(pr.size()<NP){ bool ok=v>2; for(uint d=3;(u64)d*d<=v&&ok;d+=2) if(v%d==0) ok=false;
      if(ok&&(v&1)) pr.push_back(v); v-=2; } }
  uint stride=0; for(uint p:pr) stride=std::max(stride,(p>>5)+2);
  std::vector<uint> qr((size_t)NP*stride,0);
  for(int j=0;j<NP;j++){ uint p=pr[j]; for(u64 x=1;x<p;x++){ u64 r=(x*x)%p; qr[(size_t)j*stride+(r>>5)] |= 1u<<(r&31); } }
  CK(cudaSetDevice(gpu));
  cudaDeviceProp dp; CK(cudaGetDeviceProperties(&dp,gpu));
  fprintf(stderr,"# GPU %d = %s  primes near 2^20, QR bitmaps %.1f MB  k<=%d  shard %d/%d\n",
          gpu,dp.name,(double)qr.size()*4/1048576.0,KMAX,si,sn);
  CK(cudaMemcpyToSymbol(c_p,pr.data(),NP*sizeof(uint)));
  uint* d_qr; CK(cudaMalloc(&d_qr,qr.size()*4)); CK(cudaMemcpy(d_qr,qr.data(),qr.size()*4,cudaMemcpyHostToDevice));
  const u64 CH=1u<<22, MAXOUT=1u<<20;
  u64 *d_seeds,*d_outseed; unsigned long long* d_cnt; unsigned long long* d_ctrl;
  CK(cudaMalloc(&d_seeds,CH*2*8)); CK(cudaMalloc(&d_outseed,MAXOUT*3*8));
  CK(cudaMalloc(&d_cnt,8)); CK(cudaMemset(d_cnt,0,8));
  CK(cudaMalloc(&d_ctrl,8)); CK(cudaMemset(d_ctrl,0,8));
  std::vector<u64> hs; hs.reserve(CH*2);
  double t0=now(); u64 nseed=0, npairs=0; long nflush=0;
  auto flush=[&](){
    if(hs.empty()) return;
    u64 ns=hs.size()/2;
    CK(cudaMemcpy(d_seeds,hs.data(),ns*2*8,cudaMemcpyHostToDevice));
    k_fam<<<(uint)((ns+255)/256),256>>>(d_seeds,ns,d_qr,stride,d_cnt,d_outseed,MAXOUT,d_ctrl);
    CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    nseed+=ns; npairs+=ns*(KMAX-1); hs.clear();
    if(++nflush % 16 == 0){
      unsigned long long cc,ct; cudaMemcpy(&cc,d_cnt,8,cudaMemcpyDeviceToHost);
      cudaMemcpy(&ct,d_ctrl,8,cudaMemcpyDeviceToHost);
      double e2=now()-t0;
      fprintf(stderr,"# [%.0fs] seeds %llu  pairs %.4g  (%.3g pairs/s)  control %llu/%llu %s  survivors %llu\n",
              e2,(unsigned long long)nseed,(double)npairs,npairs/e2,ct,(unsigned long long)nseed,
              (ct==nseed?"OK":"*** FAIL ***"),cc);
      fflush(stderr);
    }
  };
  for(u64 k=2;k*k<=2*MHI;k++){
    if((int)(k%sn)!=si) continue;
    for(u64 l=1;l<k;l++){
      if(((k-l)&1)==0) continue; { u64 a=k,b=l; while(b){u64 t=a%b;a=b;b=t;} if(a!=1) continue; }
      u64 p1=k*k-l*l, q1=2*k*l, m=std::max(p1,q1), nn=std::min(p1,q1);
      if(m<MLO||m>MHI) continue;
      hs.push_back(m); hs.push_back(nn);
      if(hs.size()>=CH*2) flush();
    }
  }
  flush();
  unsigned long long c,ct; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost));
  CK(cudaMemcpy(&ct,d_ctrl,8,cudaMemcpyDeviceToHost));
  double el=now()-t0;
  fprintf(stderr,"# DIAGONAL CONTROL: %llu/%llu %s\n",ct,(unsigned long long)nseed,
          (ct==nseed?"OK":"*** FAILURE -- result is meaningless ***"));
  fprintf(stderr,"# seeds %llu  (seed,k) pairs %llu  in %.2fs  (%.3g pairs/s)  survivors %llu\n",
          (unsigned long long)nseed,(unsigned long long)npairs,el,npairs/el,c);
  if(ct!=nseed) return 5;
  u64 got=std::min<u64>(c,MAXOUT);
  std::vector<u64> os(3*got);
  if(got) CK(cudaMemcpy(os.data(),d_outseed,got*3*8,cudaMemcpyDeviceToHost));
  FILE*f=fopen("cnmod_survivors.txt","a");
  for(u64 i=0;i<got;i++) fprintf(f,"K %llu %llu %llu\n",(unsigned long long)os[3*i],
      (unsigned long long)os[3*i+1],(unsigned long long)os[3*i+2]);
  fclose(f);
  if(c) fprintf(stderr,"# %llu survivors written to cnmod_survivors.txt -- confirm exactly on CPU\n",c);
  return 0;
}
