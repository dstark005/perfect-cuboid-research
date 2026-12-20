// oddedge.cu -- GPU search for a perfect cuboid by its unique odd edge x (new territory: x beyond the published odd-edge bound).
// Facts used (all elementary, proved in code/oddedge/README.md): a primitive perfect cuboid has exactly one odd edge x; every other edge and
// the face diagonal c of the two even edges are legs of Pythagorean triples with odd leg x, i.e. members of
//     S_x = { (v-u)/2 : u*v = x^2, u < v }  (u,v odd),
// and the body diagonal is then automatic (x^2 + c^2 = d^2 with d = c + u_3).  Also y,z,c even  <=>  u == v (mod 4);
// at least two of x,y,z are divisible by 3; at least one of x,y,z is divisible by 5.
// So: perfect cuboid with odd edge x  <=>  y, z, c in S_x (even members) with y^2 + z^2 = c^2.
// Per x (thread): factor x from the segmented sieve data, enumerate the even members of S_x exactly in 128 bits (x < 2^47 so x^2 < 2^94),
// hash the low 64 bits of c^2, and test every pair (y,z): probe (y^2+z^2) mod 2^64 in the hash; a probe hit is written out for exact CPU check.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define MAXF 8          // prime-factor slots per x (x < 2^47 has at most 12 distinct primes; 8 slots + cofactor cover all x with <= 9 distinct primes; overflow -> flagged for CPU)
#define MAXS 1024       // max even members of S_x handled on the GPU (else flagged)
#define HB 4096         // hash buckets (power of 2)
// ---- kernel 1: for each sieving prime p, append p to the factor lists of its odd multiples in the block [X0, X0 + 2*B)
__global__ void k_sieve(const unsigned* __restrict__ primes, unsigned np, u64 X0, unsigned B, unsigned* fac, unsigned* nf, unsigned* overflow){
  // block per prime, 256 stripes per prime (thread t handles every 256th odd multiple) -> no load imbalance from small primes
  unsigned pi=blockIdx.x; if(pi>=np) return; u64 p=primes[pi]; unsigned t=threadIdx.x;
  u64 m=((X0+p-1)/p)*p; if((m&1ULL)==0) m+=p; u64 end=X0+2ULL*B; m+=2ULL*p*t;
  for(; m<end; m+=2ULL*p*blockDim.x){ unsigned i=(unsigned)((m-X0)>>1); unsigned k=atomicAdd(&nf[i],1u); if(k<MAXF) fac[(size_t)i*MAXF+k]=(unsigned)p; else atomicOr(&overflow[i>>5],1u<<(i&31)); }
}
__device__ __forceinline__ u64 mul64lo(u64 a, u64 b){ return a*b; }
struct Leg { u64 lo, hi; };   // 128-bit value
__device__ __forceinline__ void mul128(u64 a, u64 b, u64& lo, u64& hi){ lo=a*b; hi=__umul64hi(a,b); }
__device__ __forceinline__ u64 hash64(u64 v){ v^=v>>33; v*=0xff51afd7ed558ccdULL; v^=v>>33; v*=0xc4ceb9fe1a85ec53ULL; v^=v>>33; return v; }
// ---- kernel 2: per x, enumerate even members of S_x (exact 128-bit), hash c^2 mod 2^64, test all pairs
__device__ __forceinline__ u64 mod128(u64 lo, u64 hi, u64 m, u64 two64modm){ return ((hi%m)*two64modm + lo%m)%m; }
__device__ __forceinline__ bool isqr(u64 v, u64 p){ if(v==0) return true; u64 r=1,a=v%p,e=(p-1)/2; while(e){ if(e&1) r=(u64)(((u128)r*a)%p); a=(u64)(((u128)a*a)%p); e>>=1; } return r==1; }
__global__ void k_search(u64 X0, unsigned B, const unsigned* __restrict__ fac, const unsigned* __restrict__ nf, const unsigned* __restrict__ overflow, u64* out, unsigned long long* cnt, unsigned long long maxout, u64* flagged, unsigned long long* nflag, int mode){
  unsigned i=blockIdx.x*blockDim.x+threadIdx.x; if(i>=B) return; u64 x=X0+2ULL*i; if(x<3) return;
  if(overflow[i>>5]&(1u<<(i&31))){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<1024) flagged[o]=x; return; }
  // factorization: primes from the sieve (each may divide x several times) + cofactor (prime > sqrt limit, exponent 1)
  unsigned k=nf[i]; u64 rem=x; u64 pr[MAXF+1]; unsigned ex[MAXF+1]; unsigned nd=0;
  for(unsigned j=0;j<k;j++){ u64 p=fac[(size_t)i*MAXF+j]; unsigned e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[nd]=p; ex[nd]=e; nd++; } }
  if(rem>1){ pr[nd]=rem; ex[nd]=1; nd++; }
  // divisors u of x^2 = prod p^(2e): mixed radix over f_j in [0,2e_j]; u < x  <=> f "below" (2e - f); we enumerate all u and keep u < x via 128-bit compare of u vs v
  unsigned tot=1; for(unsigned j=0;j<nd;j++) tot*=(2*ex[j]+1);
  u64 S[MAXS]; u64 Shi[MAXS]; unsigned ns=0; bool ovf=false;
  unsigned f[MAXF+1]; for(unsigned j=0;j<nd;j++) f[j]=0;
  for(unsigned t=0;t<tot;t++){
    // u = prod p^f, v = prod p^(2e-f), both as 128-bit
    u64 ulo=1,uhi=0,vlo=1,vhi=0;
    for(unsigned j=0;j<nd;j++){ for(unsigned c=0;c<f[j];c++){ u64 h=__umul64hi(ulo,pr[j]); ulo*=pr[j]; uhi=uhi*pr[j]+h; } for(unsigned c=0;c<2*ex[j]-f[j];c++){ u64 h=__umul64hi(vlo,pr[j]); vlo*=pr[j]; vhi=vhi*pr[j]+h; } }
    // advance mixed radix
    for(unsigned j=0;j<nd;j++){ if(++f[j]<=2*ex[j]) break; f[j]=0; }
    bool uless = (uhi<vhi)||(uhi==vhi&&ulo<vlo); if(!uless) continue;                  // u < v
    // parity: u == v mod 4  (both odd) -> leg even
    if(((ulo&3ULL)!=(vlo&3ULL))) continue;
    // leg = (v-u)/2 in 128 bits
    u64 dlo=vlo-ulo; u64 dhi=vhi-uhi-(vlo<ulo?1:0); u64 leglo=(dlo>>1)|(dhi<<63); u64 leghi=dhi>>1;
    if(ns<MAXS){ S[ns]=leglo; Shi[ns]=leghi; ns++; } else { ovf=true; break; }
  }
  if(ovf){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<1024) flagged[o]=x; return; }
  if(ns<3) return;
  // hash of c^2 mod 2^64 for c in S_x (low 64 bits of c^2 = (leglo*leglo) mod 2^64)
  unsigned short htab[HB]; for(unsigned h=0;h<HB;h++) htab[h]=0xffff;   // stores index+1 (chain via linear probing)
  for(unsigned a=0;a<ns;a++){ u64 key=S[a]*S[a]; unsigned h=(unsigned)(hash64(key)&(HB-1)); while(htab[h]!=0xffff) h=(h+1)&(HB-1); htab[h]=(unsigned short)a; }
  // mod-3 / mod-5 theorem filters need y,z residues: leg mod 3 and mod 5 from the 128-bit value: (hi*2^64 + lo) mod m
  const u64 M3=(u64)((((u128)1)<<64)%3), M5=(u64)((((u128)1)<<64)%5);
  unsigned x3=(unsigned)(x%3), x5=(unsigned)(x%5);
  for(unsigned a=0;a<ns;a++){ u64 ya=S[a]; unsigned y3=(unsigned)(((Shi[a]%3)*M3 + ya%3)%3), y5=(unsigned)(((Shi[a]%5)*M5 + ya%5)%5);
    for(unsigned b=a+1;b<ns;b++){ u64 zb=S[b];
      if(mode==0){ unsigned z3=(unsigned)(((Shi[b]%3)*M3 + zb%3)%3); if(x3!=0 && (y3!=0 || z3!=0)) continue;    // >=2 of x,y,z divisible by 3
        unsigned z5=(unsigned)(((Shi[b]%5)*M5 + zb%5)%5); if(x5!=0 && y5!=0 && z5!=0) continue; }               // one of x,y,z divisible by 5
      if(mode==1){   // control: Euler brick test y^2+z^2 = square, via QR tests mod two 31-bit primes (exact check on the CPU)
        const u64 PP[6]={2147483647ULL,2147483629ULL,2147483587ULL,2147483579ULL,2147483563ULL,2147483549ULL}; bool ok=true;
        for(int q=0;q<6 && ok;q++){ u64 P=PP[q], T=(u64)((((u128)1)<<64)%P); u64 y1=mod128(ya,Shi[a],P,T), z1=mod128(zb,Shi[b],P,T); u64 s1=(u64)((((u128)y1*y1)%P + ((u128)z1*z1)%P)%P); if(!isqr(s1,P)) ok=false; }
        if(!ok) continue;
        unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[8*o]=x; out[8*o+1]=ya; out[8*o+2]=Shi[a]; out[8*o+3]=zb; out[8*o+4]=Shi[b]; out[8*o+5]=0; out[8*o+6]=0; out[8*o+7]=1; }
        continue; }
      u64 key=ya*ya+zb*zb;   // (y^2+z^2) mod 2^64
      unsigned h=(unsigned)(hash64(key)&(HB-1));
      while(htab[h]!=0xffff){ unsigned c=htab[h]; if(S[c]*S[c]==key){ unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[8*o]=x; out[8*o+1]=ya; out[8*o+2]=Shi[a]; out[8*o+3]=zb; out[8*o+4]=Shi[b]; out[8*o+5]=S[c]; out[8*o+6]=Shi[c]; out[8*o+7]=0; } } h=(h+1)&(HB-1); }
    } }
}
int main(int argc,char**argv){
  // usage: oddedge X0 X1 gpu [mode]   ; X0 odd, searches odd x in [X0, X1);  mode 0 = production (mod-3/5 filters), 1 = control (no theorem filters)
  if(argc<4){fprintf(stderr,"usage: oddedge X0 X1 gpu [mode]\n"); return 1;}
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); int gpu=atoi(argv[3]); int mode=argc>4?atoi(argv[4]):0; if((X0&1ULL)==0) X0++;
  if(X1>(1ULL<<47)){fprintf(stderr,"X1 too large for 128-bit legs\n"); return 1;}
  // sieving primes up to sqrt(X1)
  u64 L=1; while(L*L<X1) L++; std::vector<unsigned char> comp(L+1,0); std::vector<unsigned> primes;
  for(u64 q=3;q<=L;q+=2){ if(comp[q]) continue; primes.push_back((unsigned)q); for(u64 m=q*q;m<=L;m+=2*q) comp[m]=1; }
  CK(cudaSetDevice(gpu)); unsigned* d_primes; CK(cudaMalloc(&d_primes,primes.size()*4)); CK(cudaMemcpy(d_primes,primes.data(),primes.size()*4,cudaMemcpyHostToDevice));
  const unsigned B=1u<<22; unsigned *d_fac,*d_nf,*d_ovf; CK(cudaMalloc(&d_fac,(size_t)B*MAXF*4)); CK(cudaMalloc(&d_nf,(size_t)B*4)); CK(cudaMalloc(&d_ovf,(size_t)(B/32)*4));
  const unsigned long long maxout=1<<20; u64* d_out; CK(cudaMalloc(&d_out,maxout*64)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8)); u64* d_flag; CK(cudaMalloc(&d_flag,1024*8)); unsigned long long* d_nflag; CK(cudaMalloc(&d_nflag,8));
  double t0=now(); unsigned long long total=0, totflag=0; u64 nx=0;
  for(u64 x0=X0; x0<X1; x0+=2ULL*B){ unsigned bb=(unsigned)std::min<u64>(B,(X1-x0+1)/2); CK(cudaMemset(d_nf,0,(size_t)B*4)); CK(cudaMemset(d_ovf,0,(size_t)(B/32)*4)); CK(cudaMemset(d_cnt,0,8)); CK(cudaMemset(d_nflag,0,8));
    k_sieve<<<(unsigned)primes.size(),256>>>(d_primes,(unsigned)primes.size(),x0,bb,d_fac,d_nf,d_ovf); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    k_search<<<(bb+127)/128,128>>>(x0,bb,d_fac,d_nf,d_ovf,d_out,d_cnt,maxout,d_flag,d_nflag,mode); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    unsigned long long c,nfl; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&nfl,d_nflag,8,cudaMemcpyDeviceToHost)); if(c>maxout){fprintf(stderr,"output overflow\n"); return 3;}
    std::vector<u64> h(8*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*64,cudaMemcpyDeviceToHost)); for(unsigned long long j=0;j<c;j++) printf("%s %llu %llu %llu %llu %llu %llu %llu\n",h[8*j+7]?"B":"P",h[8*j],h[8*j+1],h[8*j+2],h[8*j+3],h[8*j+4],h[8*j+5],h[8*j+6]);
    std::vector<u64> fl(std::min<unsigned long long>(nfl,1024)); if(nfl) CK(cudaMemcpy(fl.data(),d_flag,fl.size()*8,cudaMemcpyDeviceToHost)); for(auto v: fl) printf("F %llu\n",v); if(nfl>1024) printf("F OVERFLOW %llu\n",nfl);
    total+=c; totflag+=nfl; nx+=bb; }
  double dt=now()-t0; fprintf(stderr,"searched %llu odd x in [%llu,%llu) in %.2fs (%.3g x/s): %llu probe hits, %llu flagged for CPU\n",nx,X0,X1,dt,nx/dt,total,totflag);
  return 0; }
