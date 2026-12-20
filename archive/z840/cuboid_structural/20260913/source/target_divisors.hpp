#pragma once
// Exact target generation for endpoint discriminants only. No GPU dependency.
#include <gmpxx.h>
#include <algorithm>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <utility>
#include <vector>

namespace target_divisors {
using U=uint64_t;using Z=mpz_class;using Bits=std::vector<U>;
inline void need(bool v,const char*s){if(!v)throw std::runtime_error(s);}
inline Z z(U n){Z a;mpz_import(a.get_mpz_t(),1,1,sizeof(n),0,0,&n);return a;}
inline U u(const Z&a){need(a>=0&&mpz_sizeinbase(a.get_mpz_t(),2)<=64,"target integer exceeds64bits");U v=0;size_t count;mpz_export(&v,&count,1,sizeof(v),0,0,a.get_mpz_t());return v;}
inline U mul(U a,U b,U p){return U((__uint128_t)a*b%p);}
inline U pow(U a,U e,U p){U v=1;for(;e;e>>=1,a=mul(a,a,p))if(e&1)v=mul(v,a,p);return v;}
inline bool prime(U n){
 if(n<2)return false;
 for(U p:{2,3,5,7,11,13,17,19,23,29,31,37}){if(n==p)return true;if(n%p==0)return false;}
 U d=n-1;unsigned s=__builtin_ctzll(d);d>>=s;
 for(U a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){
  if(a%n==0)continue;
  U v=pow(a%n,d,n);if(v==1||v==n-1)continue;
  bool ok=false;for(unsigned j=1;j<s;j++){v=mul(v,v,n);if(v==n-1){ok=true;break;}}if(!ok)return false;
 }return true;
}
inline U mod(const Z&a,U p){static_assert(sizeof(unsigned long)>=sizeof(U),"64-bit GMP unsigned-long platform required");return mpz_fdiv_ui(a.get_mpz_t(),static_cast<unsigned long>(p));}
struct Factor {U p;unsigned e;};
struct Config {unsigned max_primes=3,max_classes=64,progression_cap=4096,cache_entries=32;size_t bit_cache_bytes=32u<<20;};
struct Stats {
 U calls=0,empty_inputs=0,norms=0,norm_cache_hits=0,trial_divisions=0,residual_prime_tests=0,extra_primes=0;
 U witness_primes=0,no_witness=0,bitset_calls=0,bitset_builds=0,bitset_cache_hits=0,scan_calls=0,scan_values=0;
 U iterator_calls=0,crt_classes=0,capacity_fallbacks=0,adaptive_fallbacks=0,allocation_fallbacks=0;
 U progression_calls=0,progression_values=0,mitm_calls=0,modulus_builds=0,modulus_cache_hits=0,half_queries=0;
 U generated_divisors=0,candidate_tests=0,removed=0,lenstra_threshold=0;
};
struct Half {Z value;U mask;};
struct ModulusIndex {std::vector<std::pair<Z,size_t>> right;std::vector<Z> left_inverse;};
struct SparseBits {std::map<U,Bits> rows;size_t bytes=0;};

class Index {
 U R=0;Z M;size_t D=0,words=0;Config config;std::vector<Z> targets;
 std::map<Z,size_t> target_index;std::vector<Half> left,right;
 std::vector<U> trial;
 std::map<Z,std::vector<U>> norm_cache;
 std::map<U,SparseBits> bit_cache;size_t bit_bytes=0;
 std::map<Z,ModulusIndex> modulus_cache;
 static std::vector<Half> half(const std::vector<std::pair<Factor,unsigned>>&fs){
  std::vector<Half> out{{Z(1),0}};
  for(const auto&item:fs){Factor f=item.first;unsigned bit=item.second;std::vector<Half> next;Z power=1;
   for(unsigned e=0;e<=2*f.e;++e,power*=z(f.p))for(const auto&h:out)next.push_back({h.value*power,h.mask|((e&&e<2*f.e)?U(1)<<bit:0)});
   out=std::move(next);
  }return out;
 }
 const std::vector<U>&witnesses(const Z&A,const Z&B,bool extra,Stats&st){
  Z g;mpz_gcd(g.get_mpz_t(),A.get_mpz_t(),B.get_mpz_t());Z a=A/g,b=B/g,n=a*a+b*b;
  // Each Index is used under one extra-prime policy; include it in the key
  // anyway so callers can switch modes in a unit control safely.
  Z key=2*n+unsigned(extra);auto f=norm_cache.find(key);if(f!=norm_cache.end()){++st.norm_cache_hits;return f->second;}
  ++st.norms;std::vector<U> out;Z residual=n;
  while(mpz_even_p(residual.get_mpz_t()))mpz_divexact_ui(residual.get_mpz_t(),residual.get_mpz_t(),2);
  for(U p:trial){++st.trial_divisions;unsigned e=0;Z pp=z(p);
   while(mpz_divisible_p(residual.get_mpz_t(),pp.get_mpz_t())){mpz_divexact(residual.get_mpz_t(),residual.get_mpz_t(),pp.get_mpz_t());++e;}
   if(e&1)out.push_back(p);
  }
  if(extra&&residual>1&&mpz_sizeinbase(residual.get_mpz_t(),2)<=64){
   U p=u(residual);++st.residual_prime_tests;
   if(p>2&&R%p&&prime(p)){out.push_back(p);++st.extra_primes;}
  }
  std::sort(out.begin(),out.end());out.erase(std::unique(out.begin(),out.end()),out.end());st.witness_primes+=out.size();
  if(norm_cache.size()>=100000)norm_cache.clear();
  return norm_cache.emplace(std::move(key),std::move(out)).first->second;
 }
 const SparseBits&bits(U p,Stats&st){
  auto found=bit_cache.find(p);if(found!=bit_cache.end()){++st.bitset_cache_hits;return found->second;}
  ++st.bitset_builds;SparseBits table;
  for(size_t k=0;k<D;k++){U t=mod(targets[k],p),r=mul(t,t,p);auto f=table.rows.find(r);
   if(f==table.rows.end())f=table.rows.emplace(r,Bits(words)).first;
   f->second[k/64]|=U(1)<<(k%64);
  }
  table.bytes=table.rows.size()*(words*sizeof(U)+sizeof(U)+48);
  // Clearing caches never removes a candidate. One table is at most about9MiB
  // at the hard8192-divisor bound, even when every residue is distinct.
  if(bit_cache.size()>=config.cache_entries||bit_bytes+table.bytes>config.bit_cache_bytes){bit_cache.clear();bit_bytes=0;}
  bit_bytes+=table.bytes;return bit_cache.emplace(p,std::move(table)).first->second;
 }
 void bitset_filter(Bits&out,const Z&A,const Z&B,const std::vector<U>&ps,Stats&st){
  ++st.bitset_calls;
  for(U p:ps){const auto&t=bits(p,st);U a=mod(A,p),b=mod(B,p);auto ia=t.rows.find(mul(a,a,p)),ib=t.rows.find(mul(b,b,p));
   for(size_t w=0;w<words;w++)out[w]&=(ia==t.rows.end()?0:ia->second[w])|(ib==t.rows.end()?0:ib->second[w]);
  }
 }
 const ModulusIndex&index(const Z&S,Stats&st){
  auto found=modulus_cache.find(S);if(found!=modulus_cache.end()){++st.modulus_cache_hits;return found->second;}
  ++st.modulus_builds;ModulusIndex row;
  for(size_t j=0;j<right.size();j++)row.right.emplace_back(right[j].value%S,j);
  std::sort(row.right.begin(),row.right.end(),[](const auto&a,const auto&b){return a.first<b.first;});
  for(const auto&l:left){Z inverse;need(mpz_invert(inverse.get_mpz_t(),l.value.get_mpz_t(),S.get_mpz_t())!=0,"noninvertible target half: invalid witness");row.left_inverse.push_back(std::move(inverse));}
  if(modulus_cache.size()>=config.cache_entries)modulus_cache.clear();
  return modulus_cache.emplace(S,std::move(row)).first->second;
 }
 bool classes(const Z&A,const Z&B,const std::vector<U>&ps,Z&S,std::vector<Z>&residues,Stats&st){
  std::vector<U> selected=ps;std::sort(selected.rbegin(),selected.rend());S=1;residues={Z(0)};
  unsigned used=0;
  for(U p:selected){
   if(used>=config.max_primes)break;
   if(residues.size()>config.max_classes/4)break;
   U a=mod(A,p),b=mod(B,p);std::vector<U> roots{a,a?p-a:0,b,b?p-b:0};std::sort(roots.begin(),roots.end());roots.erase(std::unique(roots.begin(),roots.end()),roots.end());
   need(a&&b&&roots.size()==4,"certified norm witness has invalid roots");
   Z pp=z(p),inverse;need(mpz_invert(inverse.get_mpz_t(),S.get_mpz_t(),pp.get_mpz_t())!=0,"repeated CRT witness prime");
   std::vector<Z> next;next.reserve(residues.size()*roots.size());
   for(const auto&r:residues)for(U v:roots){Z step=(z(v)-r)*inverse%pp;if(step<0)step+=pp;next.push_back(r+S*step);}
   S*=pp;residues=std::move(next);++used;
   if(S>=M)break;
  }
  if(!used){++st.capacity_fallbacks;return false;}
  std::sort(residues.begin(),residues.end());need(std::adjacent_find(residues.begin(),residues.end())==residues.end(),"duplicate CRT residue");
  st.crt_classes+=residues.size();if(S*S*S>M)++st.lenstra_threshold;return true;
 }
 bool satisfies(const Z&value,const Z&A,const Z&B,const std::vector<U>&ps)const{
  for(U p:ps){U k=mod(value,p),a=mod(A,p),b=mod(B,p);if(mul(k,k,p)!=mul(a,a,p)&&mul(k,k,p)!=mul(b,b,p))return false;}
  return true;
 }
 void scan_filter(Bits&out,const Z&A,const Z&B,const std::vector<U>&ps,Stats&st){
  ++st.scan_calls;
  for(size_t w=0;w<words;w++)for(U v=out[w];v;v&=v-1){unsigned bit=__builtin_ctzll(v);++st.scan_values;
   if(!satisfies(targets[w*64+bit],A,B,ps))out[w]&=~(U(1)<<bit);
  }
 }
 void iterator_filter(Bits&out,const Z&A,const Z&B,const std::vector<U>&ps,U support_mask,unsigned mode,Stats&st){
  ++st.iterator_calls;Z S;std::vector<Z> residues;
  if(!classes(A,B,ps,S,residues,st)){bitset_filter(out,A,B,ps,st);return;}
  size_t remaining=0;for(U w:out)remaining+=__builtin_popcountll(w);
  if(mode==3&&remaining<=32){++st.adaptive_fallbacks;
   bool uncached=std::any_of(ps.begin(),ps.end(),[&](U p){return bit_cache.find(p)==bit_cache.end();});
   if(uncached)scan_filter(out,A,B,ps,st);else bitset_filter(out,A,B,ps,st);return;
  }
  Bits keep(words);
  auto accept=[&](const Z&value){
   ++st.generated_divisors;auto f=target_index.find(value);need(f!=target_index.end(),"generated value is not an actual target divisor");size_t k=f->second;
   if(!(out[k/64]>>(k%64)&1))return;
   ++st.candidate_tests;if(satisfies(value,A,B,ps))keep[k/64]|=U(1)<<(k%64);
  };
  Z progression_work=z(residues.size())*((M-1)/S+1);
  if(progression_work<=z(config.progression_cap)&&progression_work<=z(left.size()*residues.size())){
   ++st.progression_calls;
   for(const auto&r:residues)for(Z v=r==0?S:r;v<=M;v+=S){++st.progression_values;auto f=target_index.find(v);if(f!=target_index.end())accept(v);}
  }else{
   ++st.mitm_calls;const auto&table=index(S,st);
   for(size_t i=0;i<left.size();i++){
    if(left[i].mask&support_mask)continue;
    for(const auto&r:residues){++st.half_queries;Z desired=r*table.left_inverse[i]%S;
     auto f=std::lower_bound(table.right.begin(),table.right.end(),desired,[](const auto&a,const Z&b){return a.first<b;});
     for(;f!=table.right.end()&&f->first==desired;++f){const auto&h=right[f->second];if(!(h.mask&support_mask))accept(left[i].value*h.value);}
    }
   }
  }
  out=std::move(keep);
 }
public:
 Index(std::vector<Factor> fs,const std::vector<Z>&ordered_targets,unsigned trial_bound,Config cfg={}):config(cfg),targets(ordered_targets){
  need(config.max_primes<=8&&config.max_classes<=4096&&config.progression_cap<=100000&&config.cache_entries>=1&&config.cache_entries<=128,"unsupported iterator resources");
  need(trial_bound<=251,"bounded trial range required");need(!fs.empty()&&fs.size()<=15,"target factorization size");
  R=1;size_t expected=1;U previous=0;std::vector<std::pair<Factor,unsigned>> axes;
  for(unsigned i=0;i<fs.size();i++){auto f=fs[i];need(f.p>2&&f.p>previous&&prime(f.p)&&f.e>0&&f.e<=31,"target factorization invalid");previous=f.p;
   for(unsigned j=0;j<f.e;j++){need(R<=((U(1)<<50)-1)/f.p,"target R exceeds2^50");R*=f.p;}
   need(expected<=8192/(2*f.e+1),"target divisor capacity");expected*=2*f.e+1;axes.push_back({f,i});
  }
  M=z(R)*z(R);D=targets.size();words=(D+63)/64;need(D==expected&&std::is_sorted(targets.begin(),targets.end()),"target list count/order mismatch");
  for(size_t i=0;i<D;i++){need(targets[i]>0&&M%targets[i]==0,"target list contains nondivisor");need(target_index.emplace(targets[i],i).second,"duplicate target label");}
  std::sort(axes.begin(),axes.end(),[](auto a,auto b){return a.first.e>b.first.e;});
  std::vector<std::pair<Factor,unsigned>> a,b;size_t na=1,nb=1;
  for(auto f:axes)if(na<=nb){a.push_back(f);na*=2*f.first.e+1;}else{b.push_back(f);nb*=2*f.first.e+1;}
  left=half(a);right=half(b);if(left.size()>right.size())left.swap(right);
  need(left.size()*right.size()==D,"target half count mismatch");
  for(unsigned p=5;p<=trial_bound;p+=4)if(R%p&&prime(p))trial.push_back(p);
 }
 size_t left_size()const{return left.size();}size_t right_size()const{return right.size();}
 // mode1: sparse cached bitsets, mode2: exact CRT/MITM, mode3: bounded adaptive,
 // mode4: scan only the already retained target labels (a simple strong baseline).
 // A,B are actual endpoint-divisor labels. Caller retains its original support,
 // ordering and body predicates in inout. This function never touches mixed forms.
 void filter(Bits&inout,const Z&A,const Z&B,U support_mask,unsigned mode,bool extra,Stats&st){
  need(mode>=1&&mode<=4&&inout.size()==words&&target_index.count(A)&&target_index.count(B)&&A!=B,"invalid target filter input");
  if(D%64)need((inout.back()>>(D%64))==0,"target bits outside complete divisor list");
  need(!(support_mask>>15),"support mask exceeds target factor domain");++st.calls;
  size_t before=0;for(U v:inout)before+=__builtin_popcountll(v);if(!before){++st.empty_inputs;return;}
  const auto&ps=witnesses(A,B,extra,st);if(ps.empty()){++st.no_witness;return;}
  if(mode==1)bitset_filter(inout,A,B,ps,st);
  else if(mode==4)scan_filter(inout,A,B,ps,st);
  else{
   // A failed iterator has not committed a partial result. Preserve the input
   // and use the exact same witnessed-prime predicate via the cached baseline.
   try{iterator_filter(inout,A,B,ps,support_mask,mode,st);}
   catch(const std::bad_alloc&){++st.allocation_fallbacks;modulus_cache.clear();bit_cache.clear();bit_bytes=0;scan_filter(inout,A,B,ps,st);}
  }
  size_t after=0;for(U v:inout)after+=__builtin_popcountll(v);need(after<=before,"target filter enlarged candidate list");st.removed+=before-after;
 }
};
} // namespace target_divisors
