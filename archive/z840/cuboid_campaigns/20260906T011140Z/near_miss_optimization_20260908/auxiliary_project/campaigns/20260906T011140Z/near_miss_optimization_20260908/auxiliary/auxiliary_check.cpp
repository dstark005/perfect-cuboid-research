#include "six_length.hpp"
#include <cerrno>
#include <charconv>
#include <cctype>
#include <csignal>
#include <cstdio>
#include <fcntl.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#include <chrono>
#ifndef AUXILIARY_SOURCE_SHA256
#define AUXILIARY_SOURCE_SHA256 "untracked"
#endif
using namespace six_length;

static std::string quote(const std::string&s){std::ostringstream out;out<<'"';for(unsigned char c:s){
 if(c=='"'||c=='\\')out<<'\\'<<char(c);else if(c<32)out<<"\\u"<<std::hex<<std::setw(4)<<std::setfill('0')<<unsigned(c)<<std::dec;else out<<char(c);
}out<<'"';return out.str();}
static unsigned long long number(const std::string&s){unsigned long long n=0;auto r=std::from_chars(s.data(),s.data()+s.size(),n);valid(!s.empty()&&r.ec==std::errc()&&r.ptr==s.data()+s.size(),"strict unsigned option required");return n;}
static void append_durable(const std::string&path,const std::string&record){
 int fd=open(path.c_str(),O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC|O_NOFOLLOW|O_NONBLOCK,0600);
 if(fd<0)throw std::runtime_error("auxiliary log open failed");
 try{
  struct stat st{};invariant(fstat(fd,&st)==0&&S_ISREG(st.st_mode),"auxiliary log must be regular");
  const std::string line=record+'\n';size_t offset=0;
  while(offset<line.size()){ssize_t n=write(fd,line.data()+offset,line.size()-offset);if(n<0&&errno==EINTR)continue;invariant(n>0,"auxiliary log write failed");offset+=size_t(n);}
  invariant(fsync(fd)==0,"auxiliary log fsync failed");int rc=close(fd);fd=-1;invariant(rc==0,"auxiliary log close failed");
  size_t slash=path.find_last_of('/');std::string parent=slash==std::string::npos?".":slash==0?"/":path.substr(0,slash);
  int dir=open(parent.c_str(),O_RDONLY|O_DIRECTORY|O_CLOEXEC);invariant(dir>=0,"auxiliary log parent unavailable");
  int a=fsync(dir),b=close(dir);invariant(a==0&&b==0,"auxiliary parent durability failed");
 }catch(...){if(fd>=0)close(fd);throw;}
}
static std::string witness_json(const Witness&w,const std::string&id){
 invariant(verify_witness(w),"non-witness reached durable candidate writer");std::ostringstream o;
 o<<"{\"status\":\"VERIFIED_AUXILIARY_CUBOID\",\"source_sha256\":"<<quote(AUXILIARY_SOURCE_SHA256)<<",\"input_id\":"<<quote(id)<<",\"edges\":[";
 for(unsigned i=0;i<3;++i){if(i)o<<',';o<<quote(w.edges[i].get_str());}o<<"],\"diagonals\":[";
 for(unsigned i=0;i<4;++i){if(i)o<<',';o<<quote(w.diagonals[i].get_str());}o<<"],\"global_interval_coverage\":false}";return o.str();
}
static void preserve(const Witness&w,const std::string&path,const std::string&id){
 const auto record=witness_json(w,id);
 try{append_durable(path,record);}catch(...){std::fprintf(stderr,"%s\n",record.c_str());std::fflush(stderr);throw;}
 if(std::printf("%s\n",record.c_str())<0||std::fflush(stdout)!=0){std::fprintf(stderr,"%s\n",record.c_str());std::fflush(stderr);throw std::runtime_error("stdout failed; candidate log retained");}
}
static double cpu_now(){timespec t{};invariant(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t)==0,"thread clock failure");return t.tv_sec+1e-9*t.tv_nsec;}
struct Record {std::string id;Known value;};
static std::vector<Record> read_file(const std::string&path,size_t max_bits){
 std::ifstream input(path);valid(bool(input),"input file unavailable");std::vector<Record> records;
 const size_t line_cap=6*(max_bits/3+4)+512;valid(line_cap<1000000,"line capacity unsupported");std::vector<char> buffer(line_cap+1);
 while(input.getline(buffer.data(),std::streamsize(buffer.size()))){
  std::istringstream row(buffer.data());Record r;std::string kind,field,extra;valid(bool(row>>r.id>>kind),"record header malformed");
  valid(r.id.size()<=64&&std::all_of(r.id.begin(),r.id.end(),[](unsigned char c){return std::isalnum(c)||c=='_'||c=='-';}),"input id format");
  valid(kind=="B"||kind=="F"||kind=="E","record kind must be B,F,E");r.value.kind=kind=="B"?Kind::body:kind=="F"?Kind::face:Kind::edge;
  for(Z&v:r.value.values){valid(bool(row>>field)&&!field.empty()&&std::all_of(field.begin(),field.end(),[](unsigned char c){return c>='0'&&c<='9';}),"six strict decimal lengths required");
   if(field.size()>max_bits/3+4)throw Error(Status::incomplete,"input decimal exceeds bit capability");
   valid(mpz_set_str(v.get_mpz_t(),field.c_str(),10)==0,"decimal parse failed");}
  valid(!(row>>extra),"extra record fields");if(records.size()>=200000)throw Error(Status::incomplete,"input record capacity exceeded");records.push_back(std::move(r));
 }
 valid(input.eof(),"input line exceeds capacity or read failed");valid(!records.empty(),"empty input file");return records;
}
static void selftest(){
 std::array<Known,3> inputs={known(BodyKnown{44,117,240,125,244,267}),known(FaceKnown{264,952,495,561,1073,1105}),known(EdgeKnown{124,957,3724,3843,965,3845})};
 for(unsigned i=0;i<3;++i){auto p=prepare(inputs[i],{});invariant(square_factor(p)==Z(i==0?5:i==1?40:60),"nonempty gcd control");
  for(bool strip:{false,true})for(unsigned bound:{0u,31u,131u}){
   Checker c({strip,bound,65536});auto r=c.evaluate(inputs[i],[](const Witness&){throw std::runtime_error("unexpected actual cuboid in known controls");});invariant(r.status==Status::rejected,"near-cuboid control accepted");
  }
 }
 auto twice=reciprocal_body(reciprocal_body(inputs[0]));invariant(body_key(twice)==body_key(inputs[0]),"reciprocal involution");
 Known bad=inputs[0];bad.values[0]+=1;invariant(Checker().screen(bad).status==Status::invalid,"invalid identity control");
 bad=inputs[0];for(Z&v:bad.values)v*=2;invariant(Checker().screen(bad).status==Status::invalid,"nonprimitive control");
 Z scale;mpz_ui_pow_ui(scale.get_mpz_t(),10,2000);Z root;invariant(exact_square(25*scale*scale,root)&&root==5*scale&&!exact_square(25*scale*scale+1,root),"large positive square control");
 for(unsigned b:{3u,31u,131u}){PrimeSquares sieve(b);for(unsigned n=0;n<1000;++n)invariant(!sieve.reject(Z(n)*n),"prime-square true-square control");}
 std::puts("{\"status\":\"PASS\",\"type\":\"SELFTEST\",\"verified_cuboids\":0}");
}
int main(int argc,char**argv){
 std::signal(SIGPIPE,SIG_IGN);std::string file,mode="direct",candidate_log="auxiliary_verified_candidates.jsonl",closure_log;
 Options o;unsigned bound=131;unsigned long long repeats=1;bool records_output=false,closure=false;
 unsigned long long checked=0,rejected=0,exact=0,modular=0,checksum=1469598103934665603ULL,reciprocals=0;std::string id;
 try{
  if(argc==2&&std::string(argv[1])=="--selftest"){selftest();return 0;}
  for(int i=1;i<argc;++i){std::string a=argv[i];valid(i+1<argc,"missing option value");std::string v=argv[++i];
   if(a=="--input")file=v;else if(a=="--mode")mode=v;else if(a=="--candidate-log")candidate_log=v;else if(a=="--closure-log")closure_log=v;
   else if(a=="--repeat")repeats=number(v);else if(a=="--prime-bound"){auto n=number(v);valid(n<=131,"prime capability");bound=unsigned(n);}
   else if(a=="--max-bits")o.max_bits=number(v);else if(a=="--records"){auto n=number(v);valid(n<=1,"records0or1");records_output=n;}
   else if(a=="--reciprocal"){auto n=number(v);valid(n<=1,"reciprocal0or1");closure=n;}else throw Error(Status::invalid,"unknown option");
  }
  valid(!file.empty()&&repeats>=1&&repeats<=100000&&o.max_bits<=131072,"input/repetition/bit capability");
  valid(mode=="direct"||mode=="gcd"||mode=="p2"||mode=="combined","unknown mode");
  o.strip=mode=="gcd"||mode=="combined";o.prime_bound=mode=="p2"||mode=="combined"?bound:0;
  check_limits(o);valid(!closure||(!closure_log.empty()&&repeats==1),"closure needs separate fresh ledger and repeat1");
  auto cold=std::chrono::steady_clock::now();double cold_cpu=cpu_now();auto inputs=read_file(file,o.max_bits);Checker checker(o);
  if(closure){int fd=open(closure_log.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC,0600);invariant(fd>=0,"closure ledger must be a fresh writable file");invariant(close(fd)==0,"closure ledger close failed");}
  const double setup_cpu=cpu_now()-cold_cpu,setup=std::chrono::duration<double>(std::chrono::steady_clock::now()-cold).count();
  const auto begin=std::chrono::steady_clock::now();const double cpubegin=cpu_now();
  auto sink=[&](const Witness&w){preserve(w,candidate_log,id);};
  auto account=[&](const Known&k,const Result&r,bool reciprocal){
   invariant(r.status==Status::rejected,"invalid/incomplete input: no completed auxiliary receipt");++checked;++rejected;exact+=r.exact_test;modular+=r.rejecting_prime!=0;reciprocals+=reciprocal;
   checksum^=mpz_get_ui(r.norm.get_mpz_t());checksum*=1099511628211ULL;checksum^=unsigned(k.kind);checksum*=1099511628211ULL;
   if(records_output||closure){std::ostringstream row;row<<"{\"type\":\"AUXILIARY_RESULT\",\"id\":"<<quote(id)<<",\"status\":\"rejected\",\"reason\":"<<quote(r.reason)<<",\"reciprocal\":"<<(reciprocal?"true":"false")<<",\"G\":"<<quote(r.G.get_str())<<",\"rejecting_prime\":"<<r.rejecting_prime<<",\"global_interval_coverage\":false}";
    if(closure)append_durable(closure_log,row.str());
    if(records_output){std::cout<<row.str()<<'\n';invariant(bool(std::cout),"record stdout failed");}}
  };
  for(unsigned long long repeat=0;repeat<repeats;++repeat)for(const auto&r:inputs){id=r.id;
   if(closure)(void)reciprocal_closure(r.value,checker,sink,account);
   else account(r.value,checker.evaluate(r.value,sink),false);
  }
  double cpu=cpu_now()-cpubegin,seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();
  std::cout<<std::setprecision(12)<<"{\"type\":\"SUMMARY\",\"status\":\"complete\",\"mode\":"<<quote(mode)<<",\"source_sha256\":"<<quote(AUXILIARY_SOURCE_SHA256)<<",\"input_records\":"<<inputs.size()<<",\"repeats\":"<<repeats<<",\"checked\":"<<checked<<",\"rejected\":"<<rejected<<",\"exact_tests\":"<<exact<<",\"modular_rejections\":"<<modular<<",\"reciprocal_checks\":"<<reciprocals<<",\"checksum_fnv64\":"<<quote(std::to_string(checksum))<<",\"setup_seconds\":"<<setup<<",\"setup_thread_cpu_seconds\":"<<setup_cpu<<",\"search_seconds\":"<<seconds<<",\"search_thread_cpu_seconds\":"<<cpu<<",\"total_seconds\":"<<setup+seconds<<",\"coverage_credited\":0}"<<std::endl;
  invariant(bool(std::cout),"summary stdout failed");return 0;
 }catch(const Found&){return 42;}catch(const std::exception&e){
  std::cerr<<"{\"type\":\"SUMMARY\",\"status\":\"incomplete\",\"input_id\":"<<quote(id)<<",\"error\":"<<quote(e.what())<<",\"checked_before_failure\":"<<checked<<",\"coverage_credited\":0}"<<std::endl;return 3;
 }
}
