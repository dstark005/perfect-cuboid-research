// Exact modular NECESSITY scanner for polynomial-family coefficient joins.
// A collision is NOT a cuboid or a constant-defect identity. The caller must
// reconstruct and check the full Laurent-polynomial coefficients afterwards.
// No floating arithmetic participates in a fingerprint or candidate decision.
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <omp.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

using U=uint64_t;
static constexpr U MOD=(U(1)<<61)-1;
static constexpr U MAX_N=1000000;
static constexpr uint32_t NONE=std::numeric_limits<uint32_t>::max();
struct Row {U fp,id;};
struct Triple {
 U i=0,j=0,k=0;
 bool operator<(const Triple&o)const{return std::tie(i,j,k)<std::tie(o.i,o.j,o.k);}
 bool operator==(const Triple&o)const{return i==o.i&&j==o.j&&k==o.k;}
};
struct Result {
 U pairs_expected=0,pairs_visited=0,lookup_hit_pairs=0,collisions_seen=0;
 bool overflow=false,counts_complete=false;
 std::vector<Triple> candidates;
 double setup_seconds=0,scan_seconds=0;
};
static void require(bool ok,const char*m){if(!ok)throw std::runtime_error(m);}
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static U mix(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
static U integer(const std::string&s){
 require(!s.empty(),"empty integer option");U out=0;
 for(char c:s){require(c>='0'&&c<='9',"integer options must contain decimal digits only");U d=U(c-'0');require(out<=(std::numeric_limits<U>::max()-d)/10,"integer option overflow");out=10*out+d;}
 return out;
}
static U read_le(std::istream&in){
 char bytes[8];in.read(bytes,8);require(in.gcount()==8,"truncated binary input");U n=0;
 for(unsigned j=0;j<8;++j)n|=U(static_cast<unsigned char>(bytes[j]))<<(8*j);
 return n;
}
static void validate(const std::vector<Row>&rows){
 require(rows.size()<=MAX_N,"N exceeds1000000");std::vector<U> ids;ids.reserve(rows.size());
 for(const auto&r:rows){require(r.fp<MOD,"fingerprint outside[0,p)");ids.push_back(r.id);}
 std::sort(ids.begin(),ids.end());require(std::adjacent_find(ids.begin(),ids.end())==ids.end(),"label IDs must be unique");
}
static std::vector<Row> read_rows(std::istream&in){
 U n=read_le(in);require(n<=MAX_N,"N exceeds1000000");std::vector<Row> rows;rows.reserve(size_t(n));
 for(U i=0;i<n;++i){U f=read_le(in),id=read_le(in);rows.push_back({f,id});}
 char extra;require(!in.get(extra),"trailing binary input bytes");require(in.eof(),"binary input read failure");validate(rows);return rows;
}
static Triple triple(const std::vector<Row>&rows,size_t i,size_t j,size_t k){
 U a=rows[i].id,b=rows[j].id;if(a>b)std::swap(a,b);return {a,b,rows[k].id};
}
static Result scan(const std::vector<Row>&rows,unsigned threads,U capacity,U max_pairs){
 require(threads>=1&&threads<=64,"threads must be1..64");require(capacity<=100000,"candidate capacity exceeds100000");validate(rows);
 Result result;const size_t n=rows.size();result.pairs_expected=U(n)*(n?U(n-1):0)/2;
 require(result.pairs_expected<=max_pairs,"expected pairs exceed explicit max-pairs budget");
 const double setup=now();size_t buckets=2;while(buckets<2*n)buckets*=2;
 const size_t mask=buckets-1;
 std::vector<U> keys(buckets,std::numeric_limits<U>::max());
 std::vector<uint32_t> head(buckets,NONE),next(n,NONE);
 for(size_t i=0;i<n;++i){
  size_t slot=size_t(mix(rows[i].fp))&mask;
  while(keys[slot]!=std::numeric_limits<U>::max()&&keys[slot]!=rows[i].fp)slot=(slot+1)&mask;
  if(keys[slot]==std::numeric_limits<U>::max())keys[slot]=rows[i].fp;
  next[i]=head[slot];head[slot]=uint32_t(i);
 }
 result.setup_seconds=now()-setup;result.candidates.resize(size_t(capacity));
 std::atomic<U> collisions(0);std::atomic<bool> halt(false),overflow(false);
 U pairs=0,key_hits=0;const double began=now();
 #pragma omp parallel for num_threads(threads) schedule(dynamic,8) reduction(+:pairs,key_hits)
 for(int64_t ii=0;ii<int64_t(n);++ii){
  if(halt.load(std::memory_order_relaxed))continue;
  const size_t i=size_t(ii);
  for(size_t j=i+1;j<n;++j){
   if(halt.load(std::memory_order_relaxed))break;
   ++pairs;U sum=rows[i].fp+rows[j].fp;if(sum>=MOD)sum-=MOD;
   size_t slot=size_t(mix(sum))&mask;
   while(keys[slot]!=std::numeric_limits<U>::max()&&keys[slot]!=sum)slot=(slot+1)&mask;
   if(keys[slot]!=sum)continue;
   ++key_hits;
   for(uint32_t k=head[slot];k!=NONE;k=next[k]){
    if(halt.load(std::memory_order_relaxed))break;
    if(k==i||k==j)continue;
    U output=collisions.fetch_add(1,std::memory_order_relaxed);
    if(output<capacity)result.candidates[size_t(output)]=triple(rows,i,j,k);
    else{overflow.store(true,std::memory_order_relaxed);halt.store(true,std::memory_order_relaxed);break;}
   }
  }
 }
 result.scan_seconds=now()-began;result.pairs_visited=pairs;result.lookup_hit_pairs=key_hits;
 result.collisions_seen=collisions.load();result.overflow=overflow.load();
 result.candidates.resize(size_t(std::min(result.collisions_seen,capacity)));
 std::sort(result.candidates.begin(),result.candidates.end());
 require(std::adjacent_find(result.candidates.begin(),result.candidates.end())==result.candidates.end(),"duplicate candidate triple from scanner");
 result.counts_complete=!result.overflow&&pairs==result.pairs_expected;
 require(result.overflow||result.counts_complete,"unexplained partial scan");
 return result;
}
static std::vector<Triple> brute(const std::vector<Row>&rows){
 std::vector<Triple> out;
 for(size_t i=0;i<rows.size();++i)for(size_t j=i+1;j<rows.size();++j){U sum=rows[i].fp+rows[j].fp;if(sum>=MOD)sum-=MOD;
  for(size_t k=0;k<rows.size();++k)if(k!=i&&k!=j&&rows[k].fp==sum)out.push_back(triple(rows,i,j,k));}
 std::sort(out.begin(),out.end());return out;
}
static void append_le(std::string&s,U n){for(unsigned j=0;j<8;++j)s.push_back(char((n>>(8*j))&255));}
template<class F> static void must_fail(F f){bool failed=false;try{f();}catch(const std::exception&){failed=true;}require(failed,"invalid input unexpectedly accepted");}
static void self_test(){
 std::vector<std::vector<Row>> cases={ {},{{0,7}},{{0,7},{0,9}},
  {{0,30},{0,20},{0,10}},{{MOD-1,1},{1,2},{0,3},{MOD-1,4},{MOD-2,5}},
  {{2,91},{3,7},{5,55},{6,99}},{{MOD-1,100},{MOD-1,200},{MOD-2,300}} };
 U rng=17;
 for(unsigned c=0;c<250;++c){
  std::vector<Row> rows;size_t n=c%29;
  for(size_t i=0;i<n;++i){rng=mix(rng);U f;
   if(c%3==0)f=rng%11;else if(c%3==1)f=MOD-1-rng%11;else f=rng%MOD;
   rows.push_back({f,1000000-U(i)*7});}
  cases.push_back(std::move(rows));
 }
 U all_candidates=0,nonempty=0;
 for(const auto&rows:cases){auto expected=brute(rows);all_candidates+=expected.size();nonempty+=!expected.empty();
  for(unsigned threads:{1u,2u,4u}){auto got=scan(rows,threads,100000,1000000);require(got.counts_complete&&!got.overflow&&got.candidates==expected,"scanner disagrees with cubic oracle");require(got.collisions_seen==expected.size(),"collision count disagrees with oracle");}}
 for(U cap:{U(0),U(1),U(2)}){auto got=scan(cases[3],4,cap,100);require(got.overflow&&!got.counts_complete&&got.candidates.size()==cap,"overflow control failed");}
 auto exact=scan(cases[3],4,3,100);require(exact.counts_complete&&exact.candidates.size()==3,"exact capacity incorrectly overflows");
 must_fail([&]{scan({{MOD,1}},1,10,100);});
 must_fail([&]{scan({{0,1},{1,1}},1,10,100);});
 must_fail([&]{scan(cases[3],0,10,100);});
 must_fail([&]{scan(cases[3],1,100001,100);});
 must_fail([&]{scan(cases[3],1,10,2);});
 std::string good;append_le(good,2);append_le(good,MOD-1);append_le(good,std::numeric_limits<U>::max());append_le(good,0);append_le(good,1);
 std::istringstream stream(good);auto parsed=read_rows(stream);require(parsed.size()==2&&parsed[0].id==std::numeric_limits<U>::max(),"binary little-endian control failed");
 must_fail([&]{std::istringstream s(good.substr(0,7));read_rows(s);});
 must_fail([&]{std::istringstream s(good.substr(0,good.size()-1));read_rows(s);});
 must_fail([&]{std::istringstream s(good+"x");read_rows(s);});
 must_fail([&]{std::string b;append_le(b,MAX_N+1);std::istringstream s(b);read_rows(s);});
 std::cout<<"{\"status\":\"SELF_TEST_PASS\",\"oracle_cases\":"<<cases.size()<<",\"thread_configurations\":3,\"nonempty_cases\":"<<nonempty<<",\"candidate_triples_checked\":"<<all_candidates<<",\"overflow_controls\":3,\"invalid_controls\":9,\"coverage_credit\":0}\n";
}
static void quote(std::ostream&o,const std::string&s){o<<'"';for(unsigned char c:s){if(c=='"'||c=='\\')o<<'\\'<<c;else if(c>=32&&c<127)o<<c;else o<<'?';}o<<'"';}
int main(int argc,char**argv){try{
 if(argc==2&&std::string(argv[1])=="--self-test"){self_test();return 0;}
 std::string path;unsigned threads=1;U capacity=100000,max_pairs=100000000;
 for(int i=1;i<argc;++i){std::string arg=argv[i];require(i+1<argc,"missing option value");std::string value=argv[++i];
  if(arg=="--input")path=value;else if(arg=="--threads"){U n=integer(value);require(n>=1&&n<=64,"threads must be1..64");threads=unsigned(n);}
  else if(arg=="--capacity")capacity=integer(value);else if(arg=="--max-pairs")max_pairs=integer(value);
  else throw std::runtime_error("unknown option");}
 require(!path.empty(),"required: --input FILE [--threads N --capacity N --max-pairs N]");
 const double began=now();std::ifstream input(path,std::ios::binary);require(bool(input),"cannot open binary input");
 auto rows=read_rows(input);const double read_seconds=now()-began;
 omp_set_dynamic(0);auto result=scan(rows,threads,capacity,max_pairs);
 std::cout<<"{\"status\":\""<<(result.counts_complete?"COMPLETE_MODULAR_NECESSITY_SCAN":"INCOMPLETE_OVERFLOW")<<"\",\"complete\":"<<(result.counts_complete?"true":"false")
  <<",\"modulus\":"<<MOD<<",\"N\":"<<rows.size()<<",\"threads\":"<<threads<<",\"capacity\":"<<capacity
  <<",\"pairs_expected\":"<<result.pairs_expected<<",\"pairs_visited\":"<<result.pairs_visited<<",\"lookup_hit_pairs\":"<<result.lookup_hit_pairs
  <<",\"collisions_seen\":"<<result.collisions_seen<<",\"candidates_stored\":"<<result.candidates.size()<<",\"overflow\":"<<(result.overflow?"true":"false")
  <<",\"counts_complete\":"<<(result.counts_complete?"true":"false")
  <<",\"read_seconds\":"<<read_seconds<<",\"setup_seconds\":"<<result.setup_seconds<<",\"scan_seconds\":"<<result.scan_seconds<<",\"seconds\":"<<now()-began
  <<",\"scope\":\"fingerprint necessity only; every collision requires full polynomial verification; incomplete counts confer no coverage\",\"candidates\":[";
 for(size_t i=0;i<result.candidates.size();++i){const auto&t=result.candidates[i];if(i)std::cout<<',';std::cout<<'['<<t.i<<','<<t.j<<','<<t.k<<']';}
 std::cout<<"]}\n";return result.counts_complete?0:3;
 }catch(const std::exception&e){std::cout<<"{\"status\":\"INCOMPLETE_ERROR\",\"complete\":false,\"error\":";quote(std::cout,e.what());std::cout<<"}\n";return 2;}}
