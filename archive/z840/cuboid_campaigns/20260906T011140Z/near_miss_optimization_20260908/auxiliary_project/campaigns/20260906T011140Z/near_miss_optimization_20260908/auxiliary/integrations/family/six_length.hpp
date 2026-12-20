#pragma once
// Exact auxiliary tests only. No statement about an unexamined search interval.
#include <gmpxx.h>
#include <algorithm>
#include <array>
#include <cstddef>
#include <functional>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace six_length {
using Z=mpz_class;
enum class Kind {body=0,face=1,edge=2};
enum class Status {passed=0,rejected=1,invalid=2,incomplete=3};
struct Error:std::runtime_error {Status status;Error(Status s,const char*m):std::runtime_error(m),status(s){}};
inline void valid(bool v,const char*m){if(!v)throw Error(Status::invalid,m);}
inline void invariant(bool v,const char*m){if(!v)throw Error(Status::incomplete,m);}
struct BodyKnown {Z a,b,c,dab,dac,dbc;};
struct FaceKnown {Z a,b,c,dac,dbc,body;}; // missing face dab
struct EdgeKnown {Z a,b,dua,dub,dab,body;}; // missing edge u
struct Known {Kind kind;std::array<Z,6> values;};
inline Known known(const BodyKnown&v){return{Kind::body,{v.a,v.b,v.c,v.dab,v.dac,v.dbc}};}
inline Known known(const FaceKnown&v){return{Kind::face,{v.a,v.b,v.c,v.dac,v.dbc,v.body}};}
inline Known known(const EdgeKnown&v){return{Kind::edge,{v.a,v.b,v.dua,v.dub,v.dab,v.body}};}
inline Z gcd(const Z&a,const Z&b){Z r;mpz_gcd(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());return r;}
inline bool exact_square(const Z&n,Z&root){
 if(n<0||!mpz_perfect_square_p(n.get_mpz_t()))return false;
 mpz_sqrt(root.get_mpz_t(),n.get_mpz_t());return root*root==n;
}
struct Options {bool strip=false;unsigned prime_bound=0;size_t max_bits=65536;};
struct Witness {std::array<Z,3> edges;std::array<Z,4> diagonals;}; // ab,ac,bc,body
struct Found:std::exception {const char*what()const noexcept override{return"verified auxiliary witness preserved; stop";}};
struct Prepared {
 Known input;
 Z norm;
 std::array<Z,6> squared;
 std::array<std::pair<unsigned,unsigned>,3> pairs;
 unsigned pair_count=0;
};
struct Result {
 Status status=Status::incomplete;
 const char*reason="not evaluated";
 Z norm=0,reduced_norm=0,G=1;
 unsigned rejecting_prime=0;
 bool exact_test=false;
};

inline void check_limits(const Options&o){
 valid(o.max_bits>=16&&o.max_bits<=1000000,"supported bit limit is16..1000000");
 valid(o.prime_bound==0||(o.prime_bound>=3&&o.prime_bound<=131),"supported prime bound is0or3..131");
}
inline Prepared prepare(const Known&input,const Options&options){
 check_limits(options);Prepared p;p.input=input;Z content=0;
 valid(input.kind==Kind::body||input.kind==Kind::face||input.kind==Kind::edge,"unknown six-length class");
 for(size_t i=0;i<6;++i){
  valid(input.values[i]>0,"six known lengths must be positive integers");
  if(mpz_sizeinbase(input.values[i].get_mpz_t(),2)>options.max_bits)throw Error(Status::incomplete,"known length exceeds bit capability");
  content=gcd(content,input.values[i]);p.squared[i]=input.values[i]*input.values[i];
 }
 valid(content==1,"six known lengths must be primitive; normalize explicitly first");
 const auto&s=p.squared;
 if(input.kind==Kind::body){
  valid(s[0]+s[1]==s[3]&&s[0]+s[2]==s[4]&&s[1]+s[2]==s[5],"body input face identity mismatch");
  p.norm=s[0]+s[1]+s[2];p.pairs={{{0,5},{1,4},{2,3}}};p.pair_count=3;
 }else if(input.kind==Kind::face){
  valid(s[0]+s[2]==s[3]&&s[1]+s[2]==s[4]&&s[0]+s[1]+s[2]==s[5],"face input known identity mismatch");
  p.norm=s[0]+s[1];p.pairs={{{0,1},{5,2},{0,0}}};p.pair_count=2;
 }else{
  p.norm=s[2]-s[0];
  valid(p.norm>0&&s[3]-s[1]==p.norm&&s[4]==s[0]+s[1]&&s[5]==p.norm+s[4],"edge input known identity or positivity mismatch");
  p.pairs={{{2,0},{3,1},{5,4}}};p.pair_count=3;
 }
 invariant(p.norm>0,"missing norm positivity invariant");return p;
}
inline Known normalize(Known v){
 Z content=0;for(const Z&x:v.values){valid(x>0,"normalization needs positive known lengths");content=gcd(content,x);}
 for(Z&x:v.values)x/=content;
 return v;
}
inline Z square_factor(const Prepared&p){
 std::array<Z,3> hs;Z G=1;
 for(unsigned i=0;i<p.pair_count;++i){
  auto indices=p.pairs[i];hs[i]=gcd(p.input.values[indices.first],p.input.values[indices.second]);
  for(unsigned j=0;j<i;++j)invariant(gcd(hs[i],hs[j])==1,"primitive cyclic gcd disjointness failed");
  G*=hs[i];
 }
 const Z G2=G*G;invariant(mpz_divisible_p(p.norm.get_mpz_t(),G2.get_mpz_t()),"cyclic gcd square does not divide norm");return G;
}

class PrimeSquares {
 struct Table {unsigned prime,modulus;std::vector<unsigned char> squares;};
 std::vector<Table> tables;
public:
 explicit PrimeSquares(unsigned bound=0){
  valid(bound==0||(bound>=3&&bound<=131),"unsupported prime-square table bound");
  for(unsigned p=3;p<=bound;p+=2){bool prime=true;for(unsigned d=2;d*d<=p;++d)if(p%d==0){prime=false;break;}
   if(!prime)continue;
   unsigned q=p*p;Table t{p,q,std::vector<unsigned char>(q)};
   for(unsigned k=0;k<q;++k)t.squares[(static_cast<unsigned long long>(k)*k)%q]=1;
   tables.push_back(std::move(t));
  }
 }
 unsigned reject(const Z&n)const{
  invariant(n>=0,"negative norm passed to prime-square sieve");
  for(const auto&t:tables)if(!t.squares[mpz_fdiv_ui(n.get_mpz_t(),t.modulus)])return t.prime;
  return 0;
 }
 size_t size()const{return tables.size();}
};

inline bool verify_witness(const Witness&w){
 for(const Z&e:w.edges)if(e<=0)return false;
 for(const Z&d:w.diagonals)if(d<=0)return false;
 const auto&e=w.edges;const auto&d=w.diagonals;
 return e[0]*e[0]+e[1]*e[1]==d[0]*d[0]&&e[0]*e[0]+e[2]*e[2]==d[1]*d[1]&&
        e[1]*e[1]+e[2]*e[2]==d[2]*d[2]&&e[0]*e[0]+e[1]*e[1]+e[2]*e[2]==d[3]*d[3];
}
inline Witness reconstruct(const Prepared&p,const Z&missing){
 const auto&v=p.input.values;Witness w;
 if(p.input.kind==Kind::body)w={{v[0],v[1],v[2]},{v[3],v[4],v[5],missing}};
 else if(p.input.kind==Kind::face)w={{v[0],v[1],v[2]},{missing,v[3],v[4],v[5]}};
 else w={{missing,v[0],v[1]},{v[2],v[3],v[4],v[5]}};
 invariant(verify_witness(w),"independent seven-length reconstruction failed");return w;
}

class Checker {
 Options options;
 PrimeSquares sieve;
 Result filter_prepared(const Prepared&p)const{
  Result r;r.norm=p.norm;r.G=options.strip?square_factor(p):Z(1);
  r.reduced_norm=r.norm/(r.G*r.G);r.rejecting_prime=sieve.reject(r.reduced_norm);
  r.status=r.rejecting_prime?Status::rejected:Status::passed;
  r.reason=r.rejecting_prime?"prime-square obstruction":"necessary conditions passed";return r;
 }
public:
 explicit Checker(Options o={}):options(o),sieve(o.prime_bound){check_limits(options);}
 Result screen(const Known&v)const{
  try{return filter_prepared(prepare(v,options));}
  catch(const Error&e){Result r;r.status=e.status;r.reason=e.status==Status::invalid?"invalid input or options":"capability/invariant incomplete";return r;}
  catch(const std::bad_alloc&){Result r;r.reason="allocation incomplete";return r;}
 }
 // The mandatory sink must durably preserve a Witness or throw. A real positive
 // result never returns: callback failure propagates; success throws Found.
 Result evaluate(const Known&v,const std::function<void(const Witness&)>&sink)const{
  valid(bool(sink),"durable witness callback required before evaluation");
  Prepared p;Result r;
  try{p=prepare(v,options);r=filter_prepared(p);}
  catch(const Error&e){r.status=e.status;r.reason=e.status==Status::invalid?"invalid six-length input":"capability/invariant incomplete";return r;}
  catch(const std::bad_alloc&){r.reason="allocation incomplete";return r;}
  if(r.status!=Status::passed)return r;
  r.exact_test=true;Z missing;
  if(!exact_square(r.reduced_norm,missing)){r.status=Status::rejected;r.reason="exact nonsquare";return r;}
  missing*=r.G;Witness w=reconstruct(p,missing);sink(w);throw Found();
 }
 const Options&config()const{return options;}
 Result screen(const BodyKnown&v)const{return screen(known(v));}
 Result screen(const FaceKnown&v)const{return screen(known(v));}
 Result screen(const EdgeKnown&v)const{return screen(known(v));}
 Result evaluate(const BodyKnown&v,const std::function<void(const Witness&)>&sink)const{return evaluate(known(v),sink);}
 Result evaluate(const FaceKnown&v,const std::function<void(const Witness&)>&sink)const{return evaluate(known(v),sink);}
 Result evaluate(const EdgeKnown&v,const std::function<void(const Witness&)>&sink)const{return evaluate(known(v),sink);}
};

inline Known reciprocal_body(const Known&v,const Options&o={}){
 valid(v.kind==Kind::body,"reciprocal closure is defined here only for Euler bricks");
 (void)prepare(v,o);const auto&x=v.values;
 Known result=known(BodyKnown{x[1]*x[2],x[0]*x[2],x[0]*x[1],x[2]*x[3],x[1]*x[4],x[0]*x[5]});
 result=normalize(std::move(result));(void)prepare(result,o);return result;
}
inline std::array<Z,3> body_key(const Known&v){
 valid(v.kind==Kind::body,"body key requires Euler brick");std::array<Z,3> r{v.values[0],v.values[1],v.values[2]};std::sort(r.begin(),r.end());return r;
}
struct ClosureResult {Result original,image;bool duplicate=false;};
inline ClosureResult reciprocal_closure(const Known&seed,const Checker&checker,
 const std::function<void(const Witness&)>&sink,
 const std::function<void(const Known&,const Result&,bool)>&ledger){
 valid(bool(ledger),"separate auxiliary closure ledger callback required");
 ClosureResult out;out.original=checker.evaluate(seed,sink);ledger(seed,out.original,false);
 if(out.original.status!=Status::rejected)return out;
 Known image=reciprocal_body(seed,checker.config());out.duplicate=body_key(seed)==body_key(image);
 if(out.duplicate){out.image=out.original;return out;}
 out.image=checker.evaluate(image,sink);ledger(image,out.image,true);return out;
}
} // namespace six_length
