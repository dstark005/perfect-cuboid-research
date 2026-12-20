// ugsieve.cu -- ULTIMATE integrated odd-edge perfect-cuboid GPU sieve.
// See ../ELIMINATION_LEDGER.md for the provenance and proof of every rejection predicate.
//
// Domain : primitive perfect cuboid (x,y,z), x the unique odd edge, X0 <= x < X1 < 2^47.
// State  : x odd; y,z in S_x = { (v-u)/2 : uv = x^2, u<v }.  Accept iff y^2+z^2=c^2 with c in S_x.
// Core new elimination:
//     R(q):  (y^2+z^2) mod q  and  (x^2+y^2+z^2) mod q  must BOTH be squares mod q,
// because y^2+z^2 = c^2 and x^2+y^2+z^2 = d^2 are squares in Z.  Unconditional; it can never
// reject a genuine perfect cuboid.
//
// nvcc -O3 -arch=native -o ugsieve ugsieve.cu
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned __int128 u128; typedef unsigned uint;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}

#define MAXF   12
#define NQ      9              // cascade moduli, all < 128, packed 7 bits each in one u64
#define NM      3              // divisibility-mask primes (the cheap pre-test)
#define QB     19              // bucket modulus
#ifndef MAXS_L
#define MAXS_L 512
#endif
#define HBL    (4*MAXS_L)
#ifndef NT
#define NT     128
#endif
#ifndef NTH
#define NTH    256
#endif
#ifndef CAPM_D
#define CAPM_D 8192u
#endif
#ifndef GSPLIT
#define GSPLIT 8u
#endif //        // a giant x is striped across this many blocks (its outer loop is split)

__constant__ uint c_q[NQ], c_R64[NQ], c_R32[NQ];
__constant__ uint c_m[NM], c_mR64[NM], c_mR32[NM];
__constant__ uint c_QBR64, c_QBR32;
// R16[i][j] = 2^(16 j) mod q_i for the 13 moduli in order: NQ cascade, NM mask, then QB
#define NALL (NQ+NM+1)
__constant__ uint c_all[NALL];
__constant__ uint c_R16[NALL][6];
__constant__ u64  c_good[NQ][128][2];   // c_good[i][x mod q_i] = 128-bit mask of allowed s
__constant__ u64  c_gb[QB];             // c_gb[x mod QB] = 19-bit mask of allowed s
__constant__ u64  c_plant[5];
__constant__ int  c_mode;
__device__ unsigned long long g_visited, g_passed, g_legs;
__constant__ int c_dbg;               // 0 production, 1 NO residue filters (control), 2 Euler-brick tables

__global__ void k_sieve(const uint* __restrict__ primes, uint np, u64 X0, uint B, uint* fac, uint* nf, uint* ovf){
  uint pi=blockIdx.x; if(pi>=np) return; u64 p=primes[pi]; uint t=threadIdx.x;
  u64 m=((X0+p-1)/p)*p; if((m&1ULL)==0) m+=p; u64 end=X0+2ULL*B; m+=2ULL*p*t;
  for(; m<end; m+=2ULL*p*blockDim.x){ uint i=(uint)((m-X0)>>1); uint k=atomicAdd(&nf[i],1u);
    if(k<MAXF) fac[(size_t)i*MAXF+k]=(uint)p; else atomicOr(&ovf[i>>5],1u<<(i&31)); }
}

__device__ __forceinline__ u64 hash64(u64 v){ return (v*0x9E3779B97F4A7C15ULL)>>20; }
// leg mod q for a 128-bit leg < 2^93 (hi < 2^29): three 32-bit reductions, no 64-bit division
__device__ __forceinline__ uint legmod(u64 lo, u64 hi, uint q, uint R64, uint R32){
  uint h=(uint)hi % q, l1=((uint)(lo>>32)) % q, l0=((uint)lo) % q;
  return (h*R64 + l1*R32 + l0) % q;
}
// leg = sum_{j<6} c_j 2^(16j) with c_j < 2^16 (leg < 2^96).  One modulo per (leg,modulus):
// each term c_j * (2^(16j) mod q) < 2^16 * 128, six terms < 2^26, so the sum never overflows u32.
__device__ __forceinline__ void leg_chunks(u64 lo, u64 hi, uint* c){
  c[0]=(uint)(lo&0xffff); c[1]=(uint)((lo>>16)&0xffff); c[2]=(uint)((lo>>32)&0xffff); c[3]=(uint)((lo>>48)&0xffff);
  c[4]=(uint)(hi&0xffff); c[5]=(uint)((hi>>16)&0xffff);
}
__device__ __forceinline__ uint legmod_c(const uint* c, int k){
  const uint* R=c_R16[k];
  return (c[0]*R[0]+c[1]*R[1]+c[2]*R[2]+c[3]*R[3]+c[4]*R[4]+c[5]*R[5]) % c_all[k];
}
__device__ __forceinline__ void leg_pack(u64 lo, u64 hi, u64& pk, unsigned char& bkt, unsigned char& msk, int nq){
  uint c[6]; leg_chunks(lo,hi,c);
  pk=0;
  for(int i=0;i<nq;i++){ uint q=c_all[i]; uint r=legmod_c(c,i); pk |= ((u64)((r*r)%q))<<(7*i); }
  uint rb=legmod_c(c,NQ+NM); bkt=(unsigned char)((rb*rb)%QB);
  unsigned char m=0;
  if(nq>=5){
    #pragma unroll
    for(int i=0;i<NM;i++) if(legmod_c(c,NQ+i)==0) m|=(1u<<i);
  }
  msk=m;
}
__device__ __forceinline__ bool cascade(u64 pka, u64 pkb, const unsigned char* __restrict__ sg, int nq){
  for(int i=0;i<nq;i++){ uint q=c_q[i]; uint s=(uint)((pka>>(7*i))&127u)+(uint)((pkb>>(7*i))&127u); if(s>=q) s-=q;
    if(!sg[(i<<7)+s]) return false; }
  return true;
}
__device__ __forceinline__ void load_tables(u64 x, unsigned char* sg, uint* sgb, unsigned char* reqm){
  for(int i=0;i<NQ;i++){ uint q=c_q[i]; uint xr=(uint)(x%q); u64 g0=c_good[i][xr][0], g1=c_good[i][xr][1];
    for(uint s=threadIdx.x; s<128; s+=blockDim.x) sg[(i<<7)+s] = (unsigned char)((s<64? (g0>>s) : (g1>>(s-64)))&1ULL); }
  if(threadIdx.x==0){ *sgb=(uint)c_gb[(uint)(x%QB)]; unsigned char r=0;
    // the {5,7,11} "q divides one of x,y,z" corollary (ledger E7) uses ALL FOUR square conditions,
    // so it is valid only in production mode; mode 2 (Euler-brick-safe) must not use it.
    if(c_mode==0) for(int i=0;i<NM;i++) if((uint)(x%c_m[i])!=0) r|=(1u<<i);
    *reqm=r; }
}
__device__ void permute_legs(uint n, const uint* order, const u64* Slo, const u64* Shi, const u64* pk,
                             const unsigned char* bkt, const unsigned char* msk,
                             u64* Slo2, u64* Shi2, u64* pk2, unsigned char* bkt2, unsigned char* msk2, uint* oidx2){
  for(uint k=threadIdx.x;k<n;k+=blockDim.x){ uint a=order[k];
    Slo2[k]=Slo[a]; Shi2[k]=Shi[a]; pk2[k]=pk[a]; bkt2[k]=bkt[a]; msk2[k]=msk[a]; oidx2[k]=a; }
  __syncthreads();
}
__device__ __forceinline__ uint pow2ceil(uint v){ uint r=64; while(r<v) r<<=1; return r; }

// ---------------------------------------------------------------- pair search (templated on hash entry type)
template<typename HT, int TAGSH, int INDIRECT>
__device__ void pair_search(u64 x, uint n, const u64* Slo, const u64* Shi, const u64* pk,
                            const unsigned char* bkt, const unsigned char* msk, const uint* order, const uint* oid, const uint* bstart,
                            HT* htab, uint hb, const unsigned char* sg, uint sgb, unsigned char reqm,
                            u64* out, unsigned long long* cnt, unsigned long long maxout, int bucketed, int nq, uint gs, uint gstep){
  const HT EMPTY=(HT)~(HT)0;
  for(uint h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=EMPTY;
  __syncthreads();
  for(uint a=threadIdx.x; a<n; a+=blockDim.x){ u64 key=Slo[a]*Slo[a];
    HT ent=(HT)(((HT)(key>>TAGSH)<<TAGSH)|(HT)a); uint h=(uint)(hash64(key)&(hb-1));
    while(atomicCAS(&htab[h],EMPTY,ent)!=EMPTY) h=(h+1)&(hb-1); }
  __syncthreads();
#define PROBE(A,B) { u64 key=Slo[A]*Slo[A]+Slo[B]*Slo[B]; HT tg=(HT)(key>>TAGSH)<<TAGSH; uint h=(uint)(hash64(key)&(hb-1)); HT e; \
    while((e=htab[h])!=EMPTY){ if((e&~(HT)((((HT)1)<<TAGSH)-1))==tg){ uint cc=(uint)(e&((((HT)1)<<TAGSH)-1)); \
      if(cc!=(A)&&cc!=(B)&&Slo[cc]*Slo[cc]==key){ unsigned long long o=atomicAdd(cnt,1ULL); \
        if(o<maxout){ out[8*o]=x; out[8*o+1]=Slo[A]; out[8*o+2]=Shi[A]; out[8*o+3]=Slo[B]; out[8*o+4]=Shi[B]; out[8*o+5]=Slo[cc]; out[8*o+6]=Shi[cc]; out[8*o+7]=0; } } } h=(h+1)&(hb-1); } }
#define TEST(A,B) { if(c_dbg) atomicAdd(&g_visited,1ULL); if(c_mode==1){ if(c_dbg) atomicAdd(&g_passed,1ULL); PROBE(A,B) } else { unsigned char mb=msk[B]; \
    if((((ma|mb)&reqm)==reqm) && cascade(pa,pk[B],sg,nq)) { if(c_dbg) atomicAdd(&g_passed,1ULL); PROBE(A,B) } } }
  if(!bucketed){
    for(uint a=0; a+1<n; a++){ u64 pa=pk[a]; unsigned char ma=msk[a];
      for(uint b=a+1+threadIdx.x; b<n; b+=blockDim.x){ TEST(a,b) } }
  } else {
    // PERMUTED space: Slo/Shi/pk/msk/bkt are already in bucket order, so the inner loop is
    // fully coalesced.  `order` is unused here.
    for(uint ia0=0; ia0<n; ia0++){ uint oa=oid[ia0]; if(gstep>1 && (oa&(gstep-1))!=gs) continue;
      uint ia=INDIRECT?oa:ia0; u64 pa=pk[ia]; unsigned char ma=msk[ia]; uint ba=bkt[ia];
      { // beta == ba : same bucket -- needs the original-index tie-break (permutation-independent)
        uint s=2*ba; if(s>=QB) s-=QB;
        if(c_mode==1 || ((sgb>>s)&1u)){ uint s0=bstart[ba], s1=bstart[ba+1];
          for(uint jb0=s0+threadIdx.x; jb0<s1; jb0+=blockDim.x){ uint ob=oid[jb0];
            if(ob<=oa) continue; uint jb=INDIRECT?ob:jb0; TEST(ia,jb) } } }
      for(uint beta=ba+1; beta<QB; beta++){                     // beta > ba : whole bucket, no tie-break needed
        uint s=ba+beta; if(s>=QB) s-=QB; if(c_mode!=1 && !((sgb>>s)&1u)) continue;
        uint s0=bstart[beta], s1=bstart[beta+1];
        for(uint jb0=s0+threadIdx.x; jb0<s1; jb0+=blockDim.x){ uint jb=INDIRECT?oid[jb0]:jb0; TEST(ia,jb) } } }
  }
#undef TEST
#undef PROBE
}

__device__ uint enum_legs(u64 x, const uint* fac, uint k, u64* Slo, u64* Shi, u64* pk,
                          unsigned char* bkt, unsigned char* msk, uint cap, uint* s_ns, uint* s_ovf, uint* s_nq){
  __shared__ u64 pr[MAXF+1]; __shared__ uint ex[MAXF+1]; __shared__ uint nd, tot;
  if(threadIdx.x==0){ u64 rem=x; uint d=0;
    for(uint j=0;j<k;j++){ u64 p=fac[j]; uint e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[d]=p; ex[d]=e; d++; } }
    if(rem>1){ pr[d]=rem; ex[d]=1; d++; } nd=d; uint t=1; for(uint j=0;j<d;j++) t*=(2*ex[j]+1); tot=t;
    uint npred=(t-1)/2;                        // |S_x| exactly (every divisor pair yields a leg; ledger E4)
    *s_ns=npred; *s_ovf=(npred>cap)?1u:0u;
    *s_nq = (npred<128)?3 : (npred<1024)?5 : (npred<16384)?7 : NQ; }
  __syncthreads();
  const int nq=*s_nq; if(*s_ovf) { __syncthreads(); return 0xffffffffu; }
  const uint half=(tot-1)/2;
  for(uint t=threadIdx.x; t<half; t+=blockDim.x){
    uint r=t; u64 ulo=1,uhi=0,vlo=1,vhi=0;
    for(uint j=0;j<nd;j++){ uint f=r%(2*ex[j]+1); r/=(2*ex[j]+1);
      for(uint c=0;c<f;c++){ u64 h=__umul64hi(ulo,pr[j]); ulo*=pr[j]; uhi=uhi*pr[j]+h; }
      for(uint c=0;c<2*ex[j]-f;c++){ u64 h=__umul64hi(vlo,pr[j]); vlo*=pr[j]; vhi=vhi*pr[j]+h; } }
    // u(t) and v(t)=u(tot-1-t) are the complementary divisors; order them.  (The classical
    // u == v (mod 8) parity test is a PROVED no-op for odd x -- ledger E4 -- and is omitted.)
    u64 dlo,dhi;
    if((uhi<vhi)||(uhi==vhi&&ulo<vlo)){ dlo=vlo-ulo; dhi=vhi-uhi-(vlo<ulo?1:0); }
    else                              { dlo=ulo-vlo; dhi=uhi-vhi-(ulo<vlo?1:0); }
    u64 llo=(dlo>>1)|(dhi<<63); u64 lhi=dhi>>1;
    u64 p; unsigned char bb,mm; leg_pack(llo,lhi,p,bb,mm,nq);
    Slo[t]=llo; Shi[t]=lhi; pk[t]=p; bkt[t]=bb; msk[t]=mm;
  }
  __syncthreads();
  // validation harness: plant extra legs into S_x for a designated x (end-to-end witness test)
  if(threadIdx.x==0 && c_plant[0]==x){
    for(int q=0;q<2;q++){ u64 plo=c_plant[1+2*q], phi=c_plant[2+2*q]; if(!plo && !phi) continue;
      uint idx=(*s_ns)++; if(idx<cap){ Slo[idx]=plo; Shi[idx]=phi; u64 p; unsigned char bb,mm; leg_pack(plo,phi,p,bb,mm,nq); pk[idx]=p; bkt[idx]=bb; msk[idx]=mm; } else *s_ovf=1; } }
  __syncthreads();
  return *s_ovf ? 0xffffffffu : *s_ns;
}
__device__ void bucket_sort(uint n, const unsigned char* bkt, uint* order, uint* bstart, uint* bcur){
  for(uint i=threadIdx.x;i<=QB;i+=blockDim.x) bstart[i]=0;
  for(uint i=threadIdx.x;i<QB;i+=blockDim.x) bcur[i]=0;
  __syncthreads();
  for(uint i=threadIdx.x;i<n;i+=blockDim.x) atomicAdd(&bstart[bkt[i]+1],1u);
  __syncthreads();
  if(threadIdx.x==0){ for(uint i=1;i<=QB;i++) bstart[i]+=bstart[i-1]; }
  __syncthreads();
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){ uint b=bkt[i]; uint p=atomicAdd(&bcur[b],1u); order[bstart[b]+p]=i; }
  __syncthreads();
}

extern __shared__ unsigned char smem[];
__global__ void k_light(u64 X0, uint B, const uint* __restrict__ fac, const uint* __restrict__ nf,
                        const uint* __restrict__ ovfw, u64* out, unsigned long long* cnt, unsigned long long maxout,
                        u64* heavy, unsigned long long* nheavy, u64* flagged, unsigned long long* nflag){
  uint i=blockIdx.x; if(i>=B) return; u64 x=X0+2ULL*i; if(x<3) return;
  if(ovfw[i>>5]&(1u<<(i&31))){ if(threadIdx.x==0){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<8192) flagged[o]=x; } return; }
  u64* Slo=(u64*)smem; u64* Shi=Slo+MAXS_L; u64* pk=Shi+MAXS_L;
  unsigned char* bkt=(unsigned char*)(pk+MAXS_L); unsigned char* msk=bkt+MAXS_L;
  uint* order=(uint*)(msk+MAXS_L); uint* bstart=order+MAXS_L; uint* bcur=bstart+QB+1; uint* htab=bcur+QB;
  unsigned char* sg=(unsigned char*)(htab+HBL);
  __shared__ uint s_ns, s_ovf, s_gb, s_nq; __shared__ unsigned char s_req;
  load_tables(x,sg,&s_gb,&s_req);
  uint n=enum_legs(x,fac+(size_t)i*MAXF,nf[i],Slo,Shi,pk,bkt,msk,MAXS_L,&s_ns,&s_ovf,&s_nq);
  if(n==0xffffffffu){ if(threadIdx.x==0){ unsigned long long o=atomicAdd(nheavy,1ULL); if(o<(1u<<22)) heavy[o]=x; } return; }
  if(n<3) return;
  if(c_dbg && threadIdx.x==0) atomicAdd(&g_legs,(unsigned long long)n);
  uint hb=pow2ceil(2*n); if(hb>HBL) hb=HBL;
  int bucketed=(n>=96);
  if(bucketed){ bucket_sort(n,bkt,order,bstart,bcur);
    // permute in shared memory using the second half of the leg arrays as scratch is not available;
    // shared memory has no coalescing penalty, so the light tier indexes through `order` directly.
  } else __syncthreads();
  pair_search<uint,16,1>(x,n,Slo,Shi,pk,bkt,msk,order,order,bstart,htab,hb,sg,(s_nq>=5?s_gb:0xffffffffu),(s_nq>=5?s_req:(unsigned char)0),out,cnt,maxout,bucketed,(int)s_nq,0,1);
}

// heavy tier: legs in a per-block global arena, persistent blocks pulling from an atomic work queue
__global__ void k_heavy(const u64* __restrict__ xs, uint nx, unsigned long long* queue,
                        const uint* __restrict__ fac, const uint* __restrict__ nf, u64 X0,
                        u64* arena, uint* aidx, unsigned char* abyte, u64* ahtab, uint cap, uint hbmax,
                        u64* out, unsigned long long* cnt, unsigned long long maxout,
                        u64* ovflist, unsigned long long* novf, uint gsplit){
  uint slot=blockIdx.x;
  u64* Slo=arena+(size_t)slot*6*cap; u64* Shi=Slo+cap; u64* pk=Shi+cap;
  u64* Slo2=pk+cap; u64* Shi2=Slo2+cap; u64* pk2=Shi2+cap;
  unsigned char* bkt=abyte+(size_t)slot*4*cap; unsigned char* msk=bkt+cap; unsigned char* bkt2=msk+cap; unsigned char* msk2=bkt2+cap;
  uint* order=aidx+(size_t)slot*2*cap; uint* oidx2=order+cap;
  u64* htab=ahtab+(size_t)slot*hbmax;
  __shared__ uint s_ns, s_ovf, s_gb, s_nq, bstart[QB+1], bcur[QB]; __shared__ unsigned char s_req;
  __shared__ unsigned long long j;
  extern __shared__ unsigned char hs[]; unsigned char* sg=hs;
  for(;;){
    if(threadIdx.x==0) j=atomicAdd(queue,1ULL);
    __syncthreads();
    if(j>=(unsigned long long)nx*gsplit) return;
    uint xi=(uint)(j/gsplit), g=(uint)(j%gsplit);
    u64 x=xs[xi]; uint i=(uint)((x-X0)>>1);
    load_tables(x,sg,&s_gb,&s_req); __syncthreads();
    uint n=enum_legs(x,fac+(size_t)i*MAXF,nf[i],Slo,Shi,pk,bkt,msk,cap,&s_ns,&s_ovf,&s_nq);
    if(n==0xffffffffu){ if(threadIdx.x==0 && g==0){ unsigned long long o=atomicAdd(novf,1ULL); if(o<(1u<<20)) ovflist[o]=x; } __syncthreads(); continue; }
    if(n<3){ __syncthreads(); continue; }
    if(c_dbg && threadIdx.x==0) atomicAdd(&g_legs,(unsigned long long)n);
    uint hb=pow2ceil(2*n); if(hb>hbmax) hb=hbmax;
    bucket_sort(n,bkt,order,bstart,bcur);
    permute_legs(n,order,Slo,Shi,pk,bkt,msk,Slo2,Shi2,pk2,bkt2,msk2,oidx2);
    pair_search<u64,32,0>(x,n,Slo2,Shi2,pk2,bkt2,msk2,order,oidx2,bstart,htab,hb,sg,s_gb,s_req,out,cnt,maxout,1,(int)s_nq,g,gsplit);
    __syncthreads();
  }
}

__global__ void k_dump(u64 x, const uint* fac, uint k, u64* obuf, uint* on, uint cap, u64* g3, unsigned char* g2){
  __shared__ uint s_ns,s_ovf,s_nq;
  u64* Slo=g3; u64* Shi=Slo+cap; u64* pk=Shi+cap; unsigned char* bkt=g2; unsigned char* msk=bkt+cap;
  uint n=enum_legs(x,fac,k,Slo,Shi,pk,bkt,msk,cap,&s_ns,&s_ovf,&s_nq);
  if(n==0xffffffffu){ if(threadIdx.x==0) *on=0xffffffffu; return; }
  if(threadIdx.x==0) *on=n|(s_nq<<24);
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){ obuf[4*i]=Slo[i]; obuf[4*i+1]=Shi[i]; obuf[4*i+2]=pk[i]; obuf[4*i+3]=((u64)bkt[i]<<8)|msk[i]; }
}

// ================================================================ host
static bool is_sq_mod(uint v, uint M, const std::vector<char>& Q){ return Q[v%M]!=0; }
struct Mod { uint q; std::vector<char> Q; };
static size_t prop_shared_limit(){ int d; cudaGetDevice(&d); cudaDeviceProp p; cudaGetDeviceProperties(&p,d); return p.sharedMemPerBlockOptin; }
static std::vector<char> qrset(uint M){ std::vector<char> Q(M,0); for(uint t=0;t<M;t++) Q[(u64)t*t%M]=1; return Q; }

int main(int argc,char**argv){
  if(argc<4){ fprintf(stderr,
    "usage: ugsieve X0 X1 gpu [--mode 0|1|2] [--plant x lo hi [lo2 hi2]] [--selftest]\n"
    "  mode 0 = production (all proved residue filters)\n"
    "  mode 1 = control: NO residue filters at all (differential reference)\n"
    "  mode 2 = filters built WITHOUT the body-diagonal condition (strictly weaker; Euler-brick-safe)\n"); return 1; }
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); int gpu=atoi(argv[3]);
  int mode=0; u64 plant[5]={0,0,0,0,0}; bool selftest=false; int dbg=0; u64 dumpx=0;
  for(int i=4;i<argc;i++){
    if(!strcmp(argv[i],"--mode")&&i+1<argc) mode=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--selftest")) selftest=true;
    else if(!strcmp(argv[i],"--dbg")) dbg=1;
    else if(!strcmp(argv[i],"--dump")&&i+1<argc) dumpx=strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--plant")&&i+3<argc){ plant[0]=strtoull(argv[i+1],0,10); plant[1]=strtoull(argv[i+2],0,10); plant[2]=strtoull(argv[i+3],0,10); i+=3;
      if(i+2<argc && argv[i+1][0]!='-'){ plant[3]=strtoull(argv[i+1],0,10); plant[4]=strtoull(argv[i+2],0,10); i+=2; } }
  }
  if((X0&1ULL)==0) X0++;
  if(X1>(1ULL<<47)){ fprintf(stderr,"X1 too large for 128-bit legs\n"); return 1; }

  // ---------------- exact residue tables (host, brute force, then self-checked)
  const uint QS[NQ]={107,83,79,103,47,71,43,101,109};
  const uint MS[NM]={5,7,11};
  uint hR64[NQ],hR32[NQ],hmR64[NM],hmR32[NM];
  static u64 hgood[NQ][128][2]; memset(hgood,0,sizeof hgood);
  static u64 hgb[QB]; memset(hgb,0,sizeof hgb);
  for(int i=0;i<NQ;i++){ uint q=QS[i]; hR64[i]=(uint)((((u128)1)<<64)%q); hR32[i]=(uint)((1ULL<<32)%q);
    std::vector<char> Q=qrset(q);
    for(uint xr=0; xr<q; xr++){ uint x2=(uint)((u64)xr*xr%q);
      for(uint s=0;s<q;s++){ bool ok = Q[s] && (mode==2 ? true : Q[(x2+s)%q]);
        if(ok) hgood[i][xr][s>>6] |= 1ULL<<(s&63); } } }
  for(int i=0;i<NM;i++){ hmR64[i]=(uint)((((u128)1)<<64)%MS[i]); hmR32[i]=(uint)((1ULL<<32)%MS[i]); }
  { std::vector<char> Q=qrset(QB);
    for(uint xr=0; xr<QB; xr++){ uint x2=(uint)((u64)xr*xr%QB);
      for(uint s=0;s<QB;s++){ bool ok = Q[s] && (mode==2 ? true : Q[(x2+s)%QB]); if(ok) hgb[xr] |= 1ULL<<s; } } }

  if(selftest){   // independent brute-force re-derivation of every table entry
    long bad=0, ent=0;
    for(int i=0;i<NQ;i++){ uint q=QS[i];
      for(uint xr=0;xr<q;xr++) for(uint s=0;s<q;s++){
        bool issq=false; for(uint t=0;t<q&&!issq;t++) if((u64)t*t%q==s) issq=true;
        uint w=(uint)(((u64)xr*xr+s)%q); bool issq2=false; for(uint t=0;t<q&&!issq2;t++) if((u64)t*t%q==w) issq2=true;
        bool want = issq && (mode==2? true : issq2);
        bool got = (hgood[i][xr][s>>6]>>(s&63))&1ULL; ent++; if(want!=got) bad++; } }
    for(uint xr=0;xr<QB;xr++) for(uint s=0;s<QB;s++){
      bool issq=false; for(uint t=0;t<QB&&!issq;t++) if(t*t%QB==s) issq=true;
      uint w=(xr*xr+s)%QB; bool issq2=false; for(uint t=0;t<QB&&!issq2;t++) if(t*t%QB==w) issq2=true;
      bool want=issq&&(mode==2?true:issq2); bool got=(hgb[xr]>>s)&1ULL; ent++; if(want!=got) bad++; }
    // also verify the 32-bit legmod reduction identity on random 128-bit values
    long lbad=0; srand(12345);
    for(int t=0;t<200000;t++){ u64 lo=((u64)rand()<<33)^((u64)rand()<<11)^rand(); u64 hi=(u64)(rand()&0x1fffffff);
      u128 v=(((u128)hi)<<64)|lo;
      for(int i=0;i<NQ;i++){ uint q=QS[i]; uint want=(uint)(v%q);
        uint h=(uint)hi%q,l1=((uint)(lo>>32))%q,l0=((uint)lo)%q; uint got=(h*hR64[i]+l1*hR32[i]+l0)%q; if(want!=got) lbad++; } }
    fprintf(stderr,"SELFTEST: residue tables %ld/%ld entries wrong; legmod %ld/%d wrong\n",bad,ent,lbad,200000*NQ);
    if(bad||lbad) return 4;
  }
  CK(cudaSetDevice(gpu));
  CK(cudaMemcpyToSymbol(c_q,QS,sizeof QS)); CK(cudaMemcpyToSymbol(c_R64,hR64,sizeof hR64)); CK(cudaMemcpyToSymbol(c_R32,hR32,sizeof hR32));
  CK(cudaMemcpyToSymbol(c_m,MS,sizeof MS)); CK(cudaMemcpyToSymbol(c_mR64,hmR64,sizeof hmR64)); CK(cudaMemcpyToSymbol(c_mR32,hmR32,sizeof hmR32));
  { uint a=(uint)((((u128)1)<<64)%QB), b=(uint)((1ULL<<32)%QB);
    CK(cudaMemcpyToSymbol(c_QBR64,&a,4)); CK(cudaMemcpyToSymbol(c_QBR32,&b,4)); }
  { uint hall[NALL]; static uint hR16[NALL][6];
    for(int i=0;i<NQ;i++) hall[i]=QS[i];
    for(int i=0;i<NM;i++) hall[NQ+i]=MS[i];
    hall[NQ+NM]=QB;
    for(int i=0;i<NALL;i++){ u64 pw=1%hall[i]; for(int j=0;j<6;j++){ hR16[i][j]=(uint)pw; pw=(pw<<16)%hall[i]; } }
    CK(cudaMemcpyToSymbol(c_all,hall,sizeof hall)); CK(cudaMemcpyToSymbol(c_R16,hR16,sizeof hR16));
    if(selftest){ long b2=0; srand(777);
      for(int t=0;t<100000;t++){ u64 lo=((u64)rand()<<33)^((u64)rand()<<11)^rand(); u64 hi=(u64)(rand()&0x1fffffff); u128 v=(((u128)hi)<<64)|lo;
        uint c[6]={(uint)(lo&0xffff),(uint)((lo>>16)&0xffff),(uint)((lo>>32)&0xffff),(uint)((lo>>48)&0xffff),(uint)(hi&0xffff),(uint)((hi>>16)&0xffff)};
        for(int i=0;i<NALL;i++){ u64 sum=0; for(int j=0;j<6;j++) sum+=(u64)c[j]*hR16[i][j];
          if(sum>=(1ULL<<32)) b2++;                        // must never overflow u32 on the device
          if((uint)(sum%hall[i])!=(uint)(v%hall[i])) b2++; } }
      fprintf(stderr,"SELFTEST: chunked reduction %ld/%d wrong-or-overflow\n",b2,100000*NALL); if(b2) return 4; } }
  CK(cudaMemcpyToSymbol(c_good,hgood,sizeof hgood)); CK(cudaMemcpyToSymbol(c_gb,hgb,sizeof hgb));
  CK(cudaMemcpyToSymbol(c_mode,&mode,4)); CK(cudaMemcpyToSymbol(c_plant,plant,40)); CK(cudaMemcpyToSymbol(c_dbg,&dbg,4));
  { unsigned long long z=0; CK(cudaMemcpyToSymbol(g_visited,&z,8)); CK(cudaMemcpyToSymbol(g_passed,&z,8)); CK(cudaMemcpyToSymbol(g_legs,&z,8)); }

  if(dumpx){   // exact dump of S_x and its per-leg residues, for differential comparison with Python
    u64 L2=1; while(L2*L2<=dumpx) L2++; std::vector<uint> pf;
    for(u64 q=3;q<L2;q+=2){ if(dumpx%q==0) pf.push_back((uint)q); }
    uint* dfac; CK(cudaMalloc(&dfac,(pf.size()+1)*4)); if(pf.size()) CK(cudaMemcpy(dfac,pf.data(),pf.size()*4,cudaMemcpyHostToDevice));
    const uint CAPD=1u<<19; u64* dob; uint* don; u64* dg3; unsigned char* dg2;
    CK(cudaMalloc(&dob,(size_t)CAPD*32)); CK(cudaMalloc(&don,4));
    CK(cudaMalloc(&dg3,(size_t)3*CAPD*8)); CK(cudaMalloc(&dg2,(size_t)2*CAPD));
    k_dump<<<1,256>>>(dumpx,dfac,(uint)pf.size(),dob,don,CAPD,dg3,dg2); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    uint raw; CK(cudaMemcpy(&raw,don,4,cudaMemcpyDeviceToHost)); if(raw==0xffffffffu){ fprintf(stderr,"dump overflow\n"); return 5; }
    uint n=raw&0xffffffu;
    std::vector<u64> ob(4*(size_t)n); CK(cudaMemcpy(ob.data(),dob,(size_t)n*32,cudaMemcpyDeviceToHost));
    printf("DUMP %llu %u\n",dumpx,raw);
    for(uint i=0;i<n;i++) printf("L %llu %llu %llu %llu\n",ob[4*i],ob[4*i+1],ob[4*i+2],ob[4*i+3]);
    return 0; }

  // ---------------- sieving primes
  u64 L=1; while(L*L<X1) L++; std::vector<unsigned char> comp(L+1,0); std::vector<uint> primes;
  for(u64 q=3;q<=L;q+=2){ if(comp[q]) continue; primes.push_back((uint)q); for(u64 m=q*q;m<=L;m+=2*q) comp[m]=1; }
  uint* d_primes; CK(cudaMalloc(&d_primes,primes.size()*4)); CK(cudaMemcpy(d_primes,primes.data(),primes.size()*4,cudaMemcpyHostToDevice));

  const uint B=1u<<20;
  uint *d_fac,*d_nf,*d_ovf; CK(cudaMalloc(&d_fac,(size_t)B*MAXF*4)); CK(cudaMalloc(&d_nf,(size_t)B*4)); CK(cudaMalloc(&d_ovf,(size_t)(B/32)*4));
  const unsigned long long maxout=1u<<20; u64* d_out; CK(cudaMalloc(&d_out,maxout*64));
  unsigned long long *d_cnt,*d_nheavy,*d_nflag,*d_ngiant,*d_queue;
  CK(cudaMalloc(&d_cnt,8)); CK(cudaMalloc(&d_nheavy,8)); CK(cudaMalloc(&d_nflag,8)); CK(cudaMalloc(&d_ngiant,8)); CK(cudaMalloc(&d_queue,8));
  u64 *d_heavy,*d_flag,*d_giant; CK(cudaMalloc(&d_heavy,(size_t)(1u<<22)*8)); CK(cudaMalloc(&d_flag,8192*8)); CK(cudaMalloc(&d_giant,(size_t)(1u<<20)*8));

  cudaDeviceProp prop; CK(cudaGetDeviceProperties(&prop,gpu));
  // arenas
  const uint CAP_M=CAPM_D, HB_M=2*CAPM_D;   uint SLOT_M=(uint)prop.multiProcessorCount*4;
  const uint CAP_G=262144,HB_G=1u<<19;  uint SLOT_G=8;
  { size_t freeB,totB; CK(cudaMemGetInfo(&freeB,&totB));
    size_t perM=(size_t)6*CAP_M*8+(size_t)2*CAP_M*4+(size_t)4*CAP_M+(size_t)HB_M*8;
    size_t perG=(size_t)6*CAP_G*8+(size_t)2*CAP_G*4+(size_t)4*CAP_G+(size_t)HB_G*8;
    size_t budget=(freeB>(size_t)2<<30)? freeB-((size_t)2<<30) : freeB/2;
    size_t useM=(size_t)SLOT_M*perM; if(useM>budget/3){ SLOT_M=(uint)std::max<size_t>(1,(budget/3)/perM); useM=(size_t)SLOT_M*perM; }
    SLOT_G=(uint)std::max<size_t>(1,std::min<size_t>((size_t)prop.multiProcessorCount*2,(budget-useM)/perG)); }
  u64 *aM,*aG,*hM,*hG; uint *iM,*iG; unsigned char *bM,*bG;
  CK(cudaMalloc(&aM,(size_t)SLOT_M*6*CAP_M*8)); CK(cudaMalloc(&iM,(size_t)SLOT_M*2*CAP_M*4)); CK(cudaMalloc(&bM,(size_t)SLOT_M*4*CAP_M)); CK(cudaMalloc(&hM,(size_t)SLOT_M*HB_M*8));
  CK(cudaMalloc(&aG,(size_t)SLOT_G*6*CAP_G*8)); CK(cudaMalloc(&iG,(size_t)SLOT_G*2*CAP_G*4)); CK(cudaMalloc(&bG,(size_t)SLOT_G*4*CAP_G)); CK(cudaMalloc(&hG,(size_t)SLOT_G*HB_G*8));

  size_t shmL=(size_t)3*MAXS_L*8 + 2*MAXS_L + (size_t)(MAXS_L+QB+1+QB)*4 + (size_t)HBL*4 + NQ*128;
  size_t shmH=(size_t)NQ*128;
  CK(cudaFuncSetAttribute(k_light,cudaFuncAttributeMaxDynamicSharedMemorySize,(int)shmL));
  fprintf(stderr,"# device %s sm_%d%d  SMs=%d  light shared=%zu B  slots M=%u G=%u\n",prop.name,prop.major,prop.minor,prop.multiProcessorCount,shmL,SLOT_M,SLOT_G);

  double t0=now(); double ts=0,tl=0,th=0,tg=0;
  unsigned long long tot=0, totheavy=0, totgiant=0, totflag=0; u64 nx=0;
  for(u64 x0=X0; x0<X1; x0+=2ULL*B){
    uint bb=(uint)std::min<u64>(B,(X1-x0+1)/2);
    CK(cudaMemset(d_nf,0,(size_t)B*4)); CK(cudaMemset(d_ovf,0,(size_t)(B/32)*4));
    CK(cudaMemset(d_cnt,0,8)); CK(cudaMemset(d_nheavy,0,8)); CK(cudaMemset(d_nflag,0,8)); CK(cudaMemset(d_ngiant,0,8));
    double a0=now();
    k_sieve<<<(uint)primes.size(),256>>>(d_primes,(uint)primes.size(),x0,bb,d_fac,d_nf,d_ovf); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    double a1=now(); ts+=a1-a0;
    k_light<<<bb,NT,shmL>>>(x0,bb,d_fac,d_nf,d_ovf,d_out,d_cnt,maxout,d_heavy,d_nheavy,d_flag,d_nflag); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    double a2=now(); tl+=a2-a1;
    unsigned long long nh; CK(cudaMemcpy(&nh,d_nheavy,8,cudaMemcpyDeviceToHost));
    if(nh>(1u<<22)){ fprintf(stderr,"heavy list overflow\n"); return 3; }
    if(nh){ CK(cudaMemset(d_queue,0,8));
      k_heavy<<<SLOT_M,NTH,shmH>>>(d_heavy,(uint)nh,d_queue,d_fac,d_nf,x0,aM,iM,bM,hM,CAP_M,HB_M,d_out,d_cnt,maxout,d_giant,d_ngiant,1u);
      CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
    double a3=now(); th+=a3-a2;
    unsigned long long ng; CK(cudaMemcpy(&ng,d_ngiant,8,cudaMemcpyDeviceToHost));
    if(ng>(1u<<20)){ fprintf(stderr,"giant list overflow\n"); return 3; }
    if(ng){ CK(cudaMemset(d_queue,0,8)); CK(cudaMemset(d_nflag,0,8));  // giant overflow -> CPU flag list
      k_heavy<<<SLOT_G,NTH,shmH>>>(d_giant,(uint)ng,d_queue,d_fac,d_nf,x0,aG,iG,bG,hG,CAP_G,HB_G,d_out,d_cnt,maxout,d_flag,d_nflag,GSPLIT);
      CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
    double a4=now(); tg+=a4-a3;
    unsigned long long c,nfl; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&nfl,d_nflag,8,cudaMemcpyDeviceToHost));
    if(c>maxout){ fprintf(stderr,"output overflow\n"); return 3; }
    std::vector<u64> h(8*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*64,cudaMemcpyDeviceToHost));
    for(unsigned long long j=0;j<c;j++) printf("P %llu %llu %llu %llu %llu %llu %llu\n",h[8*j],h[8*j+1],h[8*j+2],h[8*j+3],h[8*j+4],h[8*j+5],h[8*j+6]);
    std::vector<u64> fl(std::min<unsigned long long>(nfl,8192)); if(nfl) CK(cudaMemcpy(fl.data(),d_flag,fl.size()*8,cudaMemcpyDeviceToHost));
    for(auto v: fl) printf("F %llu\n",v); if(nfl>8192) printf("F OVERFLOW %llu\n",nfl);
    tot+=c; totheavy+=nh; totgiant+=ng; totflag+=nfl; nx+=bb;
    fflush(stdout);
  }
  if(dbg){ unsigned long long v,p,l; CK(cudaMemcpyFromSymbol(&v,g_visited,8)); CK(cudaMemcpyFromSymbol(&p,g_passed,8)); CK(cudaMemcpyFromSymbol(&l,g_legs,8));
    fprintf(stderr,"DBG legs=%llu pairs_visited=%llu pairs_passed=%llu  pass_rate=%.6g\n",l,v,p,v?(double)p/v:0.0); }
  double dt=now()-t0;
  fprintf(stderr,"searched %llu odd x in [%llu,%llu) in %.2fs (%.3g x/s): %llu probe hits, %llu heavy, %llu giant, %llu flagged for CPU [sieve %.2fs light %.2fs heavy %.2fs giant %.2fs] mode=%d\n",
          nx,X0,X1,dt,nx/dt,tot,totheavy,totgiant,totflag,ts,tl,th,tg,mode);
  return 0;
}
