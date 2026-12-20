// ratsieve.cu -- GPU rational-point sieve for homogeneous forms F_k(a,b) (k = 1..NF) that must ALL be squares (or admissible) at a
// rational point a/b: bitset-AND quadratic-residue sieve over coprime pairs (a,b), b in [b0,b1], a in [-A, A] (or [0,A] with symmetry).
// Host precomputes, for every sieve prime p and every residue class r = b mod p, the p-bit pattern of admissible a mod p (F_k(a,r) is a
// square mod p for all k, or a user-supplied admissible table); stored doubled (2p bits, word-aligned) so any 64-bit window can be read
// without wrap.  Each thread handles one (b, block of 64 consecutive a): ANDs the windows of all primes; surviving bits -> (a,b) output
// for exact big-integer verification on the host.  Cost ~ NP memory reads per 64 pairs.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <cstring>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
struct PrimeTab{ unsigned p; unsigned words; size_t off; };   // words per class (doubled pattern), offset into the pattern array (in u64)
__constant__ unsigned c_p[64]; __constant__ unsigned c_words[64]; __constant__ u64 c_off[64];
// window of 64 bits of the cyclic pattern (period p) starting at bit position s (0 <= s < p): pattern stored doubled so bits s..s+63 exist
__device__ inline u64 window(const u64* pat, unsigned words, unsigned s){   // pattern replicated to >= s+64 bits on the host
  unsigned w=s>>6, o=s&63; u64 lo=pat[w]; u64 hi=(w+1<words)?pat[w+1]:0ULL; return o ? ((lo>>o)|(hi<<(64-o))) : lo; }
__global__ void k_sieve(const u64* pats, unsigned np, long long b0, long long nb, long long a0, unsigned nablocks, u64* out, unsigned long long* cnt, unsigned long long maxout, int sym){
  size_t idx=blockIdx.x*(size_t)blockDim.x+threadIdx.x; if(idx>=(size_t)nb*nablocks) return;
  long long b=b0+(long long)(idx/nablocks); long long ablk=a0+64LL*(long long)(idx%nablocks);
  u64 m=~0ULL;
  for(unsigned i=0;i<np&&m;i++){
    unsigned p=c_p[i]; unsigned r=(unsigned)(((b%p)+p)%p); unsigned s=(unsigned)(((ablk%p)+p)%p);
    const u64* pat=pats+c_off[i]+(size_t)r*c_words[i];
    m &= window(pat,c_words[i],s);
  }
  if(sym){ if(ablk==0) m&=~1ULL; if(b>=ablk && b<ablk+64) m&=~(1ULL<<(b-ablk)); if(b>ablk+63) m=0; }   // even/symmetric forms: skip a=0, a=b, and a<b (mirror of a>b)
  while(m){ unsigned bit=__ffsll((long long)m)-1; m&=m-1; unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[2*o]=(u64)(ablk+bit); out[2*o+1]=(u64)b; } }
}
int main(int argc,char**argv){
  // input (stdin): NP; then per prime: p, then p lines? -> binary-free text: p followed by p*ceil(2p/64) words? too big for text. Use file: argv[1] = pattern file (binary), argv[2..]: b0 b1 a0 a1 gpu
  if(argc<7){fprintf(stderr,"usage: ratsieve patterns.bin b0 b1 a0 a1 gpu [maxout] [sym]\n"); return 1;}
  FILE* f=fopen(argv[1],"rb"); if(!f){fprintf(stderr,"no pattern file\n"); return 1;}
  unsigned np; fread(&np,4,1,f); std::vector<PrimeTab> tabs(np); std::vector<u64> pats; size_t off=0;
  for(unsigned i=0;i<np;i++){ unsigned p,words; fread(&p,4,1,f); fread(&words,4,1,f); tabs[i]={p,words,off}; size_t n=(size_t)p*words; pats.resize(off+n); fread(pats.data()+off,8,n,f); off+=n; }
  fclose(f);
  long long b0=atoll(argv[2]), b1=atoll(argv[3]), a0=atoll(argv[4]), a1=atoll(argv[5]); int gpu=atoi(argv[6]); unsigned long long maxout=argc>7?strtoull(argv[7],0,10):(1ULL<<24); int sym=argc>8?atoi(argv[8]):0;
  CK(cudaSetDevice(gpu));
  std::vector<unsigned> hp(np),hw(np); std::vector<u64> ho(np); for(unsigned i=0;i<np;i++){hp[i]=tabs[i].p;hw[i]=tabs[i].words;ho[i]=tabs[i].off;}
  CK(cudaMemcpyToSymbol(c_p,hp.data(),np*4)); CK(cudaMemcpyToSymbol(c_words,hw.data(),np*4)); CK(cudaMemcpyToSymbol(c_off,ho.data(),np*8));
  u64* d_pats; CK(cudaMalloc(&d_pats,pats.size()*8)); CK(cudaMemcpy(d_pats,pats.data(),pats.size()*8,cudaMemcpyHostToDevice));
  u64* d_out; CK(cudaMalloc(&d_out,maxout*16)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8));
  unsigned nablocks=(unsigned)((a1-a0+64)/64); long long nbtot=b1-b0+1; double t0=now(); unsigned long long total=0; std::vector<u64> h_out;
  long long chunk = (1LL<<26)/nablocks; if(chunk<1) chunk=1;             // ~2^26 threads per launch
  for(long long bb=b0; bb<=b1; bb+=chunk){ long long nb=std::min(chunk,b1-bb+1); CK(cudaMemset(d_cnt,0,8)); size_t threads=(size_t)nb*nablocks; k_sieve<<<(unsigned)((threads+255)/256),256>>>(d_pats,np,bb,nb,a0,nablocks,d_out,d_cnt,maxout,sym); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); if(c>maxout){fprintf(stderr,"output overflow (%llu > %llu): increase primes or reduce chunk\n",c,maxout); c=maxout;}
    size_t old=h_out.size(); h_out.resize(old+2*c); if(c) CK(cudaMemcpy(h_out.data()+old,d_out,c*16,cudaMemcpyDeviceToHost)); total+=c; }
  double dt=now()-t0; double pairs=(double)nbtot*(double)(nablocks*64);
  fprintf(stderr,"sieved %.3g pairs in %.2fs (%.3g pairs/s), %llu survivors\n",pairs,dt,pairs/dt,total);
  for(size_t i=0;i<h_out.size();i+=2) printf("%lld %lld\n",(long long)h_out[i],(long long)h_out[i+1]);
  return 0; }
