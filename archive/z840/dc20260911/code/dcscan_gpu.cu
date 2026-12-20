// dcscan_gpu — CUDA production port of the exact complete-partner walk.
//
// Same mathematics and same walk as code/dcscan.cpp: for every target k the
// two-pointer walk over the sorted partner squares certifies the minimum of
// |S_i+S_j-S_k| over ALL pairs; an exact zero is a perfect cuboid.  One thread
// per target; consecutive threads take consecutive (sorted) targets so a warp's
// walks stay spatially close and its loads coalesce.  Squares are exact
// fixed-width unsigned limbs (4, 6 or 8 x 64 bits chosen from the size of x).
// --krange k0 k1 walks only targets in [k0,k1) so one edge can be split across
// several GPUs; the host merges the per-part top lists.
//
// Floating point appears only in the per-target ranking estimate (double); the
// emitted top list carries exact integers and is re-ranked exactly downstream.
#include <cuda_runtime.h>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cmath>
#ifdef _OPENMP
#include <omp.h>
#endif
typedef unsigned __int128 u128;
#define HD __host__ __device__ __forceinline__

template<int L> struct W { unsigned long long v[L]; };

template<int L> HD W<L> zero(){ W<L> r; for(int i=0;i<L;i++) r.v[i]=0; return r; }
template<int L> HD W<L> from128(u128 a){ W<L> r=zero<L>(); r.v[0]=(unsigned long long)a; if(L>1) r.v[1]=(unsigned long long)(a>>64); return r; }
template<int L> HD W<L> add(const W<L>&a,const W<L>&b){
  W<L> r; unsigned long long c=0;
  #pragma unroll
  for(int i=0;i<L;i++){ unsigned long long s=a.v[i]+b.v[i]; unsigned long long c1=(s<a.v[i]); unsigned long long t=s+c; unsigned long long c2=(t<s); r.v[i]=t; c=c1|c2; }
  return r;
}
template<int L> HD W<L> sub(const W<L>&a,const W<L>&b){
  W<L> r; unsigned long long br=0;
  #pragma unroll
  for(int i=0;i<L;i++){ unsigned long long d=a.v[i]-b.v[i]; unsigned long long b1=(a.v[i]<b.v[i]); unsigned long long t=d-br; unsigned long long b2=(d<br); r.v[i]=t; br=b1|b2; }
  return r;
}
template<int L> HD bool lt(const W<L>&a,const W<L>&b){
  #pragma unroll
  for(int i=L-1;i>=0;i--){ if(a.v[i]!=b.v[i]) return a.v[i]<b.v[i]; }
  return false;
}
template<int L> HD int cmp(const W<L>&a,const W<L>&b){ return lt<L>(a,b)?-1:(lt<L>(b,a)?1:0); }
template<int L> HD bool isz(const W<L>&a){ unsigned long long o=0; for(int i=0;i<L;i++) o|=a.v[i]; return o==0; }
template<int L> HD double todbl(const W<L>&a){ double r=0; for(int i=L-1;i>=0;i--) r=r*18446744073709551616.0+(double)a.v[i]; return r; }

// ---------------- host-only exact helpers ----------------
template<int H> static W<2*H> mul(const W<H>&a,const W<H>&b){
  W<2*H> r=zero<2*H>();
  for(int i=0;i<H;i++){ unsigned long long carry=0;
    for(int j=0;j<H;j++){ u128 t=(u128)a.v[i]*b.v[j]+r.v[i+j]+carry; r.v[i+j]=(unsigned long long)t; carry=(unsigned long long)(t>>64); }
    if(i+H<2*H) r.v[i+H]+=carry; }
  return r;
}
template<int L> static W<L> divu(const W<L>&a,u128 d){   // exact division by d (d | a assumed; remainder discarded)
  W<L> q=zero<L>();
  if(d>>64==0){ unsigned long long dv=(unsigned long long)d, rem=0;
    for(int i=L-1;i>=0;i--){ u128 cur=((u128)rem<<64)|a.v[i]; q.v[i]=(unsigned long long)(cur/dv); rem=(unsigned long long)(cur%dv); } }
  else { u128 rem=0;
    for(int i=L-1;i>=0;i--) for(int b=63;b>=0;b--){ rem=(rem<<1)|((a.v[i]>>b)&1ULL); if(rem>=d){ rem-=d; q.v[i]|=(1ULL<<b); } } }
  return q;
}
template<int L> static W<L> shr1(W<L> a){ for(int i=0;i<L-1;i++) a.v[i]=(a.v[i]>>1)|(a.v[i+1]<<63); a.v[L-1]>>=1; return a; }
template<int L> static std::string dec(const W<L>&a){
  unsigned long long t[L]; for(int i=0;i<L;i++) t[i]=a.v[i]; std::string s; bool nz=true;
  while(nz){ u128 rem=0; nz=false; for(int i=L-1;i>=0;i--){ u128 cur=(rem<<64)|t[i]; t[i]=(unsigned long long)(cur/10); rem=cur%10; if(t[i]) nz=true; } s.push_back('0'+(char)rem); }
  std::reverse(s.begin(),s.end()); return s.empty()?"0":s;
}
static std::string u128dec(u128 a){ std::string s; if(!a) return "0"; while(a){ s.push_back('0'+(char)(a%10)); a/=10;} std::reverse(s.begin(),s.end()); return s; }
static double wall(){ return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static std::vector<std::pair<u128,unsigned>> FACT; static u128 X;
static void gendiv(size_t idx,u128 cur,std::vector<u128>&out){
  if(idx==FACT.size()){ out.push_back(cur); return; }
  u128 p=FACT[idx].first; unsigned e=FACT[idx].second; u128 v=cur;
  for(unsigned a=0;a<=2*e;a++){ if(a){ if(v>(X-1)/p) break; v*=p; } if(v>=X) break; gendiv(idx+1,v,out); }
}
#define FAIL(msg) do{ fprintf(stderr,"INCOMPLETE: %s\n",msg); return 3; }while(0)
#define CK(call) do{ cudaError_t e_=(call); if(e_!=cudaSuccess){ fprintf(stderr,"INCOMPLETE: CUDA %s at %s:%d\n",cudaGetErrorString(e_),__FILE__,__LINE__); return 3; } }while(0)

struct Out { double bits; int bi,bj,zero; };

// Vectorised read-only global load of one L-limb square (16-byte lanes).
template<int L> __device__ __forceinline__ W<L> ldS(const W<L>* __restrict__ S,int i){
  const ulonglong2* p=reinterpret_cast<const ulonglong2*>(S+i); W<L> r;
  #pragma unroll
  for(int q=0;q<L/2;q++){ ulonglong2 t=__ldg(p+q); r.v[2*q]=t.x; r.v[2*q+1]=t.y; }
  return r;
}

template<int L>
__global__ void walk_kernel(const W<L>* __restrict__ S,int n,int k0,int k1,Out* __restrict__ out){
  int k=k0+blockIdx.x*blockDim.x+threadIdx.x; if(k>=k1) return;
  const W<L> T=ldS<L>(S,k);
  int lo=0, hi=n-1; W<L> bd,Tlo,Thi; bool have=false,satlo=false; int bi=-1,bj=-1,zr=0;
  while(lo<hi){
    const W<L> N=add<L>(ldS<L>(S,lo),ldS<L>(S,hi));
    if(have){
      if(!satlo && !lt<L>(Tlo,N)){ lo++; continue; }
      if(!lt<L>(N,Thi)){ hi--; continue; }
    }
    const int c=cmp<L>(N,T);
    if(lo!=k && hi!=k){
      if(c==0){ zr=1; bi=lo; bj=hi; bd=zero<L>(); have=true; break; }
      const W<L> d=(c<0)?sub<L>(T,N):sub<L>(N,T);
      if(!have || lt<L>(d,bd)){ bd=d; have=true; bi=lo; bj=hi; satlo=!lt<L>(bd,T); if(!satlo) Tlo=sub<L>(T,bd); Thi=add<L>(T,bd); }
    }
    lo+=(c<0); hi-=(c>=0);
  }
  Out o; o.bi=bi; o.bj=bj; o.zero=zr;
  o.bits = (!have||zr) ? (zr?1e9:-1.0) : (log2(todbl<L>(T))-log2(todbl<L>(bd)));
  out[k-k0]=o;
}

template<int H> static int run(const std::vector<u128>&ds,size_t topcap,const char*tag,long long k0,long long k1,double t0,double t_prep){
  constexpr int L=2*H;
  const size_t n=ds.size();
  if(k1<0||k1>(long long)n) k1=(long long)n; if(k0<0) k0=0; if(k0>=k1) FAIL("empty krange");
  std::vector<W<L>> S(n);
  const W<H> WX=from128<H>(X); const W<L> X2=mul<H>(WX,WX);
  auto partner=[&](size_t t){ W<L> q=divu<L>(X2,ds[t]); W<L> yy=shr1<L>(sub<L>(q,from128<L>(ds[t]))); W<H> y; for(int i=0;i<H;i++) y.v[i]=yy.v[i]; return y; };
  #pragma omp parallel for schedule(static)
  for(size_t t=0;t<n;t++){ W<H> y=partner(t); S[t]=mul<H>(y,y); }
  for(size_t t=1;t<n;t++) if(cmp<L>(S[t-1],S[t])>=0) FAIL("partner squares not strictly increasing");
  double t_build=wall();
  W<L>* dS=nullptr; Out* dO=nullptr; const size_t m=(size_t)(k1-k0);
  CK(cudaMalloc(&dS,n*sizeof(W<L>))); CK(cudaMalloc(&dO,m*sizeof(Out)));
  CK(cudaMemcpy(dS,S.data(),n*sizeof(W<L>),cudaMemcpyHostToDevice));
  cudaEvent_t e0,e1; CK(cudaEventCreate(&e0)); CK(cudaEventCreate(&e1));
  CK(cudaEventRecord(e0));
  walk_kernel<L><<<(unsigned)((m+127)/128),128>>>(dS,(int)n,(int)k0,(int)k1,dO);
  CK(cudaEventRecord(e1)); CK(cudaEventSynchronize(e1)); CK(cudaGetLastError());
  float ms=0; CK(cudaEventElapsedTime(&ms,e0,e1));
  std::vector<Out> O(m); CK(cudaMemcpy(O.data(),dO,m*sizeof(Out),cudaMemcpyDeviceToHost));
  cudaFree(dS); cudaFree(dO);
  double t_scan=wall();
  // rank: exact zeros first, then by the double estimate; exact integers emitted for the top list
  std::vector<size_t> idx; idx.reserve(m); size_t zeros=0;
  for(size_t t=0;t<m;t++){ if(O[t].bi>=0) idx.push_back(t); zeros+=O[t].zero; }
  size_t keep=std::min(idx.size(),topcap);
  std::partial_sort(idx.begin(),idx.begin()+keep,idx.end(),[&](size_t a,size_t b){ return O[a].bits>O[b].bits; });
  idx.resize(keep);
  int dev=0; cudaGetDevice(&dev); cudaDeviceProp prop; cudaGetDeviceProperties(&prop,dev);
  printf("{\"tag\":\"%s\",\"x\":\"%s\",\"partners\":%zu,\"limbs_y\":%d,\"device\":\"%s\",\"krange\":[%lld,%lld],\"prep_seconds\":%.6f,\"build_seconds\":%.6f,\"scan_seconds\":%.6f,\"total_seconds\":%.6f,\"steps_estimate\":%.0f,\"ns_per_step\":%.5f,\"exact_zero_targets\":%zu,\"cuboids\":[",
    tag,u128dec(X).c_str(),n,H,prop.name,k0,k1,t_prep-t0,t_build-t_prep,ms/1000.0,t_scan-t0,(double)m*(double)n,(ms*1e6)/((double)m*(double)n),zeros);
  bool first=true;
  for(size_t t=0;t<m;t++) if(O[t].zero){ int k=(int)(k0+t); W<H> y=partner(O[t].bi),z=partner(O[t].bj),c=partner(k);
    printf("%s{\"exact_zero\":true,\"i\":%d,\"j\":%d,\"k\":%d,\"y\":\"%s\",\"z\":\"%s\",\"c\":\"%s\"}",first?"":",",O[t].bi,O[t].bj,k,dec<H>(y).c_str(),dec<H>(z).c_str(),dec<H>(c).c_str()); first=false; }
  printf("],\"top\":[");
  for(size_t q=0;q<idx.size();q++){ size_t t=idx[q]; int k=(int)(k0+t), i=O[t].bi, j=O[t].bj;
    W<L> N=add<L>(S[i],S[j]); const W<L>&T=S[k]; int c=cmp<L>(N,T); W<L> d=(c<0)?sub<L>(T,N):sub<L>(N,T);
    W<H> y=partner(i),z=partner(j),cc=partner(k);
    printf("%s{\"bits\":%.10f,\"y\":\"%s\",\"z\":\"%s\",\"c\":\"%s\",\"delta\":\"%s\",\"sign\":%d,\"d_y\":\"%s\",\"d_z\":\"%s\",\"d_c\":\"%s\",\"i\":%d,\"j\":%d,\"k\":%d}",
      q?",":"",O[t].bits,dec<H>(y).c_str(),dec<H>(z).c_str(),dec<H>(cc).c_str(),dec<L>(d).c_str(),c<0?-1:1,u128dec(ds[i]).c_str(),u128dec(ds[j]).c_str(),u128dec(ds[k]).c_str(),i,j,k); }
  printf("]}\n"); fflush(stdout); return 0;
}

int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: dcscan_gpu p^e,p^e,... [--top K] [--tag NAME] [--krange k0 k1]\n"); return 2; }
  size_t topcap=32; const char*tag="run"; long long k0=0,k1=-1;
  for(int i=2;i<argc;i++){ std::string f=argv[i];
    if(f=="--top"&&i+1<argc) topcap=(size_t)atoi(argv[++i]);
    else if(f=="--tag"&&i+1<argc) tag=argv[++i];
    else if(f=="--krange"&&i+2<argc){ k0=atoll(argv[++i]); k1=atoll(argv[++i]); }
    else { fprintf(stderr,"INCOMPLETE: unknown argument %s\n",f.c_str()); return 2; } }
  { std::string s=argv[1]; size_t pos=0;
    while(pos<s.size()){ size_t c=s.find(',',pos); if(c==std::string::npos) c=s.size(); std::string tok=s.substr(pos,c-pos);
      size_t caret=tok.find('^'); u128 p=0; unsigned e=1; std::string ps=caret==std::string::npos?tok:tok.substr(0,caret);
      if(caret!=std::string::npos) e=(unsigned)atoi(tok.c_str()+caret+1);
      for(char ch:ps){ if(ch<'0'||ch>'9'){ fprintf(stderr,"INCOMPLETE: bad prime token\n"); return 2; } p=p*10+(ch-'0'); }
      if(p<3||!(p&1)||e<1){ fprintf(stderr,"INCOMPLETE: primes must be odd and >1\n"); return 2; }
      FACT.push_back({p,e}); pos=c+1; } }
  std::sort(FACT.begin(),FACT.end(),[](auto&a,auto&b){return a.first>b.first;});
  for(size_t i=1;i<FACT.size();i++) if(FACT[i].first==FACT[i-1].first){ fprintf(stderr,"INCOMPLETE: repeated prime\n"); return 2; }
  X=1; for(auto&pe:FACT) for(unsigned j=0;j<pe.second;j++){ if(X>((u128)1<<126)/pe.first){ fprintf(stderr,"INCOMPLETE: x exceeds 2^126\n"); return 3; } X*=pe.first; }
  double t0=wall();
  std::vector<u128> ds; gendiv(0,(u128)1,ds); std::sort(ds.begin(),ds.end(),std::greater<u128>());
  { size_t tau=1; for(auto&pe:FACT) tau*=2*pe.second+1; if(ds.size()!=(tau-1)/2){ fprintf(stderr,"INCOMPLETE: partner census\n"); return 3; } }
  if(ds.size()>2000000000ULL) FAIL("partner count exceeds int32 indexing");
  double t_prep=wall();
  int xb=0; { u128 t=X; while(t){ xb++; t>>=1; } }
  int H=(2*xb+63)/64; if(H<2) H=2;
  if(H<=2) return run<2>(ds,topcap,tag,k0,k1,t0,t_prep);
  if(H<=3) return run<3>(ds,topcap,tag,k0,k1,t0,t_prep);
  if(H<=4) return run<4>(ds,topcap,tag,k0,k1,t0,t_prep);
  FAIL("x too large for compiled limb widths");
}
