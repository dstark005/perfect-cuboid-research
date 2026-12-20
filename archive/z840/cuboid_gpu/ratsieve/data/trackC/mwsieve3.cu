// mwsieve3.cu -- Mordell-Weil lattice sieve v3: precomputed periodic verdict patterns over E(F_p).
// Host precomputes, per prime p (~2^12..2^13, good reduction) and per coset of <P1_bar> in E(F_p), the ord(P1_bar)-bit pattern of verdicts
// (1 = the complementary form is a square/0 or t has a pole / R = O) along the walk R, R+P1, R+2P1, ...  For each lattice row (n2,n3,k)
// the row's start point S = -N1*P1 + n2*P2 + n3*P3 + T_k lies in some coset at some offset, so the admissible n1 (as index i = n1+N1)
// are exactly the bits of the coset pattern rotated by the offset.  The GPU ANDs the rotated patterns over primes, 64 candidates per word,
// exactly like ratsieve4.  Survivors (row, i) go to exact CPU reconstruction.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
typedef unsigned long long u64;
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){fprintf(stderr,"CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); exit(2);}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define MAXP 64
__constant__ unsigned c_ord[MAXP]; __constant__ unsigned c_words[MAXP]; __constant__ u64 c_patoff[MAXP];   // per prime: period, words per pattern, offset of its pattern block
__global__ void k_sieve(const u64* __restrict__ pats, const unsigned short* __restrict__ rowcid, const unsigned short* __restrict__ rowoff, unsigned np, unsigned nrows, unsigned nblocks, unsigned len, u64* out, unsigned long long* cnt, unsigned long long maxout){
  unsigned long long item=blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x; unsigned long long total=(unsigned long long)nrows*nblocks; if(item>=total) return;
  unsigned row=(unsigned)(item/nblocks), blk=(unsigned)(item%nblocks); unsigned i0=blk*64; u64 m=~0ULL;
  for(unsigned j=0;j<np;j++){
    unsigned ord=c_ord[j]; unsigned cid=rowcid[(size_t)j*nrows+row]; unsigned off=rowoff[(size_t)j*nrows+row];
    unsigned s=(off + i0) % ord; const u64* pat=pats + c_patoff[j] + (size_t)cid*c_words[j];
    unsigned w=s>>6, o=s&63; u64 lo=pat[w], hi=pat[w+1]; m &= o?((lo>>o)|(hi<<(64-o))):lo;
    if(!m) return;
  }
  if(i0+64>len) { if(len>i0) m &= ((len-i0)==64)?~0ULL:((1ULL<<(len-i0))-1); else m=0; }
  while(m){ unsigned bit=__ffsll((long long)m)-1; m&=m-1; unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[2*o]=row; out[2*o+1]=i0+bit; } }
}
__global__ void k_sieve_chunk(const u64* __restrict__ pats, const unsigned short* __restrict__ rowcid, const unsigned short* __restrict__ rowoff, unsigned np, unsigned nrows, unsigned nblocks, unsigned len, u64* out, unsigned long long* cnt, unsigned long long maxout, unsigned long long off0, unsigned long long count){
  unsigned long long item=off0+blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x; if(item>=off0+count) return; unsigned long long total=(unsigned long long)nrows*nblocks; if(item>=total) return;
  unsigned row=(unsigned)(item/nblocks), blk=(unsigned)(item%nblocks); unsigned i0=blk*64; u64 m=~0ULL;
  for(unsigned j=0;j<np;j++){
    unsigned ord=c_ord[j]; unsigned cid=rowcid[(size_t)j*nrows+row]; unsigned off=rowoff[(size_t)j*nrows+row];
    unsigned s=(off + i0) % ord; const u64* pat=pats + c_patoff[j] + (size_t)cid*c_words[j];
    unsigned w=s>>6, o=s&63; u64 lo=pat[w], hi=pat[w+1]; m &= o?((lo>>o)|(hi<<(64-o))):lo;
    if(!m) return;
  }
  if(i0+64>len) { if(len>i0) m &= ((len-i0)==64)?~0ULL:((1ULL<<(len-i0))-1); else m=0; }
  while(m){ unsigned bit=__ffsll((long long)m)-1; m&=m-1; unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[2*o]=row; out[2*o+1]=i0+bit; } }
}
int main(int argc,char**argv){
  // usage: mwsieve3 data.bin gpu [maxout]   ; data.bin: np, nrows, len(=2N1+1), then per prime: ord, words, ncoset, patterns (ncoset*words u64), then rowcid[np*nrows] u16, rowoff[np*nrows] u16
  if(argc<3){fprintf(stderr,"usage: mwsieve3 data.bin gpu [maxout]\n"); return 1;}
  FILE* f=fopen(argv[1],"rb"); if(!f){fprintf(stderr,"no data\n"); return 1;}
  unsigned np,nrows,len; if(fread(&np,4,1,f)!=1||fread(&nrows,4,1,f)!=1||fread(&len,4,1,f)!=1) return 1;
  std::vector<unsigned> ord(np),words(np),ncos(np); std::vector<u64> patoff(np); std::vector<u64> pats; u64 off=0;
  for(unsigned j=0;j<np;j++){ if(fread(&ord[j],4,1,f)!=1||fread(&words[j],4,1,f)!=1||fread(&ncos[j],4,1,f)!=1) return 1; size_t n=(size_t)ncos[j]*words[j]; patoff[j]=off; pats.resize(off+n); if(fread(pats.data()+off,8,n,f)!=n) return 1; off+=n; }
  std::vector<unsigned short> rc((size_t)np*nrows), ro((size_t)np*nrows); if(fread(rc.data(),2,rc.size(),f)!=rc.size()||fread(ro.data(),2,ro.size(),f)!=ro.size()) return 1; fclose(f);
  int gpu=atoi(argv[2]); unsigned long long maxout=argc>3?strtoull(argv[3],0,10):(1ULL<<24); CK(cudaSetDevice(gpu));
  CK(cudaMemcpyToSymbol(c_ord,ord.data(),np*4)); CK(cudaMemcpyToSymbol(c_words,words.data(),np*4)); CK(cudaMemcpyToSymbol(c_patoff,patoff.data(),np*8));
  u64* d_pats; CK(cudaMalloc(&d_pats,pats.size()*8)); CK(cudaMemcpy(d_pats,pats.data(),pats.size()*8,cudaMemcpyHostToDevice));
  unsigned short *d_rc,*d_ro; CK(cudaMalloc(&d_rc,rc.size()*2)); CK(cudaMalloc(&d_ro,ro.size()*2)); CK(cudaMemcpy(d_rc,rc.data(),rc.size()*2,cudaMemcpyHostToDevice)); CK(cudaMemcpy(d_ro,ro.data(),ro.size()*2,cudaMemcpyHostToDevice));
  u64* d_out; CK(cudaMalloc(&d_out,maxout*16)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8)); CK(cudaMemset(d_cnt,0,8));
  unsigned nblocks=(len+63)/64; double t0=now();
  unsigned long long items=(unsigned long long)nrows*nblocks; const unsigned long long CH=1ULL<<28;
  for(unsigned long long off0=0; off0<items; off0+=CH){ /* chunked grid */ unsigned long long cnt_chunk=std::min(CH,items-off0); k_sieve_chunk<<<(unsigned)((cnt_chunk+255)/256),256>>>(d_pats,d_rc,d_ro,np,nrows,nblocks,len,d_out,d_cnt,maxout,off0,cnt_chunk); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); } CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
  unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); double dt=now()-t0; double total=(double)nrows*len;
  if(c>maxout){fprintf(stderr,"output overflow\n"); return 3;}
  std::vector<u64> h(2*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*16,cudaMemcpyDeviceToHost));
  fprintf(stderr,"screened %.6g vectors x %u primes in %.4fs (%.3g vectors/s), %llu survivors\n",total,np,dt,total/dt,c);
  for(unsigned long long i=0;i<c;i++) printf("%llu %llu\n",h[2*i],h[2*i+1]);
  return 0; }
