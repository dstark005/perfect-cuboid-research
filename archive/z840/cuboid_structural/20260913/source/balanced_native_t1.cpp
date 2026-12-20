// Isolated GMP translation of balanced_search.py. Never included by live code.
#include "family_engine.hpp"
#include <cerrno>
#include <charconv>
#include <cmath>
#include <cstdio>
#include <fcntl.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <sys/stat.h>
#include <unistd.h>
using cuboid_family::Z;
using cuboid_family::Q;
using cuboid_family::U;
using cuboid_family::Factor;
using cuboid_family::integer;
using cuboid_family::require;
using cuboid_family::square;
using cuboid_family::prime;
using cuboid_family::uint64_exact;

static Z floor_div(const Z&a,const Z&b){Z r;mpz_fdiv_q(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());return r;}
static Z ceil_div(const Z&a,const Z&b){Z r;mpz_cdiv_q(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());return r;}
static Z zgcd(const Z&a,const Z&b){Z r;mpz_gcd(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());return r;}
static Z absolute(const Z&a){return a<0?Z(-a):a;}
static std::string quote(const std::string&s){std::ostringstream o;o<<'"';for(char c:s){if(c=='"'||c=='\\')o<<'\\';o<<c;}o<<'"';return o.str();}
static U number(const std::string&s){U n=0;auto r=std::from_chars(s.data(),s.data()+s.size(),n);require(!s.empty()&&r.ec==std::errc()&&r.ptr==s.data()+s.size(),"strict uint64 argument required");return n;}
static std::vector<Factor> parse_factors(const std::string&s){std::vector<Factor> fs;size_t at=0;while(at<s.size()){size_t end=s.find(',',at);if(end==std::string::npos)end=s.size();auto term=s.substr(at,end-at);auto colon=term.find(':');require(colon!=std::string::npos,"factor syntax p:e required");U e=number(term.substr(colon+1));require(e>0&&e<=UINT_MAX,"positive exponent capability");fs.push_back({number(term.substr(0,colon)),unsigned(e)});at=end+1;}return fs;}
struct Options{std::vector<Factor> fs;U ratio=2,lo=0,hi=0,max_work=20000000,max_divisors=10000;double seconds=120;bool have_lo=false,have_hi=false,audit=false,canonical=false;std::string candidate_log;};
struct Found{};

class Search{
 Options opt;std::vector<Factor> fs;Z m=1,M;U lo=0,hi=0,requested_hi=0;
 std::vector<Z> labels,squares,constants;std::vector<U> masks;
 std::map<Z,size_t> by_constant;std::map<Z,Z> middle;
 std::map<U,bool> prime_cache;std::map<std::string,U> counts;
 std::map<std::string,std::vector<std::string>> audit;
 std::chrono::steady_clock::time_point started;std::string alpha="null";
 double elapsed()const{return std::chrono::duration<double>(std::chrono::steady_clock::now()-started).count();}
 void visit(const char*key){++counts[key];U work=++counts["work"];require(work<=opt.max_work,"work budget exceeded: incomplete");if(!(work&1023))require(elapsed()<=opt.seconds,"time budget exceeded: incomplete");}
 void event(const char*key,const std::string&row){if(!opt.audit)return;require(audit[key].size()<1000000,"audit capacity exceeded: incomplete");audit[key].push_back(row);}
 std::vector<Z> known_divisors(Z n){std::vector<Z> out{Z(1)};for(auto f:fs){std::vector<Z> powers{Z(1)};while(mpz_divisible_ui_p(n.get_mpz_t(),f.p)){mpz_divexact_ui(n.get_mpz_t(),n.get_mpz_t(),f.p);powers.push_back(powers.back()*integer(f.p));}std::vector<Z> next;for(const auto&a:out)for(const auto&b:powers)next.push_back(a*b);out=std::move(next);}require(n==1,"known divisor has unknown prime support");std::sort(out.begin(),out.end());return out;}
 bool eligible(const Z&p){if(p<integer(lo)||p>integer(hi)||mpz_even_p(p.get_mpz_t())||mpz_divisible_p(m.get_mpz_t(),p.get_mpz_t()))return false;U n=uint64_exact(p);auto it=prime_cache.find(n);if(it==prime_cache.end()){visit("primality_tests");it=prime_cache.emplace(n,prime(n)).first;}return it->second;}
 std::vector<Q> roots(const Z&a,const Z&b,const Z&c){if(a==0){if(b!=0){Q t(-c,b);t.canonicalize();return {t};}require(c!=0,"identically zero polynomial needs separate family");return {};}
  Z disc=b*b-4*a*c,r;if(!square(disc,r))return {};std::set<Q> values;Q t(-b-r,2*a);t.canonicalize();values.insert(t);Q v(-b+r,2*a);v.canonicalize();values.insert(v);return {values.begin(),values.end()};}
 void persist(const Z&p,const Z&y,const Z&z,const Z&w,const std::string&source){
  require(y>0&&z>0&&w>0&&y!=z&&y!=w&&z!=w,"degenerate putative hit");require(y*y+z*z==w*w,"partner equality failed");
  require(zgcd(zgcd(Z(m*p),y),z)==1,"structural reconstruction is not primitive");cuboid_family::Hit hit;require(cuboid_family::verify({m*p,y,z},hit),"original four square identities failed");
  std::ostringstream rec;rec<<"{\"type\":\"VERIFIED_CANDIDATE\",\"m\":"<<quote(m.get_str())<<",\"p\":"<<quote(p.get_str())<<",\"source\":"<<source<<",\"edges\":[";
  for(int i=0;i<3;i++){if(i)rec<<',';rec<<quote(hit.edges[i].get_str());}rec<<"],\"diagonals_xy_xz_yz_body\":[";for(int i=0;i<4;i++){if(i)rec<<',';rec<<quote(hit.diagonals[i].get_str());}rec<<"]}";
  const std::string text=rec.str()+"\n";std::cerr<<text<<std::flush;
  require(!opt.candidate_log.empty(),"verified candidate printed but no persistence path supplied");
  int fd=open(opt.candidate_log.c_str(),O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK,0600);require(fd>=0,"candidate log open failed; stderr retained");struct stat st{};require(fstat(fd,&st)==0&&S_ISREG(st.st_mode),"candidate log must be regular; stderr retained");
  size_t done=0;while(done<text.size()){ssize_t n=write(fd,text.data()+done,text.size()-done);if(n<0&&errno==EINTR)continue;require(n>0,"candidate write failed; stderr retained");done+=size_t(n);}require(fsync(fd)==0,"candidate fsync failed; stderr retained");require(close(fd)==0,"candidate close failed");size_t slash=opt.candidate_log.find_last_of('/');std::string parent=slash==std::string::npos?".":(slash==0?"/":opt.candidate_log.substr(0,slash));int dir=open(parent.c_str(),O_RDONLY|O_DIRECTORY|O_CLOEXEC);require(dir>=0,"candidate directory open failed");require(fsync(dir)==0,"candidate directory fsync failed");require(close(dir)==0,"candidate directory close failed");std::cout<<text<<std::flush;throw Found{};
 }
 void mixed_join(const char*kind,const Z&p,const Z&r,const Z&s,const Z&h){
  Z a=h*r,b=h*s;size_t i=by_constant.at(a),j=by_constant.at(b);require(!(masks[i]&masks[j]),"unitary content pair primitivity failed");visit("mixed_content_joins");
  {std::ostringstream row;row<<'['<<quote(kind)<<','<<p<<','<<a<<','<<b<<']';event("mixed_content_seeds",row.str());}
  Z pp=p*p,E=M*pp/a-a,F=M*pp/b-b;bool isD=kind[0]=='D';Z norm=isD?Z(E*E+F*F):absolute(Z(E*E-F*F));require(mpz_divisible_p(norm.get_mpz_t(),pp.get_mpz_t()),"prime-square divisibility failed");Z K=norm/pp;auto it=middle.find(K);if(it==middle.end())return;Z label=it->second;size_t k=by_constant.at(label);if(masks[k]&(masks[i]|masks[j]))return;if(K==0)return;visit("exact_middle_label_joins");Z G=p*(M/label-label);std::ostringstream source;source<<'['<<quote(kind)<<','<<a<<','<<b<<','<<label<<']';
  if(isD)persist(p,absolute(E)/2,absolute(F)/2,G/2,source.str());else if(E*E<F*F)persist(p,absolute(E)/2,G/2,absolute(F)/2,source.str());else persist(p,absolute(F)/2,G/2,absolute(E)/2,source.str());
 }
 void prepare(){
  require(std::isfinite(opt.seconds)&&opt.seconds>0&&opt.seconds<=3600,"positive bounded seconds required");require(opt.max_divisors>=1&&opt.max_divisors<=10000,"divisor budget capability1..10000");
  require(!opt.candidate_log.empty(),"explicit candidate-log path required before search");
  fs=opt.fs;std::sort(fs.begin(),fs.end(),[](auto a,auto b){return a.p<b.p;});require(!fs.empty()&&fs.size()<64,"nonempty bounded factorization required");U previous=0,D=1;
  for(auto f:fs){require(f.p>2&&(f.p&1)&&f.p!=previous&&f.e>0&&prime(f.p),"distinct certified odd prime factors required");previous=f.p;require(2*U(f.e)+1<=opt.max_divisors&&D<=opt.max_divisors/(2*U(f.e)+1),"divisor budget exceeded");D*=2*U(f.e)+1;Z power;mpz_ui_pow_ui(power.get_mpz_t(),f.p,f.e);m*=power;}
  M=m*m;std::vector<std::pair<Z,U>> rows{{Z(1),0}};
  for(size_t bit=0;bit<fs.size();bit++){auto f=fs[bit];std::vector<std::pair<Z,U>> next;Z power=1;for(unsigned e=0;e<=2*f.e;e++,power*=integer(f.p))for(const auto&r:rows)next.emplace_back(r.first*power,r.second|((e>0&&e<2*f.e)?U(1)<<bit:0));rows=std::move(next);}
  std::sort(rows.begin(),rows.end());for(const auto&r:rows){size_t index=labels.size();labels.push_back(r.first);masks.push_back(r.second);squares.push_back(r.first*r.first);constants.push_back(M/r.first);by_constant.emplace(constants.back(),index);if(r.first<m){Z diff=M/r.first-r.first;middle.emplace(diff*diff,r.first);}}
  require(opt.ratio>=1,"ratio must be positive");Z low=opt.have_lo?integer(opt.lo):ceil_div(m,integer(opt.ratio));if(low<3)low=3;
  Z bound;mpz_sqrt(bound.get_mpz_t(),Z(2*M-1).get_mpz_t());Z requested=opt.have_hi?integer(opt.hi):bound;requested_hi=uint64_exact(requested);require(requested>=low,"empty or reversed requested interval");
  if(opt.canonical)for(auto f:fs)if(f.e==1&&low<=integer(f.p))low=integer(f.p)+1;lo=uint64_exact(low);hi=uint64_exact(std::min(requested,bound));
  for(auto key:{"A_templates","A_rational_roots","B_ratio_prime_seeds","D_ratio_prime_seeds","mixed_content_seeds"})audit[key]={};
 }
public:
 explicit Search(Options o):opt(std::move(o)),started(std::chrono::steady_clock::now()){}
 void run(){prepare();if(lo>hi)return;Z L2=integer(lo)*integer(lo),H2=integer(hi)*integer(hi),L4=L2*L2;
  Z amin=floor_div(Z(2*M*L2-2*M*M),L4)+1,amax=floor_div(Z(2*M*L2+M*M-1),L4);alpha="["+amin.get_str()+","+amax.get_str()+"]";
  for(size_t i=0;i<labels.size();i++)for(size_t j=i+1;j<labels.size();j++){
   visit("A_pair_slots");if(masks[i]&masks[j])continue;visit("A_compatible_pairs");Z total=squares[i]+squares[j];auto left=std::lower_bound(squares.begin(),squares.end(),Z(total-amax)),right=std::upper_bound(squares.begin(),squares.end(),Z(total-amin));
   for(auto pos=left;pos<right;++pos){size_t k=pos-squares.begin();visit("A_interval_targets");if(k==i||k==j||(masks[k]&(masks[i]|masks[j])))continue;Z a=total-squares[k],c=constants[i]*constants[i]+constants[j]*constants[j]-constants[k]*constants[k];
    {std::ostringstream row;row<<'['<<i<<','<<j<<','<<k<<','<<a<<','<<-2*M<<','<<c<<']';event("A_templates",row.str());}visit("A_quadratics");
    for(const Q&T:roots(a,Z(-2*M),c)){if(T<Q(L2)||T>Q(H2))continue;Z rn,rd;if(!square(T.get_num(),rn)||!square(T.get_den(),rd))continue;Q p(rn,rd);p.canonicalize();{std::ostringstream row;row<<'['<<i<<','<<j<<','<<k<<','<<quote(p.get_str())<<']';event("A_rational_roots",row.str());}if(rd!=1||!eligible(rn))continue;Z E=absolute(Z(labels[i]*rn*rn-constants[i]))/2,F=absolute(Z(labels[j]*rn*rn-constants[j]))/2,G=absolute(Z(labels[k]*rn*rn-constants[k]))/2;std::ostringstream source;source<<"[\"A\","<<labels[i]<<','<<labels[j]<<','<<labels[k]<<']';persist(rn,E,F,G,source.str());}
   }
  }
  for(const Z&d:labels){if(d*L2>=M)break;visit("B_small_complements");Z r=M/d;for(const Z&s:known_divisors(d)){visit("B_ratio_slots");if(s>=r||zgcd(r,s)!=1)continue;std::set<Z> ps;for(const Z&norm:{Z((r-s)/2),Z((r+s)/2)}){Z kmin=ceil_div(norm,H2),kmax=norm/L2;if(kmin<1)kmin=1;for(Z k=kmin;k<=kmax;++k){visit("B_quotients");if(!mpz_divisible_p(norm.get_mpz_t(),k.get_mpz_t()))continue;visit("B_integer_square_roots");Z p;if(square(Z(norm/k),p)&&eligible(p))ps.insert(p);}}
   for(const Z&p:ps){{std::ostringstream row;row<<'['<<r<<','<<s<<','<<p<<']';event("B_ratio_prime_seeds",row.str());}visit("B_prime_seeds");Z C=d/s;for(const Z&h:known_divisors(C)){visit("B_content_slots");if(zgcd(h,Z(C/h))==1)mixed_join("B",p,r,s,h);}}
  }}
  for(const Z&r:labels){if(r<=integer(lo))continue;if(r*integer(lo)>=M)break;visit("D_band_divisors");Z d=M/r;for(const Z&s:known_divisors(d)){visit("D_ratio_slots");if(s>=r||zgcd(r,s)!=1)continue;Z norm=(r*r+s*s)/2,kmin=ceil_div(norm,H2),kmax=norm/L2;if(kmin<1)kmin=1;for(Z k=kmin;k<=kmax;++k){visit("D_quotients");if(!mpz_divisible_p(norm.get_mpz_t(),k.get_mpz_t()))continue;visit("D_integer_square_roots");Z p;if(!square(Z(norm/k),p)||!eligible(p)||p>=r||r*p>=M)continue;{std::ostringstream row;row<<'['<<r<<','<<s<<','<<p<<']';event("D_ratio_prime_seeds",row.str());}visit("D_prime_seeds");Z C=d/s,last=(M-1)/(r*p);for(Z ell=1;ell<=last;++ell){visit("D_small_content_slots");if(mpz_divisible_p(C.get_mpz_t(),ell.get_mpz_t())&&zgcd(ell,Z(C/ell))==1)mixed_join("D",p,r,s,Z(C/ell));}}
  }}
  require(elapsed()<=opt.seconds,"time budget exceeded: incomplete");
 }
 std::string result()const{std::ostringstream out;out<<std::setprecision(12)<<"{\"complete\":true,\"coverage_type\":\"structural_domain\",\"domain\":{\"m\":"<<m<<",\"factors\":[";for(size_t i=0;i<fs.size();i++){if(i)out<<',';out<<'['<<fs[i].p<<','<<fs[i].e<<']';}out<<"],\"p_min\":"<<lo<<",\"p_max_requested\":"<<requested_hi<<",\"p_max_after_proved_bound\":"<<hi<<",\"odd_prime_outside_m\":true,\"canonical_largest_exponent_one_prime\":"<<(opt.canonical?"true":"false")<<"},\"divisors\":"<<labels.size()<<",\"alpha_bounds\":"<<alpha<<",\"counts\":{";bool comma=false;for(const auto&[key,value]:counts){if(comma)out<<',';comma=true;out<<quote(key)<<':'<<value;}out<<"},\"seconds\":"<<elapsed()<<",\"hits\":[],\"audit\":";if(!opt.audit)out<<"null";else{out<<'{';comma=false;for(const auto&[key,rows]:audit){if(comma)out<<',';comma=true;out<<quote(key)<<":[";for(size_t i=0;i<rows.size();i++){if(i)out<<',';out<<rows[i];}out<<']';}out<<'}';}out<<",\"implementation\":\"isolated_GMP_native_t1\"}";return out.str();}
};

int main(int argc,char**argv){try{Options o;for(int i=1;i<argc;i++){std::string a=argv[i];if(a=="--audit"){o.audit=true;continue;}if(a=="--canonical"){o.canonical=true;continue;}require(i+1<argc,"option value missing");std::string v=argv[++i];if(a=="--factors")o.fs=parse_factors(v);else if(a=="--ratio")o.ratio=number(v);else if(a=="--lo"){o.lo=number(v);o.have_lo=true;}else if(a=="--hi"){o.hi=number(v);o.have_hi=true;}else if(a=="--max-divisors")o.max_divisors=number(v);else if(a=="--max-work")o.max_work=number(v);else if(a=="--max-seconds")o.seconds=std::stod(v);else if(a=="--candidate-log")o.candidate_log=v;else throw std::runtime_error("unknown option "+a);}Search job(o);job.run();std::cout<<job.result()<<std::endl;return 0;}catch(const Found&){return 42;}catch(const std::exception&e){std::cout<<"{\"complete\":false,\"error\":"<<quote(e.what())<<"}"<<std::endl;return 2;}}
