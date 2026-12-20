// mwsieve.cu -- GPU modular sieve over Mordell-Weil coefficient vectors (Track C).
// For a fiber curve E: y^2 = x^3 + a2 x^2 + a4 x + a6 (integral, a1=a3=0) with generators P_1..P_r and torsion points T_k, the rational
// function t = y / (2A (x + c)) gives the fiber parameter.  For each good prime p the host supplies the reductions of E, P_i, T_k.
// A thread takes one coefficient vector (n_1,..,n_r, k) and, prime by prime, computes R = sum n_i P_i + T_k in E(F_p) (affine
// double-and-add), t_bar = y/(2A(x+c)), and the Legendre symbol of Qbar(t_bar) = W^2 t^4 + 2D t^2 + W^2.  A non-residue rejects the vector
// (exactly: if Q(t) were a rational square with t p-integral, Qbar(t_bar) would be a square or 0).  R = O, a pole of t, or Qbar = 0 -> pass.
// Survivors are written out for exact CPU reconstruction with PARI.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define MAXP 64
#define MAXG 3
#define MAXT 16
struct PrimeData { u64 p, a2, a4, a6, twoA, c, W2, twoD; u64 gx[MAXG], gy[MAXG]; unsigned char ginf[MAXG]; u64 tx[MAXT], ty[MAXT]; unsigned char tinf[MAXT]; };
__constant__ PrimeData c_pd[MAXP];
__device__ __forceinline__ u64 mulmod(u64 a, u64 b, u64 p){ return (a*b) % p; }   // primes < 2^31: a*b < 2^62 fits in u64
__device__ __forceinline__ u64 addmod(u64 a, u64 b, u64 p){ u64 s=a+b; return (s>=p)?s-p:s; }
__device__ __forceinline__ u64 submod(u64 a, u64 b, u64 p){ return (a>=b)?a-b:a+p-b; }
__device__ u64 powmod(u64 a, u64 e, u64 p){ u64 r=1; a%=p; while(e){ if(e&1) r=mulmod(r,a,p); a=mulmod(a,a,p); e>>=1; } return r; }
__device__ __forceinline__ u64 invmod(u64 a, u64 p){ return powmod(a, p-2, p); }
struct Pt { u64 x, y; bool inf; };
__device__ Pt padd(const Pt& P, const Pt& Q, const PrimeData& d){
  u64 p=d.p; if(P.inf) return Q; if(Q.inf) return P;
  u64 lam;
  if(P.x==Q.x){ if(addmod(P.y,Q.y,p)==0) return Pt{0,0,true};
    // lambda = (3x^2 + 2 a2 x + a4) / (2y)
    u64 num=addmod(addmod(mulmod(3,mulmod(P.x,P.x,p),p), mulmod(2,mulmod(d.a2,P.x,p),p),p), d.a4,p); lam=mulmod(num, invmod(addmod(P.y,P.y,p),p),p); }
  else { lam=mulmod(submod(Q.y,P.y,p), invmod(submod(Q.x,P.x,p),p),p); }
  u64 x3=submod(submod(submod(mulmod(lam,lam,p), d.a2,p), P.x,p), Q.x,p);
  u64 y3=submod(mulmod(lam, submod(P.x,x3,p),p), P.y,p);
  return Pt{x3,y3,false}; }
__device__ Pt pmul(Pt P, long long n, const PrimeData& d){ if(n<0){ n=-n; if(!P.inf) P.y=(P.y==0)?0:d.p-P.y; } Pt R{0,0,true}; while(n){ if(n&1) R=padd(R,P,d); P=padd(P,P,d); n>>=1; } return R; }
__global__ void k_sieve(unsigned np, int r, int nt, long long n1lo, long long n1hi, long long n2lo, long long n2hi, long long n3lo, long long n3hi, u64* out, unsigned long long* cnt, unsigned long long maxout, unsigned long long offset, unsigned long long count){
  long long L1=n1hi-n1lo+1, L2=n2hi-n2lo+1, L3=n3hi-n3lo+1; unsigned long long total=(unsigned long long)L1*L2*L3*nt;
  unsigned long long idx=offset+blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x; if(idx>=total || idx>=offset+count) return;
  int k=idx%nt; unsigned long long q=idx/nt; long long n1=n1lo+(long long)(q%L1); q/=L1; long long n2=n2lo+(long long)(q%L2); q/=L2; long long n3=n3lo+(long long)q;
  int fails=0; unsigned rejected_at=0xffffffffu;
  for(unsigned j=0;j<np;j++){
    const PrimeData& d=c_pd[j]; u64 p=d.p;
    Pt R{0,0,true};
    if(r>=1 && n1){ Pt G{d.gx[0],d.gy[0],d.ginf[0]!=0}; R=padd(R,pmul(G,n1,d),d); }
    if(r>=2 && n2){ Pt G{d.gx[1],d.gy[1],d.ginf[1]!=0}; R=padd(R,pmul(G,n2,d),d); }
    if(r>=3 && n3){ Pt G{d.gx[2],d.gy[2],d.ginf[2]!=0}; R=padd(R,pmul(G,n3,d),d); }
    Pt T{d.tx[k],d.ty[k],d.tinf[k]!=0}; R=padd(R,T,d);
    if(R.inf) continue;                                  // pass (t has p in the denominator)
    u64 den=mulmod(d.twoA, addmod(R.x,d.c,p),p); if(den==0) continue;   // pole of t: pass
    u64 t=mulmod(R.y, invmod(den,p),p); u64 t2=mulmod(t,t,p);
    u64 Qv=addmod(addmod(mulmod(d.W2,mulmod(t2,t2,p),p), mulmod(d.twoD,t2,p),p), d.W2,p);
    if(Qv==0) continue;
    if(powmod(Qv,(p-1)/2,p)!=1){ rejected_at=j; break; }
  }
  if(rejected_at==0xffffffffu){ unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[4*o]=(u64)n1; out[4*o+1]=(u64)n2; out[4*o+2]=(u64)n3; out[4*o+3]=(u64)k; } }
}
int main(int argc,char**argv){
  // usage: mwsieve data.bin n1lo n1hi n2lo n2hi n3lo n3hi gpu [maxout]
  if(argc<9){fprintf(stderr,"usage: mwsieve data.bin n1lo n1hi n2lo n2hi n3lo n3hi gpu [maxout]\n"); return 1;}
  FILE* f=fopen(argv[1],"rb"); if(!f){fprintf(stderr,"no data file\n"); return 1;}
  unsigned np; int r, nt; if(fread(&np,4,1,f)!=1||fread(&r,4,1,f)!=1||fread(&nt,4,1,f)!=1) return 1;
  std::vector<PrimeData> pd(np); if(fread(pd.data(),sizeof(PrimeData),np,f)!=np){fprintf(stderr,"short read\n"); return 1;} fclose(f);
  long long b[6]; for(int i=0;i<6;i++) b[i]=atoll(argv[2+i]); int gpu=atoi(argv[8]); unsigned long long maxout=argc>9?strtoull(argv[9],0,10):(1ULL<<22);
  CK(cudaSetDevice(gpu)); CK(cudaMemcpyToSymbol(c_pd,pd.data(),np*sizeof(PrimeData)));
  u64* d_out; CK(cudaMalloc(&d_out,maxout*32)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8)); CK(cudaMemset(d_cnt,0,8));
  unsigned long long total=(unsigned long long)(b[1]-b[0]+1)*(b[3]-b[2]+1)*(b[5]-b[4]+1)*nt; double t0=now();
  const unsigned long long CH=1ULL<<26; std::vector<u64> h; unsigned long long c=0;   // chunked launches: any lattice size, grid <= 2^18 blocks
  for(unsigned long long off=0; off<total; off+=CH){ unsigned long long cnt_chunk=std::min(CH,total-off); CK(cudaMemset(d_cnt,0,8));
    k_sieve<<<(unsigned)((cnt_chunk+255)/256),256>>>(np,r,nt,b[0],b[1],b[2],b[3],b[4],b[5],d_out,d_cnt,maxout,off,cnt_chunk); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    unsigned long long cc; CK(cudaMemcpy(&cc,d_cnt,8,cudaMemcpyDeviceToHost)); if(cc>maxout){fprintf(stderr,"output overflow in chunk\n"); return 3;}
    size_t old=h.size(); h.resize(old+4*cc); if(cc) CK(cudaMemcpy(h.data()+old,d_out,cc*32,cudaMemcpyDeviceToHost)); c+=cc; }
  double dt=now()-t0;
  fprintf(stderr,"screened %llu vectors x %u primes in %.3fs (%.3g vectors/s), %llu survivors\n",total,np,dt,total/dt,c);
  for(unsigned long long i=0;i<c;i++) printf("%lld %lld %lld %lld\n",(long long)h[4*i],(long long)h[4*i+1],(long long)h[4*i+2],(long long)h[4*i+3]);
  return 0; }
