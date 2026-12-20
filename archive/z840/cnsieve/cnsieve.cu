// cnsieve.cu -- GPU congruent-number sieve for the perfect cuboid.
// NO cuboid-specific machinery: the entire search is Euclid-pair arithmetic + squarefree parts.
//
// Frontier C399/C400 restates the cuboid problem as: two NON-SIMILAR rational right triangles of
// EQUAL area d, one of which is an "angle-double", satisfying (C2).  Reduced (cn_derive.py) to raw
// Euclid pairs (m,n), gcd=1, m>n>0, opposite parity -- legs (m^2-n^2, 2mn), hyp C=m^2+n^2,
// area A=mn(m^2-n^2):
//     bucket key : d = sf(A),  A = m*n*(m-n)*(m+n)      [every factor <= 2M: one SPF table]
//     (C1')      : m^2+n^2 is a perfect square
//     (C2)       : (C_P*C_Q)^2 - 16*A_P*A_Q is a perfect square
//     (C3)       : (m_P,n_P) != (m_Q,n_Q)
// Positive control: the diagonal P==Q passes (C2) identically, since
//     C^4 - 16A^2 = (m^2-2mn-n^2)^2 (m^2+2mn-n^2)^2.
//
// (C1') means (n,m,sqrt(m^2+n^2)) is itself a primitive Pythagorean triple, so angle-doubles are
// DOUBLY-PYTHAGOREAN and enumerate directly in O(M) via a nested Euclid pair {m,n}={k^2-l^2,2kl}
// (verified equal to the brute-force set).  Only the PARTNER side needs the O(M^2) GPU scan.
//
// This binary does bucketing only.  Candidate pairs go to a file and cnverify.py applies (C2) in
// unbounded integers -- (C_P C_Q)^2 exceeds 128 bits past M~1500, and matches are rare enough that
// exact big-integer arithmetic there is free.
//
// nvcc -O3 -arch=sm_70 -o cnsieve cnsieve.cu
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
#ifndef USE_TAB
#define USE_TAB 1
#endif
typedef unsigned long long u64; typedef unsigned __int128 u128; typedef unsigned uint;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}

__device__ __forceinline__ u64 hmix(u64 v){ v^=v>>33; v*=0xff51afd7ed558ccdULL; v^=v>>33; v*=0xc4ceb9fe1a85ec53ULL; v^=v>>33; return v; }
static inline u64 hmix_h(u64 v){ v^=v>>33; v*=0xff51afd7ed558ccdULL; v^=v>>33; v*=0xc4ceb9fe1a85ec53ULL; v^=v>>33; return v; }

__device__ __forceinline__ u64 gcd64(u64 a, u64 b){ while(b){ u64 t=a%b; a=b; b=t; } return a; }

// squarefree part of m*n*(m-n)*(m+n) from a PRECOMPUTED squarefree-part table.
// For squarefree x,y:  sf(x*y) = x*y/gcd(x,y)^2 = (x/g)*(y/g).  Four loads + three gcds, versus
// ~32 dependent loads walking four SPF chains -- the table is the same size, the traffic is 8x less.
__device__ __forceinline__ u128 sf_area_tab(uint m, uint n, const uint* __restrict__ sfv){
  u64 a=sfv[m], b=sfv[n], c=sfv[m-n], e=sfv[m+n];
  u64 g=gcd64(a,b), d1=(a/g)*(b/g);
  u64 h=gcd64(c,e), d2=(c/h)*(e/h);
  u64 k=gcd64(d1,d2);
  return (u128)(d1/k)*(u128)(d2/k);
}

// squarefree part of m*n*(m-n)*(m+n) via the smallest-prime-factor table
__device__ __forceinline__ u128 sf_area(uint m, uint n, const uint* __restrict__ spf){
  uint f[4]={m,n,m-n,m+n};
  uint pr[40]; int ex[40]; int np=0;
  for(int k=0;k<4;k++){
    uint v=f[k];
    while(v>1){ uint p=spf[v]; int e=0; while(v%p==0){ v/=p; e++; }
      int idx=-1;
      for(int i=0;i<np;i++) if(pr[i]==p){ idx=i; break; }
      if(idx<0){ if(np<40){ pr[np]=p; ex[np]=e; np++; } } else ex[idx]+=e; }
  }
  u128 d=1;
  for(int i=0;i<np;i++) if(ex[i]&1) d*=(u128)pr[i];
  return d;
}

// one thread per (m,n) slot; emits (m,n) whose squarefree area part matches some angle-double's
__global__ void k_scan(u64 base, u64 total, const uint* __restrict__ spf,
                       const u64* __restrict__ hlo, const u64* __restrict__ hhi, uint hb,
                       uint* out, unsigned long long* cnt, unsigned long long maxout){
  u64 idx = blockIdx.x*(u64)blockDim.x + threadIdx.x;
  if(idx >= total) return;
  // row m occupies [(m-1)(m-2)/2, m(m-1)/2): one thread per valid (m,n), no wasted lanes
  u64 t = idx + base;
  uint m = (uint)(1.5 + sqrt(2.0*(double)t + 0.25));
  while(m>2 && (u64)(m-1)*(m-2)/2 > t) m--;
  while((u64)m*(m-1)/2 <= t) m++;
  uint n = 1 + (uint)(t - (u64)(m-1)*(m-2)/2);
  if(((m-n)&1u)==0) return;                                // opposite parity
  { uint a=m,b=n; while(b){ uint t=a%b; a=b; b=t; } if(a!=1) return; }   // gcd(m,n)==1
  u128 d = USE_TAB ? sf_area_tab(m,n,spf) : sf_area(m,n,spf);
  u64 lo=(u64)d, hi=(u64)(d>>64);
  uint h=(uint)(hmix(lo^(hi*0x9E3779B97F4A7C15ULL))&(hb-1));
  for(uint probe=0; probe<hb; probe++){                    // bounded: cannot spin
    if(hlo[h]==~0ULL && hhi[h]==~0ULL) return;             // empty slot -> not present
    if(hlo[h]==lo && hhi[h]==hi){
      unsigned long long o=atomicAdd(cnt,1ULL);
      if(o<maxout){ out[2*o]=m; out[2*o+1]=n; }
      return;
    }
    h=(h+1)&(hb-1);
  }
}

int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: cnsieve M [--gpu G] [--shard i/N] [--out FILE] [--check]\n"); return 1; }
  uint M=(uint)atoll(argv[1]); int gpu=0, si=0, sn=1; bool check=false;
  uint mlo=2, admin=2, admax=0;
  const char* outf="cn_matches.txt";
  for(int i=2;i<argc;i++){
    if(!strcmp(argv[i],"--gpu")&&i+1<argc) gpu=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--shard")&&i+1<argc){ sscanf(argv[++i],"%d/%d",&si,&sn); }
    else if(!strcmp(argv[i],"--out")&&i+1<argc) outf=argv[++i];
    else if(!strcmp(argv[i],"--mlo")&&i+1<argc) mlo=(uint)atoll(argv[++i]);       // partner scan lower bound
    else if(!strcmp(argv[i],"--admin")&&i+1<argc) admin=(uint)atoll(argv[++i]);   // angle-double lower bound
    else if(!strcmp(argv[i],"--admax")&&i+1<argc) admax=(uint)atoll(argv[++i]);   // angle-double upper bound
    else if(!strcmp(argv[i],"--check")) check=true;
  }
  if(admax==0) admax=M;
  if(mlo<2) mlo=2;
  uint L=2*(M>admax?M:admax)+2;
  std::vector<uint> spf(L); for(uint i=0;i<L;i++) spf[i]=i;
  for(u64 i=2;i*i<L;i++) if(spf[i]==i) for(u64 j=i*i;j<L;j+=i) if(spf[j]==(uint)j) spf[j]=(uint)i;
  std::vector<uint> sfv(L); sfv[0]=0; if(L>1) sfv[1]=1;
  for(uint v=2;v<L;v++){ uint p=spf[v], w=v/p; sfv[v] = (w%p==0) ? sfv[w/p] : sfv[w]*p; }
  auto sf_host=[&](uint m,uint n)->u128{
    uint f[4]={m,n,m-n,m+n}; uint pr[64]; int ex[64]; int np=0;
    for(int k=0;k<4;k++){ uint v=f[k]; while(v>1){ uint p=spf[v]; int e=0; while(v%p==0){v/=p;e++;}
      int idx=-1; for(int i=0;i<np;i++) if(pr[i]==p){idx=i;break;}
      if(idx<0){pr[np]=p;ex[np]=e;np++;} else ex[idx]+=e; } }
    u128 d=1; for(int i=0;i<np;i++) if(ex[i]&1) d*=(u128)pr[i]; return d; };

  // ---- angle-doubles in O(M) by nested Euclid: {m,n} = {k^2-l^2, 2kl}
  double t0=now();
  std::vector<std::pair<uint,uint>> ad;
  for(u64 k=2; k*k<=(u64)admax+(u64)admax; k++){
    for(u64 l=1;l<k;l++){
      if(((k-l)&1ULL)==0) continue; { u64 a=k,b=l; while(b){u64 t=a%b;a=b;b=t;} if(a!=1) continue; }
      u64 p=k*k-l*l, q=2*k*l; u64 m=std::max(p,q), n=std::min(p,q);
      if(m>=admin && m<=admax && n>=1) ad.push_back({(uint)m,(uint)n});
    }
  }
  std::sort(ad.begin(),ad.end()); ad.erase(std::unique(ad.begin(),ad.end()),ad.end());
  if(check){                                                // cross-check vs brute force
    std::vector<std::pair<uint,uint>> br;
    for(uint m=admin;m<=admax;m++) for(uint n=1;n<m;n++){
      if(((m-n)&1u)==0) continue; uint a=m,b=n; while(b){uint t=a%b;a=b;b=t;} if(a!=1) continue;
      u64 c=(u64)m*m+(u64)n*n; u64 r=(u64)(sqrt((double)c)+0.5); while(r*r>c)r--; while((r+1)*(r+1)<=c)r++;
      if(r*r==c) br.push_back({m,n}); }
    std::sort(br.begin(),br.end());
    fprintf(stderr,"# CHECK angle-doubles nested=%zu brute=%zu %s\n",ad.size(),br.size(),
            (ad==br)?"IDENTICAL -- OK":"*** MISMATCH ***");
    if(ad!=br) return 4;
  }
  fprintf(stderr,"# M=%u  partners m in [%u,%u]  angle-doubles m in [%u,%u] count=%zu  (%.2fs)\n",
          M,mlo,M,admin,admax,ad.size(),now()-t0);

  uint hb=1; while((u64)hb < 4ULL*ad.size()+64) hb<<=1;
  std::vector<u64> hlo(hb,~0ULL), hhi(hb,~0ULL);
  for(auto&P:ad){ u128 d=sf_host(P.first,P.second); u64 lo=(u64)d, hi=(u64)(d>>64);
    uint h=(uint)(hmix_h(lo^(hi*0x9E3779B97F4A7C15ULL))&(hb-1));
    while(!(hlo[h]==~0ULL&&hhi[h]==~0ULL)){ if(hlo[h]==lo&&hhi[h]==hi) break; h=(h+1)&(hb-1);} hlo[h]=lo; hhi[h]=hi; }

  CK(cudaSetDevice(gpu));
  cudaDeviceProp pr; CK(cudaGetDeviceProperties(&pr,gpu));
  fprintf(stderr,"# GPU %d = %s (sm_%d%d, %zu MiB)  shard %d/%d\n",gpu,pr.name,pr.major,pr.minor,
          pr.totalGlobalMem>>20,si,sn);
  uint *d_spf; CK(cudaMalloc(&d_spf,(size_t)L*4));
  CK(cudaMemcpy(d_spf,(USE_TAB?sfv.data():spf.data()),(size_t)L*4,cudaMemcpyHostToDevice));
  u64 *d_hlo,*d_hhi; CK(cudaMalloc(&d_hlo,(size_t)hb*8)); CK(cudaMalloc(&d_hhi,(size_t)hb*8));
  CK(cudaMemcpy(d_hlo,hlo.data(),(size_t)hb*8,cudaMemcpyHostToDevice)); CK(cudaMemcpy(d_hhi,hhi.data(),(size_t)hb*8,cudaMemcpyHostToDevice));
  const unsigned long long maxout=1ULL<<25;
  uint* d_out; CK(cudaMalloc(&d_out,maxout*8)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8)); CK(cudaMemset(d_cnt,0,8));

  // shard on the triangular measure itself: every shard gets exactly the same number of (m,n)
  auto TRI=[](u64 v)->u64{ return v<2?0ULL:(v-1)*(v-2)/2; };
  double t1=now(); u64 scanned=0;
  const u64 STEP=1ULL<<28;
  u64 B0=TRI(mlo), B1=TRI((u64)M+1);
  u64 b0=B0+(B1-B0)*(u64)si/(u64)sn, b1=B0+(B1-B0)*(u64)(si+1)/(u64)sn;
  for(u64 a=b0;a<b1;a+=STEP){
    u64 total=std::min(b1,a+STEP)-a;
    u64 grid=(total+255)/256;
    k_scan<<<(uint)grid,256>>>(a,total,d_spf,d_hlo,d_hhi,hb,d_out,d_cnt,maxout);
    CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); scanned+=total;
  }
  unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost));
  double t2=now();
  fprintf(stderr,"# tri-range [%llu,%llu): scanned %llu slots in %.2fs (%.3g/s); bucket matches %llu\n",
          (unsigned long long)b0,(unsigned long long)b1,(unsigned long long)scanned,t2-t1,scanned/(t2-t1),c);
  if(c>maxout){ fprintf(stderr,"*** output overflow (%llu > %llu) -- shard smaller ***\n",c,maxout); return 3; }
  std::vector<uint> ho(2*c); if(c) CK(cudaMemcpy(ho.data(),d_out,c*8,cudaMemcpyDeviceToHost));
  FILE*f=fopen(outf,"w");
  fprintf(f,"# M %u shard %d/%d mlo %u admin %u admax %u tri %llu %llu scanned %llu\n",
          M,si,sn,mlo,admin,admax,(unsigned long long)b0,(unsigned long long)b1,(unsigned long long)scanned);
  for(auto&P:ad) fprintf(f,"A %u %u\n",P.first,P.second);
  for(unsigned long long j=0;j<c;j++) fprintf(f,"P %u %u\n",ho[2*j],ho[2*j+1]);
  fclose(f);
  fprintf(stderr,"# wrote %s (%zu angle-doubles + %llu partners)\n",outf,ad.size(),c);
  return 0;
}
