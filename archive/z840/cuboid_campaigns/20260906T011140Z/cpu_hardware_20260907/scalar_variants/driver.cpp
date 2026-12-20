// Exact one-thread CPU arithmetic/solver harness. No CUDA dependency or GPU call.
#include "campaign_hypotenuse_library.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
#include <chrono>
#include <time.h>
#ifndef HARDWARE_VARIANT
#define HARDWARE_VARIANT "unspecified"
#endif
using namespace campaign_cpu;
static U state=0x74c968c75bdf2161ULL;
static U next_random(){state+=0x9e3779b97f4a7c15ULL;return mix(state);}
static U reference_mul(U a,U b,U n){return (W)a*b%n;}
static U reference_pow(U a,U e,U n){U r=1;for(;e;e>>=1,a=reference_mul(a,a,n))if(e&1)r=reference_mul(r,a,n);return r;}
static U number(const std::string&s){require(!s.empty()&&s.size()<=20,"decimal argument");W n=0;for(char c:s){require(c>='0'&&c<='9',"decimal argument");n=n*10+c-'0';require(n<=UINT64_MAX,"argument overflow");}return (U)n;}
static double cpu_clock(clockid_t kind){timespec ts{};require(::clock_gettime(kind,&ts)==0,"CPU clock");return (double)ts.tv_sec+(double)ts.tv_nsec*1e-9;}
static void controls(){
 U mul_count=0,pow_count=0,prime_count=0;
 for(unsigned i=0;i<100000;i++){
  U n=next_random();if(!n)n=1;U a=next_random()%n,b=next_random()%n;
  require(modmul(a,b,n)==reference_mul(a,b,n),"modmul differential");mul_count++;
 }
 for(U n:std::array<U,9>{{1ULL,2ULL,3ULL,5ULL,65537ULL,(1ULL<<47)-1,(1ULL<<63)-1,(1ULL<<63)+1,UINT64_MAX}}){
  for(U a:std::array<U,4>{{0ULL,n==1?0ULL:1ULL,n/2,n-1}})for(U e:std::array<U,6>{{0ULL,1ULL,2ULL,31ULL,65537ULL,UINT64_MAX}}){
   require(modpow(a,e,n)==reference_pow(a,e,n),"modpow boundary");pow_count++;
  }
 }
 for(unsigned i=0;i<2000;i++){
  U n=(next_random()&((1ULL<<47)-1))|1;U a=next_random()%n,e=next_random();
  require(modpow(a,e,n)==reference_pow(a,e,n),"modpow differential");pow_count++;
 }
 for(U n=0;n<5000;n++){
  bool expected=n>=2;for(U d=2;d*d<=n&&expected;d++)if(n%d==0)expected=false;
  require(radical_raw_prime(n)==expected,"independent small prime control");prime_count++;
 }
 for(U n:{105ULL,117ULL,315ULL,945ULL,1000003ULL*1000033ULL,1000037ULL*1000039ULL}){
  factor_cache.clear();radical_prime_cache.clear();rngstate=n;W product=1;
  for(auto pe:factor(n))for(unsigned e=0;e<pe.second;e++)product*=pe.first;
  require(product==n,"factor reconstruction");
 }
 std::cout<<"{\"status\":\"PASS\",\"variant\":\""<<HARDWARE_VARIANT<<"\",\"mul_cases\":"<<mul_count<<",\"pow_cases\":"<<pow_count<<",\"independent_small_prime_cases\":"<<prime_count<<",\"factor_cases\":6,\"GPU_executed\":false}\n";
}
int main(int argc,char**argv){try{
 initialize_protocol();
 std::string input;U repeat=1,body=1ULL<<53;bool audit=false,rows=false,check=false;
 for(int i=1;i<argc;i++){
  std::string a=argv[i];
  if(a=="--controls")check=true;else if(a=="--audit")audit=true;else if(a=="--rows")rows=true;
  else{require(i+1<argc,"missing option value");std::string value=argv[++i];
   if(a=="--input")input=value;else if(a=="--repeat")repeat=number(value);else if(a=="--body-min")body=number(value);
   else if(a=="--candidate-log")require(::setenv("RADICAL_CANDIDATE_LOG",value.c_str(),1)==0,"candidate log configuration");
   else require(false,"unknown option");}
 }
 if(check){controls();return 0;}
 require(!input.empty()&&repeat>=1&&repeat<=1000&&(body==0||body==(1ULL<<53)),"input/repeat/threshold");
 std::ifstream stream(input);require((bool)stream,"input open");std::vector<U> jobs;std::string line;
 while(std::getline(stream,line)){
  auto marker=line.find('#');if(marker!=std::string::npos)line.resize(marker);
  std::istringstream words(line);std::string word;while(words>>word){jobs.push_back(number(word));require(jobs.size()<=20000,"bounded corpus");}
 }
 require(!jobs.empty(),"empty corpus");
 U legs=0,eligible=0,reps=0,joint=0,wide=0,hits=0,checksum=0;
 double thread_start=cpu_clock(CLOCK_THREAD_CPUTIME_ID),process_start=cpu_clock(CLOCK_PROCESS_CPUTIME_ID);
 auto start=std::chrono::steady_clock::now();
 for(U r=0;r<repeat;r++)for(U x:jobs){
  Summary s=run(x,audit,body);
  if(s.hits){std::cerr<<"CPU_HARDWARE_NATIVE_CANDIDATE_PRESERVED_STOP x="<<x<<" hits="<<s.hits<<'\n';std::cout.flush();std::cerr.flush();return 42;}
  legs+=s.legs;eligible+=s.eligible;reps+=s.representations;joint+=s.joint_hits;wide+=s.wide_reconstructions;hits+=s.hits;
  checksum^=mix(s.x)^mix(s.legs+3*s.eligible+7*s.representations+11*s.joint_hits+13*s.hits+r);
  if(rows)std::cout<<"ROW "<<r<<' '<<x<<' '<<s.legs<<' '<<s.eligible<<' '<<s.representations<<' '<<s.joint_hits<<' '<<s.wide_reconstructions<<' '<<s.hits<<'\n';
 }
 double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 double thread_seconds=cpu_clock(CLOCK_THREAD_CPUTIME_ID)-thread_start,process_seconds=cpu_clock(CLOCK_PROCESS_CPUTIME_ID)-process_start;
 std::cout.precision(17);
 std::cout<<"{\"status\":\"complete\",\"variant\":\""<<HARDWARE_VARIANT<<"\",\"jobs\":"<<jobs.size()*repeat<<",\"unique_input_rows\":"<<jobs.size()<<",\"repeat\":"<<repeat<<",\"body_min\":"<<body<<",\"audit\":"<<(audit?"true":"false")<<",\"seconds\":"<<elapsed<<",\"thread_cpu_seconds\":"<<thread_seconds<<",\"process_cpu_seconds\":"<<process_seconds<<",\"legs\":"<<legs<<",\"eligible\":"<<eligible<<",\"representations\":"<<reps<<",\"joint_hits\":"<<joint<<",\"wide_reconstructions\":"<<wide<<",\"hits\":"<<hits<<",\"checksum\":"<<checksum<<",\"GPU_executed\":false}\n";
 return 0;
 }catch(const std::exception&e){std::cerr<<"CPU_HARDWARE incomplete: "<<e.what()<<'\n';return 3;}}
