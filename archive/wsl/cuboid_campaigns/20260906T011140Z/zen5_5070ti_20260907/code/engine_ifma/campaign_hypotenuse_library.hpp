// Generated from pinned audited prototypes. Current x<2^47 only.
#pragma once
#include <algorithm>
#include <array>
#include <cerrno>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <numeric>
#include <string>
#include <unistd.h>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <mutex>
#if !defined(__CUDA_ARCH__)
#include <immintrin.h>
#endif
#include <csignal>
#include <sys/stat.h>
#include <stdexcept>
#include "campaign_hypotenuse_uint256.hpp"
namespace campaign_cpu {
static std::mutex candidate_mutex;
static std::mutex protocol_mutex;
static thread_local uint64_t protocol_attempts=0;
struct Summary {uint64_t x=0,legs=0,eligible=0,representations=0,hits=0,joint_hits=0,wide_reconstructions=0;double seconds=0;};
// Derived helper snapshot from speedup_support_hypotenuse.cpp; only exact primality memoization and optional profiling added.
// Native exact fixed-odd-edge experiment. No interval/GPU throughput claim.
// g++ -O3 -std=c++17 speedup_support_hypotenuse.cpp -o /tmp/hypotenuse
using U=uint64_t;using W=__uint128_t;using I=__int128_t;
using Factors=std::vector<std::pair<U,unsigned>>;
struct Gaussian {I r,i;};
struct Hyp {W c;U d,L,H;};
struct Candidate {std::array<W,3> edges;std::array<W,4> diagonals;};
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static void require(bool ok,const char*why){if(!ok){throw std::runtime_error(why);}}
static U mix(U z){z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
struct Hash128 {size_t operator()(W z)const{return mix((U)z)^mix((U)(z>>64));}};
static U modmul(U a,U b,U n){
 // All private callers provide n>0 and reduced a,b<n. Thus high(a*b)<n,
 // exactly the x86 DIVQ precondition; its quotient fits one unsigned64 word.
 W product=(W)a*b;U quotient,remainder;
 __asm__("divq %[divisor]" : "=&a"(quotient),"=&d"(remainder)
         : "0"((U)product),"1"((U)(product>>64)),[divisor]"r"(n) : "cc");
 return remainder;
}
struct HardwareMontgomery {
 U n,negative_inverse,one;
 explicit HardwareMontgomery(U modulus):n(modulus){
  U inverse=1;for(unsigned k=0;k<6;k++)inverse*=2-n*inverse;
  negative_inverse=0-inverse;one=(U)(((W)1<<64)%n);
 }
 U reduce(W t)const{
  // n<2^63 and t<n^2 (or t<n on decode), so this128-bit sum cannot overflow.
  U m=(U)t*negative_inverse;U high=(U)((t+(W)m*n)>>64);
  return high>=n?high-n:high;
 }
 U mul(U a,U b)const{return reduce((W)a*b);}
 U encode(U a)const{return (U)((W)(a%n)*one%n);}
};
static U modpow(U a,U e,U n){
 // Keep the generic behavior for n=1, even n and the upper unsigned64 half.
 if(n<=1||!(n&1)||n>=(1ULL<<63)){
  U r=1;for(;e;e>>=1,a=modmul(a,a,n))if(e&1)r=modmul(r,a,n);return r;
 }
 HardwareMontgomery context(n);U r=context.one,b=context.encode(a);
 for(;e;e>>=1,b=context.mul(b,b))if(e&1)r=context.mul(r,b);
 return context.reduce(r);
}

#if !defined(__CUDA_ARCH__)
// Host-only AVX512IFMA code. Generic binaries must dispatch before entering it.
// Every lane uses the SAME odd modulus; seven lanes retain the exact original
// deterministic bases. Lane7 is the neutral base1 and never affects acceptance.
static bool cpu_ifma_available(){
#if defined(CPU_IFMA_DISABLE)
 return false;
#else
 return __builtin_cpu_supports("avx512f")&&__builtin_cpu_supports("avx512ifma");
#endif
}
__attribute__((target("avx512f,avx512ifma")))
static inline __m512i prime_ifma_mul(__m512i a,__m512i b,__m512i n,__m512i np){
 const __m512i zero=_mm512_setzero_si512(),mask=_mm512_set1_epi64((1ULL<<52)-1);
 __m512i lo=_mm512_madd52lo_epu64(zero,a,b),hi=_mm512_madd52hi_epu64(zero,a,b);
 __m512i m=_mm512_and_si512(_mm512_madd52lo_epu64(zero,lo,np),mask);
 __m512i sumlo=_mm512_madd52lo_epu64(lo,m,n),sumhi=_mm512_madd52hi_epu64(hi,m,n);
 __m512i u=_mm512_add_epi64(sumhi,_mm512_srli_epi64(sumlo,52));
 return _mm512_mask_sub_epi64(u,_mm512_cmp_epu64_mask(u,n,_MM_CMPINT_NLT),u,n);
}
__attribute__((target("avx512f,avx512ifma")))
static bool prime_ifma_seven(U n,U exponent,unsigned squarings){
 // Caller has performed the original small-prime checks and2-adic split.
 // n<2^50 gives t+mn<2^103 and reduced output<2n<2^51.
 constexpr U radix=1ULL<<52,mask=radix-1;
 U inverse=1;for(unsigned i=0;i<6;i++)inverse*=2-n*inverse;
 U negative=(0-inverse)&mask,one=radix%n,r2=(W)one*one%n;
 const std::array<U,8> original{{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL,1ULL}};
 std::array<U,8> bases;
 for(unsigned i=0;i<8;i++){U b=original[i]<n?original[i]:original[i]%n;bases[i]=b?b:1;}
 __m512i nn=_mm512_set1_epi64(n),np=_mm512_set1_epi64(negative),ones=_mm512_set1_epi64(one),minus=_mm512_set1_epi64(n-one);
 __m512i a=prime_ifma_mul(_mm512_loadu_si512(bases.data()),_mm512_set1_epi64(r2),nn,np),value=ones;
 for(U e=exponent;e;e>>=1,a=prime_ifma_mul(a,a,nn,np))if(e&1)value=prime_ifma_mul(value,a,nn,np);
 unsigned passed=(unsigned)(_mm512_cmpeq_epu64_mask(value,ones)|_mm512_cmpeq_epu64_mask(value,minus));
 for(unsigned j=1;j<squarings&&(passed&127u)!=127u;j++){
  value=prime_ifma_mul(value,value,nn,np);passed|=(unsigned)_mm512_cmpeq_epu64_mask(value,minus);
 }
 return (passed&127u)==127u;
}
#endif

static bool radical_raw_prime(U n){
 if(n<2)return false;
 for(U p:{2,3,5,7,11,13,17,19,23,29,31,37})if(n%p==0)return n==p;
 U d=n-1;unsigned s=0;while(!(d&1)){d>>=1;s++;}
 // Deterministic Miller-Rabin for unsigned 64-bit integers; this experiment uses <2^47.
#if !defined(__CUDA_ARCH__)
 if(n<(1ULL<<50)&&cpu_ifma_available())return prime_ifma_seven(n,d,s);
#endif
 for(U a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){
  if(a%n==0)continue;U t=modpow(a%n,d,n);if(t==1||t==n-1)continue;
  bool composite=true;for(unsigned j=1;j<s;j++){t=modmul(t,t,n);if(t==n-1){composite=false;break;}}
  if(composite)return false;
 }return true;
}
static thread_local bool radical_memo=true,radical_profile=false;
static thread_local U radical_prime_calls=0,radical_prime_hits=0,radical_prime_true=0,radical_rho_calls=0,radical_trial_calls=0;
static thread_local double radical_prime_seconds=0,radical_rho_seconds=0,radical_trial_seconds=0;
static thread_local std::unordered_map<U,bool> radical_prime_cache;
static bool prime(U n){
 radical_prime_calls++;
 if(radical_memo){auto hit=radical_prime_cache.find(n);if(hit!=radical_prime_cache.end()){radical_prime_hits++;return hit->second;}}
 double t=radical_profile?now():0;bool answer=radical_raw_prime(n);
 if(radical_profile)radical_prime_seconds+=now()-t;
 radical_prime_true+=answer;
 if(radical_memo)radical_prime_cache.emplace(n,answer);return answer;
}
static thread_local U rngstate=1;
static U random64(){rngstate+=0x9e3779b97f4a7c15ULL;return mix(rngstate);}
static U radical_raw_rho(U n){
 for(;;){
  U y=random64()%(n-1)+1,c=random64()%(n-1)+1,g=1,r=1,x=0,ys=0;
  auto step=[&](U z){U t=modmul(z,z,n)+c;return t>=n?t-n:t;};
  while(g==1){
   x=y;for(U i=0;i<r;i++)y=step(y);
   for(U k=0;k<r&&g==1;k+=64){ys=y;U q=1;
    for(U i=0;i<std::min<U>(64,r-k);i++){y=step(y);q=modmul(q,x>y?x-y:y-x,n);}
    g=std::gcd(q,n);
   }r*=2;require(r<(1ULL<<30),"factor iteration cap");
  }
  if(g==n){do{ys=step(ys);g=std::gcd(x>ys?x-ys:ys-x,n);}while(g==1);}
  if(g!=n)return g;
 }
}
static U rho(U n){radical_rho_calls++;double t=radical_profile?now():0;U result=radical_raw_rho(n);if(radical_profile)radical_rho_seconds+=now()-t;return result;}
static void factor_rec(U n,std::vector<U>&out){
 if(n==1)return;
 radical_trial_calls++;double trial_start=radical_profile?now():0;
 for(U p:{2,3,5,7,11,13,17,19,23,29,31,37})while(n%p==0){out.push_back(p);n/=p;}
 if(radical_profile)radical_trial_seconds+=now()-trial_start;
 if(n==1)return;if(prime(n)){out.push_back(n);return;}
 U d=rho(n);factor_rec(d,out);factor_rec(n/d,out);
}
static thread_local std::unordered_map<U,Factors> factor_cache;
static const Factors&factor(U n){
 auto found=factor_cache.find(n);if(found!=factor_cache.end())return found->second;
 require(n<(1ULL<<47),"factor input exceeds exact experiment domain");
 std::vector<U> raw;factor_rec(n,raw);std::sort(raw.begin(),raw.end());Factors fs;
 for(U p:raw){if(fs.empty()||fs.back().first!=p)fs.push_back({p,1});else fs.back().second++;}
 W product=1;for(auto pe:fs){require(prime(pe.first),"nonprime factor");for(unsigned j=0;j<pe.second;j++)product*=pe.first;}
 require(product==n,"factor product mismatch");return factor_cache.emplace(n,std::move(fs)).first->second;
}
static thread_local std::unordered_map<U,Gaussian> gaussian_cache;
static Gaussian gaussian(U p){
 auto found=gaussian_cache.find(p);if(found!=gaussian_cache.end())return found->second;
 require(p%4==1&&prime(p),"invalid Gaussian prime input");
 U z=2;while(modpow(z,(p-1)/2,p)!=p-1)z++;
 U a=p,b=modpow(z,(p-1)/4,p);
 while((W)b*b>p){U t=a%b;a=b;b=t;}
 U d=(U)std::sqrt((long double)(p-b*b));while((W)d*d>p-b*b)d--;while((W)(d+1)*(d+1)<=p-b*b)d++;
 require((W)b*b+(W)d*d==p,"Cornacchia norm mismatch");
 return gaussian_cache.emplace(p,Gaussian{(I)b,(I)d}).first->second;
}
static Gaussian multiply(Gaussian a,Gaussian b){return {a.r*b.r-a.i*b.i,a.r*b.i+a.i*b.r};}
static U sqrt128(W n){U r=(U)std::sqrt((long double)n);while((W)r*r>n)r--;while((W)(r+1)*(r+1)<=n)r++;return r;}
static void decimal(W n,char*out){char tmp[64];unsigned k=0;do{tmp[k++]='0'+n%10;n/=10;}while(n);for(unsigned j=0;j<k;j++)out[j]=tmp[k-1-j];out[k]=0;}
struct ModGaussian {U r,i;};
static ModGaussian mmul(ModGaussian a,ModGaussian b){return {a.r*b.r-a.i*b.i,a.r*b.i+a.i*b.r};}
struct SquareEntry {U key=0;uint32_t id=UINT32_MAX;};
struct Split {U p;unsigned e;bool forced;std::vector<ModGaussian> options;};
static W recover_leg(U x,const Factors&fs,U t){W u=1,v=1;for(auto pe:fs){unsigned f=t%(2*pe.second+1);t/=2*pe.second+1;for(unsigned j=0;j<f;j++)u*=pe.first;for(unsigned j=f;j<2*pe.second;j++)v*=pe.first;}return (u<v?v-u:u-v)/2;}
static std::string digits(W x){char out[64];decimal(x,out);return out;}
// Called once at executable entry, before workers and protocol output.
// A broken pipe must return a write error so the native backup can still persist.
static void initialize_protocol(){require(std::signal(SIGPIPE,SIG_IGN)!=SIG_ERR,"cannot initialize protocol signal handling");}
// Exactly one P record and its flush per lock acquisition. Never hold this
// mutex while waiting for CPU work or while opening/syncing the native log.
static bool write_protocol(U x,W y,W z,W c){
 std::lock_guard<std::mutex> output_lock(protocol_mutex);
 int written=std::printf("P %llu %llu %llu %llu %llu %llu %llu\n",
  (unsigned long long)x,(unsigned long long)y,(unsigned long long)(y>>64),
  (unsigned long long)z,(unsigned long long)(z>>64),(unsigned long long)c,(unsigned long long)(c>>64));
 return written>0&&std::fflush(stdout)==0&&!std::ferror(stdout);
}
// Preserve the entire already-copied GPU batch on protocol failure.
// These are modular probes, not verified cuboids. A separate exclusive 0600
// file avoids any CPU native-file mutex and cannot overwrite prior evidence.
template<class Limb> static void backup_gpu_batch(const Limb*data,size_t count){
 static_assert(sizeof(Limb)==8,"GPU output limbs must be64 bits");
 const char*dir=std::getenv("GPU_PROBE_BACKUP_DIR");
 std::string path=std::string(dir&&*dir?dir:".")+"/gpu-unverified-"+std::to_string((long long)::getpid())+"-XXXXXX";
 std::vector<char> name(path.begin(),path.end());name.push_back(0);
 int fd=::mkstemp(name.data());FILE*f=nullptr;bool file_ok=fd>=0;
 if(fd>=0){file_ok=::fchmod(fd,0600)==0;f=::fdopen(fd,"w");if(!f){::close(fd);fd=-1;file_ok=false;}}
 if(f)std::fprintf(stderr,"GPU_UNVERIFIED_BACKUP %s records=%zu\n",name.data(),count);
 else std::fprintf(stderr,"GPU_UNVERIFIED_BACKUP unavailable; retaining full batch on stderr\n");
 for(size_t j=0;j<count;j++){
  W x=data[8*j],y=((W)data[8*j+2]<<64)|data[8*j+1],z=((W)data[8*j+4]<<64)|data[8*j+3],c=((W)data[8*j+6]<<64)|data[8*j+5];
  std::string record="{\"status\":\"UNVERIFIED_GPU_MODULAR_PROBE\",\"x\":\""+digits(x)+"\",\"y\":\""+digits(y)+"\",\"z\":\""+digits(z)+"\",\"c\":\""+digits(c)+"\"}\n";
  std::fputs(record.c_str(),stderr); // Keep every row even if the private file fails.
  if(f&&file_ok&&std::fwrite(record.data(),1,record.size(),f)!=record.size())file_ok=false;
 }
 std::fflush(stderr);
 if(f){bool flushed=std::fflush(f)==0;bool synced=::fsync(::fileno(f))==0;bool closed=std::fclose(f)==0;file_ok=file_ok&&flushed&&synced&&closed;}
 require(file_ok,"GPU raw backup file failed; full batch emitted on stderr");
}
static void persist_candidate(const Candidate&c,const char*status="exact_native_equations_passed_requires_independent_verification"){
 ++protocol_attempts; // Conservative even when output fails or blocks.
 bool protocol_ok=write_protocol((U)c.edges[0],c.edges[1],c.edges[2],c.diagonals[2]);
 // A slow native file cannot hold the stdout protocol lock or delay other P records.
 std::lock_guard<std::mutex> file_lock(candidate_mutex);
 std::string record="{\"status\":\""+std::string(status)+"\",\"edges\":[";
 for(unsigned j=0;j<3;j++)record+=(j?",":"")+std::string("\"")+digits(c.edges[j])+"\"";
 record+="],\"diagonals\":[";
 for(unsigned j=0;j<4;j++)record+=(j?",":"")+std::string("\"")+digits(c.diagonals[j])+"\"";
 record+="]}\n";
 // Emit the complete record even if opening or syncing the durable file fails.
 std::fputs(record.c_str(),stderr);std::fflush(stderr);
 const char*path=std::getenv("RADICAL_CANDIDATE_LOG");if(!path||!*path)path="radical_hypotenuse_candidates.jsonl";
 FILE*f=std::fopen(path,"a");require(f!=nullptr,"candidate log open; full record emitted to stderr");
 require(std::fwrite(record.data(),1,record.size(),f)==record.size(),"candidate log write");
 require(std::fflush(f)==0&&::fsync(::fileno(f))==0,"candidate log durable flush");
 require(std::fclose(f)==0,"candidate log close");
 require(protocol_ok,"candidate protocol output failed; complete durable record retained");
}
// Target role only. run() validates x<2^47 and body_min in {0,2^53}.
// Do not square a potentially93-bit c: the wide branch already proves D>bound.
static bool body_target_allowed(U x,W c,U body_min){
 if(!body_min)return true;
 if(c>=(W)body_min)return true; // x is positive, so equality also gives D>bound.
 return (W)x*x+c*c>(W)body_min*body_min;
}
static Summary run(U x,bool audit=false,U body_min=0){
 protocol_attempts=0;
 require(body_min==0||body_min==(1ULL<<53),"unsupported CPU body minimum");
 require(x>=3&&(x&1)&&x<(1ULL<<47),"invalid odd edge");
 factor_cache.clear();gaussian_cache.clear();radical_prime_cache.clear();
 radical_memo=true;radical_profile=false;
 radical_prime_calls=radical_prime_hits=radical_prime_true=radical_rho_calls=radical_trial_calls=0;
 radical_prime_seconds=radical_rho_seconds=radical_trial_seconds=0;
 rngstate=x;double start=now();Factors fs=factor(x);U tau=1,eh=1;unsigned threes=0;
 for(auto pe:fs){tau*=2*pe.second+1;if(pe.first%4==3){eh*=2;threes++;}else eh*=2*pe.second+1;}
 U n=(tau-1)/2,Hcount=(eh-(threes==0))/2;require(n<=1048576,"leg capacity");
 // Multiplicative mixed-radix recurrence needs O(tau) unsigned operations.
 std::vector<U> ds(1,1);for(auto pe:fs){size_t old=ds.size();ds.resize(old*(2*pe.second+1));U power=1;
  for(unsigned j=1;j<=2*pe.second;j++){power*=pe.first;for(size_t k=0;k<old;k++)ds[j*old+k]=ds[k]*power;}}
 size_t cap=64;while(cap<2*n)cap*=2;std::vector<SquareEntry> table(cap);U duplicate_squares=0;
 for(U i=0;i<n;i++){U half=(ds[i]-ds[tau-1-i])>>1,key=half*half;size_t h=mix(key)&(cap-1);
  while(table[h].id!=UINT32_MAX){if(table[h].key==key)duplicate_squares++;h=(h+1)&(cap-1);}table[h]={key,(uint32_t)i};
  if(audit){W y=recover_leg(x,fs,i);require((U)y*(U)y==key,"modular leg square");}}
 std::vector<Hyp> eligible;eligible.reserve(Hcount);
 for(U t=0;t<Hcount;t++){U r=t,d=1,a=1,b=1;
  for(auto pe:fs){U p=pe.first;unsigned e=pe.second,f;
   if(p%4==3){f=(r%2)*(2*e);r/=2;}else{f=r%(2*e+1);r/=2*e+1;}
   for(unsigned j=0;j<std::min(f,2*e-f);j++)d*=p;
   if(f>e)for(unsigned j=e;j<f;j++)a*=p;else for(unsigned j=f;j<e;j++)b*=p;
  }
  if(a>b)std::swap(a,b);require(a<b,"hypotenuse degeneracy");U L=(b-a)/2,H=(b+a)/2;W c=(W)2*d*L*H;
  require(c>0&&std::gcd(L,H)==1,"hypotenuse decomposition");if(body_target_allowed(x,c,body_min))eligible.push_back({c,d,L,H});
 }
 if(audit){std::unordered_set<W,Hash128> want,got;for(U i=0;i<n;i++){W c=recover_leg(x,fs,i);bool allow=body_target_allowed(x,c,body_min);for(auto pe:fs)if(pe.first%4==3&&c%pe.first==0)allow=false;if(allow)want.insert(c);}for(Hyp h:eligible)require(got.insert(h.c).second,"duplicate eligible hypotenuse");require(want==got,"independent eligible hypotenuse set");}
 U count=0,maxreps=0,joint_hits=0,wide_reconstructions=0,hits=0,factor_jobs=0,prime_jobs=0,unit_jobs=0,bits_hist[6]={};std::vector<Candidate> candidates;
 auto present=[&](U key){size_t h=mix(key)&(cap-1);while(table[h].id!=UINT32_MAX){if(table[h].key==key)return true;h=(h+1)&(cap-1);}return false;};
 auto exact_member=[&](W y){U key=(U)y*(U)y;size_t h=mix(key)&(cap-1);while(table[h].id!=UINT32_MAX){if(table[h].key==key&&recover_leg(x,fs,table[h].id)==y)return true;h=(h+1)&(cap-1);}return false;};
 if(audit)for(U i=0;i<n;i++){W y=recover_leg(x,fs,i);require(exact_member(y)&&!exact_member(y+1),"exact positive/negative label recovery");}
 auto diagonal=[&](W y){W lo=0,hi=(W)x+1,x2=(W)x*x;while(hi-lo>1){W m=(lo+hi)/2;if(m<=x2/(2*y+m))lo=m;else hi=m;}require(lo&&lo*(2*y+lo)==x2,"candidate diagonal");return y+lo;};
 for(Hyp h:eligible){std::map<U,unsigned> fc{{2,1}};U d=h.d;
  for(auto pe:fs)while(d%pe.first==0){fc[pe.first]++;d/=pe.first;}require(d==1,"content factorization");
  for(U v:{h.L,h.H}){const auto&vf=factor(v);factor_jobs++;unit_jobs+=v==1;prime_jobs+=vf.size()==1&&vf[0].second==1;unsigned bits=v?64-__builtin_clzll(v):0;bits_hist[bits<=8?0:bits<=16?1:bits<=24?2:bits<=32?3:bits<=40?4:5]++;for(auto pe:vf)fc[pe.first]+=pe.second;}
  W product=1;for(auto pe:fc)for(unsigned j=0;j<pe.second;j++)product*=pe.first;require(product==h.c,"hypotenuse product");
  W scalar=1;std::vector<Split> splits;U choices=1;
  for(auto pe:fc)if(pe.first%4!=1){require(pe.first==2||x%pe.first!=0,"forbidden hypotenuse prime");for(unsigned j=0;j<pe.second;j++)scalar*=pe.first;}
  for(auto pe:fc)if(pe.first%4==1){Gaussian exact=gaussian(pe.first);ModGaussian g{(U)exact.r,(U)exact.i};std::vector<ModGaussian> powers{{1,0}};
   for(unsigned j=0;j<2*pe.second;j++)powers.push_back(mmul(powers.back(),g));Split s{pe.first,pe.second,x%pe.first==0,{}};
   for(unsigned j=0;j<=2*pe.second;j++){auto b=powers[2*pe.second-j];b.i=0-b.i;s.options.push_back(mmul(powers[j],b));}
   choices*=s.forced?2:2*pe.second+1;require(choices<=1000000,"representation capacity");splits.push_back(std::move(s));}
  // Forced split first makes the conjugation representative especially simple.
  std::stable_sort(splits.begin(),splits.end(),[](const Split&a,const Split&b){return a.forced>b.forced;});
  std::vector<unsigned> selected(splits.size());U local=0;std::vector<std::pair<W,W>> audited;
  std::function<void(unsigned,bool,ModGaussian)> visit=[&](unsigned k,bool anchored,ModGaussian g){
   if(k<splits.size()){const auto&s=splits[k];for(unsigned j=0;j<=2*s.e;j++){
     if(s.forced&&j&&j!=2*s.e)continue;if(!anchored&&j>s.e)continue;selected[k]=j;visit(k+1,anchored||j<s.e,mmul(g,s.options[j]));}return;}
   if(!anchored)return;local++;U ykey=g.r*g.r,zkey=g.i*g.i;bool match=present(ykey)&&present(zkey);if(match)joint_hits++;
   if(!match&&!audit)return;wide_reconstructions++;Gaussian exact{(I)scalar,0};
   for(unsigned k=0;k<splits.size();k++){Gaussian q=gaussian(splits[k].p),conj=q;conj.i=-conj.i;Gaussian option{1,0};for(unsigned j=0;j<selected[k];j++)option=multiply(option,q);for(unsigned j=selected[k];j<2*splits[k].e;j++)option=multiply(option,conj);exact=multiply(exact,option);}
   W y=exact.r<0?-exact.r:exact.r,z=exact.i<0?-exact.i:exact.i;if(y>z)std::swap(y,z);
   require(y&&y<z&&support_norm_equal(y,z,h.c),"exact norm after modular representation");
   require(((U)y*(U)y==ykey&&(U)z*(U)z==zkey)||((U)y*(U)y==zkey&&(U)z*(U)z==ykey),"modular coordinate recovery");
   require(std::gcd(x,std::gcd((U)(y%x),(U)(z%x)))==1,"primitive representation");
   if(audit)audited.push_back({y,z});
   if(match&&exact_member(y)&&exact_member(z)){Candidate c{{(W)x,y,z},{diagonal(y),diagonal(z),h.c,diagonal(h.c)}};
    require(support_norm_equal(x,y,c.diagonals[0])&&support_norm_equal(x,z,c.diagonals[1])&&support_norm_equal(x,h.c,c.diagonals[3]),"candidate all lengths");persist_candidate(c);candidates.push_back(c);hits++;}
  };
  visit(0,false,{(U)scalar,0});U expected=(choices-(std::gcd(x,(U)(h.c%x))==1))/2;require(local==expected,"canonical representation count");
  if(audit){std::sort(audited.begin(),audited.end());require(std::adjacent_find(audited.begin(),audited.end())==audited.end(),"conjugation representative duplication");}
  count+=local;maxreps=std::max(maxreps,local);
 }
 double elapsed=now()-start;

 return {x,n,(U)eligible.size(),count,hits,joint_hits,wide_reconstructions,elapsed};
}
}
