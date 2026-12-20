// dcscan — complete divisor-complexity near-miss scan for one odd edge x.
//
// Mathematics.  For an odd x and each divisor d of x^2 with d < x the value
//     y_d = (x^2 - d^2) / (2 d)
// satisfies x^2 + y_d^2 = ((x^2+d^2)/(2d))^2, so S_x = { y_d } is the COMPLETE
// set of Pythagorean partners of x.  A perfect cuboid with odd edge x is
// exactly a triple of distinct partners y,z,c in S_x with y^2 + z^2 = c^2:
// the two face diagonals through x and the body diagonal are then automatic.
// This program computes, over the complete partner set, the exact global
// minimum of |y^2 + z^2 - c^2| / c^2 (reported as closeness bits
// -log2 of that ratio) and reports any exact zero as a perfect cuboid.
//
// Completeness.  For each target index k a two-pointer walk over the sorted
// squares visits O(n) pairs but certifies the minimum of |S_i+S_j-S_k| over
// ALL pairs i<j (strictly increasing squares; if the sum is below the target
// every smaller right index is worse, if above every larger left index is
// worse).  The whole scan is therefore an exact global optimum over all
// ~n^3/2 triples at cost O(n^2).
//
// Arithmetic is exact fixed-width unsigned; no floating point participates in
// any comparison that selects a winner.  Floating point is used only to print
// a human-readable bit estimate and to pre-order the emitted top list, which
// is re-ranked exactly downstream.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <cmath>
#include <omp.h>

typedef unsigned __int128 u128;

template<int L> struct W {
  uint64_t v[L];
  W(){ for(int i=0;i<L;i++) v[i]=0; }
  static W from(u128 a){ W r; r.v[0]=(uint64_t)a; if(L>1) r.v[1]=(uint64_t)(a>>64); return r; }
};

// Limb primitives.  The addcarryx/sbb builtins measured faster than
// unsigned __int128 chains on both Tiger Lake and Broadwell for this loop.
template<int L> static inline W<L> add(const W<L>&a,const W<L>&b){
  W<L> r; unsigned char c=0;
  #pragma GCC unroll 8
  for(int i=0;i<L;i++) c=__builtin_ia32_addcarryx_u64(c,a.v[i],b.v[i],(unsigned long long*)&r.v[i]);
  return r;
}
template<int L> static inline W<L> sub(const W<L>&a,const W<L>&b){
  W<L> r; unsigned char c=0;
  #pragma GCC unroll 8
  for(int i=0;i<L;i++) c=__builtin_ia32_sbb_u64(c,a.v[i],b.v[i],(unsigned long long*)&r.v[i]);
  return r;
}
// a<b via the borrow out of a-b (branchless)
template<int L> static inline bool lt(const W<L>&a,const W<L>&b){
  unsigned long long d; unsigned char c=0;
  #pragma GCC unroll 8
  for(int i=0;i<L;i++) c=__builtin_ia32_sbb_u64(c,a.v[i],b.v[i],&d);
  return c!=0;
}
// -1 if a<b, 0 if a==b, +1 if a>b
template<int L> static inline int cmp(const W<L>&a,const W<L>&b){
  #pragma GCC unroll 8
  for(int i=L-1;i>=0;i--){ if(a.v[i]!=b.v[i]) return a.v[i]<b.v[i]?-1:1; }
  return 0;
}
template<int L> static inline bool isz(const W<L>&a){
  uint64_t o=0; for(int i=0;i<L;i++) o|=a.v[i]; return o==0;
}
template<int L> static long double told(const W<L>&a){
  long double r=0; for(int i=L-1;i>=0;i--) r=r*18446744073709551616.0L+(long double)a.v[i];
  return r;
}
template<int L> static std::string dec(const W<L>&a){
  uint64_t t[L]; for(int i=0;i<L;i++) t[i]=a.v[i];
  std::string s; bool nz=true;
  while(nz){ u128 rem=0; nz=false;
    for(int i=L-1;i>=0;i--){ u128 cur=(rem<<64)|t[i]; t[i]=(uint64_t)(cur/10); rem=cur%10; if(t[i]) nz=true; }
    s.push_back('0'+(char)rem);
  }
  if(s.empty()) s="0";
  std::reverse(s.begin(),s.end());
  return s;
}
// full product of two H-limb numbers into a 2H-limb number
template<int H> static W<2*H> mul(const W<H>&a,const W<H>&b){
  W<2*H> r;
  for(int i=0;i<H;i++){
    uint64_t carry=0;
    for(int j=0;j<H;j++){
      u128 t=(u128)a.v[i]*b.v[j]+r.v[i+j]+carry;
      r.v[i+j]=(uint64_t)t; carry=(uint64_t)(t>>64);
    }
    if(i+H<2*H) r.v[i+H]+=carry;
  }
  return r;
}

struct Rec { long double bits; int i,j,k; };

// Truncated-prefix prefilter.
//   S[i] = Hs[i]*2^s + r_i with 0 <= r_i < 2^s, so for N = S[lo]+S[hi] and
//   H = Hs[lo]+Hs[hi]:            H*2^s <= N < (H+2)*2^s.
//   If H <= A := floor((T-bd)/2^s)-2   then N < T-bd      (walk lo++, cannot improve)
//   If H >= B := ceil ((T+bd)/2^s)     then N >= T+bd     (walk hi--, cannot improve)
//   Every other pair is decided by exact fixed-width integer arithmetic.
// The prefilter therefore never changes the result; it only skips pairs that
// exact arithmetic would have rejected.  --exact-walk disables it for control.

struct Best {
  // exact per-target minimum is kept as (delta,target); the emitted top list is
  // pre-ordered by a long double bit estimate and re-ranked exactly downstream.
  std::vector<Rec> top;
  size_t cap;
  Best(size_t c):cap(c){}
  void offer(long double b,int i,int j,int k){
    if(top.size()<cap){ top.push_back({b,i,j,k}); std::push_heap(top.begin(),top.end(),[](const Rec&a,const Rec&c){return a.bits>c.bits;}); return; }
    if(b<=top.front().bits) return;
    std::pop_heap(top.begin(),top.end(),[](const Rec&a,const Rec&c){return a.bits>c.bits;});
    top.back()={b,i,j,k};
    std::push_heap(top.begin(),top.end(),[](const Rec&a,const Rec&c){return a.bits>c.bits;});
  }
};

#include <chrono>
template<int L> static inline u128 shr_u128(const W<L>&a,int sh){
  // floor(a / 2^sh) truncated to 128 bits (callers guarantee it fits)
  int w=sh>>6, b=sh&63; u128 r=0;
  uint64_t l0 = (w   <L)? a.v[w]   : 0;
  uint64_t l1 = (w+1 <L)? a.v[w+1] : 0;
  uint64_t l2 = (w+2 <L)? a.v[w+2] : 0;
  if(b==0) r=((u128)l1<<64)|l0;
  else     r=(((u128)l2<<64|l1)<<(64-b))|((((u128)l1<<64)|l0)>>b);
  return r;
}
template<int L> static inline u128 shr_up_u128(const W<L>&a,int sh){
  u128 q=shr_u128<L>(a,sh);
  // ceil: add one unless a is an exact multiple of 2^sh
  bool exact=true;
  for(int i=0;i<sh>>6 && i<L;i++) if(a.v[i]){ exact=false; break; }
  int b=sh&63; int w=sh>>6;
  if(exact && b && w<L && (a.v[w]&((1ULL<<b)-1))) exact=false;
  return exact? q : q+1;
}
static double wall(){ return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

static std::vector<std::pair<u128,unsigned>> FACT;
static u128 X;

static std::string u128dec(u128 a){ std::string s; if(!a) return "0"; while(a){ s.push_back('0'+(char)(a%10)); a/=10;} std::reverse(s.begin(),s.end()); return s; }

// Generate every divisor d of x^2 with d < x, pruning as soon as the partial
// product reaches x (all remaining factors are >= 1 so the product only grows).
static void gendiv(size_t idx,u128 cur,std::vector<u128>&out){
  if(idx==FACT.size()){ out.push_back(cur); return; }
  u128 p=FACT[idx].first; unsigned e=FACT[idx].second;
  u128 v=cur;
  for(unsigned a=0;a<=2*e;a++){
    if(a){ if(v> (X-1)/p) break; v*=p; }
    if(v>=X) break;
    gendiv(idx+1,v,out);
  }
}

template<int H> static int run(const std::vector<u128>&ds,size_t topcap,const char*tag,int threads,double t0,double t_prep,bool prefilter,int lanes){
  const int L=2*H;
  size_t n=ds.size();
  std::vector<W<L>> S(n);
  std::vector<W<H>> Y(n);
  W<H> WX=W<H>::from(X);
  W<L> X2=mul<H>(WX,WX);
  // ds is sorted DESCENDING, so y = (x^2-d^2)/(2d) comes out ASCENDING.
  #pragma omp parallel for schedule(static)
  for(size_t t=0;t<n;t++){
    u128 d=ds[t];
    // q = x^2/d computed exactly from the factorization-free identity
    // y = (x^2/d - d)/2 using long division of the 2H-limb X2 by d (d < 2^127).
    // Schoolbook base-2^64 division by a 128-bit divisor via 64-bit chunks is
    // avoided: d divides x^2 exactly, so we divide with a simple restoring loop.
    W<L> q;
    if(d>>64==0){
      uint64_t dv=(uint64_t)d, rem=0;
      for(int i=L-1;i>=0;i--){
        u128 cur=((u128)rem<<64)|X2.v[i];
        q.v[i]=(uint64_t)(cur/dv); rem=(uint64_t)(cur%dv);
      }
    } else {
      u128 rem=0;
      for(int i=L-1;i>=0;i--)
        for(int b=63;b>=0;b--){
          rem=(rem<<1)|((X2.v[i]>>b)&1ULL);
          if(rem>=d){ rem-=d; q.v[i]|=(1ULL<<b); }
        }
    }
    // y = (q - d)/2 ; q > d because d < x
    W<L> yy=sub<L>(q,W<L>::from(d));
    // shift right by one
    for(int i=0;i<L-1;i++) yy.v[i]=(yy.v[i]>>1)|(yy.v[i+1]<<63);
    yy.v[L-1]>>=1;
    W<H> y; for(int i=0;i<H;i++) y.v[i]=yy.v[i];
    Y[t]=y; S[t]=mul<H>(y,y);
  }
  // strict increase check
  for(size_t t=1;t<n;t++){
    if(cmp<L>(S[t-1],S[t])>=0){ fprintf(stderr,"INCOMPLETE: partner squares not strictly increasing at %zu\n",t); return 3; }
  }
  // prefilter prefix: keep the top <=126 bits of the largest square
  int topbits=0; { const W<L>&m=S[n-1]; for(int i=L-1;i>=0;i--) if(m.v[i]){ topbits=i*64+64-__builtin_clzll(m.v[i]); break; } }
  int shift = topbits>126 ? topbits-126 : 0;
  std::vector<u128> Hs(prefilter?n:0);
  if(prefilter){
    #pragma omp parallel for schedule(static)
    for(size_t t=0;t<n;t++) Hs[t]=shr_u128<L>(S[t],shift);
  }
  double t_build=wall();
  volatile int found=0;
  std::vector<Best> bests(threads,Best(topcap));
  std::vector<std::string> cuboids;
  // Lockstep walks.  A two-pointer walk is latency-bound: the next load address
  // depends on the current compare.  Walking LANES targets per thread in
  // lockstep gives the core LANES independent load chains to overlap.  Every
  // walk takes exactly n-1 steps (lo and hi meet), so a block never drains
  // unevenly.  Per-walk state is kept in fixed local arrays (structure of
  // arrays) so the compiler can keep addresses simple and avoid aliasing
  // reloads.  The per-walk logic is identical to a single exact walk.
  constexpr int MAXL=64;
  const int LANES = lanes;
  #pragma omp parallel num_threads(threads)
  {
    int tid=omp_get_thread_num();
    Best &B=bests[tid];
    long long lo_[MAXL], hi_[MAXL]; int k_[MAXL], bi_[MAXL], bj_[MAXL];
    unsigned char have_[MAXL], satlo_[MAXL], useA_[MAXL], useB_[MAXL];
    W<L> T_[MAXL], bd_[MAXL], Tlo_[MAXL], Thi_[MAXL]; u128 A_[MAXL], Bnd_[MAXL];
    #pragma omp for schedule(dynamic,1)
    for(long long kb=0;kb<(long long)n;kb+=LANES){
      if(found) continue;
      const int cnt=(int)std::min<long long>(LANES,(long long)n-kb);
      for(int t=0;t<cnt;t++){
        lo_[t]=0; hi_[t]=(long long)n-1; k_[t]=(int)(kb+t); bi_[t]=bj_[t]=0;
        have_[t]=0; satlo_[t]=0; useA_[t]=useB_[t]=0; T_[t]=S[kb+t]; A_[t]=0; Bnd_[t]=0;
      }
#define DC_RETUNE(t) do{ \
        satlo_[t] = cmp<L>(bd_[t],T_[t])>=0; \
        if(!satlo_[t]) Tlo_[t]=sub<L>(T_[t],bd_[t]); \
        Thi_[t]=add<L>(T_[t],bd_[t]); \
        if(prefilter){ \
          useA_[t]=!satlo_[t]; \
          if(useA_[t]){ u128 t_=shr_u128<L>(Tlo_[t],shift); if(t_>=2) A_[t]=t_-2; else useA_[t]=0; } \
          useB_[t]=1; Bnd_[t]=shr_up_u128<L>(Thi_[t],shift); \
        } }while(0)
#define DC_ZERO(t,lo,hi) do{ _Pragma("omp critical") \
        { found=1; cuboids.push_back(std::string("{\"exact_zero\":true,\"i\":")+std::to_string(lo)+",\"j\":"+std::to_string(hi)+",\"k\":"+std::to_string(k_[t])+"}"); } }while(0)
      for(long long step=0;step+1<(long long)n;step++){
        for(int t=0;t<cnt;t++){
          const long long lo=lo_[t], hi=hi_[t];
          if(__builtin_expect(have_[t],1)){
            if(prefilter){
              const u128 HP=Hs[lo]+Hs[hi];
              const int dn=(int)(useA_[t] & (HP<=A_[t]));
              const int up=(int)(useB_[t] & (HP>=Bnd_[t]));
              if(__builtin_expect(dn|up,1)){ lo_[t]=lo+dn; hi_[t]=hi-up; continue; }
            }
            const W<L> N=add<L>(S[lo],S[hi]);
            {
              const int dn=(int)((!satlo_[t]) & (!lt<L>(Tlo_[t],N)));
              const int up=(int)(!lt<L>(N,Thi_[t]));
              if(__builtin_expect(dn|up,1)){ lo_[t]=lo+dn; hi_[t]=hi-up; continue; }
            }
            const int c=cmp<L>(N,T_[t]);
            if(lo!=k_[t] && hi!=k_[t]){
              if(c==0){ DC_ZERO(t,lo,hi); }
              else {
                const W<L> d=(c<0)?sub<L>(T_[t],N):sub<L>(N,T_[t]);
                if(cmp<L>(d,bd_[t])<0){ bd_[t]=d; bi_[t]=(int)lo; bj_[t]=(int)hi; DC_RETUNE(t); }
              }
            }
            lo_[t]=lo+(c<0); hi_[t]=hi-(c>=0);
          } else {
            const W<L> N=add<L>(S[lo],S[hi]);
            const int c=cmp<L>(N,T_[t]);
            if(lo!=k_[t] && hi!=k_[t]){
              if(c==0){ DC_ZERO(t,lo,hi); }
              else { bd_[t]=(c<0)?sub<L>(T_[t],N):sub<L>(N,T_[t]); have_[t]=1; bi_[t]=(int)lo; bj_[t]=(int)hi; DC_RETUNE(t); }
            }
            lo_[t]=lo+(c<0); hi_[t]=hi-(c>=0);
          }
        }
      }
#undef DC_RETUNE
#undef DC_ZERO
      for(int t=0;t<cnt;t++){
        if(have_[t]){
          long double b=logl(told<L>(T_[t]))/logl(2.0L)-logl(told<L>(bd_[t]))/logl(2.0L);
          B.offer(b,bi_[t],bj_[t],k_[t]);
        }
      }
    }
  }
  double t_scan=wall();
  std::vector<Rec> all;
  for(auto&B:bests) for(auto&r:B.top) all.push_back(r);
  std::sort(all.begin(),all.end(),[](const Rec&a,const Rec&b){return a.bits>b.bits;});
  if(all.size()>topcap) all.resize(topcap);
  printf("{\"tag\":\"%s\",\"x\":\"%s\",\"partners\":%zu,\"limbs_y\":%d,\"threads\":%d,",
         tag,u128dec(X).c_str(),n,H,threads);
  printf("\"prep_seconds\":%.6f,\"build_seconds\":%.6f,\"scan_seconds\":%.6f,\"total_seconds\":%.6f,",
         t_prep-t0,t_build-t_prep,t_scan-t_build,t_scan-t0);
  printf("\"lanes\":%d,\"prefilter\":%s,\"prefix_shift\":%d,\"steps_estimate\":%.0f,\"cuboids\":[",lanes,prefilter?"true":"false",shift,(double)n*(double)n);
  for(size_t i=0;i<cuboids.size();i++) printf("%s%s",i?",":"",cuboids[i].c_str());
  printf("],\"top\":[");
  for(size_t t=0;t<all.size();t++){
    const Rec&r=all[t];
    W<L> N=add<L>(S[r.i],S[r.j]);
    W<L> T=S[r.k];
    int c=cmp<L>(N,T);
    W<L> d=(c<0)?sub<L>(T,N):sub<L>(N,T);
    printf("%s{\"bits\":%.10f,\"y\":\"%s\",\"z\":\"%s\",\"c\":\"%s\",\"delta\":\"%s\",\"sign\":%d,\"d_y\":\"%s\",\"d_z\":\"%s\",\"d_c\":\"%s\"}",
      t?",":"",(double)r.bits,
      dec<H>(Y[r.i]).c_str(),dec<H>(Y[r.j]).c_str(),dec<H>(Y[r.k]).c_str(),
      dec<L>(d).c_str(),c<0?-1:1,
      u128dec(ds[r.i]).c_str(),u128dec(ds[r.j]).c_str(),u128dec(ds[r.k]).c_str());
  }
  printf("]}\n");
  fflush(stdout);
  return 0;
}

int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: dcscan p^e,p^e,... [--threads T] [--top K] [--tag NAME]\n"); return 2; }
  int threads=omp_get_max_threads(); size_t topcap=32; const char*tag="run"; int prefilter_mode=-1; int lanes=8; // -1 auto, 0 off, 1 on
  for(int i=2;i<argc;i++){
    std::string f=argv[i];
    if(f=="--threads"&&i+1<argc) threads=atoi(argv[++i]);
    else if(f=="--top"&&i+1<argc) topcap=(size_t)atoi(argv[++i]);
    else if(f=="--tag"&&i+1<argc) tag=argv[++i];
    else if(f=="--exact-walk") prefilter_mode=0;
    else if(f=="--prefilter") prefilter_mode=1;
    else if(f=="--lanes"&&i+1<argc){ lanes=atoi(argv[++i]); if(lanes<1||lanes>64){ fprintf(stderr,"INCOMPLETE: lanes 1..64\n"); return 2; } }
    else { fprintf(stderr,"INCOMPLETE: unknown argument %s\n",f.c_str()); return 2; }
  }
  // parse factorization
  {
    std::string s=argv[1]; size_t pos=0;
    while(pos<s.size()){
      size_t comma=s.find(',',pos); if(comma==std::string::npos) comma=s.size();
      std::string tok=s.substr(pos,comma-pos);
      size_t caret=tok.find('^');
      u128 p=0; unsigned e=1;
      std::string ps = caret==std::string::npos? tok : tok.substr(0,caret);
      if(caret!=std::string::npos) e=(unsigned)atoi(tok.c_str()+caret+1);
      for(char ch:ps){ if(ch<'0'||ch>'9'){ fprintf(stderr,"INCOMPLETE: bad prime token\n"); return 2;} p=p*10+(ch-'0'); }
      if(p<3||!(p&1)||e<1){ fprintf(stderr,"INCOMPLETE: primes must be odd and >1\n"); return 2; }
      FACT.push_back({p,e});
      pos=comma+1;
    }
  }
  // Cap EVERY parallel region (build, prefix, scan) at the requested count; a
  // stray default-width pool would spin-wait and steal cores from other lanes.
  omp_set_dynamic(0); omp_set_num_threads(threads);
  std::sort(FACT.begin(),FACT.end(),[](auto&a,auto&b){return a.first>b.first;});
  X=1; for(auto&pe:FACT){ for(unsigned j=0;j<pe.second;j++){ X*=pe.first; } }
  for(size_t i=1;i<FACT.size();i++) if(FACT[i].first==FACT[i-1].first){ fprintf(stderr,"INCOMPLETE: repeated prime\n"); return 2; }
  double t0=wall();
  std::vector<u128> ds; 
  {
    size_t tau=1; for(auto&pe:FACT) tau*=2*pe.second+1;
    ds.reserve(tau/2+2);
  }
  gendiv(0,(u128)1,ds);
  std::sort(ds.begin(),ds.end(),std::greater<u128>());
  {
    size_t tau=1; for(auto&pe:FACT) tau*=2*pe.second+1;
    if(ds.size()!=(tau-1)/2){ fprintf(stderr,"INCOMPLETE: partner census %zu != %zu\n",ds.size(),(tau-1)/2); return 3; }
  }
  double t_prep=wall();
  // Auto: the prefilter halves streamed bytes but costs ~40% when the table is cache-resident.
  bool prefilter = prefilter_mode<0 ? (ds.size()>=400000) : (prefilter_mode==1);
  // choose limb width for y:  y < x^2/2
  int xb=0; { u128 t=X; while(t){ xb++; t>>=1; } }
  int ybits=2*xb;               // generous bound on bits(y)
  int H = (ybits+63)/64; if(H<2) H=2;

  if(H<=2) return run<2>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes);
  if(H<=3) return run<3>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes);
  if(H<=4) return run<4>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes);
  fprintf(stderr,"INCOMPLETE: x too large for compiled limb widths\n");
  return 3;
}
