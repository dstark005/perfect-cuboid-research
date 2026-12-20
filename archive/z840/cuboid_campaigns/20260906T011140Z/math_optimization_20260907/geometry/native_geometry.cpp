// Native completed-character coefficient sieve. No physical odd-edge claim.
// Finite local images may have rank two; all geometry uses exact integers.
#include <algorithm>
#include <array>
#include <cerrno>
#include <charconv>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <filesystem>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unistd.h>
#include <vector>

using U=uint64_t; using S=int64_t; using I=__int128_t; using W=__uint128_t;
static constexpr S COORD=S(1)<<55;
struct Failure:std::runtime_error {using std::runtime_error::runtime_error;};
I plus(I a,I b){I r;if(__builtin_add_overflow(a,b,&r))throw Failure("integer_add_overflow");return r;}
I minus(I a,I b){I r;if(__builtin_sub_overflow(a,b,&r))throw Failure("integer_subtract_overflow");return r;}
I times(I a,I b){I r;if(__builtin_mul_overflow(a,b,&r))throw Failure("integer_multiply_overflow");return r;}
I absolute(I x){return x<0?minus(0,x):x;}
I floorq(I a,I b){if(b<=0)throw Failure("division_denominator");I q=a/b,r=a%b;return q-(r<0);}
I ceilq(I a,I b){return minus(0,floorq(minus(0,a),b));}
I nearest(I a,I b){return floorq(plus(times(2,a),b),times(2,b));}
int mod(I a,int m){if(m<1)throw Failure("modulus");int r=int(a%m);return r<0?r+m:r;}
S narrow(I x){if(absolute(x)>=COORD)throw Failure("lattice_coordinate_capacity");return S(x);}
struct Point {S x,y;};
I dot(Point a,Point b){return plus(times(a.x,b.x),times(a.y,b.y));}
I cross(Point a,Point b){return minus(times(a.x,b.y),times(a.y,b.x));}
struct Basis {S A=1,B=0,C=1;};
Point canonical(I x,I y,Basis b){I q=floorq(y,b.C);x=minus(x,times(q,b.B));y=minus(y,times(q,b.C));x=minus(x,times(floorq(x,b.A),b.A));return {narrow(x),narrow(y)};}
std::pair<Point,Point> gauss(Basis b){
 Point u{b.A,0},v{b.B,b.C};
 for(int iter=0;iter<256;iter++){
  if(dot(v,v)<dot(u,u))std::swap(u,v);
  I q=nearest(dot(u,v),dot(u,u));
  if(!q){if(cross(u,v)<0){v.x=-v.x;v.y=-v.y;}return {u,v};}
  v={narrow(minus(v.x,times(q,u.x))),narrow(minus(v.y,times(q,u.y)))};
 }
 throw Failure("gauss_iteration_capacity");
}
std::tuple<int,int,int> egcd(int a,int b){
 int aa=a,bb=b,u=1,v=0,s=0,t=1;
 while(bb){int q=aa/bb;int z=aa-q*bb;aa=bb;bb=z;z=u-q*s;u=s;s=z;z=v-q*t;v=t;t=z;}
 return {aa,u,v};
}
int inverse(int a,int m){if(m==1)return 0;auto[g,u,v]=egcd(mod(a,m),m);if(g!=1)throw Failure("inverse_nonunit");return mod(u,m);}
unsigned parity(W x){return (__builtin_popcountll(U(x))^__builtin_popcountll(U(x>>64)))&1;}
int bitlength(W x){if(U(x>>64))return 128-__builtin_clzll(U(x>>64));return x?64-__builtin_clzll(U(x)):0;}
int character(W x,const std::array<W,3>&m){int y=0;for(int j=0;j<3;j++)y|=int(parity(x&m[j]))<<j;return y;}
std::vector<W> nullspace(const std::vector<W>&rows,int width){
 std::array<W,128> basis{};
 for(W r:rows)while(r){int p=bitlength(r)-1;if(!basis[p]){basis[p]=r;break;}r^=basis[p];}
 std::vector<W> out;
 for(int free=0;free<width;free++)if(!basis[free]){W v=W(1)<<free;for(int p=0;p<width;p++)if(basis[p]&&parity(basis[p]&v))v^=W(1)<<p;out.push_back(v);}
 for(W v:out)for(W r:rows)if(parity(v&r))throw Failure("nullspace_invariant");
 return out;
}
struct Projection {int valid=1;std::array<W,8> correction{};std::vector<W> kernel;};
Projection project(const std::vector<W>&kernel,const std::array<W,3>&m){
 std::array<int,3> labels{};std::array<W,3> vectors{};std::vector<int> used;Projection out;
 for(W v:kernel){int lab=character(v,m);while(lab){int p=31-__builtin_clz(unsigned(lab));if(!labels[p]){labels[p]=lab;vectors[p]=v;used.push_back(p);break;}lab^=labels[p];v^=vectors[p];}if(!lab)out.kernel.push_back(v);}
 for(int p:used){int previous=out.valid;auto old=out.correction;for(int d=0;d<8;d++)if(previous>>d&1){out.valid|=1<<(d^labels[p]);out.correction[d^labels[p]]=old[d]^vectors[p];}}
 if(size_t(__builtin_popcount(unsigned(out.valid)))!=(size_t(1)<<used.size())||out.kernel.size()+used.size()!=kernel.size())throw Failure("projection_dimension");
 for(int d=0;d<8;d++)if((out.valid>>d&1)&&character(out.correction[d],m)!=d)throw Failure("projection_label");
 return out;
}
struct State {S x,y;W z;};
bool state_less(const State&a,const State&b){return std::tie(a.x,a.y,a.z)<std::tie(b.x,b.y,b.z);}
struct Table {int prime,M,h,lambda;std::array<W,3> masks;std::vector<int> labels;};
struct Support {std::array<W,3> masks;int allowed;};
struct Config {S bound=1000000;size_t state_cap=100000,point_cap=500000,branch_cap=100000;bool one_block=false;std::string input,output,audit;};
struct Input {int width;std::vector<W> structural;std::vector<Support> support;std::vector<Table> tables;};
U unsigned_token(std::istream&in){std::string s;if(!(in>>s)||s.empty()||s.size()>20||s.find_first_not_of("0123456789")!=std::string::npos)throw Failure("input_unsigned_integer");U v;auto r=std::from_chars(s.data(),s.data()+s.size(),v);if(r.ec!=std::errc()||r.ptr!=s.data()+s.size())throw Failure("input_integer_range");return v;}
int small_token(std::istream&in,int limit){U v=unsigned_token(in);if(v>U(limit))throw Failure("input_small_integer_bound");return int(v);}
W word(std::istream&in,int width){U lo=unsigned_token(in),hi=unsigned_token(in);W v=W(hi)<<64|lo;if(width<128&&(v>>width))throw Failure("input_character_width");return v;}
Input read_input(const std::string&path){
 if(std::filesystem::file_size(path)>32*1024*1024)throw Failure("input_file_capacity");
 std::ifstream in(path);std::string tag;if(!(in>>tag)||tag!="NATIVE_GEOMETRY_V1")throw Failure("input_format");
 Input out;out.width=small_token(in,126);if(out.width<3||out.width%3)throw Failure("input_width");
 int nr=small_token(in,512),ns=small_token(in,42),nt=small_token(in,128);if(!nt)throw Failure("input_empty_prime_pool");
 for(int j=0;j<nr;j++)out.structural.push_back(word(in,out.width));
 for(int j=0;j<ns;j++){Support s;for(auto&m:s.masks)m=word(in,out.width);s.allowed=small_token(in,255);if(!(s.allowed&1))throw Failure("support_zero_class_missing");out.support.push_back(s);}
 for(int j=0;j<nt;j++){Table t;t.prime=small_token(in,100000);t.M=small_token(in,4096);t.h=small_token(in,4096);if(t.prime<3||t.M<1||t.h<1||t.M*t.h>4096)throw Failure("local_image_capacity");t.lambda=small_token(in,t.M-1);for(auto&m:t.masks)m=word(in,out.width);t.labels.resize(t.M*t.h);for(int&v:t.labels){v=small_token(in,128);if(v>7&&v!=128)throw Failure("input_character_label");}out.tables.push_back(std::move(t));}
 if(in>>tag)throw Failure("input_trailing_data");
 return out;
}
bool interval(I a,I step,I bound,I&lo,I&hi){
 if(!step)return absolute(a)<=bound;
 if(step<0){a=minus(0,a);step=minus(0,step);}
 lo=std::max(lo,ceilq(minus(-bound,a),step));hi=std::min(hi,floorq(minus(bound,a),step));return lo<=hi;
}
template<class Emit> bool box_points(State state,Point u,Point v,const Config&cfg,bool first,Emit emit){
 I x=state.x,y=state.y,D=cross(u,v),N=dot(u,u);
 if(D<=0||N<=0)throw Failure("box_basis_orientation");
 if(first&&absolute(x)<=cfg.bound&&absolute(y)<=cfg.bound)return true;
 I j=nearest(minus(times(u.x,y),times(u.y,x)),D);x=minus(x,times(j,v.x));y=minus(y,times(j,v.y));
 I k=nearest(plus(times(u.x,x),times(u.y,y)),N);x=minus(x,times(k,u.x));y=minus(y,times(k,u.y));
 if(first&&absolute(x)<=cfg.bound&&absolute(y)<=cfg.bound)return true;
 I w=minus(times(u.x,y),times(u.y,x)),lim=times(cfg.bound,plus(absolute(u.x),absolute(u.y)));
 I low=ceilq(minus(-lim,w),D),high=floorq(minus(lim,w),D);
 if(high>=low&&high-low+1>I(cfg.branch_cap))throw Failure("box_row_capacity");
 bool any=false;
 for(I row=low;row<=high;row++){
  I a=plus(x,times(row,v.x)),b=plus(y,times(row,v.y)),L=-(I(1)<<120),H=I(1)<<120;
  if(!interval(a,u.x,cfg.bound,L,H)||!interval(b,u.y,cfg.bound,L,H))continue;
  if(first)return true;
  if(H-L+1>I(cfg.point_cap))throw Failure("box_point_capacity");
  for(I col=L;col<=H;col++){Point p{narrow(plus(a,times(col,u.x))),narrow(plus(b,times(col,u.y)))};emit(p);any=true;}
 }
 return any;
}
std::vector<Support> support_tests(const std::vector<W>&kernel,const std::vector<Support>&input){
 std::vector<Support> out;
 for(auto s:input){auto projected=project(kernel,s.masks);int accept=0;for(int value=0;value<8;value++)for(int delta=0;delta<8;delta++)if((projected.valid>>delta&1)&&(s.allowed>>(value^delta)&1)){accept|=1<<value;break;}s.allowed=accept;if(accept!=255)out.push_back(s);}
 return out;
}
bool support_pass(W z,const std::vector<Support>&tests){for(auto&s:tests)if(!(s.allowed>>character(z,s.masks)&1))return false;return true;}
FILE* exclusive(const std::string&path){FILE*f=std::fopen(path.c_str(),"wx");if(!f)throw Failure("output_open_failed");return f;}
void durable(FILE*f){if(std::fflush(f)||::fsync(::fileno(f)))throw Failure("output_flush_failed");}
void require_print(int n){if(n<0)throw Failure("output_write_failed");}
std::string safe_reason(std::string s){for(char&c:s)if(c=='"'||c=='\\'||c<' ')c='_';return s;}

struct Runner {
 Config cfg;Input input;FILE*out=nullptr,*audit=nullptr;size_t point_count=0,emitted=0,one_block_removed=0,audited_states=0;std::vector<size_t> stage_counts;
 bool pointwise=false;size_t fallback_stage=0;
 Runner(Config c):cfg(std::move(c)),input(read_input(cfg.input)){}
 ~Runner(){if(audit)std::fclose(audit);if(out)std::fclose(out);}
 void push(std::vector<State>&next,State r,Point u,Point v,const std::vector<Support>&tests){
  emitted++;if(!support_pass(r.z,tests)){one_block_removed++;return;}
  if(!box_points(r,u,v,cfg,true,[](Point){}))return;
  if(next.size()>=cfg.state_cap)throw Failure("state_capacity");
  next.push_back(r);
 }
 void stage_audit(size_t stage,Basis b,const std::vector<State>&states){
  stage_counts.push_back(states.size());
  if(!audit)return;
  if(states.size()>500000-audited_states)throw Failure("audit_state_capacity");
  audited_states+=states.size();
  require_print(std::fprintf(audit,"{\"type\":\"stage\",\"index\":%zu,\"pointwise\":%s,\"basis\":",stage,pointwise?"true":"false"));
  if(pointwise)require_print(std::fprintf(audit,"null"));
  else require_print(std::fprintf(audit,"[%lld,%lld,%lld]",(long long)b.A,(long long)b.B,(long long)b.C));
  require_print(std::fprintf(audit,",\"states\":["));
  for(size_t i=0;i<states.size();i++){auto r=states[i];require_print(std::fprintf(audit,"%s[%lld,%lld,%llu,%llu]",i?",":"",(long long)r.x,(long long)r.y,(unsigned long long)U(r.z),(unsigned long long)U(r.z>>64)));}
  require_print(std::fprintf(audit,"]}\n"));if(std::fflush(audit))throw Failure("audit_write_failed");
 }
 void materialize(std::vector<State>&states,Basis basis,size_t at){
  // Exact conversion of the CURRENT box intersection, before discarding any
  // lattice information. Too many rows/points still means INCOMPLETE.
  auto[u,v]=gauss(basis);std::vector<State> points;
  for(State s:states)box_points(s,u,v,cfg,false,[&](Point p){
   if(points.size()>=cfg.point_cap)throw Failure("pointwise_materialization_capacity");
   points.push_back({p.x,p.y,s.z});
  });
  std::sort(points.begin(),points.end(),state_less);
  for(size_t i=1;i<points.size();i++)if(points[i-1].x==points[i].x&&points[i-1].y==points[i].y)throw Failure("duplicate_materialized_point");
  states.swap(points);pointwise=true;fallback_stage=at;
 }
 void refine_points(std::vector<State>&states,std::vector<W>&kernel,const Table&t){
  auto projection=project(kernel,t.masks);
  auto tests=cfg.one_block?support_tests(projection.kernel,input.support):std::vector<Support>{};
  size_t kept=0;
  for(State s:states){
   int row=mod(s.y,t.h),value=mod(plus(s.x,times(t.lambda,floorq(s.y,t.h))),t.M);
   int label=t.labels[row*t.M+value];if(label==128)continue;
   int delta=label^character(s.z,t.masks);if(!(projection.valid>>delta&1))continue;
   s.z^=projection.correction[delta];emitted++;
   if(!support_pass(s.z,tests)){one_block_removed++;continue;}
   states[kept++]=s;
  }
  states.resize(kept);kernel=std::move(projection.kernel);
 }
 void emit_point(Point p){
  if(point_count>=cfg.point_cap)throw Failure("coefficient_output_capacity");
  require_print(std::fprintf(out,"{\"type\":\"coefficient\",\"n\":%lld,\"m\":%lld}\n",(long long)p.x,(long long)p.y));
  point_count++;if(std::fflush(out))throw Failure("coefficient_flush_failed");
 }
 void run(){
  out=exclusive(cfg.output);if(!cfg.audit.empty())audit=exclusive(cfg.audit);
  require_print(std::fprintf(out,"{\"type\":\"scope\",\"format\":1,\"bound\":%lld,\"one_block\":%s,\"prime_tables\":%zu}\n",(long long)cfg.bound,cfg.one_block?"true":"false",input.tables.size()));durable(out);
  auto start=std::chrono::steady_clock::now();Basis basis;std::vector<State> states{{0,0,0}};
  auto kernel=nullspace(input.structural,input.width);
  for(size_t at=0;at<input.tables.size();at++){
   auto&t=input.tables[at];
   if(pointwise){refine_points(states,kernel,t);stage_audit(at,basis,states);continue;}
   try{
   // First intersect with the kernel of m mod h. Every old coset splits
   // into h/gcd(C,h) rows; all rows are retained subject only to the box.
   int copies=t.h/std::gcd(mod(basis.C,t.h),t.h);
   if(copies>1){
    Basis row{basis.A,narrow(I(basis.B)*copies%basis.A),narrow(I(basis.C)*copies)};auto[u,v]=gauss(row);std::vector<State> next;
    for(State s:states)for(int j=0;j<copies;j++){Point p=canonical(plus(s.x,times(j,basis.B)),plus(s.y,times(j,basis.C)),row);push(next,{p.x,p.y,s.z},u,v,{});}
    states.swap(next);basis=row;
   }
   if(basis.C%t.h)throw Failure("local_row_kernel");
   // On a fixed row, the local cyclic coordinate increments by
   // aa=A and bb=B+lambda*C/h modulo M. Its kernel has old-coordinate
   // basis (xscale,0),(scol,yscale), obtained by one modular inverse.
   // This closed two-dimensional HNF formula avoids large Bezout products.
   int aa=mod(basis.A,t.M),bb=mod(plus(basis.B,times(t.lambda,basis.C/t.h)),t.M);
   int ga=std::gcd(aa,t.M),g=std::gcd(ga,bb),yscale=ga/g,xscale=t.M/ga;
   int scol=xscale==1?0:mod(-I(bb/g)*inverse(aa/ga,xscale),xscale);
   Basis nextbasis{narrow(I(basis.A)*xscale),0,narrow(I(basis.C)*yscale)};
   nextbasis.B=narrow(plus(times(basis.A,scol),times(basis.B,yscale))%nextbasis.A);
   I sx=0,sy=0;int inv=0,extensions=t.M/g;
   if(extensions>1){auto[d,eu,ev]=egcd(aa,bb);if(!d)throw Failure("local_zero_map");sx=plus(times(basis.A,eu),times(basis.B,ev));sy=times(basis.C,ev);inv=inverse(d/g,extensions);}
   auto projection=project(kernel,t.masks);auto tests=cfg.one_block?support_tests(projection.kernel,input.support):std::vector<Support>{};
   std::vector<std::vector<int>> groups(size_t(8)*t.h*g);
   for(int row=0;row<t.h;row++)for(int index=0;index<t.M;index++){int lab=t.labels[row*t.M+index];if(lab!=128)groups[(row*g+index%g)*8+lab].push_back(index);}
   auto[u,v]=gauss(nextbasis);std::vector<State> next;
   for(State s:states){int row=mod(s.y,t.h),value=mod(plus(s.x,times(t.lambda,s.y/t.h)),t.M),lab=character(s.z,t.masks);
    for(int delta=0;delta<8;delta++)if(projection.valid>>delta&1)
     for(int target:groups[(row*g+value%g)*8+(lab^delta)]){
      if((target-value)%g)throw Failure("local_extension_divisibility");
      int j=extensions==1?0:mod(I((target-value)/g)*inv,extensions);
      Point p=canonical(plus(s.x,times(j,sx)),plus(s.y,times(j,sy)),nextbasis);
      push(next,{p.x,p.y,s.z^projection.correction[delta]},u,v,tests);
     }
   }
   std::sort(next.begin(),next.end(),state_less);for(size_t j=1;j<next.size();j++)if(next[j-1].x==next[j].x&&next[j-1].y==next[j].y)throw Failure("duplicate_affine_coset");
   states.swap(next);basis=nextbasis;kernel=std::move(projection.kernel);stage_audit(at,basis,states);
   }catch(const Failure&e){
    if(std::string(e.what())!="lattice_coordinate_capacity")throw;
    // A row split may already have committed, but no character projection
    // for this table has committed. Both representations describe exactly
    // the same old points and z+kernel. Apply this table once after conversion.
    materialize(states,basis,at);refine_points(states,kernel,t);stage_audit(at,basis,states);
   }
  }
  if(pointwise){for(State s:states)emit_point({s.x,s.y});}
  else {auto[u,v]=gauss(basis);for(State s:states)box_points(s,u,v,cfg,false,[&](Point p){emit_point(p);});}
  double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  require_print(std::fprintf(out,"{\"type\":\"summary\",\"status\":\"SIEVE_COMPLETE\",\"coefficient_count\":%zu,\"coset_count\":%zu,\"kernel_dimension\":%zu,\"compatible_extensions\":%zu,\"one_block_removed\":%zu,\"native_seconds\":%.12g,\"pointwise_fallback\":%s,\"fallback_stage\":%zu,\"basis\":",point_count,states.size(),kernel.size(),emitted,one_block_removed,elapsed,pointwise?"true":"false",fallback_stage));
  if(pointwise)require_print(std::fprintf(out,"null"));
  else require_print(std::fprintf(out,"[%lld,%lld,%lld]",(long long)basis.A,(long long)basis.B,(long long)basis.C));
  require_print(std::fprintf(out,",\"stage_counts\":["));
  for(size_t j=0;j<stage_counts.size();j++)require_print(std::fprintf(out,"%s%zu",j?",":"",stage_counts[j]));
  require_print(std::fprintf(out,"]}\n"));durable(out);if(audit)durable(audit);
 }
 void incomplete(const std::string&why){if(!out)return;std::string r=safe_reason(why);std::fprintf(out,"{\"type\":\"summary\",\"status\":\"INCOMPLETE\",\"reason\":\"%s\",\"coefficient_count\":%zu}\n",r.c_str(),point_count);std::fflush(out);::fsync(::fileno(out));}
};
Config arguments(int argc,char**argv){
 Config c;std::vector<std::string> seen;
 for(int i=1;i<argc;i+=2){if(i+1>=argc)throw Failure("argument_value_missing");std::string key=argv[i],value=argv[i+1];if(std::find(seen.begin(),seen.end(),key)!=seen.end())throw Failure("duplicate_argument");seen.push_back(key);
  if(key=="--input")c.input=value;else if(key=="--output")c.output=value;else if(key=="--audit")c.audit=value;
  else{U n;auto r=std::from_chars(value.data(),value.data()+value.size(),n);if(value.empty()||value[0]=='-'||r.ec!=std::errc()||r.ptr!=value.data()+value.size())throw Failure("argument_integer");
   if(key=="--bound"){if(n>100000000)throw Failure("bound_capacity");c.bound=S(n);}
   else if(key=="--state-cap"){if(!n||n>100000)throw Failure("state_cap_bound");c.state_cap=n;}
   else if(key=="--point-cap"){if(!n||n>500000)throw Failure("point_cap_bound");c.point_cap=n;}
   else if(key=="--branch-cap"){if(!n||n>100000)throw Failure("branch_cap_bound");c.branch_cap=n;}
   else if(key=="--one-block"){if(n>1)throw Failure("one_block_flag");c.one_block=n;}
   else throw Failure("unknown_argument");
  }
 }
 if(c.input.empty()||c.output.empty()||c.input==c.output||(!c.audit.empty()&&(c.audit==c.input||c.audit==c.output)))throw Failure("required_distinct_paths");
 return c;
}
int main(int argc,char**argv){
 std::signal(SIGPIPE,SIG_IGN);
 try{Runner r(arguments(argc,argv));try{r.run();}catch(const std::exception&e){r.incomplete(e.what());std::cerr<<"INCOMPLETE "<<e.what()<<'\n';return 3;}std::cout<<"SIEVE_COMPLETE (modular coefficient search only)\n";return 0;}
 catch(const std::exception&e){std::cerr<<"INCOMPLETE "<<e.what()<<'\n';return 3;}
}
