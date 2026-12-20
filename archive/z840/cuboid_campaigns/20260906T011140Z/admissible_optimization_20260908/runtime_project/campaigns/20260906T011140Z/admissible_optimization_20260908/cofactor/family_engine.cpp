#include "family_engine.hpp"
#include <cerrno>
#include <charconv>
#include <csignal>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <iomanip>
#include <iostream>
#include <memory>
#include <sstream>
#include <sys/stat.h>
#include <unistd.h>
#ifndef FAMILY_SOURCE_SHA256
#define FAMILY_SOURCE_SHA256 "untracked"
#endif
using namespace cuboid_family;

static std::string quote(const std::string&s){std::ostringstream o;o<<'"';for(unsigned char c:s){
 if(c=='"'||c=='\\')o<<'\\'<<char(c);else if(c<32)o<<"\\u"<<std::hex<<std::setw(4)<<std::setfill('0')<<unsigned(c)<<std::dec;else o<<char(c);
}o<<'"';return o.str();}
static U number(const std::string&s){U n=0;auto r=std::from_chars(s.data(),s.data()+s.size(),n);require(!s.empty()&&r.ec==std::errc()&&r.ptr==s.data()+s.size(),"strict unsigned decimal argument required");return n;}
static std::vector<Factor> factors(const std::string&s){
 std::vector<Factor> out;size_t begin=0;
 while(begin<s.size()){
  size_t end=s.find(',',begin);if(end==std::string::npos)end=s.size();
  std::string item=s.substr(begin,end-begin);size_t colon=item.find(':');
  require(colon!=std::string::npos&&item.find(':',colon+1)==std::string::npos,"factor syntax is p:e,p:e");
  U exponent=number(item.substr(colon+1));require(exponent<=31,"factor exponent exceeds capability");
  out.push_back({number(item.substr(0,colon)),unsigned(exponent)});begin=end+1;
  require(end==s.size()||begin<s.size(),"trailing factor separator");
 }require(!out.empty(),"empty factors");return out;
}
static std::string hit_json(const Hit&h){
 std::ostringstream o;o<<"{\"schema\":1,\"type\":\"VERIFIED_CANDIDATE\",\"source_sha256\":"<<quote(FAMILY_SOURCE_SHA256)<<",\"R\":"<<quote(std::to_string(h.R))<<",\"P\":"<<quote(std::to_string(h.P))<<",\"edges\":[";
 for(size_t i=0;i<3;i++){if(i)o<<',';o<<quote(h.edges[i].get_str());}o<<"],\"diagonals\":[";
 for(size_t i=0;i<4;i++){if(i)o<<',';o<<quote(h.diagonals[i].get_str());}o<<"]}";return o.str();
}
static void append_durable(const std::string&path,const std::string&record){
 int fd=open(path.c_str(),O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK,0600);
 if(fd<0)throw std::runtime_error("candidate log open failed");
 try{
  struct stat st{};require(fstat(fd,&st)==0&&S_ISREG(st.st_mode),"candidate log must be a regular file");
  std::string line=record+'\n';size_t off=0;
  while(off<line.size()){ssize_t n=write(fd,line.data()+off,line.size()-off);if(n<0&&errno==EINTR)continue;require(n>0,"candidate log write failed");off+=size_t(n);}
  require(fsync(fd)==0,"candidate log fsync failed");int r=close(fd);fd=-1;require(r==0,"candidate log close failed");
  size_t slash=path.find_last_of('/');std::string parent=slash==std::string::npos?".":(slash==0?"/":path.substr(0,slash));
  int dir=open(parent.c_str(),O_RDONLY|O_DIRECTORY|O_CLOEXEC);require(dir>=0,"candidate directory open failed");
  int synced=fsync(dir),closed=close(dir);require(synced==0&&closed==0,"candidate directory durability failed");
 }catch(...){if(fd>=0)close(fd);throw;}
}
static void preserve_hit(const Hit&h,const std::string&path){
 // Recheck independently at the boundary before anything is labelled VERIFIED.
 Hit verified;require(verify(h.edges,verified)&&verified.edges==h.edges&&verified.diagonals==h.diagonals,"invalid candidate passed to persistence");
 const std::string record=hit_json(h);
 try{append_durable(path,record);}catch(...){std::fprintf(stderr,"%s\n",record.c_str());std::fflush(stderr);throw;}
 if(std::printf("%s\n",record.c_str())<0||std::fflush(stdout)!=0){std::fprintf(stderr,"%s\n",record.c_str());std::fflush(stderr);throw std::runtime_error("candidate stdout failed; durable log retained");}
}
static U hash_roots(const std::set<std::string>&roots){U h=1469598103934665603ULL;for(const auto&s:roots){for(unsigned char c:s){h^=c;h*=1099511628211ULL;}h^='\n';h*=1099511628211ULL;}return h;}
static std::string summary(const Options&o,const Result&r,const std::string&status,const std::string&error=""){
 std::ostringstream s;s<<std::setprecision(12)<<"{\"schema\":1,\"type\":\"RESULT\",\"status\":"<<quote(status)<<",\"source_sha256\":"<<quote(FAMILY_SOURCE_SHA256)
 <<",\"R\":"<<quote(std::to_string(r.R))<<",\"x0\":"<<quote(std::to_string(o.x0))<<",\"x1\":"<<quote(std::to_string(o.x1))
 <<",\"pmin\":"<<quote(std::to_string(r.pmin))<<",\"pmax\":"<<quote(std::to_string(r.pmax))<<",\"annulus\":"<<(o.annulus?"true":"false")<<",\"sieve_bound\":"<<o.sieve_bound
 <<",\"target_mode\":"<<o.target_mode<<",\"target_extra_prime\":"<<(o.target_extra_prime?"true":"false")<<",\"target_max_classes\":"<<o.target_max_classes
 <<",\"body_min\":"<<quote(std::to_string(o.body_min))<<",\"scope\":\"all odd exponent-one primes P outside supplied R; x0<=R*P<x1; body diagonal strictly above body_min\",\"endpoints\":"<<r.endpoints<<",\"middle\":"<<r.middle
 <<",\"whole_range_rejected\":"<<(r.whole_range_rejected?"true":"false")<<",\"wall_seconds\":"<<r.wall_seconds<<",\"thread_cpu_seconds\":"<<r.cpu_seconds<<",\"counts\":{";
 const auto&c=r.counts;
#define FIELD(name) s<<"\"" #name "\":"<<c.name<<','
 FIELD(pairs);FIELD(templates);FIELD(coefficient_rejected);FIELD(sieve_rejected);FIELD(discriminants);FIELD(negative_discriminants);FIELD(square_discriminants);FIELD(rational_T);FIELD(rational_P);FIELD(prime_P);FIELD(degenerate);FIELD(trial_norms);FIELD(trial_divisions);FIELD(annulus_joins);FIELD(body_target_pruned);FIELD(body_root_pruned);
#undef FIELD
 s<<"\"mixed_templates\":"<<c.mixed_templates<<"},\"root_count\":"<<r.roots.size()<<",\"root_digest_fnv64\":"<<quote(std::to_string(hash_roots(r.roots)));
 s<<",\"target_counts\":{";
 s<<"\"calls\":"<<r.target_counts.calls;
 s<<",\"empty_inputs\":"<<r.target_counts.empty_inputs;
 s<<",\"norms\":"<<r.target_counts.norms;
 s<<",\"norm_cache_hits\":"<<r.target_counts.norm_cache_hits;
 s<<",\"trial_divisions\":"<<r.target_counts.trial_divisions;
 s<<",\"residual_prime_tests\":"<<r.target_counts.residual_prime_tests;
 s<<",\"extra_primes\":"<<r.target_counts.extra_primes;
 s<<",\"witness_primes\":"<<r.target_counts.witness_primes;
 s<<",\"no_witness\":"<<r.target_counts.no_witness;
 s<<",\"bitset_calls\":"<<r.target_counts.bitset_calls;
 s<<",\"bitset_builds\":"<<r.target_counts.bitset_builds;
 s<<",\"bitset_cache_hits\":"<<r.target_counts.bitset_cache_hits;
 s<<",\"scan_calls\":"<<r.target_counts.scan_calls;
 s<<",\"scan_values\":"<<r.target_counts.scan_values;
 s<<",\"iterator_calls\":"<<r.target_counts.iterator_calls;
 s<<",\"crt_classes\":"<<r.target_counts.crt_classes;
 s<<",\"capacity_fallbacks\":"<<r.target_counts.capacity_fallbacks;
 s<<",\"adaptive_fallbacks\":"<<r.target_counts.adaptive_fallbacks;
 s<<",\"allocation_fallbacks\":"<<r.target_counts.allocation_fallbacks;
 s<<",\"progression_calls\":"<<r.target_counts.progression_calls;
 s<<",\"progression_values\":"<<r.target_counts.progression_values;
 s<<",\"mitm_calls\":"<<r.target_counts.mitm_calls;
 s<<",\"modulus_builds\":"<<r.target_counts.modulus_builds;
 s<<",\"modulus_cache_hits\":"<<r.target_counts.modulus_cache_hits;
 s<<",\"half_queries\":"<<r.target_counts.half_queries;
 s<<",\"generated_divisors\":"<<r.target_counts.generated_divisors;
 s<<",\"candidate_tests\":"<<r.target_counts.candidate_tests;
 s<<",\"removed\":"<<r.target_counts.removed;
 s<<",\"lenstra_threshold\":"<<r.target_counts.lenstra_threshold;
 s<<"}";
 if(o.audit_roots){s<<",\"audit_roots\":[";bool comma=false;for(const auto&root:r.roots){if(comma)s<<',';comma=true;s<<quote(root);}s<<']';}
 if(!error.empty())s<<",\"error\":"<<quote(error);
 s<<'}';return s.str();
}
static void selftest(){
 for(U n:{0ULL,1ULL,4ULL,9ULL,341ULL,561ULL,3215031751ULL,3825123056546413051ULL})require(!prime(n),"composite primality control");
 for(U n:{2ULL,3ULL,13ULL,1423ULL,18329ULL,600000001ULL,18446744073709551557ULL})require(prime(n),"prime control");
 Z scale;mpz_ui_pow_ui(scale.get_mpz_t(),10,120);Z root;
 require(square(25*scale*scale,root)&&root==5*scale&&!square(25*scale*scale+1,root),"wide square controls");
 Hit h;require(!verify({117,44,240},h)&&!verify({0,4,5},h)&&!verify({3*scale,4*scale,scale},h),"near cuboid incorrectly accepted");
 require(integer(UINT64_MAX)==Z("18446744073709551615")&&uint64_exact(integer(UINT64_MAX))==UINT64_MAX,"uint64 exact conversion");
 std::puts("{\"schema\":1,\"type\":\"SELFTEST\",\"status\":\"PASS\",\"gpu_used\":false}");
}
int main(int argc,char**argv){
 std::signal(SIGPIPE,SIG_IGN);Options options;std::string path="family_candidates.jsonl";U fixed=0;
 Result fixed_result;
 std::unique_ptr<Engine> engine;
 try{
  for(int i=1;i<argc;i++){
   std::string a=argv[i];if(a=="--selftest"){require(argc==2,"selftest is a standalone mode");selftest();return 0;}
   if(a=="--version"){require(argc==2,"version is standalone");std::cout<<"{\"schema\":1,\"source_sha256\":"<<quote(FAMILY_SOURCE_SHA256)<<",\"max_x_exclusive\":\"1125899906842624\",\"factorization\":\"supplied deterministic uint64 primes\",\"arithmetic\":\"GMP exact\",\"global_interval_coverage\":false}"<<std::endl;return 0;}
   require(i+1<argc,"option value missing");std::string v=argv[++i];
   if(a=="--factors")options.factors=factors(v);
   else if(a=="--x0")options.x0=number(v);
   else if(a=="--x1")options.x1=number(v);
   else if(a=="--body-min")options.body_min=number(v);
   else if(a=="--fixed-x")fixed=number(v);
   else if(a=="--annulus"){U n=number(v);require(n<=1,"annulus expects0or1");options.annulus=n;}
   else if(a=="--audit-roots"){U n=number(v);require(n<=1,"audit-roots expects0or1");options.audit_roots=n;}
   else if(a=="--sieve-bound"){U n=number(v);require(n<=251,"sieve bound capability");options.sieve_bound=unsigned(n);}
   else if(a=="--target-mode"){U n=number(v);require(n<=4,"target-mode expects0..4");options.target_mode=unsigned(n);}
   else if(a=="--target-extra-prime"){U n=number(v);require(n<=1,"target-extra-prime expects0or1");options.target_extra_prime=n;}
   else if(a=="--target-max-classes"){U n=number(v);require(n<=4096,"target class capacity");options.target_max_classes=unsigned(n);}
   else if(a=="--max-divisors")options.limits.divisors=number(v);
   else if(a=="--max-roots")options.limits.roots=number(v);
   else if(a=="--max-templates")options.limits.templates=number(v);
   else if(a=="--max-pairs")options.limits.pairs=number(v);
   else if(a=="--max-seconds")options.limits.seconds=number(v);
   else if(a=="--candidate-log")path=v;
   else throw std::runtime_error("unknown option: "+a);
  }
  auto sink=[&](const Hit&h){preserve_hit(h,path);};
  if(fixed){
   require(fixed>=3&&(fixed&1)&&fixed<X_LIMIT-2,"fixed x outside supported domain");
   require(options.sieve_bound==0&&options.target_mode==0&&!options.target_extra_prime,"fixed-x dispatcher does not enable experimental target modes");
   options.x0=fixed;options.x1=fixed+2;options.annulus=true;
   auto status=fixed_x_annulus(fixed,options.factors,sink,&fixed_result,options.limits,options.body_min);
   std::cout<<summary(options,fixed_result,status==Dispatch::complete?"complete":"not_applicable")<<std::endl;
   require(bool(std::cout),"result stdout failed");
   return status==Dispatch::complete?0:4;
  }
  engine=std::make_unique<Engine>(options,sink);Result result=engine->run();
  std::cout<<summary(options,result,"complete")<<std::endl;
  require(bool(std::cout),"result stdout failed");return 0;
 }catch(const Found&){
  std::cout<<summary(options,engine?engine->state():fixed_result,"found")<<std::endl;return 42;
 }catch(const std::exception&e){
  std::cout<<summary(options,engine?engine->state():fixed_result,"incomplete",e.what())<<std::endl;return 2;
 }
}
