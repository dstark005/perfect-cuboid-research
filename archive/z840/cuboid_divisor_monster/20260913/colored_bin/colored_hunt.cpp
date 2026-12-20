// Bounded primitive, balanced, cross-color divisor hunt. NOT a full-edge scan.
// Every decisive operation uses exact integers. Floating point prints bits only.
#include <boost/multiprecision/cpp_int.hpp>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdint>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <mutex>
#include <omp.h>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <unistd.h>
#include <vector>
using namespace boost::multiprecision;
using U=uint256_t;
using Q=number<cpp_int_backend<320,320,unsigned_magnitude,unchecked,void>>;
using W=uint1024_t;
struct Point {U d,y;Q square;};
struct Record {bool have=false;Q delta=0,target=1;size_t a=0,b=0,c=0;};
struct Factor {uint64_t p;unsigned e;std::vector<U> powers;};
struct JoinMonitor {std::atomic<bool>& done;std::thread& thread;~JoinMonitor(){done=true;if(thread.joinable())thread.join();}};
static std::atomic<bool> stop(false),found(false);
static volatile sig_atomic_t signaled=0;
static std::mutex output_mutex;
static double seconds(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static void require(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}
static void signal_stop(int){signaled=1;}
static uint64_t random_word(uint64_t& state){uint64_t z=(state+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
static bool better(const Record&a,const Record&b){return a.have&&(!b.have||W(a.delta)*W(b.target)<W(b.delta)*W(a.target));}
static void exclusive_file(const std::string&path,const std::string&body){
 int fd=::open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);require(fd>=0,"exclusive evidence file create failed");
 size_t n=0;while(n<body.size()){ssize_t k=::write(fd,body.data()+n,body.size()-n);if(k<=0){::close(fd);throw std::runtime_error("evidence write failed");}n+=size_t(k);}
 require(::fsync(fd)==0,"evidence fsync failed");::close(fd);
 size_t slash=path.find_last_of('/');std::string parent=slash==std::string::npos?".":slash==0?"/":path.substr(0,slash);
 int dir=::open(parent.c_str(),O_RDONLY|O_DIRECTORY);require(dir>=0,"evidence directory open failed");int ok=::fsync(dir);::close(dir);require(ok==0,"evidence directory fsync failed");
}
static Record walk(const std::vector<Point>&a,const std::vector<Point>&b,const Point&c,size_t k,uint64_t& steps){
 size_t na=std::lower_bound(a.begin(),a.end(),c.y,[](const Point&p,const U&y){return p.y<y;})-a.begin();
 size_t nb=std::lower_bound(b.begin(),b.end(),c.y,[](const Point&p,const U&y){return p.y<y;})-b.begin();
 Record best;size_t i=0;long long j=static_cast<long long>(nb)-1;
 while(i<na&&j>=0){
  Q sum=a[i].square+b[size_t(j)].square;
  Q delta=sum<c.square?Q(c.square-sum):Q(sum-c.square);++steps;
  if(!best.have||delta<best.delta)best={true,delta,c.square,i,size_t(j),k};
  if(delta==0)break;
  if(sum<c.square)++i;else --j;
 }
 return best;
}
static Point point(unsigned y){return {U(0),U(y),Q(y)*y};}
static void self_test(){
 uint64_t rng=17;
 for(unsigned run=0;run<500;++run){
  std::vector<Point>a,b,c;std::set<unsigned>sa,sb,sc;
  for(unsigned j=0;j<12;++j){sa.insert(1+random_word(rng)%80);sb.insert(1+random_word(rng)%80);sc.insert(1+random_word(rng)%120);}
  for(auto y:sa)a.push_back(point(y));for(auto y:sb)b.push_back(point(y));for(auto y:sc)c.push_back(point(y));
  for(size_t k=0;k<c.size();++k){
   uint64_t steps=0;Record got=walk(a,b,c[k],k,steps),expected;
   for(size_t i=0;i<a.size();++i)for(size_t j=0;j<b.size();++j)if(a[i].y<c[k].y&&b[j].y<c[k].y){
    Q sum=a[i].square+b[j].square,d=sum<c[k].square?Q(c[k].square-sum):Q(sum-c[k].square);
    Record r{true,d,c[k].square,i,j,k};if(better(r,expected))expected=r;
   }
   require(got.have==expected.have&&(!got.have||got.delta==expected.delta),"walk disagrees with cubic oracle");
  }
 }
 std::vector<Point>a{point(3)},b{point(4)};uint64_t n=0;require(walk(a,b,point(5),0,n).delta==0,"synthetic exact root missed");
 U x=(U(1)<<128)-1,y=3*x;require(Q(y)*Q(y)<(Q(1)<<260),"square width bound");
 std::cout<<"{\"status\":\"PASS\",\"synthetic\":true,\"random_oracle_sets\":500,\"coverage_credit\":0}\n";
}
int main(int argc,char**argv){try{
 if(argc==2&&std::string(argv[1])=="--self-test"){self_test();return 0;}
 require(argc==7,"usage: colored_hunt p:e,... N PARTITIONS THREADS SECONDS OUTPUT_PREFIX");
 size_t n=std::stoull(argv[2]);unsigned rounds=std::stoul(argv[3]),threads=std::stoul(argv[4]);double limit=std::stod(argv[5]);std::string prefix=argv[6];
 require(n>=3&&n<=100000&&rounds>=1&&rounds<=3&&threads>=1&&threads<=44&&limit>0&&limit<=1800,"explicit workload cap exceeded");
 std::vector<Factor>fs;std::stringstream input(argv[1]);std::string part;cpp_int bigx=1;
 while(std::getline(input,part,',')){
  size_t colon=part.find(':');require(colon!=std::string::npos,"p:e required");uint64_t p=std::stoull(part.substr(0,colon));unsigned e=std::stoul(part.substr(colon+1));
  require(p>=3&&p<=1000000&&(p&1)&&e>=1&&e<=80,"factor capability");for(uint64_t d=3;d*d<=p;d+=2)require(p%d!=0,"composite factor");
  require(fs.empty()||p>fs.back().p,"distinct ordered primes required");for(unsigned j=0;j<e;++j)bigx*=p;
  require(bigx<(cpp_int(1)<<128),"x must be below2^128");fs.push_back({p,e,{}});
 }
 require(fs.size()>=3&&fs.size()<=32&&fs[0].p==3&&fs[1].p==5,"3,5 and at least one further prime required");
 require(bigx==cpp_int("259376395943870822784723991574822557875"),"this experiment uses the reviewed128-bit maximum and owner partitions");
 U x=bigx.convert_to<U>(),M=x*x;
 for(auto&f:fs){f.powers.push_back(1);for(unsigned j=1;j<=2*f.e;++j)f.powers.push_back(f.powers.back()*f.p);}
 omp_set_dynamic(0);omp_set_num_threads(threads);std::signal(SIGTERM,signal_stop);std::signal(SIGINT,signal_stop);
 double start=seconds();std::atomic<unsigned> finished_rounds(0);std::atomic<uint64_t> total_steps(0),targets_done(0);std::atomic<bool> done(false);
 std::thread monitor([&]{while(!done){if(signaled||seconds()-start>=limit)stop=true;std::this_thread::sleep_for(std::chrono::milliseconds(100));}});
 JoinMonitor join_monitor{done,monitor};
 Record overall;U best_a=0,best_b=0,best_c=0,best_da=0,best_db=0,best_dc=0;unsigned best_round=0;std::vector<std::string> summaries;
 for(unsigned round=0;round<rounds&&!stop;++round){
  std::vector<unsigned>owner{0,0,0,1,0,1,0,1,2,0,0,1,1,0,2,1,0,0,1,1,0,1,2,0};
  require(owner.size()==fs.size(),"reviewed owner dimension");owner[1]=round%3;
  std::vector<Point>colors[3];uint64_t attempts[3]={0,0,0};std::string generation_error;
  #pragma omp parallel for num_threads(3)
  for(int color=0;color<3;++color){try{
   std::set<U> seen;auto&v=colors[color];v.reserve(n);uint64_t rng=0x921600ULL+round*104729+color*1009;
   while(v.size()<n&&!stop){
    if(++attempts[color]>500000000ULL){stop=true;break;}
    U d=1;
    for(size_t i=0;i<fs.size();++i){const auto&f=fs[i];unsigned j;
     if(owner[i]!=unsigned(color))j=(random_word(rng)&1)?2*f.e:0;
     else if(f.p==3||f.p==5)j=1+random_word(rng)%(2*f.e-1);
     else j=random_word(rng)%(2*f.e+1);
     d*=f.powers[j];
    }
    U q=M/d;if(d>q)std::swap(d,q);if(d==q)continue;U y=(q-d)>>1;
    if((y<<1)<x||y>3*x)continue;
    if(color==0?bool(y%16!=0):bool(y%8!=4))continue;
    if(!seen.insert(d).second)continue;
    v.push_back({d,y,Q(y)*Q(y)});
   }
   std::sort(v.begin(),v.end(),[](const Point&a,const Point&b){return a.y<b.y;});
  }catch(const std::exception&e){std::lock_guard<std::mutex>g(output_mutex);generation_error=e.what();stop=true;}}
  if(!generation_error.empty())std::cerr<<"generation: "<<generation_error<<'\n';
  if(stop)break;
  for(unsigned color=0;color<3;++color){
   std::ostringstream body;body<<"# x="<<x<<" round="<<round<<" color="<<color<<" d y\n";
   for(const auto&p:colors[color])body<<p.d<<' '<<p.y<<'\n';
   exclusive_file(prefix+".r"+std::to_string(round)+".c"+std::to_string(color)+".txt",body.str());
  }
  std::cerr<<"GENERATION_COMPLETE round="<<round<<" labels="<<3*n<<" elapsed="<<seconds()-start<<'\n';
  Record winner;uint64_t round_steps=0,round_targets=0;
  #pragma omp parallel num_threads(threads)
  {
   Record local;uint64_t steps=0,targets=0;
   #pragma omp for schedule(dynamic,32)
   for(size_t k=0;k<n;++k){
    if(stop)continue;Record r=walk(colors[0],colors[1],colors[2][k],k,steps);++targets;
    if(better(r,local))local=r;
    if(r.have&&r.delta==0){
     std::lock_guard<std::mutex>g(output_mutex);
     if(!found.exchange(true)){
      std::ostringstream hit;hit<<"{\"type\":\"CANDIDATE\",\"x\":\""<<x<<"\",\"y\":\""<<colors[0][r.a].y<<"\",\"z\":\""<<colors[1][r.b].y<<"\",\"c\":\""<<colors[2][r.c].y<<"\"}\n";
      std::cerr<<hit.str()<<std::flush;::fsync(STDERR_FILENO);
      try{exclusive_file(prefix+".CANDIDATE.json",hit.str());}
      catch(const std::exception&e){std::cerr<<"CANDIDATE_EVIDENCE_WRITE_ERROR: "<<e.what()<<std::endl;}
     }stop=true;
    }
   }
   #pragma omp critical
   {round_steps+=steps;round_targets+=targets;if(better(local,winner))winner=local;}
  }
  total_steps+=round_steps;targets_done+=round_targets;
  if(better(winner,overall)){
   overall=winner;best_round=round;best_a=colors[0][winner.a].y;best_b=colors[1][winner.b].y;best_c=colors[2][winner.c].y;
   best_da=colors[0][winner.a].d;best_db=colors[1][winner.b].d;best_dc=colors[2][winner.c].d;
  }
  std::ostringstream summary;summary<<"{\"round\":"<<round<<",\"targets_completed\":"<<round_targets<<",\"walk_steps\":"<<round_steps<<",\"owners\":[";
  for(size_t i=0;i<owner.size();++i)summary<<(i?",":"")<<owner[i];
  summary<<"],\"attempts\":["<<attempts[0]<<','<<attempts[1]<<','<<attempts[2]<<"]}";summaries.push_back(summary.str());
  if(round_targets==n)++finished_rounds;
  std::cerr<<"ROUND_COMPLETE "<<summary.str()<<" elapsed="<<seconds()-start<<'\n';
 }
 done=true;monitor.join();std::ostringstream result;
 result<<"{\"status\":\""<<(found?"CANDIDATE":finished_rounds==rounds?"COMPLETE_SUBSET":"INCOMPLETE_SUBSET")<<"\",\"coverage\":\"sampled cross-color balanced divisor products only; NOT whole edge\",\"x\":\""<<x<<"\",\"labels_per_color\":"<<n<<",\"partitions_requested\":"<<rounds<<",\"partitions_completed\":"<<finished_rounds<<",\"threads\":"<<threads<<",\"elapsed_seconds\":"<<seconds()-start<<",\"walk_steps\":"<<total_steps<<",\"targets_completed\":"<<targets_done<<",\"rounds\":[";
 for(size_t i=0;i<summaries.size();++i)result<<(i?",":"")<<summaries[i];result<<"],\"best\":";
 if(!overall.have)result<<"null";else result<<"{\"round\":"<<best_round<<",\"y\":\""<<best_a<<"\",\"z\":\""<<best_b<<"\",\"c\":\""<<best_c<<"\",\"d_y\":\""<<best_da<<"\",\"d_z\":\""<<best_db<<"\",\"d_c\":\""<<best_dc<<"\",\"delta\":\""<<overall.delta<<"\",\"target_square\":\""<<overall.target<<"\",\"bits_display\":"<<(overall.delta==0?0:std::log2(overall.target.convert_to<long double>())-std::log2(overall.delta.convert_to<long double>()))<<"}";
 result<<"}\n";exclusive_file(prefix+".RESULT.json",result.str());std::cout<<result.str();return found?42:finished_rounds==rounds?0:3;
 }catch(const std::exception&e){std::cerr<<"INCOMPLETE: "<<e.what()<<'\n';return 2;}}
