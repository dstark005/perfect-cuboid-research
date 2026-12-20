// padic_join.cu -- bounded-memory GPU engine for the quadratic-Chabauty root step (H_2 / Bianchi setting).
// Input (padic_join_pack.py): per residue disc a truncated series R(t) mod p^L; Omega given IMPLICITLY as factor lists W_1..W_F
// (Omega = W_1 + ... + W_F, a Minkowski sum that is NEVER formed when large).
// For each disc, level j = 1..J: keep t mod p^j with p^sv * R(t) == p^so * omega (mod p^(j+sv)) for some omega in Omega.
// Membership structures per level modulus m: SMALL (|Omega| <= maxHalf: sorted array), BITSET (m <= bitsetBits: bitset of Omega mod m
// built by iterated cyclic shift-OR over the factor lists, cost sum|W_i| * m/64 word-ops, memory m/8 bytes), MITM (two halves, sorted).
// Frontier tiles stream host<->device; discs are sharded round-robin over GPUs (no inter-GPU traffic). Hard caps: HBM tile, host bytes.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <map>
#include <thread>
#include <mutex>
#include <atomic>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <sstream>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
__host__ __device__ inline u64 mulmod(u64 a,u64 b,u64 m){return (u64)(((u128)a*b)%m);}
static u64 powu(u64 p,int e){u64 r=1;while(e-->0)r*=p;return r;}

struct Disc{int idx,M,sv,so,J; std::vector<u64> c;};
struct Input{u64 p; int L; std::vector<std::vector<u64>> F; std::vector<Disc> discs;};
static Input read_input(const char* fn){ std::ifstream in(fn); if(!in){fprintf(stderr,"cannot open %s\n",fn);exit(1);} Input I; int nF; in>>I.p>>I.L>>nF; I.F.resize(nF);
  for(int i=0;i<nF;i++){size_t n; in>>n; I.F[i].resize(n); for(auto&v:I.F[i]) in>>v;} int nd; in>>nd; I.discs.resize(nd);
  for(auto&d:I.discs){in>>d.idx>>d.M>>d.sv>>d.so>>d.J; d.c.resize(d.M); for(auto&v:d.c) in>>v;} return I; }

// ---------- kernels ----------
__global__ void k_rot_or(const u64* S,u64* T,u64 w,u64 m,size_t nwords){
  size_t i=blockIdx.x*(size_t)blockDim.x+threadIdx.x; if(i>=nwords) return; u64 base=i*64; if(base>=m) return; u64 acc=0;
  u64 s0=(base+m-w)%m;
  if(s0+63<m){ size_t ws=s0>>6; unsigned off=(unsigned)(s0&63); u64 lo=S[ws]; u64 hi=(ws+1<nwords)?S[ws+1]:0ULL; acc=off?((lo>>off)|(hi<<(64-off))):lo; }
  else { for(unsigned b=0;b<64;b++){ u64 ob=base+b; if(ob>=m) break; u64 sb=(ob+m-w)%m; if((S[sb>>6]>>(sb&63))&1ULL) acc|=1ULL<<b; } }
  if(base+64>m){ unsigned valid=(unsigned)(m-base); acc&=(valid>=64)?~0ULL:((1ULL<<valid)-1); }
  T[i]|=acc; }
__global__ void k_popcount(const u64* S,size_t nwords,unsigned long long* out){ size_t i=blockIdx.x*(size_t)blockDim.x+threadIdx.x; if(i>=nwords) return; unsigned c=__popcll(S[i]); if(c) atomicAdd(out,(unsigned long long)c); }
__device__ inline bool bsearch_dev(const u64* a,size_t n,u64 x){ size_t lo=0,hi=n; while(lo<hi){size_t mid=(lo+hi)>>1; if(a[mid]<x) lo=mid+1; else hi=mid;} return lo<n&&a[lo]==x; }
// mode: 0 = sorted full set (SMALL), 1 = bitset, 2 = MITM (A array, sorted B)
__global__ void k_expand(const u64* front,size_t nf,u64 p,u64 pj1,u64 m,const u64* coef,int M,u64 psv,int mode,const u64* set,size_t nset,const u64* A,size_t nA,const u64* bits,u64* out,unsigned long long* cnt){
  size_t idx=blockIdx.x*(size_t)blockDim.x+threadIdx.x; if(idx>=nf*p) return; size_t i=idx/p; u64 d=idx%p; u64 t=front[i]+d*pj1;
  u64 r=0; for(int k=M-1;k>=0;k--) r=(mulmod(r,t,m)+coef[k])%m; u64 x=mulmod(r,psv,m); bool ok=false;
  if(mode==0) ok=bsearch_dev(set,nset,x);
  else if(mode==1) ok=(bits[x>>6]>>(x&63))&1ULL;
  else { for(size_t a=0;a<nA&&!ok;a++){ u64 y=(x+m-A[a]%m)%m; ok=bsearch_dev(set,nset,y);} }
  if(ok){ unsigned long long o=atomicAdd(cnt,1ULL); out[o]=t; } }

// ---------- per-GPU worker ----------
struct Opts{ std::vector<int> gpus; u64 bitsetBits=(1ULL<<33); size_t tile=1<<22; double hostCapGB=8; size_t maxHalf=1<<22; bool forceMitm=false; int levels=0; bool split=false; double maxProbes=1e12; std::string out="padic_join_out.json"; };
struct LevelInfo{ int j; int so; std::string mode; double omega_count; double build_s; };
struct DiscResult{ int idx,J; std::vector<size_t> frontier; std::vector<u64> balls; size_t n_balls=0; std::string status; double secs=0; };
struct Shared{ const Input* I; const Opts* O; std::atomic<int> next{0}; std::mutex mu; std::vector<DiscResult> res; std::vector<LevelInfo> levels; std::atomic<size_t> hostBytes{0}; double peakUsedMB=0; std::map<int,size_t> freeStart; };

struct Membership{ int mode; u64 m; u64* d_set=nullptr; size_t nset=0; u64* d_A=nullptr; size_t nA=0; u64* d_bits=nullptr; double count=0; };

static void worker(int gpu,Shared* Sh){
  const Input& I=*Sh->I; const Opts& O=*Sh->O; CK(cudaSetDevice(gpu)); u64 p=I.p; { size_t fr,tot; cudaMemGetInfo(&fr,&tot); std::lock_guard<std::mutex> g(Sh->mu); Sh->freeStart[gpu]=fr; }
  // host-side Omega representations (built once): total size
  double total=1; for(auto&W:I.F) total*=(double)W.size();
  bool small=(!O.forceMitm)&&(total<=(double)O.maxHalf);
  std::vector<u64> Om, OmA, OmB; u64 mL=powu(p,I.L);
  if(small){ Om={0}; for(auto&W:I.F){ std::vector<u64> nx; nx.reserve(Om.size()*W.size()); for(u64 a:Om) for(u64 w:W) nx.push_back((u64)(((u128)a+w)%mL)); std::sort(nx.begin(),nx.end()); nx.erase(std::unique(nx.begin(),nx.end()),nx.end()); Om.swap(nx);} }
  else { // split factor lists into two halves of balanced product size (greedy by log size)
    std::vector<int> ord(I.F.size()); for(size_t i=0;i<ord.size();i++) ord[i]=i; std::sort(ord.begin(),ord.end(),[&](int a,int b){return I.F[a].size()>I.F[b].size();});
    double la=0,lb=0; std::vector<int> side(I.F.size());
    for(int i:ord){ double l=log((double)I.F[i].size()); if(la<=lb){side[i]=0;la+=l;} else {side[i]=1;lb+=l;} }
    auto build=[&](int s){ std::vector<u64> S={0}; for(size_t i=0;i<I.F.size();i++) if(side[i]==s){ std::vector<u64> nx; nx.reserve(S.size()*I.F[i].size()); for(u64 a:S) for(u64 w:I.F[i]) nx.push_back((u64)(((u128)a+w)%mL)); std::sort(nx.begin(),nx.end()); nx.erase(std::unique(nx.begin(),nx.end()),nx.end()); S.swap(nx); if(S.size()>O.maxHalf){fprintf(stderr,"half exceeds maxHalf (%zu) -- refusing (bounded-memory rule)\n",O.maxHalf); exit(3);} } return S; };
    OmA=build(0); OmB=build(1); }
  std::map<std::pair<int,int>,Membership> cache; // key (j+sv exponent, so)
  size_t tile=O.tile; u64 *d_front,*d_out,*d_coef; unsigned long long* d_cnt; CK(cudaMalloc(&d_front,tile*8)); CK(cudaMalloc(&d_out,tile*p*8)); CK(cudaMalloc(&d_coef,4096*8)); CK(cudaMalloc(&d_cnt,8));
  auto track=[&](){ size_t fr,tot; cudaMemGetInfo(&fr,&tot); std::lock_guard<std::mutex> g(Sh->mu); double used=((double)Sh->freeStart[gpu]-(double)fr)/1048576.0; if(used>Sh->peakUsedMB) Sh->peakUsedMB=used; };
  auto get_membership=[&](int e,int so)->Membership&{ auto key=std::make_pair(e,so); auto it=cache.find(key); if(it!=cache.end()) return it->second; Membership Mb; u64 m=powu(p,e); Mb.m=m; u64 psh=powu(p,so)%m; double t0=now();
    if(small){ std::vector<u64> v; v.reserve(Om.size()); for(u64 o:Om) v.push_back(mulmod(o%m,psh,m)); std::sort(v.begin(),v.end()); v.erase(std::unique(v.begin(),v.end()),v.end()); Mb.mode=0; Mb.nset=v.size(); Mb.count=v.size(); CK(cudaMalloc(&Mb.d_set,v.size()*8)); CK(cudaMemcpy(Mb.d_set,v.data(),v.size()*8,cudaMemcpyHostToDevice)); }
    else if(m<=O.bitsetBits){ size_t nw=(m+63)/64; u64 *S,*T; CK(cudaMalloc(&S,nw*8)); CK(cudaMalloc(&T,nw*8)); CK(cudaMemset(S,0,nw*8)); u64 one=1; CK(cudaMemcpy(S,&one,8,cudaMemcpyHostToDevice)); size_t blocks=(nw+255)/256;
      for(auto&W:I.F){ CK(cudaMemset(T,0,nw*8)); for(u64 w:W){ u64 ws=mulmod(w%m,psh,m); k_rot_or<<<blocks,256>>>(S,T,ws,m,nw);} CK(cudaGetLastError()); std::swap(S,T); }
      CK(cudaDeviceSynchronize()); cudaFree(T); unsigned long long* dc; CK(cudaMalloc(&dc,8)); CK(cudaMemset(dc,0,8)); k_popcount<<<blocks,256>>>(S,nw,dc); unsigned long long cnt; CK(cudaMemcpy(&cnt,dc,8,cudaMemcpyDeviceToHost)); cudaFree(dc); Mb.mode=1; Mb.d_bits=S; Mb.count=(double)cnt; }
    else { std::vector<u64> A,B; for(u64 o:OmA) A.push_back(mulmod(o%m,psh,m)); for(u64 o:OmB) B.push_back(mulmod(o%m,psh,m)); std::sort(A.begin(),A.end()); A.erase(std::unique(A.begin(),A.end()),A.end()); std::sort(B.begin(),B.end()); B.erase(std::unique(B.begin(),B.end()),B.end());
      Mb.mode=2; Mb.nA=A.size(); Mb.nset=B.size(); Mb.count=-1; CK(cudaMalloc(&Mb.d_A,A.size()*8)); CK(cudaMemcpy(Mb.d_A,A.data(),A.size()*8,cudaMemcpyHostToDevice)); CK(cudaMalloc(&Mb.d_set,B.size()*8)); CK(cudaMemcpy(Mb.d_set,B.data(),B.size()*8,cudaMemcpyHostToDevice)); }
    track(); { std::lock_guard<std::mutex> g(Sh->mu); Sh->levels.push_back({e,so,Mb.mode==0?"small":(Mb.mode==1?"bitset":"mitm"),Mb.count,now()-t0}); }
    return cache[key]=Mb; };
  size_t nunits=O.split?I.discs.size()*p:I.discs.size();
  while(true){ int ui=Sh->next.fetch_add(1); if(ui>=(int)nunits) break; int di=O.split?ui/(int)p:ui; u64 rcls=O.split?(u64)(ui%(int)p):0; const Disc& D=I.discs[di]; DiscResult R; R.idx=D.idx; R.J=D.J; if(O.levels&&O.levels<R.J) R.J=O.levels; double t0=now();
    std::vector<u64> front={0}; R.status="ok"; CK(cudaMemcpy(d_coef,D.c.data(),D.M*8,cudaMemcpyHostToDevice));
    for(int j=1;j<=R.J;j++){ int e=j+D.sv; u64 m=powu(p,e); Membership& Mb=get_membership(e,D.so); u64 pj1=powu(p,j-1); u64 psv=powu(p,D.sv)%m; std::vector<u64> nxt;
      if(Mb.mode==2){ double probes=(double)front.size()*(double)p*(double)Mb.nA; if(probes>O.maxProbes){ R.status="probe budget exceeded at level "+std::to_string(j)+" (mitm, "+std::to_string((long long)probes)+" probes)"; break; } }
      for(size_t off=0;off<front.size();off+=tile){ size_t nf=std::min(tile,front.size()-off); CK(cudaMemcpy(d_front,front.data()+off,nf*8,cudaMemcpyHostToDevice)); CK(cudaMemset(d_cnt,0,8)); size_t threads=nf*p; size_t blocks=(threads+255)/256;
        k_expand<<<blocks,256>>>(d_front,nf,p,pj1,m,d_coef,D.M,psv,Mb.mode,Mb.d_set,Mb.nset,Mb.d_A,Mb.nA,Mb.d_bits,d_out,d_cnt); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); unsigned long long cnt; CK(cudaMemcpy(&cnt,d_cnt,8,cudaMemcpyDeviceToHost));
        size_t old=nxt.size(); nxt.resize(old+cnt); if(cnt) CK(cudaMemcpy(nxt.data()+old,d_out,cnt*8,cudaMemcpyDeviceToHost)); }
      front.swap(nxt); if(O.split&&j==1){ std::vector<u64> keep; for(u64 t:front) if(t%p==rcls) keep.push_back(t); front.swap(keep); } R.frontier.push_back(front.size()); Sh->hostBytes.store(front.size()*8);
      if(front.size()*8>O.hostCapGB*1073741824.0){ R.status="host-cap exceeded at level "+std::to_string(j); break; }
      if(front.empty()) break; }
    track(); std::sort(front.begin(),front.end()); R.n_balls=front.size(); R.balls.assign(front.begin(),front.begin()+std::min<size_t>(front.size(),100000)); R.secs=now()-t0;
    { std::lock_guard<std::mutex> g(Sh->mu); DiscResult* tgt=nullptr; for(auto&x:Sh->res) if(x.idx==R.idx){tgt=&x;break;}
      if(!tgt){ Sh->res.push_back(R); } else { for(size_t k=0;k<R.frontier.size();k++){ if(k<tgt->frontier.size()) tgt->frontier[k]+=R.frontier[k]; else tgt->frontier.push_back(R.frontier[k]); } tgt->n_balls+=R.n_balls; tgt->balls.insert(tgt->balls.end(),R.balls.begin(),R.balls.end()); if(tgt->balls.size()>100000) tgt->balls.resize(100000); tgt->secs+=R.secs; if(R.status!="ok") tgt->status=R.status; }
      fprintf(stderr,"[gpu %d] disc %d%s J=%d frontier=",gpu,D.idx,O.split?(" r="+std::to_string(rcls)).c_str():"",R.J); for(size_t s:R.frontier) fprintf(stderr,"%zu ",s); fprintf(stderr,"-> %zu balls (%.2fs) %s\n",R.n_balls,R.secs,R.status.c_str()); } }
  for(auto&kv:cache){ if(kv.second.d_set) cudaFree(kv.second.d_set); if(kv.second.d_A) cudaFree(kv.second.d_A); if(kv.second.d_bits) cudaFree(kv.second.d_bits);} cudaFree(d_front); cudaFree(d_out); cudaFree(d_coef); cudaFree(d_cnt); }

static size_t vmhwm_mb(){ std::ifstream f("/proc/self/status"); std::string l; while(std::getline(f,l)) if(l.rfind("VmHWM:",0)==0){ std::istringstream ss(l.substr(6)); size_t kb; ss>>kb; return kb/1024; } return 0; }
int main(int argc,char**argv){ if(argc<2){fprintf(stderr,"usage: padic_join input.txt [--gpus 0,1] [--bitset-bits N] [--tile N] [--host-cap-gb G] [--max-half N] [--force-mitm] [--split] [--levels J] [--max-probes P] [--out f.json]\n"); return 1;}
  Opts O; O.gpus={0}; for(int i=2;i<argc;i++){ std::string a=argv[i]; auto val=[&](){return std::string(argv[++i]);};
    if(a=="--gpus"){O.gpus.clear(); std::stringstream ss(val()); std::string x; while(std::getline(ss,x,',')) O.gpus.push_back(atoi(x.c_str()));}
    else if(a=="--bitset-bits") O.bitsetBits=strtoull(val().c_str(),0,10); else if(a=="--tile") O.tile=strtoull(val().c_str(),0,10); else if(a=="--host-cap-gb") O.hostCapGB=atof(val().c_str());
    else if(a=="--max-half") O.maxHalf=strtoull(val().c_str(),0,10); else if(a=="--force-mitm") O.forceMitm=true; else if(a=="--split") O.split=true; else if(a=="--max-probes") O.maxProbes=atof(val().c_str()); else if(a=="--levels") O.levels=atoi(val().c_str()); else if(a=="--out") O.out=val(); else {fprintf(stderr,"unknown option %s\n",a.c_str()); return 1;} }
  Input I=read_input(argv[1]); double total=1; for(auto&W:I.F) total*=(double)W.size();
  fprintf(stderr,"p=%llu L=%d discs=%zu factor lists=%zu |Omega|<=%.4g gpus=%zu tile=%zu bitsetBits=%llu\n",I.p,I.L,I.discs.size(),I.F.size(),total,O.gpus.size(),O.tile,O.bitsetBits);
  Shared Sh; Sh.I=&I; Sh.O=&O; double t0=now(); std::vector<std::thread> th; for(int g:O.gpus) th.emplace_back(worker,g,&Sh); for(auto&t:th) t.join(); double wall=now()-t0;
  std::sort(Sh.res.begin(),Sh.res.end(),[](const DiscResult&a,const DiscResult&b){return a.idx<b.idx;}); for(auto&R:Sh.res) std::sort(R.balls.begin(),R.balls.end());
  FILE* f=fopen(O.out.c_str(),"w"); fprintf(f,"{\"p\":%llu,\"L\":%d,\"omega_bound\":%.6g,\"gpus\":%zu,\"wall_s\":%.3f,\"peak_hbm_delta_mb\":%.1f,\"host_vmhwm_mb\":%zu,\"levels\":[",I.p,I.L,total,O.gpus.size(),wall,Sh.peakUsedMB,vmhwm_mb());
  for(size_t i=0;i<Sh.levels.size();i++){ auto&L=Sh.levels[i]; fprintf(f,"%s{\"exp\":%d,\"so\":%d,\"mode\":\"%s\",\"omega_mod_count\":%.0f,\"build_s\":%.3f}",i?",":"",L.j,L.so,L.mode.c_str(),L.omega_count,L.build_s); }
  fprintf(f,"],\"discs\":["); for(size_t i=0;i<Sh.res.size();i++){ auto&R=Sh.res[i]; fprintf(f,"%s{\"idx\":%d,\"J\":%d,\"status\":\"%s\",\"secs\":%.3f,\"frontier\":[",i?",":"",R.idx,R.J,R.status.c_str(),R.secs); for(size_t k=0;k<R.frontier.size();k++) fprintf(f,"%s%zu",k?",":"",R.frontier[k]); fprintf(f,"],\"n_balls\":%zu,\"balls\":[",R.n_balls); for(size_t k=0;k<R.balls.size();k++) fprintf(f,"%s%llu",k?",":"",R.balls[k]); fprintf(f,"]}"); }
  fprintf(f,"]}\n"); fclose(f); fprintf(stderr,"wall %.2fs peak HBM used %.0f MB host VmHWM %zu MB -> %s\n",wall,Sh.peakUsedMB,vmhwm_mb(),O.out.c_str()); return 0; }
