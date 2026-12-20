// ratsieve4.cu -- v4 (from v3): only the first NTRACK primes are tracked incrementally in registers; later primes (rarely reached after early exit) use a lazy modulo.
// ratsieve3.cu -- v3: one block per b (patterns for that b in shared memory); each thread walks a-blocks with stride blockDim, tracking
// (ablk mod p) incrementally per prime (no 64-bit divisions in the inner loop); early exit on empty mask.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
__constant__ unsigned c_p[64]; __constant__ unsigned c_words[64]; __constant__ u64 c_off[64];
#define MAXW 8
#define NT 256
#define NTRACK 12
__global__ void k_sieve(const u64* __restrict__ pats, unsigned np, long long b0, long long a0, unsigned nablocks, u64* out, unsigned long long* cnt, unsigned long long maxout, int sym){
  __shared__ u64 sp[64*MAXW];
  long long b=b0+blockIdx.x;
  for(unsigned i=threadIdx.x;i<np*MAXW;i+=blockDim.x){ unsigned pi=i/MAXW, w=i%MAXW; unsigned p=c_p[pi]; unsigned r=(unsigned)(((b%p)+p)%p); sp[i]=(w<c_words[pi])?pats[c_off[pi]+(size_t)r*c_words[pi]+w]:0ULL; }
  __syncthreads();
  unsigned s[NTRACK], st[NTRACK];
  long long ablk0=a0+64LL*threadIdx.x;
  #pragma unroll
  for(unsigned i=0;i<NTRACK;i++){ unsigned p=c_p[i]; s[i]=(unsigned)(((ablk0%p)+p)%p); st[i]=(unsigned)((64ULL*NT)%p); }
  for(unsigned blk=threadIdx.x; blk<nablocks; blk+=NT){
    long long ablk=a0+64LL*blk; u64 m=~0ULL;
    #pragma unroll
    for(unsigned i=0;i<NTRACK;i++){ if(i<np && m){ unsigned sv=s[i]; unsigned w=sv>>6, o=sv&63; const u64* pat=sp+i*MAXW; u64 lo=pat[w], hi=pat[w+1]; m &= o?((lo>>o)|(hi<<(64-o))):lo; } unsigned v=s[i]+st[i]; unsigned p=c_p[i]; s[i]=(v>=p)?v-p:v; }
    for(unsigned i=NTRACK;i<np && m;i++){ unsigned p=c_p[i]; unsigned sv=(unsigned)(((ablk%p)+p)%p); unsigned w=sv>>6, o=sv&63; const u64* pat=sp+i*MAXW; u64 lo=pat[w], hi=pat[w+1]; m &= o?((lo>>o)|(hi<<(64-o))):lo; }
    if(sym && m){ if(ablk==0) m&=~1ULL; if(b>=ablk && b<ablk+64) m&=~(1ULL<<(b-ablk)); if(b>ablk+63) m=0; }
    while(m){ unsigned bit=__ffsll((long long)m)-1; m&=m-1; unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[2*o]=(u64)(ablk+bit); out[2*o+1]=(u64)b; } }
  }
}
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage: ratsieve3 patterns.bin b0 b1 a0 a1 gpu [maxout] [sym]\n"); return 1;}
  FILE* f=fopen(argv[1],"rb"); if(!f){fprintf(stderr,"no pattern file\n"); return 1;}
  unsigned np; if(fread(&np,4,1,f)!=1) return 1; if(np>64){fprintf(stderr,"too many primes\n"); return 1;} std::vector<unsigned> hp(np),hw(np); std::vector<u64> ho(np); std::vector<u64> pats; size_t off=0;
  for(unsigned i=0;i<np;i++){ unsigned p,words; if(fread(&p,4,1,f)!=1||fread(&words,4,1,f)!=1) return 1; if(words>MAXW){fprintf(stderr,"prime %u needs %u words > MAXW\n",p,words); return 1;} hp[i]=p; hw[i]=words; ho[i]=off; size_t n=(size_t)p*words; pats.resize(off+n); if(fread(pats.data()+off,8,n,f)!=n) return 1; off+=n; }
  fclose(f);
  long long b0=atoll(argv[2]), b1=atoll(argv[3]), a0=atoll(argv[4]), a1=atoll(argv[5]); int gpu=atoi(argv[6]); unsigned long long maxout=argc>7?strtoull(argv[7],0,10):(1ULL<<24); int sym=argc>8?atoi(argv[8]):0;
  CK(cudaSetDevice(gpu)); CK(cudaSetDeviceFlags(cudaDeviceScheduleBlockingSync));   // P600 lane: do not busy-wait a host core
  CK(cudaMemcpyToSymbol(c_p,hp.data(),np*4)); CK(cudaMemcpyToSymbol(c_words,hw.data(),np*4)); CK(cudaMemcpyToSymbol(c_off,ho.data(),np*8));
  u64* d_pats; CK(cudaMalloc(&d_pats,pats.size()*8)); CK(cudaMemcpy(d_pats,pats.data(),pats.size()*8,cudaMemcpyHostToDevice));
  u64* d_out; CK(cudaMalloc(&d_out,maxout*16)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8));
  unsigned nablocks=(unsigned)((a1-a0+64)/64); long long nbtot=b1-b0+1; double t0=now(); unsigned long long total=0; std::vector<u64> h_out;
  long long chunk=1<<16;
  for(long long bb=b0; bb<=b1; bb+=chunk){ long long nb=std::min(chunk,b1-bb+1); CK(cudaMemset(d_cnt,0,8)); k_sieve<<<(unsigned)nb,NT>>>(d_pats,np,bb,a0,nablocks,d_out,d_cnt,maxout,sym); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); if(c>maxout){fprintf(stderr,"output overflow (%llu > %llu)\n",c,maxout); c=maxout;}
    size_t old=h_out.size(); h_out.resize(old+2*c); if(c) CK(cudaMemcpy(h_out.data()+old,d_out,c*16,cudaMemcpyDeviceToHost)); total+=c; }
  double dt=now()-t0; double pairs=(double)nbtot*(double)(nablocks*64);
  fprintf(stderr,"sieved %.3g pairs in %.2fs (%.3g pairs/s), %llu survivors\n",pairs,dt,pairs/dt,total);
  for(size_t i=0;i<h_out.size();i+=2) printf("%lld %lld\n",(long long)h_out[i],(long long)h_out[i+1]);
  return 0; }
