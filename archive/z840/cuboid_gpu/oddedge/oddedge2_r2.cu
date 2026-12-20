// oddedge2.cu -- odd-edge perfect-cuboid search, v2: one CUDA block per x, S_x (even legs, exact 128-bit) in shared memory,
// residue-lemma group split (19/11/7/5) for the pair loop, hashed c^2 probe, heavy-x global-memory path. See README.md for the proofs.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define MAXF 12
#define MAXS 3072       // even legs kept in shared memory per x
#define HB 8192         // hash buckets (u32, atomicCAS)
#define HEAVYS 65536    // legs per heavy x (global scratch)
#define HHB (1<<17)
#define NT 256
__constant__ u64 c_plant[5];   // planted control: x, leg1 lo/hi, leg2 lo/hi (0 = none)
__constant__ int c_mode;        // 0 = production (residue lemmas on), 1 = control (lemmas off)
__global__ void k_sieve(const unsigned* __restrict__ primes, unsigned np, u64 X0, unsigned B, unsigned* fac, unsigned* nf, unsigned* overflow){
  unsigned pi=blockIdx.x; if(pi>=np) return; u64 p=primes[pi]; unsigned t=threadIdx.x;
  u64 m=((X0+p-1)/p)*p; if((m&1ULL)==0) m+=p; u64 end=X0+2ULL*B; m+=2ULL*p*t;
  for(; m<end; m+=2ULL*p*blockDim.x){ unsigned i=(unsigned)((m-X0)>>1); unsigned k=atomicAdd(&nf[i],1u); if(k<MAXF) fac[(size_t)i*MAXF+k]=(unsigned)p; else atomicOr(&overflow[i>>5],1u<<(i&31)); }
}
__device__ __forceinline__ u64 hash64(u64 v){ return (v*0x9E3779B97F4A7C15ULL)>>20; }   // multiply-shift; low bits masked by the caller
__device__ __forceinline__ unsigned mod128_small(u64 lo, u64 hi, unsigned q){ // (hi*2^64+lo) mod q for small q
  u64 t=(u64)((((u128)1)<<64)%q); return (unsigned)((((hi%q)*t)%q + lo%q)%q); }
// core search for one x; S arrays and hash in memory pointed to by the args (shared or global)
__device__ void search_x(u64 x, const unsigned* fac, unsigned k, u64* Slo, u64* Shi, unsigned char* mask, unsigned* htab, unsigned maxs, unsigned hb, unsigned* s_ns, unsigned* s_ovf, u64* out, unsigned long long* cnt, unsigned long long maxout){
  __shared__ u64 pr[MAXF+1]; __shared__ unsigned ex[MAXF+1]; __shared__ unsigned nd, tot; __shared__ unsigned xq[5]; __shared__ unsigned grpq;
  if(threadIdx.x==0){ u64 rem=x; unsigned d=0;
    for(unsigned j=0;j<k;j++){ u64 p=fac[j]; unsigned e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[d]=p; ex[d]=e; d++; } }
    if(rem>1){ pr[d]=rem; ex[d]=1; d++; } nd=d; unsigned t=1; for(unsigned j=0;j<d;j++) t*=(2*ex[j]+1); tot=((c_mode==2&&nd<3)?0u:t); *s_ns=0; *s_ovf=0;
    const unsigned qs[5]={3,5,7,11,19}; for(int i=0;i<5;i++) xq[i]=(unsigned)(x%qs[i]);
    grpq = (xq[4]!=0)?19:(xq[3]!=0)?11:(xq[2]!=0)?7:(xq[1]!=0)?5:0; }
  __syncthreads();
  for(unsigned h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=0xffffffffu;
  // divisor enumeration: thread-strided over mixed-radix index t
  for(unsigned t=threadIdx.x; t<tot; t+=blockDim.x){
    unsigned r=t; u64 ulo=1,uhi=0,vlo=1,vhi=0;
    for(unsigned j=0;j<nd;j++){ unsigned f=r%(2*ex[j]+1); r/=(2*ex[j]+1);
      for(unsigned c=0;c<f;c++){ u64 h=__umul64hi(ulo,pr[j]); ulo*=pr[j]; uhi=uhi*pr[j]+h; }
      for(unsigned c=0;c<2*ex[j]-f;c++){ u64 h=__umul64hi(vlo,pr[j]); vlo*=pr[j]; vhi=vhi*pr[j]+h; } }
    bool uless=(uhi<vhi)||(uhi==vhi&&ulo<vlo); if(!uless) continue;
    if((ulo&7ULL)!=(vlo&7ULL)) continue;                       // leg divisible by 4  <=>  u == v (mod 8)
    u64 dlo=vlo-ulo; u64 dhi=vhi-uhi-(vlo<ulo?1:0); u64 llo=(dlo>>1)|(dhi<<63); u64 lhi=dhi>>1;
    unsigned char m=0; const unsigned qs[5]={3,5,7,11,19}; for(int i=0;i<5;i++) if(mod128_small(llo,lhi,qs[i])==0) m|=(1<<i);
    unsigned idx=atomicAdd(s_ns,1u); if(idx<maxs){ Slo[idx]=llo; Shi[idx]=lhi; mask[idx]=m; } else *s_ovf=1;
  }
  __syncthreads();
  if(threadIdx.x==0 && c_plant[0]==x){ for(int q=0;q<2;q++){ if(c_plant[1+2*q]==0 && c_plant[2+2*q]==0) continue; unsigned idx=atomicAdd(s_ns,1u); if(idx<maxs){ Slo[idx]=c_plant[1+2*q]; Shi[idx]=c_plant[2+2*q]; mask[idx]=0xff; } else *s_ovf=1; } }
  __syncthreads(); unsigned ns=*s_ns; if(*s_ovf){ return; } if(ns<3) return;
  // hash c^2 mod 2^64 -> index (atomicCAS linear probing)
  for(unsigned a=threadIdx.x; a<ns; a+=blockDim.x){ u64 key=Slo[a]*Slo[a]; unsigned h=(unsigned)(hash64(key)&(hb-1)); while(atomicCAS(&htab[h],0xffffffffu,a)!=0xffffffffu) h=(h+1)&(hb-1); }
  // group lists: G[q] = indices of legs divisible by q, for q in {5,7,11,19} not dividing x (bit positions 1..4); stored after the mask array
  __shared__ unsigned gcount[5]; __shared__ unsigned gstart[5]; unsigned short* G=(unsigned short*)(mask+maxs);   // capacity: maxs entries per group would be too much; use total capacity 2*maxs shared among groups
  if(threadIdx.x==0){ for(int i=0;i<5;i++) gcount[i]=0; }
  __syncthreads();
  for(unsigned a=threadIdx.x; a<ns; a+=blockDim.x) for(int i=1;i<5;i++) if(xq[i]!=0 && (mask[a]&(1<<i))) atomicAdd(&gcount[i],1u);
  __syncthreads();
  if(threadIdx.x==0){ unsigned off=0; for(int i=0;i<5;i++){ gstart[i]=off; off+=gcount[i]; gcount[i]=0; } if(off>2*maxs) *s_ovf=1; }
  __syncthreads(); if(*s_ovf) return;
  for(unsigned a=threadIdx.x; a<ns; a+=blockDim.x) for(int i=1;i<5;i++) if(xq[i]!=0 && (mask[a]&(1<<i))){ unsigned p=atomicAdd(&gcount[i],1u); G[gstart[i]+p]=(unsigned short)a; }
  __syncthreads();
  // required set Q = {i in 1..4 : q_i does not divide x}; choose the largest q1 in Q for the outer group; for each a in G[q1], the inner loop runs over
  // G[q2] with q2 the largest element of Q not dividing leg a (or over all legs if none)
  int q1=-1; for(int i=4;i>=1;i--) if(xq[i]!=0){ q1=i; break; }
  unsigned char need3=(xq[0]!=0)?1:0; unsigned char reqmask=0; for(int i=1;i<5;i++) if(xq[i]!=0) reqmask|=(1<<i);
  if(c_mode==1){ need3=0; reqmask=0; q1=-1; }
  unsigned na = (q1<0)? ns : gcount[q1];
  for(unsigned ia=0; ia<na; ia++){ unsigned a = (q1<0)? ia : G[gstart[q1]+ia]; unsigned char ma=mask[a];
    unsigned char rem = reqmask & ~ma; int q2=-1; for(int i=4;i>=1;i--) if(rem&(1<<i)){ q2=i; break; }
    unsigned nb = (q2<0)? ns : gcount[q2];
    for(unsigned ib=threadIdx.x; ib<nb; ib+=blockDim.x){ unsigned b=(q2<0)? ib : G[gstart[q2]+ib]; if(b==a) continue; unsigned char mb=mask[b];
      if(((ma|mb)&reqmask)!=reqmask) continue; if(need3 && ((ma&mb&1)==0)) continue;
      u64 key=Slo[a]*Slo[a]+Slo[b]*Slo[b]; unsigned h=(unsigned)(hash64(key)&(hb-1));
      while(htab[h]!=0xffffffffu){ unsigned c=htab[h]; if(Slo[c]*Slo[c]==key && c!=a && c!=b){ unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[8*o]=x; out[8*o+1]=Slo[a]; out[8*o+2]=Shi[a]; out[8*o+3]=Slo[b]; out[8*o+4]=Shi[b]; out[8*o+5]=Slo[c]; out[8*o+6]=Shi[c]; out[8*o+7]=0; } } h=(h+1)&(hb-1); }
    } }
}

// ---------- heavy path: sorted two-pointer scan (no hashing) ----------
__device__ __forceinline__ double leg_d(u64 lo, u64 hi){ return (double)hi*18446744073709551616.0 + (double)lo; }
__global__ void k_heavy_enum(const u64* __restrict__ xs, unsigned nx, const unsigned* __restrict__ fac, const unsigned* __restrict__ nf, u64 X0, u64* gS, double* gD, unsigned char* gM, unsigned* gN, u64* flagged, unsigned long long* nflag){
  unsigned j=blockIdx.x; if(j>=nx) return; u64 x=xs[j]; unsigned i=(unsigned)((x-X0)>>1); const unsigned* fx=fac+(size_t)i*MAXF; unsigned k=nf[i];
  u64* Slo=gS+(size_t)j*2*HEAVYS; u64* Shi=Slo+HEAVYS; double* Sd=gD+(size_t)j*HEAVYS; unsigned char* mask=gM+(size_t)j*HEAVYS;
  __shared__ u64 pr[MAXF+1]; __shared__ unsigned ex[MAXF+1]; __shared__ unsigned nd, tot; __shared__ unsigned s_ns, s_ovf;
  if(threadIdx.x==0){ u64 rem=x; unsigned d=0; for(unsigned q=0;q<k;q++){ u64 p=fx[q]; unsigned e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[d]=p; ex[d]=e; d++; } } if(rem>1){ pr[d]=rem; ex[d]=1; d++; } nd=d; unsigned t=1; for(unsigned q=0;q<d;q++) t*=(2*ex[q]+1); tot=((c_mode==2&&nd<3)?0u:t); s_ns=0; s_ovf=0; }
  __syncthreads();
  for(unsigned t=threadIdx.x; t<tot; t+=blockDim.x){ unsigned r=t; u64 ulo=1,uhi=0,vlo=1,vhi=0;
    for(unsigned q=0;q<nd;q++){ unsigned f=r%(2*ex[q]+1); r/=(2*ex[q]+1); for(unsigned c=0;c<f;c++){ u64 h=__umul64hi(ulo,pr[q]); ulo*=pr[q]; uhi=uhi*pr[q]+h; } for(unsigned c=0;c<2*ex[q]-f;c++){ u64 h=__umul64hi(vlo,pr[q]); vlo*=pr[q]; vhi=vhi*pr[q]+h; } }
    bool uless=(uhi<vhi)||(uhi==vhi&&ulo<vlo); if(!uless) continue; if((ulo&7ULL)!=(vlo&7ULL)) continue;
    u64 dlo=vlo-ulo; u64 dhi=vhi-uhi-(vlo<ulo?1:0); u64 llo=(dlo>>1)|(dhi<<63); u64 lhi=dhi>>1;
    unsigned char m=0; const unsigned qs[5]={3,5,7,11,19}; for(int q=0;q<5;q++) if(mod128_small(llo,lhi,qs[q])==0) m|=(1<<q);
    unsigned idx=atomicAdd(&s_ns,1u); if(idx<HEAVYS){ Slo[idx]=llo; Shi[idx]=lhi; Sd[idx]=leg_d(llo,lhi); mask[idx]=m; } else s_ovf=1; }
  __syncthreads();
  if(threadIdx.x==0 && c_plant[0]==x){ for(int q=0;q<2;q++){ if(c_plant[1+2*q]==0 && c_plant[2+2*q]==0) continue; unsigned idx=atomicAdd(&s_ns,1u); if(idx<HEAVYS){ Slo[idx]=c_plant[1+2*q]; Shi[idx]=c_plant[2+2*q]; Sd[idx]=leg_d(Slo[idx],Shi[idx]); mask[idx]=0xff; } else s_ovf=1; } }
  __syncthreads();
  if(threadIdx.x==0){ if(s_ovf){ gN[j]=0; unsigned long long o=atomicAdd(nflag,1ULL); if(o<4096) flagged[o]=x; } else gN[j]=s_ns; }
}
// heavy path: legs in global memory; hash in shared memory (n <= 12288) or in global scratch (larger n); pair loop = outer a, inner strided b
#define HSH 16384
// packed hash entry: (tag16 << 16) | index16 ; empty = 0xffffffff ; n <= 65535
__device__ void heavy_core(u64 x, unsigned n, const u64* Slo, const u64* Shi, const unsigned char* mask, unsigned* htab, unsigned hb, u64* out, unsigned long long* cnt, unsigned long long maxout){
  for(unsigned h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=0xffffffffu; __syncthreads();
  for(unsigned a=threadIdx.x; a<n; a+=blockDim.x){ u64 key=Slo[a]*Slo[a]; unsigned ent=((unsigned)(key>>48)<<16)|(a&0xffffu); unsigned h=(unsigned)(hash64(key)&(hb-1)); while(atomicCAS(&htab[h],0xffffffffu,ent)!=0xffffffffu) h=(h+1)&(hb-1); } __syncthreads();
  const unsigned qs[5]={3,5,7,11,19}; unsigned xq[5]; for(int q=0;q<5;q++) xq[q]=(unsigned)(x%qs[q]);
  unsigned char need3=(xq[0]!=0)?1:0; unsigned char reqmask=0; for(int q=1;q<5;q++) if(xq[q]!=0) reqmask|=(1<<q); if(c_mode==1){ need3=0; reqmask=0; }
  for(unsigned a=0; a+1<n; a++){ u64 la=Slo[a]; u64 ka=la*la; unsigned char ma=mask[a];
    unsigned b=a+1+threadIdx.x; const unsigned step=blockDim.x;
    #define PROBE(LB,MB,BI) { if((((ma|MB)&reqmask)==reqmask) && !(need3 && ((ma&MB&1)==0))){ u64 key=ka+(LB)*(LB); unsigned tg=(unsigned)(key>>48); unsigned h=(unsigned)(hash64(key)&(hb-1)); unsigned e; while((e=htab[h])!=0xffffffffu){ if((e>>16)==tg){ unsigned c=e&0xffffu; if(c!=a && c!=(BI) && Slo[c]*Slo[c]==key){ unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[8*o]=x; out[8*o+1]=la; out[8*o+2]=Shi[a]; out[8*o+3]=(LB); out[8*o+4]=Shi[BI]; out[8*o+5]=Slo[c]; out[8*o+6]=Shi[c]; out[8*o+7]=0; } } } h=(h+1)&(hb-1); } } }
    for(; b+3*step<n; b+=4*step){ u64 l0=Slo[b], l1=Slo[b+step], l2=Slo[b+2*step], l3=Slo[b+3*step]; unsigned char m0=mask[b], m1=mask[b+step], m2=mask[b+2*step], m3=mask[b+3*step];
      PROBE(l0,m0,b) PROBE(l1,m1,b+step) PROBE(l2,m2,b+2*step) PROBE(l3,m3,b+3*step) }
    for(; b<n; b+=step){ u64 lb=Slo[b]; unsigned char mb=mask[b]; PROBE(lb,mb,b) }
    #undef PROBE
  }
}
__global__ void k_heavy_hash(const u64* __restrict__ xs, unsigned nx, const u64* __restrict__ gS, const unsigned char* __restrict__ gM, const unsigned* __restrict__ gN, unsigned* gH, u64* out, unsigned long long* cnt, unsigned long long maxout){
  extern __shared__ unsigned hsm[]; unsigned j=blockIdx.x; if(j>=nx) return; u64 x=xs[j]; unsigned n=gN[j]; if(n<3) return;
  const u64* Slo=gS+(size_t)j*2*HEAVYS; const u64* Shi=Slo+HEAVYS; const unsigned char* mask=gM+(size_t)j*HEAVYS;
  if(n <= HSH/2) heavy_core(x,n,Slo,Shi,mask,hsm,HSH,out,cnt,maxout); else heavy_core(x,n,Slo,Shi,mask,gH+(size_t)j*2*HHB,HHB,out,cnt,maxout);
}

#define HEAVYS_G 262144
#define HHB_G (1u<<19)
__device__ void heavy_core64(u64 x, unsigned n, const u64* Slo, const u64* Shi, const unsigned char* mask, unsigned long long* htab, unsigned hb, u64* out, unsigned long long* cnt, unsigned long long maxout){
  for(unsigned h=threadIdx.x; h<hb; h+=blockDim.x) htab[h]=0xffffffffffffffffULL; __syncthreads();
  for(unsigned a=threadIdx.x; a<n; a+=blockDim.x){ u64 key=Slo[a]*Slo[a]; unsigned long long ent=(((unsigned long long)(key>>32))<<32)|a; unsigned h=(unsigned)(hash64(key)&(hb-1)); while(atomicCAS(&htab[h],0xffffffffffffffffULL,ent)!=0xffffffffffffffffULL) h=(h+1)&(hb-1); } __syncthreads();
  const unsigned qs[5]={3,5,7,11,19}; unsigned xq[5]; for(int q=0;q<5;q++) xq[q]=(unsigned)(x%qs[q]);
  unsigned char need3=(xq[0]!=0)?1:0; unsigned char reqmask=0; for(int q=1;q<5;q++) if(xq[q]!=0) reqmask|=(1<<q); if(c_mode==1){ need3=0; reqmask=0; }
  for(unsigned a=0; a+1<n; a++){ u64 la=Slo[a]; u64 ka=la*la; unsigned char ma=mask[a];
    for(unsigned b=a+1+threadIdx.x; b<n; b+=blockDim.x){ unsigned char mb=mask[b]; if(((ma|mb)&reqmask)!=reqmask) continue; if(need3 && ((ma&mb&1)==0)) continue;
      u64 lb=Slo[b]; u64 key=ka+lb*lb; unsigned tg=(unsigned)(key>>32); unsigned h=(unsigned)(hash64(key)&(hb-1)); unsigned long long e;
      while((e=htab[h])!=0xffffffffffffffffULL){ if((unsigned)(e>>32)==tg){ unsigned c=(unsigned)(e&0xffffffffu); if(c!=a && c!=b && Slo[c]*Slo[c]==key){ unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[8*o]=x; out[8*o+1]=la; out[8*o+2]=Shi[a]; out[8*o+3]=lb; out[8*o+4]=Shi[b]; out[8*o+5]=Slo[c]; out[8*o+6]=Shi[c]; out[8*o+7]=0; } } } h=(h+1)&(hb-1); }
    } }
}
__global__ void k_giant_enum(u64 x, const unsigned* __restrict__ fac, const unsigned* __restrict__ nfp, u64* Slo, u64* Shi, unsigned char* mask, unsigned* gN, u64* flagged, unsigned long long* nflag){
  __shared__ u64 pr[MAXF+1]; __shared__ unsigned ex[MAXF+1]; __shared__ unsigned nd, tot; __shared__ unsigned s_ns, s_ovf; unsigned k=*nfp;
  if(threadIdx.x==0){ u64 rem=x; unsigned d=0; for(unsigned q=0;q<k;q++){ u64 p=fac[q]; unsigned e=0; while(rem%p==0){ rem/=p; e++; } if(e){ pr[d]=p; ex[d]=e; d++; } } if(rem>1){ pr[d]=rem; ex[d]=1; d++; } nd=d; unsigned t=1; for(unsigned q=0;q<d;q++) t*=(2*ex[q]+1); tot=((c_mode==2&&nd<3)?0u:t); s_ns=0; s_ovf=0; }
  __syncthreads();
  for(unsigned t=threadIdx.x; t<tot; t+=blockDim.x){ unsigned r=t; u64 ulo=1,uhi=0,vlo=1,vhi=0;
    for(unsigned q=0;q<nd;q++){ unsigned f=r%(2*ex[q]+1); r/=(2*ex[q]+1); for(unsigned c=0;c<f;c++){ u64 h=__umul64hi(ulo,pr[q]); ulo*=pr[q]; uhi=uhi*pr[q]+h; } for(unsigned c=0;c<2*ex[q]-f;c++){ u64 h=__umul64hi(vlo,pr[q]); vlo*=pr[q]; vhi=vhi*pr[q]+h; } }
    bool uless=(uhi<vhi)||(uhi==vhi&&ulo<vlo); if(!uless) continue; if((ulo&7ULL)!=(vlo&7ULL)) continue;
    u64 dlo=vlo-ulo; u64 dhi=vhi-uhi-(vlo<ulo?1:0); u64 llo=(dlo>>1)|(dhi<<63); u64 lhi=dhi>>1;
    unsigned char m=0; const unsigned qs[5]={3,5,7,11,19}; for(int q=0;q<5;q++) if(mod128_small(llo,lhi,qs[q])==0) m|=(1<<q);
    unsigned idx=atomicAdd(&s_ns,1u); if(idx<HEAVYS_G){ Slo[idx]=llo; Shi[idx]=lhi; mask[idx]=m; } else s_ovf=1; }
  __syncthreads();
  if(threadIdx.x==0 && c_plant[0]==x){ for(int q=0;q<2;q++){ if(c_plant[1+2*q]==0 && c_plant[2+2*q]==0) continue; unsigned idx=atomicAdd(&s_ns,1u); if(idx<HEAVYS_G){ Slo[idx]=c_plant[1+2*q]; Shi[idx]=c_plant[2+2*q]; mask[idx]=0xff; } else s_ovf=1; } }
  __syncthreads(); if(threadIdx.x==0){ if(s_ovf){ *gN=0; unsigned long long o=atomicAdd(nflag,1ULL); if(o<4096) flagged[o]=x; } else *gN=s_ns; }
}
__global__ void k_giant_hash(u64 x, const u64* __restrict__ Slo, const u64* __restrict__ Shi, const unsigned char* __restrict__ mask, const unsigned* __restrict__ gN, unsigned long long* htab, u64* out, unsigned long long* cnt, unsigned long long maxout){
  unsigned n=*gN; if(n<3) return; heavy_core64(x,n,Slo,Shi,mask,htab,HHB_G,out,cnt,maxout);
}

extern __shared__ unsigned char smem[];
__global__ void k_search(u64 X0, unsigned B, const unsigned* __restrict__ fac, const unsigned* __restrict__ nf, const unsigned* __restrict__ overflow, u64* out, unsigned long long* cnt, unsigned long long maxout, u64* heavy, unsigned long long* nheavy, u64* flagged, unsigned long long* nflag){
  unsigned i=blockIdx.x; if(i>=B) return; u64 x=X0+2ULL*i; if(x<3) return;
  if(overflow[i>>5]&(1u<<(i&31))){ if(threadIdx.x==0){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<4096) flagged[o]=x; } return; }
  u64* Slo=(u64*)smem; u64* Shi=Slo+MAXS; unsigned* htab=(unsigned*)(Shi+MAXS); unsigned char* mask=(unsigned char*)(htab+HB);
  __shared__ unsigned s_ns, s_ovf;
  search_x(x, fac+(size_t)i*MAXF, nf[i], Slo, Shi, mask, htab, MAXS, HB, &s_ns, &s_ovf, out, cnt, maxout);
  __syncthreads(); if(threadIdx.x==0 && s_ovf){ unsigned long long o=atomicAdd(nheavy,1ULL); if(o<65536) heavy[o]=x; }
}
__global__ void k_search_heavy(const u64* __restrict__ xs, unsigned nx, const unsigned* __restrict__ fac, const unsigned* __restrict__ nf, u64 X0, u64* gS, unsigned* gH, unsigned char* gM, u64* out, unsigned long long* cnt, unsigned long long maxout, u64* flagged, unsigned long long* nflag){
  unsigned j=blockIdx.x; if(j>=nx) return; u64 x=xs[j]; unsigned i=(unsigned)((x-X0)>>1);
  u64* Slo=gS+(size_t)j*2*HEAVYS; u64* Shi=Slo+HEAVYS; unsigned* htab=gH+(size_t)j*HHB; unsigned char* mask=gM+(size_t)j*(HEAVYS+4*HEAVYS);
  __shared__ unsigned s_ns, s_ovf;
  search_x(x, fac+(size_t)i*MAXF, nf[i], Slo, Shi, mask, htab, HEAVYS, HHB, &s_ns, &s_ovf, out, cnt, maxout);
  __syncthreads(); if(threadIdx.x==0 && s_ovf){ unsigned long long o=atomicAdd(nflag,1ULL); if(o<4096) flagged[o]=x; }
}
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage: oddedge2 X0 X1 gpu\n"); return 1;}
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); int gpu=atoi(argv[3]); if((X0&1ULL)==0) X0++;
  u64 plant[5]={0,0,0,0,0}; if(argc>=7){ plant[0]=strtoull(argv[4],0,10); plant[1]=strtoull(argv[5],0,10); plant[2]=strtoull(argv[6],0,10); } int mode=(argc>=8)?atoi(argv[7]):0; if(argc>=10){ plant[3]=strtoull(argv[8],0,10); plant[4]=strtoull(argv[9],0,10); }
  if(X1>(1ULL<<47)){fprintf(stderr,"X1 too large\n"); return 1;}
  u64 L=1; while(L*L<X1) L++; std::vector<unsigned char> comp(L+1,0); std::vector<unsigned> primes;
  for(u64 q=3;q<=L;q+=2){ if(comp[q]) continue; primes.push_back((unsigned)q); for(u64 m=q*q;m<=L;m+=2*q) comp[m]=1; }
  CK(cudaSetDevice(gpu)); CK(cudaMemcpyToSymbol(c_plant,plant,40)); CK(cudaMemcpyToSymbol(c_mode,&mode,4)); unsigned* d_primes; CK(cudaMalloc(&d_primes,primes.size()*4)); CK(cudaMemcpy(d_primes,primes.data(),primes.size()*4,cudaMemcpyHostToDevice));
  const unsigned B=1u<<20; unsigned *d_fac,*d_nf,*d_ovf; CK(cudaMalloc(&d_fac,(size_t)B*MAXF*4)); CK(cudaMalloc(&d_nf,(size_t)B*4)); CK(cudaMalloc(&d_ovf,(size_t)(B/32)*4));
  const unsigned long long maxout=1<<20; u64* d_out; CK(cudaMalloc(&d_out,maxout*64)); unsigned long long *d_cnt,*d_nheavy,*d_nflag; CK(cudaMalloc(&d_cnt,8)); CK(cudaMalloc(&d_nheavy,8)); CK(cudaMalloc(&d_nflag,8));
  u64 *d_heavy,*d_flag; CK(cudaMalloc(&d_heavy,65536*8)); CK(cudaMalloc(&d_flag,4096*8));
  const unsigned HEAVY_BATCH=256; u64* d_gS; double* d_gD; unsigned char* d_gM; unsigned* d_gN; unsigned* d_gH; CK(cudaMalloc(&d_gS,(size_t)HEAVY_BATCH*2*HEAVYS*8)); CK(cudaMalloc(&d_gD,(size_t)HEAVY_BATCH*HEAVYS*8)); CK(cudaMalloc(&d_gM,(size_t)HEAVY_BATCH*HEAVYS)); CK(cudaMalloc(&d_gN,(size_t)HEAVY_BATCH*4)); CK(cudaMalloc(&d_gH,(size_t)HEAVY_BATCH*2*HHB*4));
  u64* d_GS; unsigned char* d_GM; unsigned* d_GN; unsigned long long* d_GH; CK(cudaMalloc(&d_GS,(size_t)2*HEAVYS_G*8)); CK(cudaMalloc(&d_GM,(size_t)HEAVYS_G)); CK(cudaMalloc(&d_GN,4)); CK(cudaMalloc(&d_GH,(size_t)HHB_G*8)); u64* d_flag2; unsigned long long* d_nflag2; CK(cudaMalloc(&d_flag2,4096*8)); CK(cudaMalloc(&d_nflag2,8));
  size_t shm=(size_t)2*MAXS*8+(size_t)HB*4+MAXS+(size_t)2*MAXS*2; CK(cudaFuncSetAttribute(k_search,cudaFuncAttributeMaxDynamicSharedMemorySize,(int)shm)); CK(cudaFuncSetAttribute(k_heavy_hash,cudaFuncAttributeMaxDynamicSharedMemorySize,(int)(HSH*4)));
  double t0=now(); unsigned long long total=0, totheavy=0, totflag=0, totgiant=0; u64 nx=0; double ts=0,tq=0,th=0;
  for(u64 x0=X0; x0<X1; x0+=2ULL*B){ unsigned bb=(unsigned)std::min<u64>(B,(X1-x0+1)/2);
    CK(cudaMemset(d_nf,0,(size_t)B*4)); CK(cudaMemset(d_ovf,0,(size_t)(B/32)*4)); CK(cudaMemset(d_cnt,0,8)); CK(cudaMemset(d_nheavy,0,8)); CK(cudaMemset(d_nflag,0,8));
    double a0=now(); k_sieve<<<(unsigned)primes.size(),256>>>(d_primes,(unsigned)primes.size(),x0,bb,d_fac,d_nf,d_ovf); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); double a1=now(); ts+=a1-a0;
    k_search<<<bb,NT,shm>>>(x0,bb,d_fac,d_nf,d_ovf,d_out,d_cnt,maxout,d_heavy,d_nheavy,d_flag,d_nflag); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); double a2=now(); tq+=a2-a1;
    unsigned long long nh; CK(cudaMemcpy(&nh,d_nheavy,8,cudaMemcpyDeviceToHost)); if(nh>65536){fprintf(stderr,"heavy list overflow\n"); return 3;}
    std::vector<u64> hv(nh); if(nh) CK(cudaMemcpy(hv.data(),d_heavy,nh*8,cudaMemcpyDeviceToHost));
    double b0=now(); for(unsigned long long s=0;s<nh;s+=HEAVY_BATCH){ unsigned n=(unsigned)std::min<unsigned long long>(HEAVY_BATCH,nh-s); CK(cudaMemcpy(d_heavy,hv.data()+s,n*8,cudaMemcpyHostToDevice)); k_heavy_enum<<<n,NT>>>(d_heavy,n,d_fac,d_nf,x0,d_gS,d_gD,d_gM,d_gN,d_flag,d_nflag); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
      if(getenv("OE_DEBUG")){ std::vector<unsigned> gn(n); CK(cudaMemcpy(gn.data(),d_gN,n*4,cudaMemcpyDeviceToHost)); unsigned mx=0; double s2=0; unsigned big=0; for(auto v: gn){ mx=std::max(mx,v); s2+=(double)v*v/2; if(v>HSH/2) big++; } double s2g=0; for(auto v: gn) if(v>HSH/2) s2g+=(double)v*v/2; fprintf(stderr,"heavy batch %u: max legs %u, pairs %.3g (global-tier x %u with pairs %.3g)\n",n,mx,s2,big,s2g); double hb0=now(); k_heavy_hash<<<n,512,(size_t)HSH*4>>>(d_heavy,n,d_gS,d_gM,d_gN,d_gH,d_out,d_cnt,maxout); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); fprintf(stderr,"  heavy hash+pairs %.3fs -> %.3g pairs/s\n",now()-hb0,s2/(now()-hb0)); continue; } k_heavy_hash<<<n,512,(size_t)HSH*4>>>(d_heavy,n,d_gS,d_gM,d_gN,d_gH,d_out,d_cnt,maxout); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
    // giant tier: x flagged by the heavy enumeration (> HEAVYS legs) are processed one at a time with the giant scratch
    unsigned long long nfl0; CK(cudaMemcpy(&nfl0,d_nflag,8,cudaMemcpyDeviceToHost)); std::vector<u64> fl0(std::min<unsigned long long>(nfl0,4096)); if(nfl0) CK(cudaMemcpy(fl0.data(),d_flag,fl0.size()*8,cudaMemcpyDeviceToHost));
    CK(cudaMemset(d_nflag2,0,8));
    for(auto xg: fl0){ unsigned i=(unsigned)((xg-x0)>>1); k_giant_enum<<<1,1024>>>(xg,d_fac+(size_t)i*MAXF,d_nf+i,d_GS,d_GS+HEAVYS_G,d_GM,d_GN,d_flag2,d_nflag2); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); k_giant_hash<<<1,1024>>>(xg,d_GS,d_GS+HEAVYS_G,d_GM,d_GN,d_GH,d_out,d_cnt,maxout); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
    if(nfl0>4096){ fprintf(stderr,"flag list overflow\n"); return 3; } totgiant+=nfl0;
    th+=now()-b0;
    unsigned long long c,nfl; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&nfl,d_nflag2,8,cudaMemcpyDeviceToHost)); if(c>maxout){fprintf(stderr,"output overflow\n"); return 3;}
    std::vector<u64> h(8*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*64,cudaMemcpyDeviceToHost)); for(unsigned long long j=0;j<c;j++) printf("P %llu %llu %llu %llu %llu %llu %llu\n",h[8*j],h[8*j+1],h[8*j+2],h[8*j+3],h[8*j+4],h[8*j+5],h[8*j+6]);
    std::vector<u64> fl(std::min<unsigned long long>(nfl,4096)); if(nfl) CK(cudaMemcpy(fl.data(),d_flag2,fl.size()*8,cudaMemcpyDeviceToHost)); for(auto v: fl) printf("F %llu\n",v); if(nfl>4096) printf("F OVERFLOW %llu\n",nfl);
    total+=c; totheavy+=nh; totflag+=nfl; nx+=bb; }
  double dt=now()-t0; fprintf(stderr,"searched %llu odd x in [%llu,%llu) in %.2fs (%.3g x/s): %llu probe hits, %llu heavy, %llu giant, %llu flagged for CPU [sieve %.2fs search %.2fs heavy %.2fs]\n",nx,X0,X1,dt,nx/dt,total,totheavy,totgiant,totflag,ts,tq,th);
  return 0; }
