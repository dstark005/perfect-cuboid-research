// fibersieve.cu -- GPU search in the MASTER-TUPLE (fiber) parametrisation of the perfect cuboid.
//
// For coprime opposite-parity (a,b) and (m,n), with U=m^2-n^2, V=2mn, W=m^2+n^2, the tuple
//   X = U1 U/g, Y = V1 U/g, Z = U1 V/g   (U1=a^2-b^2, V1=2ab, g=gcd(U1,U))
// automatically satisfies X^2+Y^2 = square and X^2+Z^2 = square (project claim C1, re-verified
// exactly in fiber_math.py).  It is a PERFECT CUBOID iff, in addition, BOTH homogeneous quartics
//   P*(a,b) = V^2 b^4 + (4U^2 - 2V^2) a^2 b^2 + V^2 a^4        (<=> Y^2+Z^2 square)
//   Q*(a,b) = W^2 b^4 + 2(U^2 - V^2) a^2 b^2 + W^2 a^4         (<=> X^2+Y^2+Z^2 square)
// are perfect squares (claim C2, re-verified exactly).  Every primitive perfect cuboid arises this
// way exactly once (surjectivity + uniqueness; independently proved in this session's consultation).
//
// SIEVE: for each prime p and each residue r = b mod p, the admissible a mod p form a p-bit mask.
// A 64-bit window of that (doubled) mask is ANDed across primes; a surviving bit is an (a,b) to be
// verified exactly on the host.  The forms are used HOMOGENEOUSLY -- the class a == 0 (mod p), i.e.
// the point t = infinity, is included.  (The project previously shipped an affine version that
// omitted it and wrongly discarded 2103 genuine candidates on one fiber: CLAIMS.md C69/C85.)
//
// nvcc -O3 -arch=native -o fibersieve fibersieve.cu
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
#ifdef _OPENMP
#include <omp.h>
#endif
typedef unsigned long long u64; typedef unsigned __int128 u128; typedef unsigned uint;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define MAXP 40                     // sieving primes per fiber

__constant__ uint c_p[MAXP];        // the prime list (global, same for every fiber)
__constant__ uint c_words[MAXP];    // words per residue class of the doubled pattern
__constant__ u64  c_off[MAXP];      // offset of prime i inside one fiber's pattern block (in u64)
__constant__ u64  c_fstride;        // u64 words per fiber

__device__ __forceinline__ u64 window(const u64* pat, uint words, uint s){
  uint w=s>>6, o=s&63; u64 lo=pat[w]; u64 hi=(w+1<words)?pat[w+1]:0ULL;
  return o ? ((lo>>o)|(hi<<(64-o))) : lo;
}

// one thread = (fiber, b, block of 64 consecutive a)
__global__ void k_fsieve(const u64* __restrict__ pats, const unsigned char* __restrict__ ord,
                         uint nf, uint np, long long b0, long long nb, long long a0, long long nablk,
                         long long amax, long long amin0, u64* out, unsigned long long* cnt, unsigned long long maxout){
  size_t idx=blockIdx.x*(size_t)blockDim.x+threadIdx.x;
  size_t total=(size_t)nf*nb*nablk; if(idx>=total) return;
  uint fi=(uint)(idx/((size_t)nb*nablk)); size_t rem=idx%((size_t)nb*nablk);
  long long b=b0+(long long)(rem/nablk); long long ablk=a0+64LL*(long long)(rem%nablk);
  // opposite parity: keep only a with a != b (mod 2)
  u64 m = ((ablk^b)&1LL) ? 0x5555555555555555ULL : 0xAAAAAAAAAAAAAAAAULL;
  // a must exceed b, and stay within amax
  if(b>=ablk){ long long k=b-ablk+1; m = (k>=64)? 0ULL : (m & (~0ULL<<k)); }
  if(ablk+63>amax){ long long k=amax-ablk+1; if(k<=0) return; if(k<64) m &= (~0ULL>>(64-k)); }
  if(ablk<amin0){ long long k=amin0-ablk; if(k>=64) return; m &= (~0ULL<<k); }   // shell lower edge
  if(!m) return;
  const u64* fpat=pats+(size_t)fi*c_fstride;
  const unsigned char* fo=ord+(size_t)fi*MAXP;
  for(uint j=0;j<np && m;j++){
    uint i=fo[j]; uint p=c_p[i];
    uint r=(uint)(b%p), s=(uint)(ablk%p);
    m &= window(fpat+c_off[i]+(size_t)r*c_words[i], c_words[i], s);
  }
  while(m){ uint bit=__ffsll((long long)m)-1; m&=m-1;
    unsigned long long o=atomicAdd(cnt,1ULL);
    if(o<maxout){ out[3*o]=(u64)fi; out[3*o+1]=(u64)(ablk+bit); out[3*o+2]=(u64)b; } }
}

// ---------------------------------------------------------------- host
static bool issq_mod(u64 v, uint p, const std::vector<char>& Q){ return Q[v%p]!=0; }
int main(int argc,char**argv){
  if(argc<5){ fprintf(stderr,"usage: fibersieve fibers.txt A B gpu [--np N] [--chunkb N] [--brick]\n"
                             "  searches coprime opposite-parity (a,b), b in [1,B], b < a <= A, over every fiber in fibers.txt\n"
                             "  --brick : sieve on P* only (Euler-brick mode; used for the planted-witness test)\n"); return 1; }
  const char* ffile=argv[1]; long long A=atoll(argv[2]); long long B=atoll(argv[3]); int gpu=atoi(argv[4]);
  uint np=24; long long chunkb=4096; int brick=0; long long amin=1;
  for(int i=5;i<argc;i++){ if(!strcmp(argv[i],"--np")&&i+1<argc) np=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--chunkb")&&i+1<argc) chunkb=atoll(argv[++i]);
    else if(!strcmp(argv[i],"--brick")) brick=1;
    else if(!strcmp(argv[i],"--amin")&&i+1<argc) amin=atoll(argv[++i]); }
  // fibers
  std::vector<std::pair<long long,long long>> fib;
  { FILE* f=fopen(ffile,"r"); if(!f){fprintf(stderr,"no fiber file\n"); return 1;}
    long long m,n; while(fscanf(f,"%lld %lld",&m,&n)==2) fib.push_back({m,n}); fclose(f); }
  uint nf=(uint)fib.size(); if(!nf){fprintf(stderr,"no fibers\n"); return 1;}
  // prime pool: the projective wheel primes first, then generic primes (2 and 3 carry no information)
  std::vector<uint> pool={7,11,19,13,17,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131,137,139,149,151,157,163,167,173,179,181,191};
  if(np>pool.size()) np=(uint)pool.size(); if(np>MAXP) np=MAXP;
  std::vector<uint> P(pool.begin(),pool.begin()+np);
  std::vector<uint> words(np); std::vector<u64> off(np); u64 fstride=0;
  // the pattern has period p but a 64-bit window may start at any s < p, so it must be
  // replicated to at least p+64 bits (NOT 2p: for p < 64 that is too short).
  for(uint i=0;i<np;i++){ words[i]=(P[i]+64+63)/64; off[i]=fstride; fstride+=(u64)P[i]*words[i]; }
  fprintf(stderr,"# fibers=%u primes=%u pattern words/fiber=%llu (%.1f MB total)\n",
          nf,np,(unsigned long long)fstride,(double)nf*fstride*8/1e6);
  // patterns
  std::vector<u64> pats((size_t)nf*fstride,0ULL);
  std::vector<unsigned char> ord((size_t)nf*MAXP,0);
  #pragma omp parallel for schedule(dynamic,8)
  for(int fi=0; fi<(int)nf; fi++){
    long long m=fib[fi].first, n=fib[fi].second;
    u128 U=(u128)(m*m-n*n), V=(u128)(2*m*n), Wq=(u128)(m*m+n*n);
    std::vector<std::pair<double,uint>> sel;
    for(uint i=0;i<np;i++){ uint p=P[i]; std::vector<char> Q(p,0); for(uint t=0;t<p;t++) Q[(u64)t*t%p]=1;
      u64 Um=(u64)(U%p), Vm=(u64)(V%p), Wm=(u64)(Wq%p);
      u64 cP0=(Vm*Vm)%p, cP1=(( (4*Um%p)*Um%p + p*p - 2*Vm%p*Vm%p )%p), cQ0=(Wm*Wm)%p,
          cQ1=((2*((Um*Um%p + p - Vm*Vm%p)%p))%p);
      cP1=((4*Um%p*Um%p)%p + (p - (2*((Vm*Vm)%p))%p))%p;
      long cnt1=0;
      for(uint r=0;r<p;r++){
        u64* row=pats.data()+(size_t)fi*fstride+off[i]+(size_t)r*words[i];
        for(uint s=0;s<p;s++){
          u64 a2=(u64)s*s%p, b2=(u64)r*r%p, a4=a2*a2%p, b4=b2*b2%p;
          u64 Pv=(cP0*b4 + cP1*(a2*b2%p) + cP0*a4)%p;
          u64 Qv=(cQ0*b4 + cQ1*(a2*b2%p) + cQ0*a4)%p;
          bool ok = Q[Pv] && (brick? true : Q[Qv]);
          if(ok){ for(uint t2=s; t2<64*words[i]; t2+=p) row[t2>>6] |= 1ULL<<(t2&63); cnt1++; }
        } }
      sel.push_back({(double)cnt1/((double)p*p), i});
    }
    std::sort(sel.begin(),sel.end());                       // most selective prime first
    for(uint j=0;j<np;j++) ord[(size_t)fi*MAXP+j]=(unsigned char)sel[j].second;
  }
  CK(cudaSetDevice(gpu));
  CK(cudaMemcpyToSymbol(c_p,P.data(),np*4)); CK(cudaMemcpyToSymbol(c_words,words.data(),np*4));
  CK(cudaMemcpyToSymbol(c_off,off.data(),np*8)); CK(cudaMemcpyToSymbol(c_fstride,&fstride,8));
  u64* d_pats; CK(cudaMalloc(&d_pats,pats.size()*8)); CK(cudaMemcpy(d_pats,pats.data(),pats.size()*8,cudaMemcpyHostToDevice));
  unsigned char* d_ord; CK(cudaMalloc(&d_ord,ord.size())); CK(cudaMemcpy(d_ord,ord.data(),ord.size(),cudaMemcpyHostToDevice));
  const unsigned long long maxout=1ULL<<22;
  u64* d_out; CK(cudaMalloc(&d_out,maxout*24)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8));
  double t0=now(); unsigned long long tot=0;
  // exact number of (a,b) searched: amin<=a<=A, 1<=b<min(a,B+1), a-b odd
  double pairs=0; for(long long aa=amin; aa<=A; aa++){ long long bm=std::min(aa-1,B); pairs += (double)((bm+ (aa%2==0?1:0))/2 + ((aa%2==1 && bm>=1)?(bm+1)/2 - (bm+1)/2 :0)); }
  { double q=0; for(long long aa=amin; aa<=A; aa++){ long long bm=std::min(aa-1,B); long long odd=(aa%2==0)?((bm+1)/2):(bm/2); q+=(double)odd; } pairs=q*(double)nf; }   // x number of fibers
  // the growing box is covered by shells: pairs with b < a <= A and a >= amin, PLUS pairs with
  // a < amin and b in [amin, a) -- the latter is empty since b < a.  So one shell = a in [amin,A].
  long long ablk0=(amin-1)/64;
  for(long long bs=1; bs<=B; bs+=chunkb){
    long long nb=std::min(chunkb,B-bs+1);
    long long nablk=(A+63)/64 - ablk0; if(nablk<=0) break;
    CK(cudaMemset(d_cnt,0,8));
    size_t total=(size_t)nf*nb*nablk; uint bl=256; size_t grid=(total+bl-1)/bl;
    k_fsieve<<<(uint)grid,bl>>>(d_pats,d_ord,nf,np,bs,nb,ablk0*64,nablk,A,amin,d_out,d_cnt,maxout);
    CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost));
    if(c>maxout){ fprintf(stderr,"output overflow\n"); return 3; }
    std::vector<u64> h(3*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*24,cudaMemcpyDeviceToHost));
    for(unsigned long long j=0;j<c;j++) printf("S %lld %lld %llu %llu\n",fib[h[3*j]].first,fib[h[3*j]].second,h[3*j+1],h[3*j+2]);
    tot+=c;
    fflush(stdout);
  }
  double dt=now()-t0;
  fprintf(stderr,"searched %u fibers, b in [1,%lld], a in (b,%lld]: ~%.4g (a,b) pairs in %.2fs (%.4g pairs/s): %llu survivors%s\n",
          nf,B,A,pairs,dt,pairs/dt,tot,brick?" [BRICK MODE: P* only]":"");
  return 0;
}
