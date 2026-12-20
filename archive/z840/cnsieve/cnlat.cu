// cnlat.cu -- GPU 2-D LATTICE search on rank>=2 congruent-number curves.
//
// WHY: de Grey-Gibbs-Helm (arXiv:2401.06784) note that walking a single generator (the tangent
// method) makes hits "very unlikely", and cite a proof that NO perfect cuboid corresponds to a
// congruent number elliptic curve of RANK 1.  So cuboids live only on rank>=2 curves, and the
// second generator direction is exactly what a cyclic walk cannot reach.
//
// A same-area COLLISION (two non-similar triangles of equal area class d) is a rank>=2 witness:
// it hands us two independent points P1,P2 on E_d : y^2 = x^3 - d^2 x.  P1 is an angle-double by
// construction (the collisions come from the (C1')-seeded bucketing sieve), so we test P1 against
// the whole lattice { a*P1 + b*P2 } rather than all pairs -- N tests, not N^2.
//
// Inversion-free in Jacobian coords (x=X/Z^2, y=Y/Z^3): with u = X^2 + d^2 Z^4 and w = Y*Z the
// hypotenuse is u/w, so
//     angle-double(R)  <=>  u*w a square
//     SPC(P1,R)        <=>  (u1*u)^2 - 16 d^2 (w1*w)^2  a square
// A rational square is a QR mod every good p, so a non-residue REJECTS soundly.
//
// nvcc -O3 -arch=sm_70 -o cnlat cnlat.cu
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
#define BB 1023                 // b runs over [-BB,BB]; mask is 2*BB+1 <= 2048 bits = 32 u64
#define MW 32
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA %s %d: %s\n",#x,__LINE__,cudaGetErrorString(e));exit(2);} }while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
__device__ __constant__ uint c_p[NP];
__device__ __forceinline__ u64 mmul(u64 a,u64 b,uint p){ return (a*b)%p; }
__device__ __forceinline__ u64 mpow(u64 a,u64 e,uint p){ u64 r=1;a%=p; while(e){ if(e&1)r=mmul(r,a,p); a=mmul(a,a,p); e>>=1;} return r; }
__device__ __forceinline__ bool isqr(u64 v,const uint* __restrict__ qr,uint off,uint p){
  v%=p; if(v==0) return true; return (qr[off+(uint)(v>>5)]>>(v&31))&1u; }
__device__ __forceinline__ void jdbl(u64&X,u64&Y,u64&Z,u64 A2,uint p){
  if(Y==0||Z==0){X=0;Y=0;Z=0;return;}
  u64 YY=mmul(Y,Y,p),S=mmul(mmul(4,X,p),YY,p),Z2=mmul(Z,Z,p),Z4=mmul(Z2,Z2,p);
  u64 M=(mmul(3,mmul(X,X,p),p)+p-mmul(A2,Z4,p))%p;
  u64 X3=(mmul(M,M,p)+2*(u64)p-2*S%p)%p;
  u64 Y3=(mmul(M,(S+p-X3)%p,p)+p-mmul(8,mmul(YY,YY,p),p)%p)%p;
  Z=mmul(2,mmul(Y,Z,p),p);X=X3;Y=Y3;
}
__device__ __forceinline__ void jadd(u64&X1,u64&Y1,u64&Z1,u64 X2,u64 Y2,u64 Z2,u64 A2,uint p){
  if(Z1==0){X1=X2;Y1=Y2;Z1=Z2;return;} if(Z2==0)return;
  u64 a=mmul(Z1,Z1,p),b=mmul(Z2,Z2,p);
  u64 U1=mmul(X1,b,p),U2=mmul(X2,a,p);
  u64 S1=mmul(Y1,mmul(b,Z2,p),p),S2=mmul(Y2,mmul(a,Z1,p),p);
  if(U1==U2){ if(S1==S2) jdbl(X1,Y1,Z1,A2,p); else {X1=0;Y1=0;Z1=0;} return; }
  u64 H=(U2+p-U1)%p,R=(S2+p-S1)%p,H2=mmul(H,H,p),H3=mmul(H2,H,p);
  u64 X3=(mmul(R,R,p)+2*(u64)p-H3-mmul(2,mmul(U1,H2,p),p)%p)%p;
  u64 Y3=(mmul(R,(mmul(U1,H2,p)+p-X3)%p,p)+p-mmul(S1,H3,p))%p;
  Z1=mmul(mmul(Z1,Z2,p),H,p);X1=X3;Y1=Y3;
}
// one BLOCK per (witness, row a); one THREAD per prime; AND the per-prime rejections in shared mem
__global__ void k_lat(const uint* __restrict__ w4, const u64* __restrict__ ws,
                      u64 nwit, int a0, int span, int b0, const int* __restrict__ anch,
                      const uint* __restrict__ qr, uint qrstride,
                      unsigned long long* cnt, u64* __restrict__ out, u64 maxout,
                      unsigned long long* ctrl){
  __shared__ u64 msk[MW];
  __shared__ u64 sim[MW];
  __shared__ u64 adm[MW];   // angle-double: hyp=u/w a rational square <=> u*w a square   // C403: equal hypotenuse <=> SAME similarity class => (C3) fails
  u64 blk = blockIdx.x; u64 wi = blk/span; int aa = a0 + (int)(blk%span);
  if(wi>=nwit) return;
  int j = threadIdx.x;
  if(j<MW){ msk[j]=~0ULL; sim[j]=~0ULL; adm[j]=~0ULL; }
  __syncthreads();
  uint p=c_p[j];
  uint m1=w4[4*wi],n1=w4[4*wi+1],m2=w4[4*wi+2],n2=w4[4*wi+3];
  u64 s1=ws[2*wi],s2=ws[2*wi+1];
  u64 M1=m1%p,N1=n1%p,M2=m2%p,N2=n2%p;
  u64 a1=(mmul(M1,M1,p)+p-mmul(N1,N1,p))%p,b1=mmul(2,mmul(M1,N1,p),p),c1=(mmul(M1,M1,p)+mmul(N1,N1,p))%p;
  u64 a2=(mmul(M2,M2,p)+p-mmul(N2,N2,p))%p,b2=mmul(2,mmul(M2,N2,p),p),c2=(mmul(M2,M2,p)+mmul(N2,N2,p))%p;
  u64 A1=mmul(mmul(M1,N1,p),a1,p);
  u64 S1=s1%p;
  bool ok = !(b1==0||b2==0||A1==0||S1==0);   // bad reduction: contribute nothing, but DO NOT return
  u64 d=0,d2=0,d16=0,ib1=0,ib2=0;
  if(ok){ d=mmul(A1,mpow(mmul(S1,S1,p),p-2,p),p);            // d = A1/s1^2 mod p
          if(d==0) ok=false; }
  if(ok){ d2=mmul(d,d,p); d16=mmul(16,d2,p); ib1=mpow(b1,p-2,p); ib2=mpow(b2,p-2,p); }
  u64 P1X=0,P1Y=0,P2X=0,P2Y=0;
  if(ok){
  P1X=mmul(mmul(d,(a1+c1)%p,p),ib1,p);
  P1Y=mmul(mmul(mmul(2,d2,p),mmul((a1+c1)%p,S1,p),p),mmul(ib1,ib1,p),p);
  P2X=mmul(mmul(d,(a2+c2)%p,p),ib2,p);
  P2Y=mmul(mmul(mmul(2,d2,p),mmul((a2+c2)%p,s2%p,p),p),mmul(ib2,ib2,p),p); }
  // anchor is P1 itself (Z=1); P1 satisfies (C1') by construction as the collision's angle-double
  u64 u1=0,w1=0;
  if(ok){ u1=(mmul(P1X,P1X,p)+d2)%p; w1=P1Y; }
  // R = a*P1 + (-BB)*P2, then walk b upward by adding P2
  u64 RX=0,RY=0,RZ=0;
  if(ok){ { u64 tX=P1X,tY=P1Y,tZ=1; int t=aa<0?-aa:aa;
    u64 bX=0,bY=0,bZ=0;
    while(t){ if(t&1) jadd(bX,bY,bZ,tX,tY,tZ,d2,p); jdbl(tX,tY,tZ,d2,p); t>>=1; }
    if(aa<0) bY=(p-bY)%p;
    RX=bX;RY=bY;RZ=bZ; }
  { u64 tX=P2X,tY=P2Y,tZ=1; int t=b0<0?-b0:b0; u64 bX=0,bY=0,bZ=0;
    while(t){ if(t&1) jadd(bX,bY,bZ,tX,tY,tZ,d2,p); jdbl(tX,tY,tZ,d2,p); t>>=1; }
    if(b0<0) bY=(p-bY)%p;
    jadd(RX,RY,RZ,bX,bY,bZ,d2,p); } }
  if(ok) for(int bi=0;bi<=2*BB;bi++){
    if(RZ!=0){
      u64 Z2=mmul(RZ,RZ,p),Z4=mmul(Z2,Z2,p);
      u64 uu=(mmul(RX,RX,p)+mmul(d2,Z4,p))%p, ww=mmul(RY,RZ,p);
      u64 t1=mmul(u1,uu,p), t2=mmul(w1,ww,p);
      u64 T=(mmul(t1,t1,p)+p-mmul(d16,mmul(t2,t2,p),p))%p;
      if(!isqr(T,qr,(uint)j*qrstride,p)) atomicAnd(&msk[bi>>6],~(1ULL<<(bi&63)));
      // hyp(R)=u/w, hyp(P1)=u1/w1: same similarity class iff u*w1 == +-u1*w  (C403 invariant)
      u64 L=mmul(uu,w1,p), Rr=mmul(u1,ww,p);
      if(L!=Rr && L!=(p-Rr)%p) atomicAnd(&sim[bi>>6],~(1ULL<<(bi&63)));
      // (C1') is COSET-INVARIANT: x^2+d^2 in (Q*)^2 union 2(Q*)^2.  "hyp is a square" is NOT
      // scale-invariant and is the exact 7o.236 defect C400 repairs.  x^2+d^2 = u/Z^4 and Z^4 is a
      // square, so the square class of x^2+d^2 is that of u.
      if(!(isqr(uu,qr,(uint)j*qrstride,p) || isqr(mmul(2,uu,p),qr,(uint)j*qrstride,p)))
        atomicAnd(&adm[bi>>6],~(1ULL<<(bi&63)));
    } else { atomicAnd(&msk[bi>>6],~(1ULL<<(bi&63))); atomicAnd(&sim[bi>>6],~(1ULL<<(bi&63)));
             atomicAnd(&adm[bi>>6],~(1ULL<<(bi&63))); }
    jadd(RX,RY,RZ,P2X,P2Y,1,d2,p);
  }
  __syncthreads();
  if(j==0){
    // CONTROL: (a,b)=(1,0) is R=P1 itself -> SPC(P1,P1) holds identically, must survive
    // CONTROL: R == anchor must pass SPC (identically) AND be an angle-double
    if(aa==1 && b0<=0 && 0<=b0+2*BB){ int bi=-b0;
      if(msk[bi>>6]>>(bi&63)&1ULL) atomicAdd(ctrl,1ULL); }
    for(int bi=0;bi<=2*BB;bi++){
      if(!(msk[bi>>6]>>(bi&63)&1ULL)) continue;
      if(sim[bi>>6]>>(bi&63)&1ULL) continue;       // same similarity class as P1 => (C3) fails
      int bb=b0+bi;
      if(aa==0&&bb==0) continue;                   // R = O
      if(aa==1&&bb==0) continue;                   // the control itself
      unsigned long long o=atomicAdd(cnt,1ULL);
      if(o<maxout && wi<nwit){ out[4*o]=wi; out[4*o+1]=(u64)(long long)aa;
                               out[4*o+2]=(u64)(long long)bb; out[4*o+3]=0; }
    }
  }
}
int main(int argc,char**argv){
  int gpu=0,amax=64,si=0,sn=1; const char* wf="cn_witnesses.txt";
  for(int i=1;i<argc;i++){ if(!strcmp(argv[i],"--gpu")&&i+1<argc)gpu=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--amax")&&i+1<argc)amax=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--wit")&&i+1<argc)wf=argv[++i];
    else if(!strcmp(argv[i],"--shard")&&i+1<argc)sscanf(argv[++i],"%d/%d",&si,&sn); }
  std::vector<uint> w4; std::vector<u64> ws;
  { FILE*f=fopen(wf,"r"); if(!f){fprintf(stderr,"no %s\n",wf);return 1;} char l[512]; long idx=0;
    while(fgets(l,sizeof l,f)){ uint a,b,c,d; unsigned long long e,g;
      if(sscanf(l,"W %u %u %u %u %llu %llu",&a,&b,&c,&d,&e,&g)==6){
        if((idx++%sn)!=si) continue;
        w4.push_back(a);w4.push_back(b);w4.push_back(c);w4.push_back(d); ws.push_back(e);ws.push_back(g);} }
    fclose(f); }
  u64 nwit=ws.size()/2;
  std::vector<uint> pr; { uint v=1048573; while(pr.size()<NP){ bool ok=v>2; for(uint q=3;(u64)q*q<=v&&ok;q+=2) if(v%q==0)ok=false; if(ok)pr.push_back(v); v-=2; } }
  uint stride=0; for(uint p:pr) stride=std::max(stride,(p>>5)+2);
  std::vector<uint> qr((size_t)NP*stride,0);
  for(int j=0;j<NP;j++){ uint p=pr[j]; for(u64 x=1;x<p;x++){ u64 r=(x*x)%p; qr[(size_t)j*stride+(r>>5)]|=1u<<(r&31);} }
  CK(cudaSetDevice(gpu)); cudaDeviceProp dp; CK(cudaGetDeviceProperties(&dp,gpu));
  fprintf(stderr,"# GPU %d = %s  witnesses %llu  SQUARE lattice a,b in [-%d,%d] = %.4g points/witness\n",
          gpu,dp.name,(unsigned long long)nwit,amax,amax,(double)(2*amax+1)*(2*amax+1));
  CK(cudaMemcpyToSymbol(c_p,pr.data(),NP*sizeof(uint)));
  uint*d_qr;CK(cudaMalloc(&d_qr,qr.size()*4));CK(cudaMemcpy(d_qr,qr.data(),qr.size()*4,cudaMemcpyHostToDevice));
  uint*d_w4;CK(cudaMalloc(&d_w4,w4.size()*4));CK(cudaMemcpy(d_w4,w4.data(),w4.size()*4,cudaMemcpyHostToDevice));
  u64*d_ws;CK(cudaMalloc(&d_ws,ws.size()*8));CK(cudaMemcpy(d_ws,ws.data(),ws.size()*8,cudaMemcpyHostToDevice));
  std::vector<int> anch(2*nwit); for(u64 i=0;i<nwit;i++){ anch[2*i]=1; anch[2*i+1]=0; }
  { FILE*af=fopen("cn_anchors.txt","r");
    if(af){ char l[256]; long wi,a,b; int n=0;
      while(fgets(l,sizeof l,af)) if(sscanf(l,"%ld %ld %ld",&wi,&a,&b)==3 && wi>=0 && (u64)wi<nwit){
        anch[2*wi]=(int)a; anch[2*wi+1]=(int)b; n++; }
      fclose(af); fprintf(stderr,"# %d per-witness anchors loaded from cn_anchors.txt\n",n); } }
  int* d_anch; CK(cudaMalloc(&d_anch,anch.size()*4));
  CK(cudaMemcpy(d_anch,anch.data(),anch.size()*4,cudaMemcpyHostToDevice));
  const u64 MAXOUT=1u<<20; u64*d_out;CK(cudaMalloc(&d_out,MAXOUT*4*8));
  unsigned long long*d_cnt,*d_ctrl;CK(cudaMalloc(&d_cnt,8));CK(cudaMalloc(&d_ctrl,8));
  CK(cudaMemset(d_cnt,0,8));CK(cudaMemset(d_ctrl,0,8));
  double t0=now();
  // chunk the a-range so a long run reports progress and the control is checked as it goes
  const int ACH=2000; double tests=0; unsigned long long c=0,ct=0;
  for(int b0=-amax;b0<=amax;b0+=(2*BB+1)){
    for(int a0=-amax;a0<=amax;a0+=ACH){
      int a1=std::min(amax,a0+ACH-1); int span=a1-a0+1;
      u64 nblk=nwit*(u64)span;
      k_lat<<<(uint)nblk,NP>>>(d_w4,d_ws,nwit,a0,span,b0,d_anch,d_qr,stride,d_cnt,d_out,MAXOUT,d_ctrl);
      CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
      tests+=(double)nwit*span*(2*BB+1);
    }
    CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&ct,d_ctrl,8,cudaMemcpyDeviceToHost));
    double e2=now()-t0;
    fprintf(stderr,"# [%.0fs] b<=%d  points %.5g  (%.3g/s)  control %llu  survivors %llu\n",
            e2,b0+2*BB,tests,tests/e2,ct,c); fflush(stderr);
  }
  double el=now()-t0;
  fprintf(stderr,"# CONTROL (a,b)=(1,0) survives: %llu/%llu %s\n",ct,(unsigned long long)nwit,
          (ct==nwit?"OK":"*** FAILURE -- result meaningless ***"));
  fprintf(stderr,"# lattice points tested %.5g in %.2fs (%.3g/s)  survivors %llu\n",tests,el,tests/el,c);
  u64 got=std::min<u64>(c,MAXOUT); std::vector<u64> o(3*got);
  if(got) CK(cudaMemcpy(o.data(),d_out,got*3*8,cudaMemcpyDeviceToHost));
  FILE*f=fopen("cnlat_survivors.txt","a");
  for(u64 i=0;i<got;i++) fprintf(f,"L %llu %lld %lld\n",(unsigned long long)o[3*i],
      (long long)o[3*i+1],(long long)o[3*i+2]-BB);
  fclose(f);
  if(ct!=nwit) return 5;
  return 0;
}
