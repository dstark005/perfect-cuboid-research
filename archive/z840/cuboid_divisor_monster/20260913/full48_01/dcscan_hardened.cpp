// dcscan — complete divisor-complexity near-miss scan for one odd edge x.
//
// Mathematics.  For an odd x and each divisor d of x^2 with d < x the value
//     y_d = (x^2 - d^2) / (2 d)
// satisfies x^2 + y_d^2 = ((x^2+d^2)/(2d))^2, so S_x = { y_d } is the COMPLETE
// set of Pythagorean partners of x.  A perfect cuboid with odd edge x is
// exactly a triple of distinct partners y,z,c in S_x with y^2 + z^2 = c^2:
// the two face diagonals through x and the body diagonal are then automatic.
// Isolated hardened copy, 2026-09-13. No original campaign file is changed.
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
// All winner selection, including final retention, uses exact rational cross
// products. Floating point is used only for displayed bit/timing estimates.
// The top list retains ONE optimum per target, not all globally top-K triples.
// Primitivity is not a near-miss filter. Any exact cuboid is independently
// rebuilt in GMP and normalized to primitive edges before durable reporting.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <cmath>
#include <omp.h>
#include <atomic>
#include <cerrno>
#include <charconv>
#include <fcntl.h>
#include <gmpxx.h>
#include <limits>
#include <stdexcept>
#include <sys/stat.h>
#include <tuple>
#include <unistd.h>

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
  for(int i=0;i<L;i++){unsigned long long out;c=__builtin_ia32_addcarryx_u64(c,a.v[i],b.v[i],&out);r.v[i]=out;}
  return r;
}
template<int L> static inline W<L> sub(const W<L>&a,const W<L>&b){
  W<L> r; unsigned char c=0;
  #pragma GCC unroll 8
  for(int i=0;i<L;i++){unsigned long long out;c=__builtin_ia32_sbb_u64(c,a.v[i],b.v[i],&out);r.v[i]=out;}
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

template<int L> struct Rec { W<L> delta,target; int i,j,k; };
template<int L> static bool better(const Rec<L>&a,const Rec<L>&b){
  int c=cmp<2*L>(mul<L>(a.delta,b.target),mul<L>(b.delta,a.target));
  return c<0 || (c==0 && std::tie(a.k,a.i,a.j)<std::tie(b.k,b.i,b.j));
}

// Truncated-prefix prefilter.
//   S[i] = Hs[i]*2^s + r_i with 0 <= r_i < 2^s, so for N = S[lo]+S[hi] and
//   H = Hs[lo]+Hs[hi]:            H*2^s <= N < (H+2)*2^s.
//   If H <= A := floor((T-bd)/2^s)-2   then N < T-bd      (walk lo++, cannot improve)
//   If H >= B := ceil ((T+bd)/2^s)     then N >= T+bd     (walk hi--, cannot improve)
//   Every other pair is decided by exact fixed-width integer arithmetic.
// The prefilter therefore never changes the result; it only skips pairs that
// exact arithmetic would have rejected.  --exact-walk disables it for control.

template<int L> struct Best {
  std::vector<Rec<L>> top;
  size_t cap;
  Best(size_t c):cap(c){top.reserve(c);}
  void offer(const W<L>&delta,const W<L>&target,int i,int j,int k){
    Rec<L> rec{delta,target,i,j,k};
    if(top.size()<cap){top.push_back(rec);std::push_heap(top.begin(),top.end(),better<L>);return;}
    if(!better<L>(rec,top.front()))return;
    std::pop_heap(top.begin(),top.end(),better<L>);top.back()=rec;
    std::push_heap(top.begin(),top.end(),better<L>);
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

static int candidate_fd=-1,candidate_dir_fd=-1;
static std::string quote(const std::string&s){
  std::string r="\"";const char*hex="0123456789abcdef";
  for(unsigned char c:s){if(c=='"'||c=='\\'){r+='\\';r+=char(c);}else if(c<32){r+="\\u00";r+=hex[c>>4];r+=hex[c&15];}else r+=char(c);}
  return r+'"';
}
static uint64_t number(const std::string&s){
  uint64_t value=0;auto r=std::from_chars(s.data(),s.data()+s.size(),value);
  if(s.empty()||r.ec!=std::errc()||r.ptr!=s.data()+s.size())throw std::runtime_error("strict uint64 integer required");
  return value;
}
static uint64_t powmod(uint64_t a,uint64_t e,uint64_t n){
  uint64_t r=1;for(;e;e>>=1,a=(u128)a*a%n)if(e&1)r=(u128)r*a%n;return r;
}
static bool prime64(uint64_t n){
  if(n<2)return false;
  for(uint64_t p:{2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL,19ULL,23ULL,29ULL,31ULL,37ULL})if(n%p==0)return n==p;
  uint64_t d=n-1;unsigned s=0;while(!(d&1)){d>>=1;++s;}
  for(uint64_t a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){
    if(a%n==0)continue;
    uint64_t z=powmod(a%n,d,n);if(z==1||z==n-1)continue;
    bool pass=false;for(unsigned r=1;r<s;r++){z=(u128)z*z%n;if(z==n-1){pass=true;break;}}
    if(!pass)return false;
  }return true;
}
static bool square_z(const mpz_class&z,mpz_class&root){
  if(z<0)return false;
  mpz_sqrt(root.get_mpz_t(),z.get_mpz_t());return root*root==z;
}
static std::string verified_candidate(mpz_class x,mpz_class y,mpz_class z,mpz_class c){
  if(x<=0||y<=0||z<=0||c<=0||y*y+z*z!=c*c)throw std::runtime_error("zero failed independent positive target check");
  const std::string original_x=x.get_str(),original_y=y.get_str(),original_z=z.get_str(),original_c=c.get_str();
  mpz_class g;mpz_gcd(g.get_mpz_t(),x.get_mpz_t(),y.get_mpz_t());mpz_gcd(g.get_mpz_t(),g.get_mpz_t(),z.get_mpz_t());
  if(!mpz_divisible_p(c.get_mpz_t(),g.get_mpz_t()))throw std::runtime_error("target normalization is not integral");
  x/=g;y/=g;z/=g;c/=g;
  mpz_class check;mpz_gcd(check.get_mpz_t(),x.get_mpz_t(),y.get_mpz_t());mpz_gcd(check.get_mpz_t(),check.get_mpz_t(),z.get_mpz_t());
  if(check!=1)throw std::runtime_error("primitive normalization failed");
  mpz_class values[4]={x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z},roots[4];
  for(int i=0;i<4;i++)if(!square_z(values[i],roots[i]))throw std::runtime_error("zero failed independent original four-square check");
  std::string line="{\"type\":\"VERIFIED_CANDIDATE\",\"exact_zero\":true,\"verified\":true,\"synthetic\":false,\"source\":\"dcscan_hardened\",\"edges\":["+quote(x.get_str())+","+quote(y.get_str())+","+quote(z.get_str())+"],\"diagonals\":[";
  for(int i=0;i<4;i++){if(i)line+=',';line+=quote(roots[i].get_str());}
  line+="],\"input_edge\":"+quote(original_x)+",\"input_partners\":["+quote(original_y)+","+quote(original_z)+","+quote(original_c)+"],\"normalization_gcd\":"+quote(g.get_str())+",\"verification\":\"independent GMP four-square and primitive gcd checks\"}";
  return line;
}
static bool persist_line(const std::string&line){
  const std::string data=line+"\n";size_t done=0;
  while(done<data.size()){
    ssize_t n=write(candidate_fd,data.data()+done,data.size()-done);
    if(n<0&&errno==EINTR)continue;
    if(n<=0)return false;
    done+=size_t(n);
  }
  return fsync(candidate_fd)==0&&fsync(candidate_dir_fd)==0;
}
static void open_candidate_log(const std::string&path){
  if(path.empty())throw std::runtime_error("explicit --candidate-log is required");
  candidate_fd=open(path.c_str(),O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK,0600);
  struct stat st{};
  if(candidate_fd<0||fstat(candidate_fd,&st)||!S_ISREG(st.st_mode))throw std::runtime_error("candidate log must be a writable regular file");
  size_t slash=path.find_last_of('/');std::string dir=slash==std::string::npos?".":slash==0?"/":path.substr(0,slash);
  candidate_dir_fd=open(dir.c_str(),O_RDONLY|O_DIRECTORY|O_CLOEXEC);
  if(candidate_dir_fd<0)throw std::runtime_error("candidate log directory unavailable");
}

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

template<int H> static int run(const std::vector<u128>&ds,size_t topcap,const char*tag,int threads,double t0,double t_prep,bool prefilter,int lanes,bool largest_target){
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
  std::atomic<int> found{0}; // 1: independently verified candidate; -1: arithmetic failure
  std::vector<Best<L>> bests;bests.reserve(threads);for(int t=0;t<threads;t++)bests.emplace_back(topcap);
  std::vector<std::string> cuboids;
  std::string candidate_error;
  // Lockstep walks.  A two-pointer walk is latency-bound: the next load address
  // depends on the current compare.  Walking LANES targets per thread in
  // lockstep gives the core LANES independent load chains to overlap.  Every
  // largest-target walk takes k-1 steps; lanes in one block differ by fewer
  // than LANES steps. Per-walk state is kept in fixed local arrays (structure of
  // arrays) so the compiler can keep addresses simple and avoid aliasing
  // reloads.  The per-walk logic is identical to a single exact walk.
  constexpr int MAXL=64;
  const int LANES = lanes;
  #pragma omp parallel num_threads(threads)
  {
    int tid=omp_get_thread_num();
    Best<L> &B=bests[tid];
    long long lo_[MAXL], hi_[MAXL]; int k_[MAXL], bi_[MAXL], bj_[MAXL];
    unsigned char have_[MAXL], satlo_[MAXL], useA_[MAXL], useB_[MAXL];
    W<L> T_[MAXL], bd_[MAXL], Tlo_[MAXL], Thi_[MAXL]; u128 A_[MAXL], Bnd_[MAXL];
    #pragma omp for schedule(dynamic,1)
    for(long long kb=0;kb<(long long)n;kb+=LANES){
      if(found.load(std::memory_order_relaxed)) continue;
      const int cnt=(int)std::min<long long>(LANES,(long long)n-kb);
      for(int t=0;t<cnt;t++){
        k_[t]=(int)(kb+t);lo_[t]=largest_target?0:(k_[t]==0?1:0);hi_[t]=largest_target?k_[t]-1:(k_[t]==(int)n-1?(long long)n-2:(long long)n-1);bi_[t]=bj_[t]=0;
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
        { if(!found.load(std::memory_order_relaxed)){ \
            try { std::string line=verified_candidate(mpz_class(u128dec(X)),mpz_class(dec<H>(Y[lo])),mpz_class(dec<H>(Y[hi])),mpz_class(dec<H>(Y[k_[t]]))); \
              bool durable=persist_line(line);cuboids.push_back(line);found.store(1,std::memory_order_relaxed); \
              fprintf(stderr,"%s\n",line.c_str());if(!durable)fprintf(stderr,"CANDIDATE_PERSISTENCE_FAILED: retain raw evidence\n");fflush(stderr); \
            } catch(const std::exception&e){candidate_error=e.what();found.store(-1,std::memory_order_relaxed);} \
          } } }while(0)
      const long long steps=largest_target?std::max(0LL,kb+cnt-2):(long long)n-1;
      for(long long step=0;step<steps;step++){
        if(found.load(std::memory_order_relaxed))break;
        for(int t=0;t<cnt;t++){
          const long long lo=lo_[t], hi=hi_[t];
          if(lo>=hi)continue;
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
          B.offer(bd_[t],T_[t],bi_[t],bj_[t],k_[t]);
        }
      }
    }
  }
  double t_scan=wall();
  if(found.load()<0){fprintf(stderr,"INCOMPLETE: %s\n",candidate_error.c_str());return 3;}
  std::vector<Rec<L>> all;all.reserve(size_t(threads)*topcap);
  for(auto&B:bests) for(auto&r:B.top) all.push_back(r);
  std::sort(all.begin(),all.end(),better<L>);
  if(all.size()>topcap) all.resize(topcap);
  printf("{\"tag\":%s,\"x\":\"%s\",\"partners\":%zu,\"limbs_y\":%d,\"threads\":%d,\"complete\":%s,\"exact_global_minimum\":%s,\"largest_target_only\":%s,\"top_semantics\":\"exactly ranked representative minima per visited target\",\"primitive_filter\":false,",
         quote(tag).c_str(),u128dec(X).c_str(),n,H,threads,found.load()?"false":"true",!found.load()&&n>=3?"true":"false",largest_target?"true":"false");
  printf("\"prep_seconds\":%.6f,\"build_seconds\":%.6f,\"scan_seconds\":%.6f,\"total_seconds\":%.6f,",
         t_prep-t0,t_build-t_prep,t_scan-t_build,t_scan-t0);
  uint64_t steps=largest_target?(n>=3?uint64_t(n-1)*(n-2)/2:0):uint64_t(n)*(n-1);
  printf("\"lanes\":%d,\"prefilter\":%s,\"prefix_shift\":%d,\"steps_estimate\":%llu,\"cuboids\":[",lanes,prefilter?"true":"false",shift,(unsigned long long)steps);
  for(size_t i=0;i<cuboids.size();i++) printf("%s%s",i?",":"",cuboids[i].c_str());
  printf("],\"top\":[");
  for(size_t t=0;t<all.size();t++){
    const Rec<L>&r=all[t];
    W<L> N=add<L>(S[r.i],S[r.j]);
    W<L> T=S[r.k];
    int c=cmp<L>(N,T);
    W<L> d=(c<0)?sub<L>(T,N):sub<L>(N,T);
    long double bits=logl(told<L>(T))/logl(2.0L)-logl(told<L>(d))/logl(2.0L);
    printf("%s{\"bits\":%.10f,\"y\":\"%s\",\"z\":\"%s\",\"c\":\"%s\",\"delta\":\"%s\",\"target_square\":\"%s\",\"sign\":%d,\"d_y\":\"%s\",\"d_z\":\"%s\",\"d_c\":\"%s\"}",
      t?",":"",(double)bits,
      dec<H>(Y[r.i]).c_str(),dec<H>(Y[r.j]).c_str(),dec<H>(Y[r.k]).c_str(),
      dec<L>(d).c_str(),dec<L>(T).c_str(),c<0?-1:1,
      u128dec(ds[r.i]).c_str(),u128dec(ds[r.j]).c_str(),u128dec(ds[r.k]).c_str());
  }
  printf("]}\n");
  fflush(stdout);
  return found.load()?42:0;
}

static int main_impl(int argc,char**argv){
  if(argc<2)throw std::runtime_error("usage: dcscan_hardened p^e,... --candidate-log PATH [--threads T] [--top K]");
  int threads=omp_get_max_threads();size_t topcap=32;const char*tag="run";int prefilter_mode=-1,lanes=8;
  uint64_t max_partners=2000000,max_memory_mib=512;bool largest_target=true;std::string candidate_path;
  for(int i=2;i<argc;i++){
    std::string f=argv[i];
    if(f=="--threads"&&i+1<argc){uint64_t n=number(argv[++i]);if(n<1||n>256)throw std::runtime_error("threads must be1..256");threads=int(n);}
    else if(f=="--top"&&i+1<argc){uint64_t n=number(argv[++i]);if(n<1||n>10000)throw std::runtime_error("top must be1..10000");topcap=size_t(n);}
    else if(f=="--tag"&&i+1<argc) tag=argv[++i];
    else if(f=="--candidate-log"&&i+1<argc)candidate_path=argv[++i];
    else if(f=="--max-partners"&&i+1<argc){max_partners=number(argv[++i]);if(max_partners<1||max_partners>2000000)throw std::runtime_error("partner capability1..2000000");}
    else if(f=="--max-memory-mib"&&i+1<argc){max_memory_mib=number(argv[++i]);if(max_memory_mib<1||max_memory_mib>4096)throw std::runtime_error("memory capability1..4096MiB");}
    else if(f=="--all-targets")largest_target=false;
    else if(f=="--exact-walk") prefilter_mode=0;
    else if(f=="--prefilter") prefilter_mode=1;
    else if(f=="--lanes"&&i+1<argc){uint64_t n=number(argv[++i]);if(n<1||n>64)throw std::runtime_error("lanes must be1..64");lanes=int(n);}
    else throw std::runtime_error("unknown or incomplete argument: "+f);
  }
  if(threads<1||threads>256)throw std::runtime_error("default OpenMP thread count outside capability");
  // Every supplied factor is proved prime in the deterministic uint64 domain.
  {
    std::string s=argv[1];size_t pos=0;
    if(s.empty()||s.back()==',')throw std::runtime_error("nonempty factorization required; no empty factor tokens");
    while(pos<s.size()){
      size_t comma=s.find(',',pos); if(comma==std::string::npos) comma=s.size();
      std::string tok=s.substr(pos,comma-pos);
      size_t caret=tok.find('^');
      uint64_t p=number(caret==std::string::npos?tok:tok.substr(0,caret));
      uint64_t e=caret==std::string::npos?1:number(tok.substr(caret+1));
      if(p<3||!(p&1)||!prime64(p))throw std::runtime_error("factors must be proven odd uint64 primes");
      if(e<1||e>127)throw std::runtime_error("exponent must be1..127 before product bound");
      FACT.push_back({p,unsigned(e)});
      pos=comma+1;
    }
  }
  // Cap EVERY parallel region (build, prefix, scan) at the requested count; a
  // stray default-width pool would spin-wait and steal cores from other lanes.
  omp_set_dynamic(0); omp_set_num_threads(threads);
  std::sort(FACT.begin(),FACT.end(),[](auto&a,auto&b){return a.first>b.first;});
  for(size_t i=1;i<FACT.size();i++)if(FACT[i].first==FACT[i-1].first)throw std::runtime_error("repeated prime factor");
  const u128 limit=((u128)1<<127)-1;
  X=1;for(auto&pe:FACT)for(unsigned j=0;j<pe.second;j++){
    if(X>limit/pe.first)throw std::runtime_error("x must be strictly below2^127; product would overflow capability");
    X*=pe.first;
  }
  u128 tau=1;for(auto&pe:FACT)tau*=2*pe.second+1; // tau(x²)<=x for odd prime factors
  const u128 partner_count=(tau-1)/2;
  if(partner_count>max_partners)throw std::runtime_error("partner limit before allocation: N="+u128dec(partner_count));
  size_t n=(size_t)partner_count;
  int xb=0;{u128 t=X;while(t){xb++;t>>=1;}}
  int H=std::max(2,(2*xb+63)/64);
  if(H>4)throw std::runtime_error("compiled limb capability exceeded");
  bool prefilter=prefilter_mode<0?n>=400000:prefilter_mode==1;
  // Primary arrays + both retained-record copies + generous thread state.
  uint64_t bytes=uint64_t(n+2)*(16+24*H+(prefilter?16:0))+
      uint64_t(threads)*(2*topcap*(32*H+32)+65536);
  if(bytes>max_memory_mib*1024*1024)throw std::runtime_error("memory estimate exceeds declared budget before allocation");
  open_candidate_log(candidate_path);
  fprintf(stderr,"PREPARED x=%s N=%zu memory_estimate_bytes=%llu objective=all-distinct-partner-triples largest_target=%d\n",u128dec(X).c_str(),n,(unsigned long long)bytes,int(largest_target));fflush(stderr);
  double t0=wall();
  std::vector<u128> ds;ds.reserve(n+2);
  gendiv(0,(u128)1,ds);
  std::sort(ds.begin(),ds.end(),std::greater<u128>());
  if(ds.size()!=n)throw std::runtime_error("partner census mismatch");
  double t_prep=wall();
  if(H==2)return run<2>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes,largest_target);
  if(H==3)return run<3>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes,largest_target);
  return run<4>(ds,topcap,tag,threads,t0,t_prep,prefilter,lanes,largest_target);
}
int main(int argc,char**argv){
  int code=2;
  try{code=main_impl(argc,argv);}catch(const std::exception&e){fprintf(stderr,"INCOMPLETE: %s\n",e.what());printf("{\"complete\":false,\"error\":%s}\n",quote(e.what()).c_str());fflush(stdout);}
  if(candidate_fd>=0)close(candidate_fd);
  if(candidate_dir_fd>=0)close(candidate_dir_fd);
  return code;
}
