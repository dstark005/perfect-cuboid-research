#ifndef MATH_PRIME_GATE
#define MATH_PRIME_GATE 0
#endif
#ifndef MATH_ANNULUS_MODE
#define MATH_ANNULUS_MODE 0
#endif
#ifndef MATH_ANNULUS_HEAVY_ONLY
#define MATH_ANNULUS_HEAVY_ONLY 0
#endif
static_assert(MATH_ANNULUS_MODE>=0 && MATH_ANNULUS_MODE<=2,"annulus mode must be0,1,2");
#ifndef MATH_FACTOR_LABEL
#define MATH_FACTOR_LABEL 0
#endif
#ifndef MATH_NEAR_GAP
#define MATH_NEAR_GAP 0
#endif
static_assert(MATH_NEAR_GAP>=0&&MATH_NEAR_GAP<=2,"near gap mode0/1/2");
#include "near_miss_pair_math.hpp"
#ifndef MATH_NEAR_PHYSICAL_MIN
#define MATH_NEAR_PHYSICAL_MIN 0
#endif
#ifndef MATH_NEAR_PHYSICAL_COMPACT
#define MATH_NEAR_PHYSICAL_COMPACT 0
#endif
static_assert(!MATH_NEAR_PHYSICAL_COMPACT || MATH_NEAR_PHYSICAL_MIN,"physical compaction needs marker");
// The first thirteen odd primes have product6541380665835015>2^50.
// Natural production inputs therefore use only support bits3..14. Bit15
// marks a leg forbidden as a PHYSICAL edge, never as a target diagonal.
static constexpr unsigned short NEAR_PHYSICAL_FORBIDDEN=32768u;
static_assert(6541380665835015ULL>(1ULL<<50),"physical marker needs at most12 odd prime factors");
__device__ __forceinline__ bool near_physical_ok(unsigned short mask){
  return !MATH_NEAR_PHYSICAL_MIN || !(mask&NEAR_PHYSICAL_FORBIDDEN);
}

#ifndef MATH_NEAR_TARGET_SIZE
#define MATH_NEAR_TARGET_SIZE 0
#endif
#ifndef MATH_NEAR_TARGET_SUPPORT
#define MATH_NEAR_TARGET_SUPPORT 0
#endif
#ifndef MATH_NEAR_P2_MASK
#define MATH_NEAR_P2_MASK 0
#endif
#ifndef MATH_NEAR_P2_NORMALIZED
#define MATH_NEAR_P2_NORMALIZED 1
#endif
#include "normalized_prime_square.hpp"
static_assert(MATH_NEAR_P2_MASK>=0 && MATH_NEAR_P2_MASK<32,"p² mask supports five primes");
static_assert(!MATH_NEAR_GAP || !MATH_NEAR_P2_MASK || !(MATH_NEAR_P2_MASK&7),"gap metadata can share only p13/p17 tokens");
namespace nps=normalized_prime_square;
__device__ __forceinline__ unsigned short near_token(unsigned slot,unsigned long long lo,unsigned long long hi=0){
  return MATH_NEAR_P2_NORMALIZED?nps::prepare_slot(slot,lo,hi):nps::raw_slot(slot,lo,hi);
}
__device__ __forceinline__ unsigned short near_load_token(unsigned j,unsigned long long pk,unsigned short bkt){
  if(j==0)return bkt;
  return MATH_NEAR_GAP?(unsigned short)(pk>>50):(unsigned short)(pk>>(16*(j-1)));
}
__device__ __forceinline__ bool near_p2_keep(const nps::Pack<MATH_NEAR_P2_MASK>& xt,
    unsigned long long pa,unsigned short ba,unsigned long long pb,unsigned short bb){
  unsigned j=0;
  #pragma unroll
  for(unsigned slot=0;slot<5;++slot)if(MATH_NEAR_P2_MASK&(1u<<slot)){
    unsigned short a=near_load_token(j,pa,ba),b=near_load_token(j,pb,bb);
    bool keep=MATH_NEAR_P2_NORMALIZED?nps::keep_slot(slot,xt.token[j],a,b):nps::keep_raw_slot(slot,xt.token[j],a,b);
    if(!keep)return false;
    ++j;
  }
  return true;
}
#if MATH_FACTOR_LABEL
#include "factor_label_host.hpp"
__constant__ factor_label::View c_factor_label_view;
__constant__ int c_factor_label_enabled;
#endif
// OFFLINE VARIANT: target-support-only; canonical input remains unchanged.
// Campaign staging copy; retained source SHA256 371ecf66e8f8484f7b02bb912fdd6eabfff7021c6513dcfe075e0fbd5526d183.
// ugsieve.cu -- ULTIMATE integrated odd-edge perfect-cuboid GPU sieve.
// See ../ELIMINATION_LEDGER.md for the provenance and proof of every rejection predicate.
//
// Domain : primitive perfect cuboid (x,y,z), x the unique odd edge, X0 <= x < X1 <= 2^47.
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
#include <cerrno>
#include <climits>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
#include "campaign_cpu_pool.hpp"
typedef unsigned long long u64; typedef unsigned __int128 u128; typedef unsigned uint;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}

#ifndef CPU_HYBRID_THREADS
#define CPU_HYBRID_THREADS 4u
#endif
#ifndef CPU_HYBRID_CUTOFF
#define CPU_HYBRID_CUTOFF 32768u
#endif
static_assert(CPU_HYBRID_THREADS<=64u && CPU_HYBRID_CUTOFF>=1u && CPU_HYBRID_CUTOFF<=1048576u,"CPU hybrid defaults outside bounded domain");
#ifndef OVERLAP_METRICS_DEFAULT
#define OVERLAP_METRICS_DEFAULT 0u
#endif
static_assert(OVERLAP_METRICS_DEFAULT<=1u,"metrics default");
#ifndef EARLY_CPU_DEFAULT
#define EARLY_CPU_DEFAULT 0u
#endif
#ifndef LOOKAHEAD_DEFAULT
#define LOOKAHEAD_DEFAULT 0u
#endif
static_assert(EARLY_CPU_DEFAULT<=1u && LOOKAHEAD_DEFAULT<=1u,"scheduling defaults");
#define MAXF   12
#define NQ      9              // cascade moduli, all < 128, packed 7 bits each in one u64
#define NM      3              // divisibility-mask primes (the cheap pre-test)
#define QB     19              // first bucket modulus
#define QB2    23              // second bucket modulus (2-D bucket skip)
#define NB2    (QB*32)          // 2-D bucket index = r19*32 + r23  (r23 < 23 < 32)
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
static_assert(NT>=32 && NT%32==0, "light direct search requires whole warps");
#ifndef NB2D
#define NB2D 2048u        // use the 2-D (R(19) x R(23)) bucket skip from this |S_x| upward
#endif
#ifndef CAPM_D
#define CAPM_D 8192u
#endif
#ifndef GSPLIT
#define GSPLIT 8u
#endif //        // a giant x is striped across this many blocks (its outer loop is split)
#ifndef DIRECT_M
#define DIRECT_M 256u
#endif
static_assert(NTH>=32 && NTH%32==0, "medium direct search requires whole warps");
static_assert(GSPLIT>0 && (GSPLIT&(GSPLIT-1))==0, "giant row stripes require a power of two");
#ifndef RETAINED_GSPLIT
#define RETAINED_GSPLIT 16u
#endif
static_assert(RETAINED_GSPLIT>0 && (RETAINED_GSPLIT&(RETAINED_GSPLIT-1))==0, "retained giant stripes require a power of two");
static_assert(NT<=1024 && NTH<=1024,"CUDA block size");
static_assert(MAXS_L>0 && (MAXS_L&(MAXS_L-1))==0 && MAXS_L<=32768,"light hash/control index capacity");
static_assert(CAPM_D>=MAXS_L && (CAPM_D&(CAPM_D-1))==0 && CAPM_D<=262144,"medium hash capacity");
static_assert(DIRECT_M<=CAPM_D,"direct cutoff capacity");
static_assert(!(MATH_NEAR_GAP||MATH_NEAR_P2_MASK)||DIRECT_M>=MAXS_L,"near direct metadata requires light tier inside direct cutoff");
#ifndef MAXOUT_D
#define MAXOUT_D (1u<<20)
#endif
static_assert(MAXOUT_D>0 && MAXOUT_D<=(1u<<20),"candidate output capacity");


__constant__ uint c_q[NQ], c_R64[NQ], c_R32[NQ];
__constant__ uint c_m[NM], c_mR64[NM], c_mR32[NM];
__constant__ uint c_QBR64, c_QBR32;
// R16[i][j] = 2^(16 j) mod q_i for the 13 moduli in order: NQ cascade, NM mask, then QB
#define NALL (NQ+NM+2)
__constant__ uint c_all[NALL];
__constant__ uint c_R16[NALL][6];
__constant__ u64  c_good[NQ][128][2];   // c_good[i][x mod q_i] = 128-bit mask of allowed s
__constant__ u64  c_gb[QB];             // c_gb[x mod QB] = 19-bit mask of allowed s
__constant__ u64  c_gb2[QB2];           // c_gb2[x mod QB2] = 23-bit mask of allowed s
__constant__ u64  c_plant[5];
__constant__ int  c_mode;
__device__ unsigned long long g_visited, g_passed, g_legs;
__constant__ int c_dbg;
__constant__ int c_diagnostic_dump;
__constant__ u64 c_body_min;
__constant__ int c_omega3;   // 1 = apply the proved omega(x) >= 3 skip (Theorem R2)
// c_mode: 0 production, 1 NO residue filters (control), 2 Euler-brick tables

__global__ void k_sieve(const uint* __restrict__ primes, uint np, u64 X0, uint B, uint* fac, uint* nf, uint* ovf){
  uint pi=blockIdx.x; if(pi>=np) return; u64 p=primes[pi]; uint t=threadIdx.x;
  u64 m=((X0+p-1)/p)*p; if((m&1ULL)==0) m+=p; u64 end=X0+2ULL*B; m+=2ULL*p*t;
  for(; m<end; m+=2ULL*p*blockDim.x){ uint i=(uint)((m-X0)>>1); uint k=atomicAdd(&nf[i],1u);
    if(k<MAXF) fac[(size_t)i*MAXF+k]=(uint)p; else atomicOr(&ovf[i>>5],1u<<(i&31)); }
}

// Exact two-limb comparison x^2+c^2 > 2^106; target role only.
__device__ __forceinline__ bool body_above_2p53(u64 x,u64 lo,u64 hi){
 if(hi||lo>=(1ULL<<53))return true;
 const u64 c0=lo*lo,c1=__umul64hi(lo,lo),x0=x*x,x1=__umul64hi(x,x),sum=c0+x0;
 const u64 high=c1+x1+(sum<c0?1ULL:0ULL);
 return high>(1ULL<<42)||(high==(1ULL<<42)&&sum!=0);
}
// TARGET ROLE ONLY: p=3 mod4 dividing x cannot divide c in a primitive cuboid.
// Keep every original physical-edge label and every collision label in the hash.
__device__ __forceinline__ bool target_allowed(u64 x,u64 lo,u64 hi,
                                              unsigned short support,unsigned short inert_mask){
 if(c_mode!=0||c_diagnostic_dump||c_plant[0]==x)return true;
 return !(support&inert_mask) && (!c_body_min||body_above_2p53(x,lo,hi));
}
__device__ __forceinline__ u64 hash64(u64 v){ return (v*0x9E3779B97F4A7C15ULL)>>20; }
// BEGIN DYADIC_AUDIT_HELPERS
// Exact Q_2 square criterion for two positive legs: their 2-adic
// valuations differ by at least two. Zero is outside the cuboid domain.
__device__ __forceinline__ uint leg_v2_full(u64 lo,u64 hi){
 if(lo)return (uint)(__ffsll((long long)lo)-1);
 if(hi)return 64u+(uint)(__ffsll((long long)hi)-1);
 return 128u;
}
__device__ __forceinline__ bool dyadic_v2_compatible(uint a,uint b){
 return a<128u && b<128u && (a+1u<b || b+1u<a);
}
__device__ __forceinline__ bool dyadic_pair_gate_enabled(u64 x){
 return c_mode==0 && !c_diagnostic_dump && c_plant[0]!=x;
}
// All new target checks require natural, primitive production tuples. In
// particular, modes 1/2 and planted controls do not assert body integrality.
__device__ __forceinline__ bool near_target_keep(u64 x,uint a,uint b,uint c,
    const u64* lo,const u64* hi,const unsigned short* masks,unsigned short pm){
  if(!dyadic_pair_gate_enabled(x))return true;
  if(MATH_NEAR_TARGET_SUPPORT && (masks[c]&(masks[a]|masks[b])&pm))return false;
  return !MATH_NEAR_TARGET_SIZE || !near_pair_math::target_size_reject(
      lo[a],hi[a],lo[b],hi[b],lo[c],hi[c]);
}
// END DYADIC_AUDIT_HELPERS

#ifndef GROUP_DYADIC_MIN
#define GROUP_DYADIC_MIN 32u
#endif
static_assert(2*QB+1>=33,"direct-path bucket scratch needs33 uint words");
static_assert(DIRECT_M<(1u<<24),"grouped direct indices need24 bits");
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
__device__ __forceinline__ void leg_pack(u64 lo, u64 hi, u64& pk, unsigned short& bkt, unsigned short& msk, int nq){
  uint c[6]; leg_chunks(lo,hi,c);
  pk=0;
  for(int i=0;i<nq;i++){ uint q=c_all[i]; uint r=legmod_c(c,i); pk |= ((u64)((r*r)%q))<<(7*i); }
  uint rb=legmod_c(c,NQ+NM); uint rb2=legmod_c(c,NQ+NM+1);
  bkt=(unsigned short)((((rb*rb)%QB)<<5) | ((rb2*rb2)%QB2));
  unsigned short m=0;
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
__device__ __forceinline__ void load_tables(u64 x, unsigned char* sg, uint* sgb, uint* sgb2, unsigned short* reqm){
  for(int i=0;i<NQ;i++){ uint q=c_q[i]; uint xr=(uint)(x%q); u64 g0=c_good[i][xr][0], g1=c_good[i][xr][1];
    for(uint s=threadIdx.x; s<128; s+=blockDim.x) sg[(i<<7)+s] = (unsigned char)((s<64? (g0>>s) : (g1>>(s-64)))&1ULL); }
  if(threadIdx.x==0){ *sgb=(uint)c_gb[(uint)(x%QB)]; *sgb2=(uint)c_gb2[(uint)(x%QB2)]; unsigned short r=0;
    // the {5,7,11} "q divides one of x,y,z" corollary (ledger E7) uses ALL FOUR square conditions,
    // so it is valid only in production mode; mode 2 (Euler-brick-safe) must not use it.
    if(c_mode==0) for(int i=0;i<NM;i++) if((uint)(x%c_m[i])!=0) r|=(1u<<i);
    *reqm=r; }
}
__device__ void permute_legs(uint n, const uint* order, const u64* Slo, const u64* Shi, const u64* pk,
                             const unsigned short* bkt, const unsigned short* msk,
                             u64* Slo2, u64* Shi2, u64* pk2, unsigned short* bkt2, unsigned short* msk2, uint* oidx2){
  for(uint k=threadIdx.x;k<n;k+=blockDim.x){ uint a=order[k];
    Slo2[k]=Slo[a]; Shi2[k]=Shi[a]; pk2[k]=pk[a]; bkt2[k]=bkt[a]; msk2[k]=msk[a]; oidx2[k]=a; }
  __syncthreads();
}
__device__ __forceinline__ uint pow2ceil(uint v){ uint r=64; while(r<v) r<<=1; return r; }

// ---------------------------------------------------------------- pair search (templated on hash entry type)
template<typename HT, int TAGSH, int INDIRECT>
__device__ void pair_search(u64 x, uint n, const u64* Slo, const u64* Shi, const u64* pk,
                            const unsigned short* bkt, const unsigned short* msk, const uint* order, const uint* oid, const uint* bstart,
                            HT* htab, uint hb, const unsigned char* sg, uint sgb, unsigned short reqm, unsigned short pmk, unsigned short p3mask,
                            u64* out, unsigned long long* cnt, unsigned long long maxout, int bucketed, int nq, uint gs, uint gstep){
  const HT EMPTY=(HT)~(HT)0;
  for(uint h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=EMPTY;
  __syncthreads();
  for(uint a=threadIdx.x; a<n; a+=blockDim.x){ if(!target_allowed(x,Slo[a],Shi[a],msk[a],p3mask))continue;u64 key=Slo[a]*Slo[a];
    HT ent=(HT)(((HT)(key>>TAGSH)<<TAGSH)|(HT)a); uint h=(uint)(hash64(key)&(hb-1));
    while(atomicCAS(&htab[h],EMPTY,ent)!=EMPTY) h=(h+1)&(hb-1); }
  __syncthreads();
#define PROBE(A,B) { u64 key=Slo[A]*Slo[A]+Slo[B]*Slo[B]; HT tg=(HT)(key>>TAGSH)<<TAGSH; uint h=(uint)(hash64(key)&(hb-1)); HT e; \
    while((e=htab[h])!=EMPTY){ if((e&~(HT)((((HT)1)<<TAGSH)-1))==tg){ uint cc=(uint)(e&((((HT)1)<<TAGSH)-1)); \
      if(cc!=(A)&&cc!=(B)&&Slo[cc]*Slo[cc]==key && near_target_keep(x,(A),(B),cc,Slo,Shi,msk,pmk)){ unsigned long long o=atomicAdd(cnt,1ULL); \
        if(o<maxout){ out[8*o]=x; out[8*o+1]=Slo[A]; out[8*o+2]=Shi[A]; out[8*o+3]=Slo[B]; out[8*o+4]=Shi[B]; out[8*o+5]=Slo[cc]; out[8*o+6]=Shi[cc]; out[8*o+7]=0; } } } h=(h+1)&(hb-1); } }
#define TEST(A,B) { if(c_dbg) atomicAdd(&g_visited,1ULL); if(c_mode==1){ if(c_dbg) atomicAdd(&g_passed,1ULL); PROBE(A,B) } else { unsigned short mb=msk[B]; \
    if(near_physical_ok(mb) && (((ma|mb)&reqm)==reqm) && ((ma&mb&pmk)==0) && cascade(pa,pk[B],sg,nq)) { if(c_dbg) atomicAdd(&g_passed,1ULL); PROBE(A,B) } } }
  if(!bucketed){
    for(uint a=0; a+1<n; a++){ u64 pa=pk[a]; unsigned short ma=msk[a]; if(!near_physical_ok(ma))continue;
      for(uint b=a+1+threadIdx.x; b<n; b+=blockDim.x){ TEST(a,b) } }
  } else {
    // PERMUTED space: Slo/Shi/pk/msk/bkt are already in bucket order, so the inner loop is
    // fully coalesced.  `order` is unused here.
    for(uint ia0=0; ia0<n; ia0++){ uint oa=oid[ia0]; if(gstep>1 && (oa&(gstep-1))!=gs) continue;
      uint ia=INDIRECT?oa:ia0; u64 pa=pk[ia]; unsigned short ma=msk[ia]; if(!near_physical_ok(ma))continue; uint ba=bkt[ia]>>5;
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
                          unsigned short* bkt, unsigned short* msk, uint cap, uint* s_ns, uint* s_ovf, uint* s_nq, unsigned short* s_pm, unsigned short* s_p3,
                          u64* s_annulus_r, bool direct_light=false){
  __shared__ u64 pr[MAXF+1]; __shared__ uint ex[MAXF+1]; __shared__ uint nd, tot;
  if(threadIdx.x==0){ *s_annulus_r=0; u64 rem=x; uint d=0;
    for(uint j=0;j<k;j++){ u64 p=fac[j]; uint e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[d]=p; ex[d]=e; d++; } }
    if(rem>1){ pr[d]=rem; ex[d]=1; d++; }
    // sort the prime list ascending: makes the primitivity bit<->prime map deterministic
    // (the segmented sieve fills fac[] in atomic order, which is not reproducible)
    for(uint i=1;i<d;i++){ u64 kp=pr[i]; uint ke=ex[i]; int q2=(int)i-1;
      while(q2>=0 && pr[q2]>kp){ pr[q2+1]=pr[q2]; ex[q2+1]=ex[q2]; q2--; }
      pr[q2+1]=kp; ex[q2+1]=ke; }
    nd=d; uint t=1; for(uint j=0;j<d;j++) t*=(2*ex[j]+1); tot=t;
    uint npred=(t-1)/2;                        // |S_x| exactly (every divisor pair yields a leg; ledger E4)
    *s_ns=npred; *s_ovf=(npred>cap)?1u:0u;
    *s_nq = (npred<128)?3 : (npred<1024)?5 : (npred<16384)?7 : NQ;
    unsigned short pm=0; for(uint j=0;j<d && j<13;j++) pm|=(unsigned short)(1u<<(3+j)); *s_pm=pm;
    // Same deterministic bit-to-prime assignment as the per-leg support mask.
    unsigned short p3=0;
    for(uint j=0;j<d && j<13;j++) if((pr[j]&3ULL)==3ULL) p3|=(unsigned short)(1u<<(3+j));
    *s_p3=p3;
    if(c_mode==0 && !c_diagnostic_dump && c_omega3 && d<3 && c_plant[0]!=x) *s_ovf=2u;
    // Proved whole-edge exclusions apply only to the perfect-cuboid mode.
    // Preserve artificial planted controls.  Prime factors are sorted above.
    if(c_mode==0 && !c_diagnostic_dump && c_plant[0]!=x){
      if(d<3) *s_ovf=2u;
      if(d>=2 && ex[d-1]==1){
        const u64 P=pr[d-1],R=x/P;
        if(P>=R){
          const u64 R2=R*R; // R²<=x<2^47 in this branch.
          const bool big=(P>=2*R)||(P*P>=2*R2); // P² evaluated only if P<2R.
          if(big && (MATH_PRIME_GATE || (P&3ULL)==3ULL || P*pr[0]>=R2+1)) *s_ovf=2u;
          // R<P<sqrt(2)R: both middle roles are impossible. Because the
          // sorted P digit is last, the first tau(R²) labels are endpoints.
          if(MATH_ANNULUS_MODE && !big && *s_ovf!=2u){
            *s_annulus_r=R; *s_ns=tot/3u;
            *s_ovf=(*s_ns>cap)?1u:0u;
            *s_nq=(*s_ns<128)?3:(*s_ns<1024)?5:(*s_ns<16384)?7:NQ;
          }
        }
      }
    }
#if MATH_FACTOR_LABEL
    if(*s_ovf!=2u &&
       factor_label::guarded_rejection_code(c_factor_label_view,c_factor_label_enabled,
          c_mode,c_diagnostic_dump,c_plant[0],x,pr,ex,d)) *s_ovf=2u;
#endif
  }
  __syncthreads();
  const int nq=*s_nq; if(*s_ovf==2u){ __syncthreads(); return 0u; }   // omega(x) <= 2: Theorem R2 skip
  if(*s_ovf) { __syncthreads(); return 0xffffffffu; }
  const uint half=*s_ns;
  for(uint t=threadIdx.x; t<half; t+=blockDim.x){
    uint r=t; u64 ulo=1,uhi=0,vlo=1,vhi=0,annulus_b=0; unsigned short pmk=0;
    for(uint j=0;j<nd;j++){ uint f=r%(2*ex[j]+1); r/=(2*ex[j]+1);
      if(MATH_ANNULUS_MODE==2 && *s_annulus_r && j+1==nd)annulus_b=vlo;
      // p_j divides the leg (v-u)/2 exactly when min(f, 2e_j-f) >= 1 -- free primitivity bit
      if(j<13 && f>=1 && f<=2*ex[j]-1) pmk|=(unsigned short)(1u<<(3+j));
      for(uint c=0;c<f;c++){ u64 h=__umul64hi(ulo,pr[j]); ulo*=pr[j]; uhi=uhi*pr[j]+h; }
      for(uint c=0;c<2*ex[j]-f;c++){ u64 h=__umul64hi(vlo,pr[j]); vlo*=pr[j]; vhi=vhi*pr[j]+h; } }
    // u(t) and v(t)=u(tot-1-t) are the complementary divisors; order them.  (The classical
    // u == v (mod 8) parity test is a PROVED no-op for odd x -- ledger E4 -- and is omitted.)
    u64 dlo,dhi;
    if((uhi<vhi)||(uhi==vhi&&ulo<vlo)){ dlo=vlo-ulo; dhi=vhi-uhi-(vlo<ulo?1:0); }
    else                              { dlo=ulo-vlo; dhi=uhi-vhi-(ulo<vlo?1:0); }
    u64 llo=(dlo>>1)|(dhi<<63); u64 lhi=dhi>>1;
    u64 p=0; unsigned short bb=0; unsigned short mm=0;
    if(!(MATH_ANNULUS_MODE==2 && *s_annulus_r) &&
       (!direct_light || c_mode!=0 || *s_ns>DIRECT_M || c_plant[0]==x)) leg_pack(llo,lhi,p,bb,mm,nq);
    if(MATH_ANNULUS_MODE==2 && *s_annulus_r)p=annulus_b;
    // Direct mode does not consume the packed odd-prime cascade. Reuse its
    // existing word for the exact small divisor, without allocating an arena.
    if((MATH_NEAR_GAP || MATH_NEAR_P2_MASK) && direct_light && c_mode==0 && !c_diagnostic_dump &&
       c_plant[0]!=x && *s_ns<=DIRECT_M && !(MATH_ANNULUS_MODE==2 && *s_annulus_r)){
      p=MATH_NEAR_GAP?(((uhi<vhi)||(uhi==vhi&&ulo<vlo))?ulo:vlo):0;
      unsigned j=0;
      #pragma unroll
      for(unsigned slot=0;slot<5;++slot)if(MATH_NEAR_P2_MASK&(1u<<slot)){
        unsigned short tok=near_token(slot,llo,lhi);
        if(j==0)bb=tok;
        else p|=(u64)tok<<(MATH_NEAR_GAP?50:16*(j-1));
        ++j;
      }
    }
    if(MATH_NEAR_PHYSICAL_MIN && nd<=12 && c_mode==0 && !c_diagnostic_dump && c_plant[0]!=x){
      const u64 small_lo=((uhi<vhi)||(uhi==vhi&&ulo<vlo))?ulo:vlo;
      const u64 small_hi=uhi<vhi?uhi:vhi;
      // Odd-gap theorem: labels1 and3 cannot participate in any physical
      // pair whose exact face hypotenuse is another member of S_x.
      if(!small_hi && small_lo<=3)mm|=NEAR_PHYSICAL_FORBIDDEN;
    }
    Slo[t]=llo; Shi[t]=lhi; pk[t]=p; bkt[t]=bb; msk[t]=(unsigned short)(mm|pmk);
  }
  __syncthreads();
  // validation harness: plant extra legs into S_x for a designated x (end-to-end witness test)
  if(threadIdx.x==0 && c_plant[0]==x){
    for(int q=0;q<2;q++){ u64 plo=c_plant[1+2*q], phi=c_plant[2+2*q]; if(!plo && !phi) continue;
      uint idx=(*s_ns)++; if(idx<cap){ Slo[idx]=plo; Shi[idx]=phi; u64 p; unsigned short bb; unsigned short mm; leg_pack(plo,phi,p,bb,mm,nq); pk[idx]=p; bkt[idx]=bb; msk[idx]=mm; } else *s_ovf=1; } }
  __syncthreads();
  return *s_ovf ? 0xffffffffu : *s_ns;
}
// counting sort into NB buckets.  key2d=0 -> bucket = r19 (1-D, NB=QB); key2d=1 -> bucket = r19*32+r23 (2-D, NB=NB2)
__device__ void bucket_sort(uint n, const unsigned short* bkt, uint* order, uint* bstart, uint* bcur, uint NB, int key2d){
  for(uint i=threadIdx.x;i<=NB;i+=blockDim.x) bstart[i]=0;
  for(uint i=threadIdx.x;i<NB;i+=blockDim.x) bcur[i]=0;
  __syncthreads();
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){ uint b=key2d?bkt[i]:(bkt[i]>>5); atomicAdd(&bstart[b+1],1u); }
  __syncthreads();
  if(threadIdx.x==0){ for(uint i=1;i<=NB;i++) bstart[i]+=bstart[i-1]; }
  __syncthreads();
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){ uint b=key2d?bkt[i]:(bkt[i]>>5); uint p=atomicAdd(&bcur[b],1u); order[bstart[b]+p]=i; }
  __syncthreads();
}


// ---------------------------------------------------------------- 2-D bucket skip: R(19) x R(23)
// Legs are bucket-sorted on the pair (leg^2 mod 19, leg^2 mod 23).  For each source bucket alpha the
// admissible target buckets are gathered ONCE into a contiguous scratch list G, so the inner loop is
// both coalesced and full-width; pairs in inadmissible bucket-pairs are never touched at all.
// Survival of the joint skip is ~0.105 of all pairs (vs 0.263 for R(19) alone).
// Goid retains its arena name but stores only a mask; full original indices are oid[Gpos[k]].
__device__ void pair_search_2d(u64 x, uint n, const u64* Slo, const u64* Shi, const u64* pk,
                               const unsigned short* bkt, const unsigned short* msk, const uint* oid,
                               const uint* bstart, u64* Glo, u64* Gpk, uint* Goid, uint* Gpos,
                               u64* htab, uint hb, const unsigned char* sg, uint sgb, uint sgb2,
                               unsigned short reqm, unsigned short pmk, unsigned short p3mask, u64* out, unsigned long long* cnt,
                               unsigned long long maxout, int nq, uint gs, uint gstep,
                               unsigned short* nelist){
  const u64 EMPTY=~0ULL;
  for(uint h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=EMPTY;
  __syncthreads();
  for(uint a=threadIdx.x; a<n; a+=blockDim.x){ if(!target_allowed(x,Slo[a],Shi[a],msk[a],p3mask))continue;u64 key=Slo[a]*Slo[a];
    u64 ent=(((u64)(key>>32))<<32)|(u64)a; uint h=(uint)(hash64(key)&(hb-1));
    while(atomicCAS(&htab[h],EMPTY,ent)!=EMPTY) h=(h+1)&(hb-1); }
  __shared__ uint s_ng, s_nsame, s_ne;
  if(threadIdx.x==0) s_ne=0;
  __syncthreads();
  if(threadIdx.x==0){ for(uint b=0;b<NB2;b++) if(bstart[b]!=bstart[b+1]) nelist[s_ne++]=(unsigned short)b; }
  __syncthreads();
  uint ne=s_ne;
  const bool whole_bucket_stripes=gstep>1 && n<32768;
  for(uint ai=0; ai<ne; ai++){
    if(whole_bucket_stripes && ai%gstep!=gs) continue;
    uint alpha=nelist[ai]; uint a0=bstart[alpha], a1=bstart[alpha+1];
    uint ar=alpha>>5, ar2=alpha&31;
    if(threadIdx.x==0) s_ng=0;
    __syncthreads();
    { uint s=2*ar;  if(s>=QB)   s-=QB;
      uint s2=2*ar2; if(s2>=QB2) s2-=QB2;
      if(c_mode==1 || (((sgb>>s)&1u) && ((sgb2>>s2)&1u)))
        for(uint k=a0+threadIdx.x; k<a1; k+=blockDim.x){ if(MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(msk[k]))continue; uint o=atomicAdd(&s_ng,1u);
          Glo[o]=Slo[k]; Gpk[o]=pk[k]; Goid[o]=msk[k]; Gpos[o]=k; } }
    __syncthreads();
    if(threadIdx.x==0) s_nsame=s_ng;
    __syncthreads();
    for(uint bi=ai+1; bi<ne; bi++){
      uint beta=nelist[bi]; uint br=beta>>5, br2=beta&31;
      uint s=ar+br;  if(s>=QB)   s-=QB;
      uint s2=ar2+br2; if(s2>=QB2) s2-=QB2;
      if(c_mode!=1 && !(((sgb>>s)&1u) && ((sgb2>>s2)&1u))) continue;
      for(uint k=bstart[beta]+threadIdx.x; k<bstart[beta+1]; k+=blockDim.x){ if(MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(msk[k]))continue; uint o=atomicAdd(&s_ng,1u);
        Glo[o]=Slo[k]; Gpk[o]=pk[k]; Goid[o]=msk[k]; Gpos[o]=k; } }
    __syncthreads();
    uint ng=s_ng, nsame=s_nsame;
    if(ng){
      for(uint ia=a0; ia<a1; ia++){
        uint oa=oid[ia];if(gstep>1 && !whole_bucket_stripes && (oa&(gstep-1))!=gs)continue;
        u64 pa=pk[ia]; unsigned short ma=msk[ia]; u64 la=Slo[ia];
      if(!near_physical_ok(ma))continue;
        for(uint k=threadIdx.x; k<ng; k+=blockDim.x){
          uint packed=Goid[k]; unsigned short mb=(unsigned short)(packed&0xffffu);
          // Original indices can exceed 65535 in the giant tier. Recover the full uint
          // through the retained permutation position; packing it above a 16-bit mask
          // previously truncated it and silently omitted same-bucket pairs.
          if(k<nsame && oid[Gpos[k]]<=oa) continue;
          if(c_dbg) atomicAdd(&g_visited,1ULL);
          if(c_mode!=1){ if(!MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(mb))continue; if(((ma|mb)&reqm)!=reqm) continue;
                         if((ma&mb&pmk)!=0) continue;              // primitivity: no p|x divides both y and z
                         if(!cascade(pa,Gpk[k],sg,nq)) continue; }
          if(c_dbg) atomicAdd(&g_passed,1ULL);
          u64 lb=Glo[k]; u64 key=la*la+lb*lb; u64 tg=((u64)(key>>32))<<32;
          uint h=(uint)(hash64(key)&(hb-1)); u64 e;
          while((e=htab[h])!=EMPTY){
            if((e&0xffffffff00000000ULL)==tg){ uint cc=(uint)(e&0xffffffffu);
              if(cc!=ia && cc!=Gpos[k] && Slo[cc]*Slo[cc]==key && near_target_keep(x,ia,Gpos[k],cc,Slo,Shi,msk,pmk)){
                unsigned long long o=atomicAdd(cnt,1ULL);
                if(o<maxout){ out[8*o]=x; out[8*o+1]=la; out[8*o+2]=Shi[ia]; out[8*o+3]=lb;
                              out[8*o+4]=Shi[Gpos[k]]; out[8*o+5]=Slo[cc]; out[8*o+6]=Shi[cc]; out[8*o+7]=0; } } }
            h=(h+1)&(hb-1); }
        } }
    }
    __syncthreads();
  }
}

extern __shared__ unsigned char smem[];
// Light jobs: probe the full low-64 square key directly, with warp-owned rows.
// This is a weaker necessary screen; all seven integer lengths still require
// the independent host verifier. Full coordinates are retained for every hit.
__device__ void direct_light_pairs(u64 x,uint n,const u64* Slo,const u64* Shi,
                                   const u64* divisor_labels,const unsigned short* prime_tokens,bool metadata_valid,
                                   const unsigned short* masks,unsigned short prime_mask,unsigned short p3mask,
                                   uint* group_index,uint* group_starts,uint* htab,uint hb,u64* out,unsigned long long* count,
                                   unsigned long long cap){
  const uint EMPTY=~0u;
  const bool dgroup=dyadic_pair_gate_enabled(x) && n>=GROUP_DYADIC_MIN;
  const bool use_gap=MATH_NEAR_GAP && metadata_valid && dyadic_pair_gate_enabled(x);
  const bool use_p2=MATH_NEAR_P2_MASK && metadata_valid && dyadic_pair_gate_enabled(x);
  nps::Pack<MATH_NEAR_P2_MASK> xt{};
  if(use_p2){unsigned j=0;
    #pragma unroll
    for(unsigned slot=0;slot<5;++slot)if(MATH_NEAR_P2_MASK&(1u<<slot))xt.token[j++]=near_token(slot,x);
  }
  if(dgroup)for(uint g=threadIdx.x;g<=32;g+=blockDim.x)group_starts[g]=0;
  for(uint h=threadIdx.x;h<hb;h+=blockDim.x) htab[h]=EMPTY;
  __syncthreads();
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){
    // Classify every physical leg before the target-only insertion gate.
    if(dgroup && (!MATH_NEAR_PHYSICAL_COMPACT || near_physical_ok(masks[i]))){uint v=leg_v2_full(Slo[i],Slo[i]?0ULL:Shi[i]);atomicAdd(group_starts+(v<31?v:31u),1u);}
    if(!target_allowed(x,Slo[i],Shi[i],masks[i],p3mask))continue;
    u64 key=Slo[i]*Slo[i];uint h=(uint)(hash64(key)&(hb-1));
    while(atomicCAS(htab+h,EMPTY,i)!=EMPTY)h=(h+1)&(hb-1);
  }
  __syncthreads();
  if(dgroup){
    // Prefix ends are consumed by atomicSub scatter into exact prefix starts.
    if(threadIdx.x==0){uint sum=0;for(uint g=0;g<32;g++){sum+=group_starts[g];group_starts[g]=sum;}group_starts[32]=sum;}
    __syncthreads();
    for(uint i=threadIdx.x;i<n;i+=blockDim.x){
      if(MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(masks[i]))continue;
      uint v=leg_v2_full(Slo[i],Slo[i]?0ULL:Shi[i]);uint g=v<31?v:31u;
      uint pos=atomicSub(group_starts+g,1u)-1u;group_index[pos]=(v<<24)|i;
    }
    __syncthreads();
  }
  const uint lane=threadIdx.x&31u,warp=threadIdx.x>>5,warps=blockDim.x>>5;

  // Positive natural S_x only: zero divisors are excluded by enumeration,
  // and every planted/control/dump input bypasses grouping.
  if(dgroup){
    const uint physical_n=MATH_NEAR_PHYSICAL_COMPACT?group_starts[32]:n;
#define GROUPED_DYADIC_PROBE(JPOS) { \
    const uint pb=group_index[JPOS],ib=pb&0x00ffffffu; \
    if(c_dbg)atomicAdd(&g_visited,1ULL); \
    if((!MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(masks[ib])) || (ma&masks[ib]&prime_mask))continue; \
    if(use_gap && near_pair_math::gap_reject(divisor_labels[ia]&near_pair_math::label_mask,divisor_labels[ib]&near_pair_math::label_mask,MATH_NEAR_GAP==2))continue; \
    if(use_p2 && !near_p2_keep(xt,divisor_labels[ia],prime_tokens[ia],divisor_labels[ib],prime_tokens[ib]))continue; \
    if(c_dbg)atomicAdd(&g_passed,1ULL); \
    const u64 b=Slo[ib],key=a2+b*b;uint h=(uint)(hash64(key)&(hb-1)); \
    for(uint e=htab[h];e!=EMPTY;h=(h+1)&(hb-1),e=htab[h]){ \
      if(e!=ia&&e!=ib&&Slo[e]*Slo[e]==key && near_target_keep(x,ia,ib,e,Slo,Shi,masks,prime_mask)){ \
        unsigned long long o=atomicAdd(count,1ULL); \
        if(o<cap){out[8*o]=x;out[8*o+1]=a;out[8*o+2]=Shi[ia];out[8*o+3]=b; \
          out[8*o+4]=Shi[ib];out[8*o+5]=Slo[e];out[8*o+6]=Shi[e];out[8*o+7]=0;} \
      } \
    } \
  }
    for(uint i=warp;i<physical_n;i+=warps){
      const uint pa=group_index[i],ia=pa&0x00ffffffu,va=pa>>24;
      const u64 a=Slo[ia],a2=a*a;const unsigned short ma=masks[ia];
      if(!MATH_NEAR_PHYSICAL_COMPACT && !near_physical_ok(ma))continue;
      if(va<30){
        // All generated partners have v2 at least two higher; no pair gate.
        for(uint j=group_starts[va+2]+lane;j<physical_n;j+=32){GROUPED_DYADIC_PROBE(j)}
      }else{
        // Bin30 may pair with v2>=32 inside the tail; tail pairs use one order.
        const uint begin=va==30?group_starts[31]:i+1;
        for(uint j=begin+lane;j<physical_n;j+=32){
          if(!dyadic_v2_compatible(va,group_index[j]>>24))continue;
          GROUPED_DYADIC_PROBE(j)
        }
      }
    }
#undef GROUPED_DYADIC_PROBE
    return;
  }
  for(uint i=warp;i<n;i+=warps){
    const u64 a=Slo[i],a2=a*a;const unsigned short ma=masks[i];
      if(!near_physical_ok(ma))continue;
    for(uint j=i+1+lane;j<n;j+=32){
      if(c_dbg)atomicAdd(&g_visited,1ULL);
      if(!near_physical_ok(masks[j]) || (ma&masks[j]&prime_mask))continue;
      if(use_gap && near_pair_math::gap_reject(divisor_labels[i]&near_pair_math::label_mask,divisor_labels[j]&near_pair_math::label_mask,MATH_NEAR_GAP==2))continue;
      if(use_p2 && !near_p2_keep(xt,divisor_labels[i],prime_tokens[i],divisor_labels[j],prime_tokens[j]))continue;
      if(c_dbg)atomicAdd(&g_passed,1ULL);
      const u64 key=a2+Slo[j]*Slo[j];uint h=(uint)(hash64(key)&(hb-1));
      for(uint e=htab[h];e!=EMPTY;h=(h+1)&(hb-1),e=htab[h]){
        if(e!=i&&e!=j&&Slo[e]*Slo[e]==key && near_target_keep(x,i,j,e,Slo,Shi,masks,prime_mask)){
          unsigned long long o=atomicAdd(count,1ULL);
          if(o<cap){out[8*o]=x;out[8*o+1]=a;out[8*o+2]=Shi[i];
            out[8*o+3]=Slo[j];out[8*o+4]=Shi[j];out[8*o+5]=Slo[e];out[8*o+6]=Shi[e];out[8*o+7]=0;}
        }
      }
    }
  }
}
// Exact alpha=1 divisor-target join for the proved annulus. The low64 key
// locates candidates only: all collision labels and full128 alpha are kept.
// Actual endpoint lengths remain in Slo/Shi for the normal independent verifier.
__device__ void annulus_pairs(u64 x,uint n,const u64*Slo,const u64*Shi,const u64*B,
                              const unsigned short*masks,unsigned short pm,unsigned short p3,
                              uint*htab,uint hb,u64*out,unsigned long long*count,
                              unsigned long long cap){
  const uint EMPTY=~0u;
  for(uint h=threadIdx.x;h<hb;h+=blockDim.x)htab[h]=EMPTY;
  __syncthreads();
  for(uint k=threadIdx.x;k<n;k+=blockDim.x){
    if(!target_allowed(x,Slo[k],Shi[k],masks[k],p3))continue;
    const u64 key=B[k]*B[k];uint h=(uint)(hash64(key)&(hb-1));
    while(atomicCAS(htab+h,EMPTY,k)!=EMPTY)h=(h+1)&(hb-1);
  }
  __syncthreads();
  const uint lane=threadIdx.x&31u,warp=threadIdx.x>>5,warps=blockDim.x>>5;
  for(uint i=warp;i<n;i+=warps){
    const u64 bi=B[i],ai=bi*bi,ahi=__umul64hi(bi,bi),y=Slo[i],y2=y*y;
    const unsigned short mi=masks[i];
      if(!near_physical_ok(mi))continue;
    for(uint j=i+1+lane;j<n;j+=32){
      if(c_dbg)atomicAdd(&g_visited,1ULL);
      if(!near_physical_ok(masks[j]) || (mi&masks[j]&pm))continue;
      const u64 bj=B[j],bj2=bj*bj;
      u64 low=ai+bj2,high=ahi+__umul64hi(bj,bj)+(low<ai?1ULL:0ULL);
      high-=(low==0?1ULL:0ULL);--low;
      uint h=(uint)(hash64(low)&(hb-1));
      for(uint k=htab[h];k!=EMPTY;h=(h+1)&(hb-1),k=htab[h]){
        const u64 bk=B[k];
        if(bk<=bi||bk<=bj||(masks[k]&(mi|masks[j])&pm))continue;
        if(bk*bk!=low||__umul64hi(bk,bk)!=high)continue;
        if(!dyadic_v2_compatible(leg_v2_full(y,Shi[i]),leg_v2_full(Slo[j],Shi[j])))continue;
        if(c_dbg)atomicAdd(&g_passed,1ULL);
        if(y2+Slo[j]*Slo[j]!=Slo[k]*Slo[k])continue;
        if(!near_target_keep(x,i,j,k,Slo,Shi,masks,pm))continue;
        const unsigned long long o=atomicAdd(count,1ULL);
        if(o<cap){
          out[8*o]=x;out[8*o+1]=y;out[8*o+2]=Shi[i];
          out[8*o+3]=Slo[j];out[8*o+4]=Shi[j];
          out[8*o+5]=Slo[k];out[8*o+6]=Shi[k];out[8*o+7]=0;
        }
      }
    }
  }
}

__global__ void k_light(u64 X0, uint B, const uint* __restrict__ fac, const uint* __restrict__ nf,
                        const uint* __restrict__ ovfw, u64* out, unsigned long long* cnt, unsigned long long maxout,
                        u64* heavy, unsigned long long* nheavy, u64* flagged, unsigned long long* nflag,
                        uint early_cutoff,u64* cpu_early,unsigned long long* ncpu_early){
  uint i=blockIdx.x; if(i>=B) return; u64 x=X0+2ULL*i; if(x<3) return;
  if(ovfw[i>>5]&(1u<<(i&31))){ if(threadIdx.x==0){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<B) flagged[o]=x; } return; }
  u64* Slo=(u64*)smem; u64* Shi=Slo+MAXS_L; u64* pk=Shi+MAXS_L;
  unsigned short* bkt=(unsigned short*)(pk+MAXS_L); unsigned short* msk=bkt+MAXS_L;
  uint* order=(uint*)(msk+MAXS_L); uint* bstart=order+MAXS_L; uint* bcur=bstart+QB+1; uint* htab=bcur+QB;
  unsigned char* sg=(unsigned char*)(htab+HBL);
  __shared__ uint s_ns, s_ovf, s_gb, s_gb2, s_nq; __shared__ unsigned short s_req, s_pm, s_p3; __shared__ u64 s_annulus_r;
  if(c_mode!=0)load_tables(x,sg,&s_gb,&s_gb2,&s_req);
  uint n=enum_legs(x,fac+(size_t)i*MAXF,nf[i],Slo,Shi,pk,bkt,msk,MAXS_L,&s_ns,&s_ovf,&s_nq,&s_pm,&s_p3,&s_annulus_r,true);
  if(n==0xffffffffu){ if(threadIdx.x==0){
    // enum_legs has already applied every whole-x exclusion and retained exact N.
    // Only original giant-tier inputs can be moved; one output owner per x.
    if(early_cutoff && s_ns>CAPM_D && s_ns>=early_cutoff){
      unsigned long long o=atomicAdd(ncpu_early,1ULL);if(o<B)cpu_early[o]=x;
    }else{unsigned long long o=atomicAdd(nheavy,1ULL);if(o<B)heavy[o]=x;}
  }return; }
  if(n<3) return;
  if(c_dbg && threadIdx.x==0) atomicAdd(&g_legs,(unsigned long long)n);
  uint hb=pow2ceil(2*n); if(hb>HBL) hb=HBL;
  if(MATH_ANNULUS_MODE==2 && !MATH_ANNULUS_HEAVY_ONLY && s_annulus_r){
    annulus_pairs(x,n,Slo,Shi,pk,msk,s_pm,s_p3,htab,hb,out,cnt,maxout);return;
  }
  if(c_mode==0){direct_light_pairs(x,n,Slo,Shi,pk,bkt,!(MATH_ANNULUS_MODE==2 && s_annulus_r),msk,s_pm,s_p3,order,bstart,htab,hb,out,cnt,maxout);return;}
  int bucketed=(n>=96);
  if(bucketed){ bucket_sort(n,bkt,order,bstart,bcur,QB,0);
    // permute in shared memory using the second half of the leg arrays as scratch is not available;
    // shared memory has no coalescing penalty, so the light tier indexes through `order` directly.
  } else __syncthreads();
  pair_search<uint,16,1>(x,n,Slo,Shi,pk,bkt,msk,order,order,bstart,htab,hb,sg,s_gb,(s_nq>=5?s_req:(unsigned short)0),s_pm,s_p3,out,cnt,maxout,bucketed,(int)s_nq,0,1);
}

// heavy tier: legs in a per-block global arena, persistent blocks pulling from an atomic work queue
__global__ void k_heavy(const u64* __restrict__ xs, uint nx, unsigned long long* queue,
                        const uint* __restrict__ fac, const uint* __restrict__ nf, u64 X0,
                        u64* arena, uint* aidx, unsigned char* abyte, u64* ahtab, u64* gscr, uint* gidx, uint cap, uint hbmax,
                        u64* out, unsigned long long* cnt, unsigned long long maxout,
                        u64* ovflist, unsigned long long* novf, uint gsplit, uint overflow_capacity){
  uint slot=blockIdx.x;
  u64* Slo=arena+(size_t)slot*6*cap; u64* Shi=Slo+cap; u64* pk=Shi+cap;
  u64* Slo2=pk+cap; u64* Shi2=Slo2+cap; u64* pk2=Shi2+cap;
  unsigned short* bkt=(unsigned short*)(abyte+(size_t)slot*8*cap); unsigned short* bkt2=bkt+cap;
  unsigned short* msk=bkt2+cap; unsigned short* msk2=msk+cap;
  uint* order=aidx+(size_t)slot*2*cap; uint* oidx2=order+cap;
  u64* Glo=gscr+(size_t)slot*2*cap; u64* Gpk=Glo+cap;
  uint* Goid=gidx+(size_t)slot*2*cap; uint* Gpos=Goid+cap;
  u64* htab=ahtab+(size_t)slot*hbmax;
  __shared__ uint s_ns, s_ovf, s_gb, s_gb2, s_nq; __shared__ unsigned short s_req, s_pm, s_p3; __shared__ u64 s_annulus_r;
  extern __shared__ unsigned char hs2[];               // dynamic: sg | bstart[NB2+1] | bcur[NB2]
  __shared__ unsigned long long j;
  unsigned char* sg=hs2; uint* bstart=(uint*)(sg+NQ*128); uint* bcur=bstart+NB2+1;
  unsigned short* nelist=(unsigned short*)(bcur+NB2);
  for(;;){
    if(threadIdx.x==0) j=atomicAdd(queue,1ULL);
    __syncthreads();
    if(j>=(unsigned long long)nx*gsplit) return;
    uint xi=(uint)(j/gsplit), g=(uint)(j%gsplit);
    u64 x=xs[xi]; uint i=(uint)((x-X0)>>1);
    uint n=enum_legs(x,fac+(size_t)i*MAXF,nf[i],Slo,Shi,pk,bkt,msk,cap,&s_ns,&s_ovf,&s_nq,&s_pm,&s_p3,&s_annulus_r,gsplit==1);
    if(n==0xffffffffu){ if(threadIdx.x==0 && g==0){ unsigned long long o=atomicAdd(novf,1ULL); if(o<overflow_capacity) ovflist[o]=x; } __syncthreads(); continue; }
    if(n<3){ __syncthreads(); continue; }
    if(c_dbg && threadIdx.x==0) atomicAdd(&g_legs,(unsigned long long)n);
    uint hb=pow2ceil(2*n); if(hb>hbmax) hb=hbmax;
    if(MATH_ANNULUS_MODE==2 && s_annulus_r){
      // One mathematical owner even if the complete retry uses several stripes.
      if(g==0)annulus_pairs(x,n,Slo,Shi,pk,msk,s_pm,s_p3,(uint*)htab,hb,out,cnt,maxout);
      __syncthreads();continue;
    }
    if(c_mode==0 && gsplit==1 && n<=DIRECT_M){
      direct_light_pairs(x,n,Slo,Shi,pk,bkt,!(MATH_ANNULUS_MODE==2 && s_annulus_r),msk,s_pm,s_p3,order,bstart,(uint*)htab,hb,out,cnt,maxout);
      __syncthreads();continue;
    }
    load_tables(x,sg,&s_gb,&s_gb2,&s_req);__syncthreads();
    int use2d = (n>=NB2D);
    bucket_sort(n,bkt,order,bstart,bcur,use2d?NB2:QB,use2d);
    permute_legs(n,order,Slo,Shi,pk,bkt,msk,Slo2,Shi2,pk2,bkt2,msk2,oidx2);
    if(use2d) pair_search_2d(x,n,Slo2,Shi2,pk2,bkt2,msk2,oidx2,bstart,Glo,Gpk,Goid,Gpos,htab,hb,sg,s_gb,s_gb2,s_req,s_pm,s_p3,out,cnt,maxout,(int)s_nq,g,gsplit,nelist);
    else      pair_search<u64,32,0>(x,n,Slo2,Shi2,pk2,bkt2,msk2,order,oidx2,bstart,htab,hb,sg,s_gb,s_req,s_pm,s_p3,out,cnt,maxout,1,(int)s_nq,g,gsplit);
    __syncthreads();
  }
}

__global__ void k_dump(u64 x, const uint* fac, uint k, u64* obuf, uint* on, uint cap, u64* g3, unsigned char* g2){
  __shared__ uint s_ns,s_ovf,s_nq; __shared__ unsigned short s_pm, s_p3; __shared__ u64 s_annulus_r;
  u64* Slo=g3; u64* Shi=Slo+cap; u64* pk=Shi+cap; unsigned short* bkt=(unsigned short*)g2; unsigned short* msk=bkt+cap;
  uint n=enum_legs(x,fac,k,Slo,Shi,pk,bkt,msk,cap,&s_ns,&s_ovf,&s_nq,&s_pm,&s_p3,&s_annulus_r);
  if(n==0xffffffffu){ if(threadIdx.x==0) *on=0xffffffffu; return; }
  if(threadIdx.x==0) *on=n|(s_nq<<24);
  for(uint i=threadIdx.x;i<n;i+=blockDim.x){ obuf[4*i]=Slo[i]; obuf[4*i+1]=Shi[i]; obuf[4*i+2]=pk[i]; obuf[4*i+3]=((u64)bkt[i]<<16)|msk[i]; }
}

// ================================================================ host
static bool is_sq_mod(uint v, uint M, const std::vector<char>& Q){ return Q[v%M]!=0; }
struct Mod { uint q; std::vector<char> Q; };
static size_t prop_shared_limit(){ int d; cudaGetDevice(&d); cudaDeviceProp p; cudaGetDeviceProperties(&p,d); return p.sharedMemPerBlockOptin; }
static std::vector<char> qrset(uint M){ std::vector<char> Q(M,0); for(uint t=0;t<M;t++) Q[(u64)t*t%M]=1; return Q; }


// Classify existing giant x only; no edge is excluded by this kernel.
__global__ void k_cpu_giant_sizes(const u64*xs,uint n,const uint*fac,const uint*nf,u64 x0,uint bb,uint*sizes){
 uint j=blockIdx.x*blockDim.x+threadIdx.x;if(j>=n)return;
 u64 x=xs[j];if(x<x0||x>=x0+2ULL*bb||!(x&1)){sizes[j]=0xffffffffu;return;}
 uint i=(uint)((x-x0)>>1),k=nf[i];
 if(k>MAXF){sizes[j]=0xffffffffu;return;}
 u64 rem=x,tau=1;
 for(uint a=0;a<k;a++){uint p=fac[(size_t)i*MAXF+a];if(p<3||!(p&1)){sizes[j]=0xffffffffu;return;}
  uint e=0;while(rem%p==0){rem/=p;e++;}tau*=2*e+1;
 }
 if(rem>1)tau*=3;
 sizes[j]=tau<=2097153u?(uint)((tau-1)/2):0xffffffffu;
}

static bool parse_number(const char*s,u64&v){
 if(!s||!*s)return false;for(const char*p=s;*p;p++)if(*p<'0'||*p>'9')return false;
 errno=0;char*e;v=strtoull(s,&e,10);return !errno&&e!=s&&!*e;
}
static bool valid_arguments(int argc,char**argv){
 u64 x0,x1,g;if(argc<4||!parse_number(argv[1],x0)||!parse_number(argv[2],x1)||!parse_number(argv[3],g)||g>INT_MAX||x0<1||x0>=(1ULL<<47)||x1>(1ULL<<47)||x1<=x0)return false;
 for(int i=4;i<argc;i++){
  if(!strcmp(argv[i],"--selftest")||!strcmp(argv[i],"--dbg")||!strcmp(argv[i],"--omega3"))continue;
  if(!strcmp(argv[i],"--mode")||!strcmp(argv[i],"--body-min")||!strcmp(argv[i],"--dump")||!strcmp(argv[i],"--cpu-cutoff")||!strcmp(argv[i],"--cpu-threads")||!strcmp(argv[i],"--overlap-metrics")||!strcmp(argv[i],"--early-cpu")||!strcmp(argv[i],"--lookahead")||!strcmp(argv[i],"--factor-label")){
   const char*option=argv[i];u64 v;if(i+1>=argc||!parse_number(argv[++i],v))return false;
   if(!strcmp(option,"--cpu-cutoff")&&(v<1||v>1048576))return false;
   if(!strcmp(option,"--cpu-threads")&&v>64)return false;
   if((!strcmp(option,"--overlap-metrics")||!strcmp(option,"--early-cpu")||!strcmp(option,"--lookahead"))&&v>1)return false;
   if(!strcmp(option,"--mode")&&v>2)return false;
   if(!strcmp(option,"--factor-label")&&(v>1||(!MATH_FACTOR_LABEL&&v)))return false;
   if(!strcmp(option,"--body-min")&&v!=0&&v!=(1ULL<<53))return false;
   if(!strcmp(option,"--dump")&&(v<3||!(v&1)||v>=(1ULL<<47)))return false;
  }else if(!strcmp(argv[i],"--plant")){
   u64 p[5]={};if(i+3>=argc)return false;for(int j=0;j<3;j++)if(!parse_number(argv[i+j+1],p[j]))return false;i+=3;
   if(i+1<argc&&argv[i+1][0]!='-'){if(i+2>=argc||!parse_number(argv[i+1],p[3])||!parse_number(argv[i+2],p[4]))return false;i+=2;}
   if(p[0]<3||!(p[0]&1)||p[0]<x0||p[0]>=x1||p[2]>=(1ULL<<29)||p[4]>=(1ULL<<29)||(!p[1]&&!p[2]))return false;
  }else return false;
 }
 return true;
}
static void output_flush(){if(fflush(stdout)!=0||ferror(stdout)){fprintf(stderr,"output write failed; incomplete\n");exit(3);}}
// Pageable host buffers remain alive until this stream completes the transfer.
// This waits only the current stream, never the independent lookahead stream.
static cudaError_t copy_on_stream(void*dst,const void*src,size_t n,cudaMemcpyKind kind,cudaStream_t stream){
 cudaError_t e=cudaMemcpyAsync(dst,src,n,kind,stream);if(e!=cudaSuccess)return e;
 return cudaStreamSynchronize(stream);
}
static int campaign_main(int argc,char**argv){
  if(!valid_arguments(argc,argv)){fprintf(stderr,"invalid range, GPU index, or option; incomplete\n");return 1;}

  if(argc<4){ fprintf(stderr,
    "usage: ugsieve X0 X1 gpu [--mode 0|1|2] [--plant x lo hi [lo2 hi2]] [--selftest]\n"
    "  mode 0 = production (all proved residue filters)\n"
    "  mode 1 = control: NO residue filters at all (differential reference)\n"
    "  mode 2 = filters built WITHOUT the body-diagonal condition (strictly weaker; Euler-brick-safe)\n"); return 1; }
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); int gpu=atoi(argv[3]);
  uint cpu_cutoff=CPU_HYBRID_CUTOFF,cpu_threads=CPU_HYBRID_THREADS;
  uint overlap_metrics=OVERLAP_METRICS_DEFAULT,early_cpu=EARLY_CPU_DEFAULT,lookahead=LOOKAHEAD_DEFAULT;
  u64 body_min=0; int mode=0; u64 plant[5]={0,0,0,0,0}; bool selftest=false; int dbg=0; u64 dumpx=0; int omega3=0;
  int factor_label_enabled=MATH_FACTOR_LABEL;
  for(int i=4;i<argc;i++){
    if(!strcmp(argv[i],"--mode")&&i+1<argc) mode=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--cpu-cutoff")&&i+1<argc) cpu_cutoff=(uint)strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--cpu-threads")&&i+1<argc) cpu_threads=(uint)strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--overlap-metrics")&&i+1<argc) overlap_metrics=(uint)strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--early-cpu")&&i+1<argc) early_cpu=(uint)strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--lookahead")&&i+1<argc) lookahead=(uint)strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--factor-label")&&i+1<argc) factor_label_enabled=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--body-min")&&i+1<argc) body_min=strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--selftest")) selftest=true;
    else if(!strcmp(argv[i],"--dbg")) dbg=1;
    else if(!strcmp(argv[i],"--omega3")) omega3=1;
    else if(!strcmp(argv[i],"--dump")&&i+1<argc) dumpx=strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"--plant")&&i+3<argc){ plant[0]=strtoull(argv[i+1],0,10); plant[1]=strtoull(argv[i+2],0,10); plant[2]=strtoull(argv[i+3],0,10); i+=3;
      if(i+2<argc && argv[i+1][0]!='-'){ plant[3]=strtoull(argv[i+1],0,10); plant[4]=strtoull(argv[i+2],0,10); i+=2; } }
  }
  if((X0&1ULL)==0) X0++;
  if(X0>=X1){fprintf(stderr,"range contains no odd edge\n");return 1;}
  if(X1>(1ULL<<47)){ fprintf(stderr,"X1 too large for 128-bit legs\n"); return 1; }

  // ---------------- exact residue tables (host, brute force, then self-checked)
  const uint QS[NQ]={107,83,79,103,47,71,43,101,109};
  const uint MS[NM]={5,7,11};
  uint hR64[NQ],hR32[NQ],hmR64[NM],hmR32[NM];
  static u64 hgood[NQ][128][2]; memset(hgood,0,sizeof hgood);
  static u64 hgb[QB]; memset(hgb,0,sizeof hgb);
  static u64 hgb2[QB2]; memset(hgb2,0,sizeof hgb2);
  for(int i=0;i<NQ;i++){ uint q=QS[i]; hR64[i]=(uint)((((u128)1)<<64)%q); hR32[i]=(uint)((1ULL<<32)%q);
    std::vector<char> Q=qrset(q);
    for(uint xr=0; xr<q; xr++){ uint x2=(uint)((u64)xr*xr%q);
      for(uint s=0;s<q;s++){ bool ok = Q[s] && (mode==2 ? true : Q[(x2+s)%q]);
        if(ok) hgood[i][xr][s>>6] |= 1ULL<<(s&63); } } }
  for(int i=0;i<NM;i++){ hmR64[i]=(uint)((((u128)1)<<64)%MS[i]); hmR32[i]=(uint)((1ULL<<32)%MS[i]); }
  { std::vector<char> Q=qrset(QB);
    for(uint xr=0; xr<QB; xr++){ uint x2=(uint)((u64)xr*xr%QB);
      for(uint s=0;s<QB;s++){ bool ok = Q[s] && (mode==2 ? true : Q[(x2+s)%QB]); if(ok) hgb[xr] |= 1ULL<<s; } } }
  { std::vector<char> Q=qrset(QB2);
    for(uint xr=0; xr<QB2; xr++){ uint x2=(uint)((u64)xr*xr%QB2);
      for(uint s=0;s<QB2;s++){ bool ok = Q[s] && (mode==2 ? true : Q[(x2+s)%QB2]); if(ok) hgb2[xr] |= 1ULL<<s; } } }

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
#if MATH_FACTOR_LABEL
  unsigned char* d_factor_labels=nullptr;factor_label::View factor_view{nullptr};
  const double factor_label_begin=now();
  if(factor_label_enabled){
    auto blob=factor_label::embedded_span();
    CK(cudaMalloc(&d_factor_labels,blob.size));
    CK(cudaMemcpy(d_factor_labels,blob.data,blob.size,cudaMemcpyHostToDevice));
    factor_view.bytes=d_factor_labels;
  }
  CK(cudaMemcpyToSymbol(c_factor_label_view,&factor_view,sizeof(factor_view)));
  CK(cudaMemcpyToSymbol(c_factor_label_enabled,&factor_label_enabled,sizeof(factor_label_enabled)));
  fprintf(stderr,"# factor_label enabled=%d bytes=%zu setup_seconds=%.9f\n",
          factor_label_enabled,(size_t)(factor_label_enabled?factor_label::kBlobBytes:0),now()-factor_label_begin);
#endif
  fprintf(stderr,"# near_options gap=%d p2_mask=%d normalized=%d target_size=%d target_support=%d physical_min=%d\n",MATH_NEAR_GAP,MATH_NEAR_P2_MASK,MATH_NEAR_P2_NORMALIZED,MATH_NEAR_TARGET_SIZE,MATH_NEAR_TARGET_SUPPORT,MATH_NEAR_PHYSICAL_MIN);
  fprintf(stderr,"# math_options prime_gate=%u annulus_mode=%u factor_label=%d\n",
          (unsigned)MATH_PRIME_GATE,(unsigned)MATH_ANNULUS_MODE,factor_label_enabled);
  CK(cudaMemcpyToSymbol(c_q,QS,sizeof QS)); CK(cudaMemcpyToSymbol(c_R64,hR64,sizeof hR64)); CK(cudaMemcpyToSymbol(c_R32,hR32,sizeof hR32));
  CK(cudaMemcpyToSymbol(c_m,MS,sizeof MS)); CK(cudaMemcpyToSymbol(c_mR64,hmR64,sizeof hmR64)); CK(cudaMemcpyToSymbol(c_mR32,hmR32,sizeof hmR32));
  { uint a=(uint)((((u128)1)<<64)%QB), b=(uint)((1ULL<<32)%QB);
    CK(cudaMemcpyToSymbol(c_QBR64,&a,4)); CK(cudaMemcpyToSymbol(c_QBR32,&b,4)); }
  { uint hall[NALL]; static uint hR16[NALL][6];
    for(int i=0;i<NQ;i++) hall[i]=QS[i];
    for(int i=0;i<NM;i++) hall[NQ+i]=MS[i];
    hall[NQ+NM]=QB; hall[NQ+NM+1]=QB2;
    for(int i=0;i<NALL;i++){ u64 pw=1%hall[i]; for(int j=0;j<6;j++){ hR16[i][j]=(uint)pw; pw=(pw<<16)%hall[i]; } }
    CK(cudaMemcpyToSymbol(c_all,hall,sizeof hall)); CK(cudaMemcpyToSymbol(c_R16,hR16,sizeof hR16));
    if(selftest){ long b2=0; srand(777);
      for(int t=0;t<100000;t++){ u64 lo=((u64)rand()<<33)^((u64)rand()<<11)^rand(); u64 hi=(u64)(rand()&0x1fffffff); u128 v=(((u128)hi)<<64)|lo;
        uint c[6]={(uint)(lo&0xffff),(uint)((lo>>16)&0xffff),(uint)((lo>>32)&0xffff),(uint)((lo>>48)&0xffff),(uint)(hi&0xffff),(uint)((hi>>16)&0xffff)};
        for(int i=0;i<NALL;i++){ u64 sum=0; for(int j=0;j<6;j++) sum+=(u64)c[j]*hR16[i][j];
          if(sum>=(1ULL<<32)) b2++;                        // must never overflow u32 on the device
          if((uint)(sum%hall[i])!=(uint)(v%hall[i])) b2++; } }
      fprintf(stderr,"SELFTEST: chunked reduction %ld/%d wrong-or-overflow\n",b2,100000*NALL); if(b2) return 4; } }
  CK(cudaMemcpyToSymbol(c_good,hgood,sizeof hgood)); CK(cudaMemcpyToSymbol(c_gb,hgb,sizeof hgb)); CK(cudaMemcpyToSymbol(c_gb2,hgb2,sizeof hgb2));
  CK(cudaMemcpyToSymbol(c_body_min,&body_min,8));
  fprintf(stderr,"# body_min=%llu target_only=1 (0=disabled)\n",body_min);
  CK(cudaMemcpyToSymbol(c_mode,&mode,4)); CK(cudaMemcpyToSymbol(c_plant,plant,40)); CK(cudaMemcpyToSymbol(c_dbg,&dbg,4)); CK(cudaMemcpyToSymbol(c_omega3,&omega3,4));
  { int dumping=dumpx?1:0;CK(cudaMemcpyToSymbol(c_diagnostic_dump,&dumping,4)); }
  { unsigned long long z=0; CK(cudaMemcpyToSymbol(g_visited,&z,8)); CK(cudaMemcpyToSymbol(g_passed,&z,8)); CK(cudaMemcpyToSymbol(g_legs,&z,8)); }

  if(dumpx){   // exact dump of S_x and its per-leg residues, for differential comparison with Python
    u64 L2=1; while(L2*L2<=dumpx) L2++; std::vector<uint> pf;
    for(u64 q=3;q<L2;q+=2){ if(dumpx%q==0) pf.push_back((uint)q); }
    uint* dfac; CK(cudaMalloc(&dfac,(pf.size()+1)*4)); if(pf.size()) CK(cudaMemcpy(dfac,pf.data(),pf.size()*4,cudaMemcpyHostToDevice));
    const uint CAPD=1u<<19; u64* dob; uint* don; u64* dg3; unsigned char* dg2;
    CK(cudaMalloc(&dob,(size_t)CAPD*32)); CK(cudaMalloc(&don,4));
    CK(cudaMalloc(&dg3,(size_t)3*CAPD*8)); CK(cudaMalloc(&dg2,(size_t)4*CAPD));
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

  const uint B=1u<<BATCH_LOG2_DEFAULT;
  struct FactorBuffer {uint*fac=nullptr,*nf=nullptr,*ovf=nullptr;cudaEvent_t ready=nullptr,begun=nullptr;u64 x0=0;uint count=0;bool queued=false;};
  FactorBuffer factors[2];
  cudaStream_t work_stream=nullptr,factor_stream=nullptr;
  if(lookahead){int low,high;CK(cudaDeviceGetStreamPriorityRange(&low,&high));
    CK(cudaStreamCreateWithPriority(&work_stream,cudaStreamNonBlocking,high));
    CK(cudaStreamCreateWithPriority(&factor_stream,cudaStreamNonBlocking,low));}
  for(unsigned f=0;f<(lookahead?2u:1u);f++){
    CK(cudaMalloc(&factors[f].fac,(size_t)B*MAXF*4));CK(cudaMalloc(&factors[f].nf,(size_t)B*4));CK(cudaMalloc(&factors[f].ovf,(size_t)(B/32)*4));
    if(lookahead){CK(cudaEventCreateWithFlags(&factors[f].ready,overlap_metrics?cudaEventDefault:cudaEventDisableTiming));if(overlap_metrics)CK(cudaEventCreate(&factors[f].begun));}
  }
  uint *d_fac=factors[0].fac,*d_nf=factors[0].nf,*d_ovf=factors[0].ovf;
  auto queue_factor=[&](unsigned slot,u64 start,uint count){
    auto& f=factors[slot];campaign_cpu::require(!f.queued,"factor buffer still owned");
    if(overlap_metrics)CK(cudaEventRecord(f.begun,factor_stream));
    CK(cudaMemsetAsync(f.nf,0,(size_t)B*4,factor_stream));CK(cudaMemsetAsync(f.ovf,0,(size_t)(B/32)*4,factor_stream));
    k_sieve<<<(uint)primes.size(),256,0,factor_stream>>>(d_primes,(uint)primes.size(),start,count,f.fac,f.nf,f.ovf);
    CK(cudaGetLastError());CK(cudaEventRecord(f.ready,factor_stream));f.x0=start;f.count=count;f.queued=true;
  };
  const unsigned long long maxout=MAXOUT_D; u64* d_out; CK(cudaMalloc(&d_out,maxout*64));
  unsigned long long *d_cnt,*d_nheavy,*d_nflag,*d_ngiant,*d_queue;
  CK(cudaMalloc(&d_cnt,8)); CK(cudaMalloc(&d_nheavy,8)); CK(cudaMalloc(&d_nflag,8)); CK(cudaMalloc(&d_ngiant,8)); CK(cudaMalloc(&d_queue,8));
  u64 *d_heavy,*d_flag,*d_giant; CK(cudaMalloc(&d_heavy,(size_t)B*8)); CK(cudaMalloc(&d_flag,(size_t)B*8)); CK(cudaMalloc(&d_giant,(size_t)B*8));

  cudaDeviceProp prop; CK(cudaGetDeviceProperties(&prop,gpu));
  // arenas
  const uint CAP_M=CAPM_D, HB_M=2*CAPM_D;   uint SLOT_M=(uint)prop.multiProcessorCount*4;
  const uint CAP_G=262144,HB_G=1u<<19;  uint SLOT_G=8;
  { size_t freeB,totB; CK(cudaMemGetInfo(&freeB,&totB));
    size_t perM=(size_t)8*CAP_M*8+(size_t)4*CAP_M*4+(size_t)8*CAP_M+(size_t)HB_M*8;
    size_t perG=(size_t)8*CAP_G*8+(size_t)4*CAP_G*4+(size_t)8*CAP_G+(size_t)HB_G*8;
    size_t budget=(freeB>(size_t)2<<30)? freeB-((size_t)2<<30) : freeB/2;
    size_t useM=(size_t)SLOT_M*perM; if(useM>budget/3){ SLOT_M=(uint)std::max<size_t>(1,(budget/3)/perM); useM=(size_t)SLOT_M*perM; }
    SLOT_G=(uint)std::max<size_t>(1,std::min<size_t>((size_t)prop.multiProcessorCount*2,(budget-useM)/perG)); }
  u64 *aM,*aG,*hM,*hG,*sM,*sG; uint *iM,*iG,*jM,*jG; unsigned char *bM,*bG;
  CK(cudaMalloc(&aM,(size_t)SLOT_M*6*CAP_M*8)); CK(cudaMalloc(&iM,(size_t)SLOT_M*2*CAP_M*4)); CK(cudaMalloc(&bM,(size_t)SLOT_M*8*CAP_M)); CK(cudaMalloc(&hM,(size_t)SLOT_M*HB_M*8));
  CK(cudaMalloc(&sM,(size_t)SLOT_M*2*CAP_M*8)); CK(cudaMalloc(&jM,(size_t)SLOT_M*2*CAP_M*4));
  CK(cudaMalloc(&aG,(size_t)SLOT_G*6*CAP_G*8)); CK(cudaMalloc(&iG,(size_t)SLOT_G*2*CAP_G*4)); CK(cudaMalloc(&bG,(size_t)SLOT_G*8*CAP_G)); CK(cudaMalloc(&hG,(size_t)SLOT_G*HB_G*8));
  CK(cudaMalloc(&sG,(size_t)SLOT_G*2*CAP_G*8)); CK(cudaMalloc(&jG,(size_t)SLOT_G*2*CAP_G*4));

  size_t shmL=(size_t)3*MAXS_L*8 + 4*MAXS_L + (size_t)(MAXS_L+QB+1+QB)*4 + (size_t)HBL*4 + NQ*128;
  size_t shmH=(size_t)NQ*128 + (size_t)(2*NB2+1)*4 + (size_t)NB2*2;
  CK(cudaFuncSetAttribute(k_light,cudaFuncAttributeMaxDynamicSharedMemorySize,(int)shmL));
  fprintf(stderr,"# device %s sm_%d%d  SMs=%d  light shared=%zu B  slots M=%u G=%u\n",prop.name,prop.major,prop.minor,prop.multiProcessorCount,shmL,SLOT_M,SLOT_G);

  // Controls retain the original GPU path, including artificial targets.
  const bool cpu_enabled=cpu_threads>0&&mode==0&&!dumpx&&!plant[0];
  std::unique_ptr<campaign_cpu::Pool> cpu_pool;
  if(cpu_enabled)cpu_pool.reset(new campaign_cpu::Pool(cpu_threads,(campaign_cpu::U)body_min,overlap_metrics!=0));
  uint*d_cpu_sizes=nullptr;if(cpu_enabled)CK(cudaMalloc(&d_cpu_sizes,(size_t)B*4));
  const bool use_early_cpu=cpu_enabled&&early_cpu;
  u64*d_cpu_early=nullptr;unsigned long long*d_ncpu_early=nullptr;
  if(use_early_cpu){CK(cudaMalloc(&d_cpu_early,(size_t)B*8));CK(cudaMalloc(&d_ncpu_early,8));}
  fprintf(stderr,"# batch_size log2=%u odd_inputs=%u queues=%u flag_capacity=%u\n",(unsigned)BATCH_LOG2_DEFAULT,B,B,B);
  fprintf(stderr,"# scheduling early_cpu=%d lookahead=%u extra_factor_bytes=%zu\n",(int)use_early_cpu,lookahead,lookahead?((size_t)B*(MAXF+1)*4+(size_t)(B/32)*4):0);
  unsigned long long cpu_submitted=0,cpu_completed=0,cpu_total_hits=0,cpu_gpu_retried=0;
  double cpu_native_sum=0,cpu_wall_sum=0,cpu_partition_sum=0;
  double measured_cpu_ready_sum=0,measured_cpu_wait_sum=0,measured_gpu_giant_sum=0;
  unsigned long long measured_cpu_batches=0;
  double measured_factor_service=0;unsigned long long measured_prefetched=0;
  fprintf(stderr,"# cpu_hybrid enabled=%d cutoff=%u threads=%u current_domain=2^47\n",(int)cpu_enabled,cpu_cutoff,cpu_threads);
  // Complete legacy/default-stream initialization before either nonblocking stream consumes it.
  // This one-time setup barrier is outside steady-state timing and adds no loop synchronization.
  if(lookahead) CK(cudaStreamSynchronize(nullptr));
  double t0=now(); double ts=0,tl=0,th=0,tg=0;
  unsigned long long tot=0, totheavy=0, totgiant=0, totflag=0; u64 nx=0;
  for(u64 x0=X0; x0<X1; x0+=2ULL*B){
    uint bb=(uint)std::min<u64>(B,(X1-x0+1)/2);
    unsigned slot=lookahead?(unsigned)(((x0-X0)/(2ULL*B))&1u):0;
    auto& current_factor=factors[slot];d_fac=current_factor.fac;d_nf=current_factor.nf;d_ovf=current_factor.ovf;
    if(!lookahead){CK(cudaMemsetAsync(d_nf,0,(size_t)B*4,work_stream));CK(cudaMemsetAsync(d_ovf,0,(size_t)(B/32)*4,work_stream));}
    if(use_early_cpu)CK(cudaMemsetAsync(d_ncpu_early,0,8,work_stream));
    CK(cudaMemsetAsync(d_cnt,0,8,work_stream)); CK(cudaMemsetAsync(d_nheavy,0,8,work_stream)); CK(cudaMemsetAsync(d_nflag,0,8,work_stream)); CK(cudaMemsetAsync(d_ngiant,0,8,work_stream));
    unsigned long long emitted=0;
    auto emit_candidates=[&](){
      unsigned long long c;CK(copy_on_stream(&c,d_cnt,8,cudaMemcpyDeviceToHost,work_stream));
      const unsigned long long stored=std::min(c,maxout);
      if(stored>emitted){std::vector<u64> h((size_t)8*(stored-emitted));CK(copy_on_stream(h.data(),d_out+8*emitted,h.size()*8,cudaMemcpyDeviceToHost,work_stream));
        for(unsigned long long j=0;j<stored-emitted;j++){
          bool ok=campaign_cpu::write_protocol((campaign_cpu::U)h[8*j],
            ((campaign_cpu::W)h[8*j+2]<<64)|h[8*j+1],((campaign_cpu::W)h[8*j+4]<<64)|h[8*j+3],
            ((campaign_cpu::W)h[8*j+6]<<64)|h[8*j+5]);
          if(!ok){campaign_cpu::backup_gpu_batch(h.data(),(size_t)(stored-emitted));campaign_cpu::require(false,"GPU protocol output failed; unverified batch preserved; incomplete");}
        }
        output_flush();emitted=stored;
      }
      return c;
    };
    double a0=now();
    if(lookahead){
      if(!current_factor.queued)queue_factor(slot,x0,bb);else measured_prefetched++;
      campaign_cpu::require(current_factor.x0==x0&&current_factor.count==bb,"factor lookahead identity mismatch");
      CK(cudaStreamWaitEvent(work_stream,current_factor.ready,0));CK(cudaStreamSynchronize(work_stream));
      if(overlap_metrics){float ms=0;CK(cudaEventElapsedTime(&ms,current_factor.begun,current_factor.ready));measured_factor_service+=ms/1000.0;}
    }else{k_sieve<<<(uint)primes.size(),256,0,work_stream>>>(d_primes,(uint)primes.size(),x0,bb,d_fac,d_nf,d_ovf);CK(cudaGetLastError());CK(cudaStreamSynchronize(work_stream));}
    double a1=now(); ts+=a1-a0;
    k_light<<<bb,NT,shmL,work_stream>>>(x0,bb,d_fac,d_nf,d_ovf,d_out,d_cnt,maxout,d_heavy,d_nheavy,d_flag,d_nflag,use_early_cpu?cpu_cutoff:0,d_cpu_early,d_ncpu_early);CK(cudaGetLastError());
    // Queue the next factor sieve only after current light work is launched.
    if(lookahead&&x0+2ULL*B<X1){u64 next=x0+2ULL*B;uint nb=(uint)std::min<u64>(B,(X1-next+1)/2);queue_factor(slot^1u,next,nb);}
    CK(cudaStreamSynchronize(work_stream));
    emit_candidates();
    double a2=now(); tl+=a2-a1;
    std::vector<campaign_cpu::U> cpu_jobs;double cpu_begin=0;
    if(use_early_cpu){
      double partition_start=now();unsigned long long nc=0;CK(copy_on_stream(&nc,d_ncpu_early,8,cudaMemcpyDeviceToHost,work_stream));
      if(nc>bb){fprintf(stderr,"early CPU list overflow; incomplete\n");return 3;}
      if(nc){std::vector<u64> values((size_t)nc);CK(copy_on_stream(values.data(),d_cpu_early,values.size()*8,cudaMemcpyDeviceToHost,work_stream));
        auto unique=values;std::sort(unique.begin(),unique.end());
        if(std::adjacent_find(unique.begin(),unique.end())!=unique.end()){fprintf(stderr,"duplicate early CPU input; incomplete\n");return 3;}
        for(u64 value:values){if(value<x0||value>=x0+2ULL*bb||!(value&1)){fprintf(stderr,"invalid early CPU input; incomplete\n");return 3;}cpu_jobs.push_back((campaign_cpu::U)value);}
      }
      cpu_partition_sum+=now()-partition_start;
      if(!cpu_jobs.empty()){cpu_begin=now();cpu_pool->start(cpu_jobs);cpu_submitted+=cpu_jobs.size();}
    }
    const unsigned long long early_cpu_count=cpu_jobs.size();
    unsigned long long nh; CK(copy_on_stream(&nh,d_nheavy,8,cudaMemcpyDeviceToHost,work_stream));
    if(nh>bb || early_cpu_count>bb-nh){ fprintf(stderr,"heavy list overflow\n"); return 3; }
    if(nh){ CK(cudaMemsetAsync(d_queue,0,8,work_stream));
      k_heavy<<<SLOT_M,NTH,shmH,work_stream>>>(d_heavy,(uint)nh,d_queue,d_fac,d_nf,x0,aM,iM,bM,hM,sM,jM,CAP_M,HB_M,d_out,d_cnt,maxout,d_giant,d_ngiant,1u,bb);
      CK(cudaGetLastError()); CK(cudaStreamSynchronize(work_stream)); }
    emit_candidates();
    double a3=now(); th+=a3-a2;
    unsigned long long ng; CK(copy_on_stream(&ng,d_ngiant,8,cudaMemcpyDeviceToHost,work_stream));
    if(ng>bb || early_cpu_count>bb-ng){ fprintf(stderr,"giant list overflow\n"); return 3; }
    const unsigned long long original_ng=ng+early_cpu_count;
    if(cpu_enabled&&!use_early_cpu&&ng){double partition_start=now();
      k_cpu_giant_sizes<<<((uint)ng+127)/128,128,0,work_stream>>>(d_giant,(uint)ng,d_fac,d_nf,x0,bb,d_cpu_sizes);
      CK(cudaGetLastError());CK(cudaStreamSynchronize(work_stream));
      std::vector<u64> all((size_t)ng),keep;std::vector<uint> sizes((size_t)ng);
      CK(copy_on_stream(all.data(),d_giant,all.size()*8,cudaMemcpyDeviceToHost,work_stream));
      CK(copy_on_stream(sizes.data(),d_cpu_sizes,sizes.size()*4,cudaMemcpyDeviceToHost,work_stream));
      auto unique=all;std::sort(unique.begin(),unique.end());
      if(std::adjacent_find(unique.begin(),unique.end())!=unique.end()){fprintf(stderr,"duplicate giant input; incomplete\n");return 3;}
      for(size_t j=0;j<all.size();j++){
        if(all[j]<x0||all[j]>=x0+2ULL*bb||!(all[j]&1)||sizes[j]==0xffffffffu){fprintf(stderr,"invalid giant classification; incomplete\n");return 3;}
        if(sizes[j]>=cpu_cutoff)cpu_jobs.push_back((campaign_cpu::U)all[j]);else keep.push_back(all[j]);
      }
      ng=keep.size();if(ng)CK(copy_on_stream(d_giant,keep.data(),keep.size()*8,cudaMemcpyHostToDevice,work_stream));
      cpu_partition_sum+=now()-partition_start;
      if(!cpu_jobs.empty()){cpu_begin=now();cpu_pool->start(cpu_jobs);cpu_submitted+=cpu_jobs.size();}
    }
    double retained_gpu_begin=overlap_metrics?now():0;
    if(ng){ CK(cudaMemsetAsync(d_queue,0,8,work_stream)); // Existing factor-overflow flags remain; giant flags append.
      k_heavy<<<SLOT_G,NTH,shmH,work_stream>>>(d_giant,(uint)ng,d_queue,d_fac,d_nf,x0,aG,iG,bG,hG,sG,jG,CAP_G,HB_G,d_out,d_cnt,maxout,d_flag,d_nflag,RETAINED_GSPLIT,bb);
      CK(cudaGetLastError()); CK(cudaStreamSynchronize(work_stream));
      // GPU_BEFORE_CPU_WAIT: preserve completed GPU records before any CPU join.
      if(emit_candidates()>maxout){fprintf(stderr,"probe capacity exceeded before CPU wait; stored records emitted; incomplete\n");return 3;}
    }
    if(overlap_metrics&&ng)measured_gpu_giant_sum+=now()-retained_gpu_begin;
    unsigned long long cpu_hits=0;
    std::vector<u64> cpu_retry;
    if(!cpu_jobs.empty()){
      double wait_begin=overlap_metrics?now():0;
      const auto& results=cpu_pool->wait();double waited_at=now();cpu_wall_sum+=waited_at-cpu_begin;
      if(overlap_metrics){measured_cpu_wait_sum+=waited_at-wait_begin;measured_cpu_ready_sum+=cpu_pool->completion_time()-cpu_begin;measured_cpu_batches++;}
      if(results.size()!=cpu_jobs.size()){emit_candidates();fprintf(stderr,"CPU result count mismatch; incomplete\n");return 3;}
      bool failed=false;
      for(size_t j=0;j<results.size();j++){
        if(!results[j].error.empty()){
          if(campaign_cpu::quiet_retry_allowed(results[j])){
            cpu_retry.push_back((u64)cpu_jobs[j]);
            fprintf(stderr,"# CPU fixed-x %llu failed without output: %s; retrying complete input on GPU\n",(unsigned long long)cpu_jobs[j],results[j].error.c_str());
          }else{
            fprintf(stderr,"CPU fixed-x %llu failed after %llu protocol attempts: %s; incomplete\n",(unsigned long long)cpu_jobs[j],(unsigned long long)results[j].protocol_attempts,results[j].error.c_str());failed=true;
          }
          continue;
        }
        if(results[j].protocol_attempts!=results[j].summary.hits){fprintf(stderr,"CPU witness accounting mismatch; incomplete\n");failed=true;continue;}
        if(results[j].summary.x!=cpu_jobs[j]){fprintf(stderr,"CPU fixed-x identity mismatch; incomplete\n");failed=true;continue;}
        cpu_completed++;cpu_hits+=results[j].summary.hits;cpu_native_sum+=results[j].summary.seconds;
      }
      if(failed){emit_candidates();return 3;}
    }
    // Quiet CPU failures have emitted no P records and therefore need no
    // duplicate accounting. Re-run their entire fixed-x domain on the GPU.
    // The worker pool has joined every CPU task before this branch.
    if(!cpu_retry.empty()){
      if(emit_candidates()>maxout){fprintf(stderr,"probe capacity exceeded before CPU retry; stored records emitted; incomplete\n");return 3;}
      CK(copy_on_stream(d_giant,cpu_retry.data(),cpu_retry.size()*8,cudaMemcpyHostToDevice,work_stream));
      CK(cudaMemsetAsync(d_queue,0,8,work_stream));
      k_heavy<<<SLOT_G,NTH,shmH,work_stream>>>(d_giant,(uint)cpu_retry.size(),d_queue,d_fac,d_nf,x0,aG,iG,bG,hG,sG,jG,CAP_G,HB_G,d_out,d_cnt,maxout,d_flag,d_nflag,GSPLIT,bb);
      CK(cudaGetLastError());CK(cudaStreamSynchronize(work_stream));
    }
    cpu_total_hits+=cpu_hits;
    double a4=now(); tg+=a4-a3;
    unsigned long long c=emit_candidates(),nfl;CK(copy_on_stream(&nfl,d_nflag,8,cudaMemcpyDeviceToHost,work_stream));
    std::vector<u64> fl(std::min<unsigned long long>(nfl,bb));if(!fl.empty())CK(copy_on_stream(fl.data(),d_flag,fl.size()*8,cudaMemcpyDeviceToHost,work_stream));
    for(auto value:fl)printf("F %llu\n",value);if(nfl>bb)printf("F OVERFLOW %llu\n",nfl);output_flush();
    if(c>maxout||nfl>bb){fprintf(stderr,"output overflow: probes=%llu/%llu flags=%llu/%u; stored records emitted; incomplete\n",c,maxout,nfl,bb);return 3;}
    if(!cpu_retry.empty()&&nfl){fprintf(stderr,"GPU retry did not complete every input; flags preserved; incomplete\n");return 3;}
    cpu_gpu_retried+=cpu_retry.size();
    tot+=c+cpu_hits; totheavy+=nh+early_cpu_count; totgiant+=original_ng; totflag+=nfl; nx+=bb;
    output_flush();
    // CPU tasks, quiet GPU retries and output checks are complete before reuse.
    if(lookahead)current_factor.queued=false;
  }
  if(dbg){ unsigned long long v,p,l; CK(cudaMemcpyFromSymbol(&v,g_visited,8)); CK(cudaMemcpyFromSymbol(&p,g_passed,8)); CK(cudaMemcpyFromSymbol(&l,g_legs,8));
    fprintf(stderr,"DBG legs=%llu pairs_visited=%llu pairs_passed=%llu  pass_rate=%.6g\n",l,v,p,v?(double)p/v:0.0); }
  if(lookahead){for(auto& f:factors){campaign_cpu::require(!f.queued,"unconsumed factor lookahead");CK(cudaEventDestroy(f.ready));if(f.begun)CK(cudaEventDestroy(f.begun));}
    CK(cudaStreamDestroy(work_stream));CK(cudaStreamDestroy(factor_stream));}
#if MATH_FACTOR_LABEL
  if(d_factor_labels)CK(cudaFree(d_factor_labels));
#endif
  double dt=now()-t0;
  fprintf(stderr,"# cpu_hybrid submitted=%llu completed=%llu hits=%llu native_sum_seconds=%.9f batch_wall_seconds=%.9f partition_seconds=%.9f\n",cpu_submitted,cpu_completed,cpu_total_hits,cpu_native_sum,cpu_wall_sum,cpu_partition_sum);
  fprintf(stderr,"# cpu_hybrid GPU_retried=%llu\n",cpu_gpu_retried);
  if(overlap_metrics)fprintf(stderr,"# overlap_metrics cpu_batches=%llu cpu_ready_seconds=%.9f post_gpu_wait_seconds=%.9f retained_gpu_seconds=%.9f\n",measured_cpu_batches,measured_cpu_ready_sum,measured_cpu_wait_sum,measured_gpu_giant_sum);
  if(overlap_metrics)fprintf(stderr,"# lookahead_metrics prefetched_batches=%llu factor_service_seconds=%.9f factor_wait_seconds=%.9f\n",measured_prefetched,measured_factor_service,ts);
  if(cpu_submitted!=cpu_completed+cpu_gpu_retried){fprintf(stderr,"CPU/GPU completion mismatch; incomplete\n");return 3;}
  fprintf(stderr,"searched %llu odd x in [%llu,%llu) in %.6fs (%.9g x/s): %llu probe hits, %llu heavy, %llu giant, %llu flagged for CPU [sieve %.6fs light %.6fs heavy %.6fs giant %.6fs] mode=%d\n",
          nx,X0,X1,dt,nx/dt,tot,totheavy,totgiant,totflag,ts,tl,th,tg,mode);
  return 0;
}

int main(int argc,char**argv){try{campaign_cpu::initialize_protocol();return campaign_main(argc,argv);}catch(const std::exception&e){std::fprintf(stderr,"CPU hybrid exception: %s; incomplete\n",e.what());std::fflush(stdout);return 3;}catch(...){std::fprintf(stderr,"CPU hybrid unknown exception; incomplete\n");std::fflush(stdout);return 3;}}
