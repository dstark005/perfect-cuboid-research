// Bounded complete CPU interval reference. Segmented small-prime factoring,
// Exact direct square hash through DIRECT_LIMIT legs; unchanged Gaussian search thereafter.
#include "interval_library.hpp"
#include <fstream>
using namespace campaign_cpu;
#ifndef DIRECT_LIMIT
#define DIRECT_LIMIT 128u
#endif
static_assert(DIRECT_LIMIT==128u || DIRECT_LIMIT==512u || DIRECT_LIMIT==2048u || DIRECT_LIMIT==8192u, "supported selector");
struct Leg {W value;U key;unsigned mask;};
struct PairHit {unsigned i,j,c;};
static std::vector<Leg> make_legs(U x,const Factors&fs){
 U tau=1;for(auto pe:fs)tau*=2*pe.second+1;require((tau-1)/2<=DIRECT_LIMIT,"direct leg capacity");
 std::vector<Leg> a;
 for(U i=0;i<(tau-1)/2;i++){U t=i;W u=1,v=1;unsigned mask=0;
  for(unsigned k=0;k<fs.size();k++){auto pe=fs[k];unsigned f=t%(2*pe.second+1);t/=2*pe.second+1;if(f&&f<2*pe.second)mask|=1u<<k;
   for(unsigned j=0;j<f;j++)u*=pe.first;for(unsigned j=f;j<2*pe.second;j++)v*=pe.first;}
  W y=(u<v?v-u:u-v)/2;a.push_back({y,(U)y*(U)y,mask});
 }return a;
}
template<class Hit>static void direct_pairs(U x,const std::vector<Leg>&a,unsigned inert,U body,Hit hit){
 require(a.size()<=DIRECT_LIMIT+2u,"direct fixture capacity");unsigned cap=1;while(cap<2*a.size()+1)cap*=2;
 std::vector<unsigned> table(cap,UINT32_MAX);
 for(unsigned i=0;i<a.size();i++)if(!(a[i].mask&inert)&&body_target_allowed(x,a[i].value,body)){
  unsigned h=mix(a[i].key)&(cap-1);while(table[h]!=UINT32_MAX)h=(h+1)&(cap-1);table[h]=i;}
 for(unsigned i=0;i<a.size();i++)for(unsigned j=i+1;j<a.size();j++)if(!(a[i].mask&a[j].mask)){
  U key=a[i].key+a[j].key;unsigned h=mix(key)&(cap-1);
  while(table[h]!=UINT32_MAX){unsigned c=table[h];if(c!=i&&c!=j&&a[c].key==key)hit(PairHit{i,j,c});h=(h+1)&(cap-1);}
 }
}
static W diagonal(U x,W y){W lo=0,hi=(W)x+1,x2=(W)x*x;while(hi-lo>1){W m=(lo+hi)/2;if(m<=x2/(2*y+m))lo=m;else hi=m;}require(lo&&lo*(2*y+lo)==x2,"direct diagonal");return y+lo;}
static bool excluded(U x,const Factors&fs){
 if(fs.size()<3)return true;
 auto pe=fs.back();if(pe.second!=1)return false;U p=pe.first,r=x/p;if(p<r)return false;
 U r2=r*r;bool big=p>=2*r||p*p>=2*r2;
 return big&&(p%4==3||p*fs.front().first>=r2+1);
}
static std::vector<Factors> segmented_factors(const std::vector<U>&xs){
 constexpr unsigned LIMIT=65536;std::vector<unsigned char> composite(LIMIT+1);
 std::vector<U> rem=xs;std::vector<Factors> all(xs.size());
 for(unsigned p=3;p<=LIMIT;p+=2){if(composite[p])continue;
  if((U)p*p<=LIMIT)for(unsigned j=p*p;j<=LIMIT;j+=2*p)composite[j]=1;
  U first=(xs.front()/p+(xs.front()%p!=0))*p;if(!(first&1))first+=p;
  for(U value=first;value<=xs.back();value+=2ULL*p){size_t i=(value-xs.front())/2;unsigned e=0;while(rem[i]%p==0){rem[i]/=p;e++;}if(e)all[i].push_back({p,e});}
 }
 for(size_t i=0;i<xs.size();i++){
  factor_cache.clear();gaussian_cache.clear();radical_prime_cache.clear();rngstate=xs[i];
  if(rem[i]>1){auto rest=factor(rem[i]);all[i].insert(all[i].end(),rest.begin(),rest.end());}
  W product=1;for(auto pe:all[i])for(unsigned j=0;j<pe.second;j++)product*=pe.first;
  require(product==xs[i],"segmented factor product");
 }return all;
}
static void selftest(){
 for(U x=3;x<=501;x+=2){auto fs=factor(x);auto a=make_legs(x,fs);
  for(unsigned fixture=0;fixture<(x==117?3u:1u);fixture++){
   auto legs=a;if(fixture){W c=(W)244+(fixture==2?((W)1<<64):0);unsigned mask=0;for(unsigned k=0;k<fs.size();k++)if(c%fs[k].first==0)mask|=1u<<k;legs.push_back({c,(U)c*(U)c,mask});}
   std::vector<PairHit> hits;direct_pairs(x,legs,0,0,[&](PairHit h){hits.push_back(h);});
   std::printf("{\"kind\":\"TEST_ONLY_direct\",\"x\":%llu,\"fixture\":%u,\"legs\":[",(unsigned long long)x,fixture);
   for(unsigned j=0;j<legs.size();j++)std::printf("%s\"%s\"",j?",":"",digits(legs[j].value).c_str());
   std::printf("],\"hits\":[");for(unsigned j=0;j<hits.size();j++)std::printf("%s[%u,%u,%u]",j?",":"",hits[j].i,hits[j].j,hits[j].c);std::printf("]}\n");
  }
 }
 std::vector<U> xs;for(U x=3;x<515;x+=2)xs.push_back(x);auto fs=segmented_factors(xs);
 for(size_t i=0;i<xs.size();i++){auto wanted=factor(xs[i]);require(wanted==fs[i],"segmented independent factor control");}
 std::fprintf(stderr,"SELFTEST PASS; synthetic targets are not cuboids\n");
}
int main(int argc,char**argv){try{
 initialize_protocol();if(argc==2&&std::string(argv[1])=="--selftest"){selftest();return 0;}
 require(argc==2||argc==4,"usage: interval_reference input_file [--body-min 0|9007199254740992]");
 U body=1ULL<<53;if(argc==4){require(std::string(argv[2])=="--body-min","option");std::string v=argv[3];require(v=="0"||v=="9007199254740992","body minimum");body=v=="0"?0:1ULL<<53;}
 double begin=now();std::ifstream file(argv[1]);require(bool(file),"input file");std::vector<U> xs;U x;
 while(file>>x){require(x>=3&&(x&1)&&x<RADICAL_EXCLUSIVE_LIMIT,"odd input domain");require(xs.empty()||x==xs.back()+2,"input must be a contiguous odd interval");require(xs.size()<65536,"bounded interval capacity");xs.push_back(x);}
 require(file.eof()&&!xs.empty(),"input parse");double read=now();auto fs=segmented_factors(xs);double factored=now();
 U skipped=0,direct=0,hyp=0,labels=0,reps=0,probes=0;double gaussian_native=0;
 for(size_t i=0;i<xs.size();i++){
  x=xs[i];if(excluded(x,fs[i])){skipped++;continue;}
  U tau=1;unsigned inert=0;for(unsigned k=0;k<fs[i].size();k++){tau*=2*fs[i][k].second+1;if(fs[i][k].first%4==3)inert|=1u<<k;}
  U n=(tau-1)/2;labels+=n;
  if(n<=DIRECT_LIMIT){direct++;auto legs=make_legs(x,fs[i]);direct_pairs(x,legs,inert,body,[&](PairHit h){
    probes++;W y=legs[h.i].value,z=legs[h.j].value,c=legs[h.c].value;if(!support_norm_equal(y,z,c))return;
    Candidate found{{x,y,z},{diagonal(x,y),diagonal(x,z),c,diagonal(x,c)}};
    require(support_norm_equal(x,y,found.diagonals[0])&&support_norm_equal(x,z,found.diagonals[1])&&support_norm_equal(x,c,found.diagonals[3]),"direct complete witness norms");
    persist_candidate(found);throw std::runtime_error("exact witness saved; independent verification required; interval incomplete");
   });
  }else{hyp++;auto r=run(x,false,body,&fs[i]);reps+=r.representations;gaussian_native+=r.seconds;require(!r.hits,"exact witness saved; stop benchmark for independent verification");}
 }
 double end=now();std::printf("{\"kind\":\"CPU_interval_reference\",\"count\":%zu,\"start\":%llu,\"end_exclusive\":%llu,\"body_min\":%llu,\"segmented_prime_limit\":65536,\"direct_limit\":%u,\"whole_x_skipped\":%llu,\"direct_x\":%llu,\"gaussian_x\":%llu,\"leg_labels\":%llu,\"representation_classes\":%llu,\"direct_modular_probes\":%llu,\"input_seconds\":%.9f,\"factor_frontend_seconds\":%.9f,\"search_seconds\":%.9f,\"gaussian_native_seconds\":%.9f,\"total_seconds\":%.9f,\"verified_cuboids\":0}\n",xs.size(),(unsigned long long)xs.front(),(unsigned long long)(xs.back()+2),(unsigned long long)body,(unsigned)DIRECT_LIMIT,(unsigned long long)skipped,(unsigned long long)direct,(unsigned long long)hyp,(unsigned long long)labels,(unsigned long long)reps,(unsigned long long)probes,read-begin,factored-read,end-factored,gaussian_native,end-begin);return 0;
 }catch(const std::exception&e){std::fprintf(stderr,"INCOMPLETE %s\n",e.what());return 3;}}
