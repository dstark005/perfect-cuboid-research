#pragma once
// Exact exponent-one cofactor families. No production engine includes this file yet.
#include <gmpxx.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#include <ctime>
#include <memory>
#include "target_divisors.hpp"

namespace cuboid_family {
using U=uint64_t;
using Z=mpz_class;
using Q=mpq_class;
constexpr U X_LIMIT=U(1)<<50;
struct Factor {U p;unsigned e;};
struct Limits {size_t divisors=4096,roots=100000;U templates=100000000,pairs=10000000;double seconds=120;};
struct Options {
 std::vector<Factor> factors;
 U x0=3,x1=X_LIMIT-1;
 U body_min=0;
 bool annulus=false,audit_roots=false;
 unsigned sieve_bound=0;
 unsigned target_mode=0;bool target_extra_prime=false;
 unsigned target_max_classes=64;
 Limits limits;
};
struct Hit {
 std::array<Z,3> edges;
 std::array<Z,4> diagonals; // xy, xz, yz, body
 U R=0,P=0;
};
struct Found:std::exception {const char*what()const noexcept override{return "verified candidate preserved";}};
struct Counts {
 U pairs=0,templates=0,coefficient_rejected=0,sieve_rejected=0,discriminants=0;
 U negative_discriminants=0,square_discriminants=0,rational_T=0,rational_P=0;
 U prime_P=0,degenerate=0,trial_norms=0,trial_divisions=0,annulus_joins=0,mixed_templates=0;
 U body_target_pruned=0,body_root_pruned=0;
};
struct Result {
 U R=0,pmin=0,pmax=0;size_t endpoints=0,middle=0;
 Counts counts;
 target_divisors::Stats target_counts;
 std::set<std::string> roots;
 bool complete=false,whole_range_rejected=false;
 double wall_seconds=0,cpu_seconds=0;
};
inline void require(bool v,const char*why){if(!v)throw std::runtime_error(why);}
inline Z integer(U n){Z z;mpz_import(z.get_mpz_t(),1,1,sizeof(n),0,0,&n);return z;}
inline U uint64_exact(const Z&z){
 require(z>=0&&mpz_sizeinbase(z.get_mpz_t(),2)<=64,"integer exceeds uint64 domain");
 U n=0;size_t count=0;mpz_export(&n,&count,1,sizeof(n),0,0,z.get_mpz_t());return n;
}
inline U mulmod(U a,U b,U n){return U((__uint128_t)a*b%n);}
inline U powmod(U a,U e,U n){U r=1;for(;e;e>>=1,a=mulmod(a,a,n))if(e&1)r=mulmod(r,a,n);return r;}
// Deterministic for every uint64 input; no probable-prime result is accepted.
inline bool prime(U n){
 if(n<2)return false;
 for(U p:{2,3,5,7,11,13,17,19,23,29,31,37}){if(n==p)return true;if(n%p==0)return false;}
 U d=n-1;unsigned s=__builtin_ctzll(d);d>>=s;
 for(U a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){
  if(a%n==0)continue;
  U v=powmod(a%n,d,n);if(v==1||v==n-1)continue;
  bool ok=false;for(unsigned j=1;j<s;j++){v=mulmod(v,v,n);if(v==n-1){ok=true;break;}}
  if(!ok)return false;
 }return true;
}
inline U gcd64(U a,U b){while(b){U t=a%b;a=b;b=t;}return a;}
inline double thread_time(){timespec t{};require(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t)==0,"thread clock failed");return t.tv_sec+1e-9*t.tv_nsec;}
inline bool square(const Z&n,Z&root){if(n<0)return false;mpz_sqrt(root.get_mpz_t(),n.get_mpz_t());return root*root==n;}
inline bool verify(const std::array<Z,3>&edges,Hit&hit){
 if(std::any_of(edges.begin(),edges.end(),[](const Z&z){return z<=0;}))return false;
 hit.edges=edges;Z g;mpz_gcd(g.get_mpz_t(),edges[0].get_mpz_t(),edges[1].get_mpz_t());
 mpz_gcd(g.get_mpz_t(),g.get_mpz_t(),edges[2].get_mpz_t());
 for(Z&z:hit.edges)z/=g;
 const auto&e=hit.edges;
 std::array<Z,4>s={e[0]*e[0]+e[1]*e[1],e[0]*e[0]+e[2]*e[2],e[1]*e[1]+e[2]*e[2],e[0]*e[0]+e[1]*e[1]+e[2]*e[2]};
 for(size_t i=0;i<4;i++)if(!square(s[i],hit.diagonals[i]))return false;
 return true;
}
struct Form {Z A,B,a,b,c;U mask=0;bool middle=false;};
using Bits=std::vector<U>;

class Engine {
 Options opt;
 std::function<void(const Hit&)> sink;
 Result result;
 bool started=false;
 std::vector<Form> forms;
 Z M;
 std::chrono::steady_clock::time_point start;
 double cpu_start=0;
 size_t D=0,words=0;
 std::map<U,Bits> support;
 std::vector<unsigned> trial_primes;
 std::map<unsigned,std::vector<Bits>> residue_tables;
 std::map<Z,std::vector<unsigned>> norm_cache;
 std::map<Z,size_t> square_lookup;
 std::unique_ptr<target_divisors::Index> target_iterator;
 void budget(){
  require(result.counts.pairs<=opt.limits.pairs,"pair limit exceeded: family incomplete");
  require(result.counts.templates<=opt.limits.templates,"template limit exceeded: family incomplete");
  require(result.roots.size()<=opt.limits.roots,"root limit exceeded: family incomplete");
  const double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  require(elapsed<=opt.limits.seconds,"time limit exceeded: family incomplete");
 }
 void pair_visit(){++result.counts.pairs;if((result.counts.pairs&1023)==0)budget();}
 void template_visit(bool middle=false){++result.counts.templates;if(middle)++result.counts.mixed_templates;if((result.counts.templates&1023)==0)budget();}
 void prepare(){
  require(opt.x0>=3&&opt.x0<X_LIMIT&&opt.x1>opt.x0&&opt.x1<X_LIMIT&&(opt.x0&1)&&(opt.x1&1),"odd inclusive/exclusive bounds must lie below2^50");
  require(!opt.factors.empty()&&opt.factors.size()<=15,"factor count outside capability");
  require(opt.limits.divisors>=3&&opt.limits.divisors<=8192&&opt.limits.roots<=1000000&&opt.limits.seconds>0&&opt.limits.seconds<=3600,"unsupported resource limits");
  require(opt.sieve_bound==0||opt.sieve_bound==31||opt.sieve_bound==101||opt.sieve_bound==251,"supported sieve bounds:0,31,101,251");
  require(opt.body_min==0||opt.body_min==(U(1)<<53),"supported body minimum is0or2^53");
  require(opt.target_mode<=4&&opt.target_max_classes<=4096,"target mode/class capability");
  require(opt.target_mode||!opt.target_extra_prime,"extra norm prime requires experimental target mode");
  std::sort(opt.factors.begin(),opt.factors.end(),[](auto a,auto b){return a.p<b.p;});
  U R=1;size_t d=1;U previous=0;
  for(auto f:opt.factors){
   require(f.p>2&&(f.p&1)&&f.p!=previous&&f.e>0&&f.e<=31&&prime(f.p),"distinct proved odd factors and positive bounded exponents required");
   previous=f.p;for(unsigned e=0;e<f.e;e++){require(R<=(X_LIMIT-1)/f.p,"R exceeds supported range");R*=f.p;}
   require(d<=opt.limits.divisors/(2*f.e+1),"divisor limit exceeded: family incomplete");d*=2*f.e+1;
  }
  result.R=R;M=integer(R)*integer(R);D=d;words=(D+63)/64;
  result.endpoints=D;result.middle=(D-1)/2;
  result.pmin=std::max<U>(3,opt.x0/R+(opt.x0%R!=0));result.pmax=(opt.x1-1)/R;
  // Universal exponent-one theorem, common to reference and optimized modes.
  Z upper;mpz_sqrt(upper.get_mpz_t(),Z(2*M-1).get_mpz_t());result.pmax=std::min(result.pmax,uint64_exact(upper));
  if(result.pmin>result.pmax){result.whole_range_rejected=true;return;}
  std::vector<std::pair<Z,U>> rows{{Z(1),0}};
  for(size_t bit=0;bit<opt.factors.size();bit++){
   auto f=opt.factors[bit];std::vector<std::pair<Z,U>> next;next.reserve(rows.size()*(2*f.e+1));
   Z power=1;for(unsigned e=0;e<=2*f.e;e++,power*=integer(f.p))
    for(const auto&r:rows)next.emplace_back(r.first*power,r.second|((e>0&&e<2*f.e)?U(1)<<bit:0));
   rows=std::move(next);
  }
  std::sort(rows.begin(),rows.end(),[](const auto&a,const auto&b){return a.first<b.first;});
  for(const auto&row:rows){Z A=M/row.first,B=row.first;forms.push_back({A,B,B*B,-2*M,A*A,row.second,false});}
  for(size_t i=0;i<D;i++)square_lookup.emplace(forms[i].B*forms[i].B,i);
  for(size_t i=0;i<D;i++)if(forms[i].A<forms[i].B){
   const Form&f=forms[i];Z diff=f.B-f.A;forms.push_back({f.A,f.B,0,diff*diff,0,f.mask|(U(1)<<opt.factors.size()),true});
  }
  require(forms.size()==D+(D-1)/2,"partner layout count mismatch");
  if(opt.sieve_bound)for(unsigned p=5;p<=opt.sieve_bound;p+=4)if(prime(p)&&R%p){
   trial_primes.push_back(p);
   if(!opt.target_mode){
    std::vector<Bits> table(p,Bits(words));
    for(size_t k=0;k<D;k++){Z sq=forms[k].B*forms[k].B;unsigned r=mpz_fdiv_ui(sq.get_mpz_t(),p);table[r][k/64]|=U(1)<<(k%64);}
    residue_tables.emplace(p,std::move(table));
   }
  }
  if(opt.target_mode && result.pmin<result.R){
   std::vector<target_divisors::Factor> fs;std::vector<Z> labels;
   for(auto f:opt.factors)fs.push_back({f.p,f.e});
   for(size_t k=0;k<D;k++)labels.push_back(forms[k].B);
   target_divisors::Config cfg;cfg.max_classes=opt.target_max_classes;
   target_iterator=std::make_unique<target_divisors::Index>(fs,labels,opt.sieve_bound,cfg);
  }
  budget();
 }
 const Bits&allowed(U mask){
  auto found=support.find(mask);if(found!=support.end())return found->second;
  Bits bits(words);for(size_t k=0;k<D;k++)if(!(forms[k].mask&mask))bits[k/64]|=U(1)<<(k%64);
  return support.emplace(mask,std::move(bits)).first->second;
 }
 const std::vector<unsigned>&norm_primes(size_t i,size_t j){
  Z g;mpz_gcd(g.get_mpz_t(),forms[i].B.get_mpz_t(),forms[j].B.get_mpz_t());
  Z a=forms[i].B/g,b=forms[j].B/g,n=a*a+b*b;
  auto found=norm_cache.find(n);if(found!=norm_cache.end())return found->second;
  ++result.counts.trial_norms;std::vector<unsigned> odd;
  for(unsigned p:trial_primes){
   ++result.counts.trial_divisions;unsigned e=0;Z residual=n;
   while(mpz_divisible_ui_p(residual.get_mpz_t(),p)){mpz_divexact_ui(residual.get_mpz_t(),residual.get_mpz_t(),p);++e;}
   if(e&1)odd.push_back(p);
  }
  // Bounded cache eviction changes only reuse, never the accepted predicate.
  if(norm_cache.size()>=100000)norm_cache.clear();
  return norm_cache.emplace(std::move(n),std::move(odd)).first->second;
 }
 void apply_sieve(Bits&bits,size_t i,size_t j){
  if(trial_primes.empty())return;
  for(unsigned p:norm_primes(i,j)){
   auto found=residue_tables.find(p);
   if(found==residue_tables.end()){
    std::vector<Bits> table(p,Bits(words));
    for(size_t k=0;k<D;k++){unsigned r=mpz_fdiv_ui(forms[k].a.get_mpz_t(),p);table[r][k/64]|=U(1)<<(k%64);}
    found=residue_tables.emplace(p,std::move(table)).first;
   }
   const auto&table=found->second;
   const auto&a=table[mpz_fdiv_ui(forms[i].a.get_mpz_t(),p)];const auto&b=table[mpz_fdiv_ui(forms[j].a.get_mpz_t(),p)];
   for(size_t w=0;w<words;w++){U previous=bits[w];bits[w]&=a[w]|b[w];result.counts.sieve_rejected+=__builtin_popcountll(previous^bits[w]);}
  }
 }
 void accept_T(const Q&T,size_t i,size_t j,size_t k,U lo,U hi){
  if(T<=0||T<Q(integer(lo)*integer(lo))||T>Q(integer(hi)*integer(hi)))return;
  ++result.counts.rational_T;Z numerator,denominator;
  if(!square(T.get_num(),numerator)||!square(T.get_den(),denominator))return;
  ++result.counts.rational_P;Q p(numerator,denominator);p.canonicalize();
  if(opt.body_min){
   const Form&target=forms[k];Q doubled_body;
   if(target.middle)doubled_body=Q(target.A+target.B)*p;
   else doubled_body=Q(target.B)*T+Q(target.A);
   if(doubled_body<=Q(2*integer(opt.body_min))){++result.counts.body_root_pruned;return;}
  }
  std::string key=std::to_string(i)+","+std::to_string(j)+","+std::to_string(k)+":"+p.get_str();
  result.roots.insert(key);
  const auto leg=[&](size_t index){const Form&f=forms[index];Z raw;
   if(f.middle)raw=(f.B-f.A)*numerator*denominator;else raw=f.B*numerator*numerator-f.A*denominator*denominator;
   return raw<0?Z(-raw):raw;
  };
  Z y=leg(i),z=leg(j),c=leg(k);
  require(y*y+z*z==c*c,"root substitution failed");
  if(y==0||z==0){++result.counts.degenerate;budget();return;}
  // Every nondegenerate rational root is verified/preserved, even if its parameter
  // is outside the promised prime family. This can only add a true witness.
  Hit hit;Z x=2*integer(result.R)*numerator*denominator;
  require(verify({x,y,z},hit),"nondegenerate root failed original seven-length check");
  hit.R=result.R;
  if(denominator==1&&mpz_sizeinbase(numerator.get_mpz_t(),2)<=64){hit.P=uint64_exact(numerator);if((hit.P&1)&&result.R%hit.P&&prime(hit.P))++result.counts.prime_P;}
  require(bool(sink),"candidate callback required");sink(hit);throw Found();
 }
 void polynomial(size_t i,size_t j,size_t k,U lo,U hi,bool annulus){
  const Form&u=forms[i];const Form&v=forms[j];const Form&w=forms[k];
  Z a=u.a+v.a-w.a;
  if(annulus&&a!=1){++result.counts.coefficient_rejected;return;}
  Z b=u.b+v.b-w.b,c=u.c+v.c-w.c;
  if(a==0){require(b!=0||c!=0,"polynomial identity: family incomplete");if(b!=0){Q t(-c,b);t.canonicalize();accept_T(t,i,j,k,lo,hi);}return;}
  ++result.counts.discriminants;Z disc=b*b-4*a*c;
  if(disc<0){++result.counts.negative_discriminants;return;}
  Z s;if(!square(disc,s))return;++result.counts.square_discriminants;
  Q t(-b+s,2*a);t.canonicalize();accept_T(t,i,j,k,lo,hi);
  if(s!=0){Q other(-b-s,2*a);other.canonicalize();accept_T(other,i,j,k,lo,hi);}
 }
 void endpoints(U lo,U hi,bool annulus){
  if(lo>hi)return;
  Bits target_body(words);Z high_squared=integer(hi)*integer(hi),cut=2*integer(opt.body_min);
  for(size_t k=0;k<D;k++)if(!opt.body_min||forms[k].B*high_squared+forms[k].A>cut)target_body[k/64]|=U(1)<<(k%64);
  for(size_t i=0;i<D;i++)for(size_t j=i+1;j<D;j++){
   if(forms[i].mask&forms[j].mask)continue;
   pair_visit();Bits candidates(words);
   if(annulus&&opt.annulus){
    Z key=forms[i].a+forms[j].a-1;auto hit=square_lookup.find(key);
    if(hit==square_lookup.end()||hit->second<=j)continue;
    size_t k=hit->second;
    if(forms[k].mask&(forms[i].mask|forms[j].mask))continue;
    candidates[k/64]|=U(1)<<(k%64);++result.counts.annulus_joins;
   }else{
    candidates=allowed(forms[i].mask|forms[j].mask);
    const auto below=[](size_t stop,size_t base)->U{if(stop<=base)return 0;if(stop-base>=64)return ~U(0);return (U(1)<<(stop-base))-1;};
    for(size_t w=0;w<words;w++){U high=~below(j+1,w*64);U low=annulus?0:below(i,w*64);candidates[w]&=low|high;}
   }
   for(size_t w=0;w<words;w++){U before=candidates[w];candidates[w]&=target_body[w];result.counts.body_target_pruned+=__builtin_popcountll(before^candidates[w]);}
   if(target_iterator && !annulus){
    U before=result.target_counts.removed;
    target_iterator->filter(candidates,forms[i].B,forms[j].B,forms[i].mask|forms[j].mask,
                            opt.target_mode,opt.target_extra_prime,result.target_counts);
    result.counts.sieve_rejected+=result.target_counts.removed-before;
   }else apply_sieve(candidates,i,j);
   for(size_t w=0;w<words;w++)for(U word=candidates[w];word;word&=word-1){
    size_t k=w*64+__builtin_ctzll(word);template_visit();polynomial(i,j,k,lo,hi,annulus);
   }
  }
 }
 void mixed(U lo,U hi){
  if(lo>hi)return;
  std::vector<bool> target_body(forms.size(),true);Z high=integer(hi),high_squared=high*high,cut=2*integer(opt.body_min);
  if(opt.body_min)for(size_t k=0;k<forms.size();k++){
   const Form&f=forms[k];Z maximum=f.middle?Z((f.A+f.B)*high):Z(f.B*high_squared+f.A);target_body[k]=maximum>cut;
  }
  for(size_t i=0;i<D;i++)for(size_t j=i+1;j<D;j++){
   if(forms[i].mask&forms[j].mask)continue;
   pair_visit();
   for(size_t k=D;k<forms.size();k++)if(!(forms[k].mask&(forms[i].mask|forms[j].mask))){
    if(target_body[k]){template_visit(true);polynomial(i,j,k,lo,hi,false);}else ++result.counts.body_target_pruned;
    if(target_body[j]){template_visit(true);polynomial(i,k,j,lo,hi,false);}else ++result.counts.body_target_pruned;
    if(target_body[i]){template_visit(true);polynomial(j,k,i,lo,hi,false);}else ++result.counts.body_target_pruned;
   }
  }
 }
public:
 explicit Engine(Options options,std::function<void(const Hit&)> candidate_sink):opt(std::move(options)),sink(std::move(candidate_sink)){require(bool(sink),"durable candidate callback required before search");}
 const Result&state()const{return result;}
 Result run(){
  require(!started,"Engine is a single-use job object");started=true;
  start=std::chrono::steady_clock::now();cpu_start=thread_time();
  try{
   prepare();
   if(!result.whole_range_rejected){
    U below=std::min(result.pmax,result.R-1);
    endpoints(result.pmin,below,false);mixed(result.pmin,below);
    endpoints(std::max(result.pmin,result.R),result.pmax,true);
   }
   budget();result.complete=true;
  }catch(...){result.wall_seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();result.cpu_seconds=thread_time()-cpu_start;throw;}
  result.wall_seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();result.cpu_seconds=thread_time()-cpu_start;return result;
 }
};

enum class Dispatch {not_applicable,complete};
// Complete only for one fixed x whose supplied factorization has an outside
// exponent-one largest prime in the proved annulus. No factorization is hidden.
inline Dispatch fixed_x_annulus(U x,const std::vector<Factor>&factors,
                                const std::function<void(const Hit&)>&sink,Result*statistics=nullptr,Limits limits={},U body_min=0){
 require(x>=3&&(x&1)&&x<X_LIMIT-2,"fixed x outside supported domain");
 require(!factors.empty(),"missing factorization");
 require(body_min==0||body_min==(U(1)<<53),"unsupported fixed-x body minimum");
 auto fs=factors;std::sort(fs.begin(),fs.end(),[](auto a,auto b){return a.p<b.p;});
 U product=1,previous=0;
 for(auto f:fs){require(f.p>2&&(f.p&1)&&f.p!=previous&&f.e&&f.e<=31&&prime(f.p),"invalid fixed-x factorization");previous=f.p;
  for(unsigned e=0;e<f.e;e++){require(product<=x/f.p,"factorization product exceeds x");product*=f.p;}}
 require(product==x,"factorization product mismatch");
 if(fs.back().e!=1||fs.size()<2)return Dispatch::not_applicable;
 U p=fs.back().p,R=x/p;
 if(p<R||(__uint128_t)p*p>=2*(__uint128_t)R*R)return Dispatch::not_applicable;
 fs.pop_back();Options opt;opt.factors=fs;opt.x0=x;opt.x1=x+2;opt.annulus=true;opt.limits=limits;opt.body_min=body_min;
 Engine engine(opt,sink);Result result;
 try{result=engine.run();}catch(...){if(statistics)*statistics=engine.state();throw;}
 require(result.complete,"fixed x not complete");
 if(statistics)*statistics=std::move(result);
 return Dispatch::complete;
}
}
