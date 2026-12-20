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

struct PrimeGeo { u64 p, a2, a4; u64 bx, by; unsigned char binf; u64 g2x, g2y; unsigned char g2inf; u64 g3x, g3y; unsigned char g3inf; u64 tx[16], ty[16]; unsigned char tinf[16]; unsigned char pad[5]; };
__constant__ PrimeGeo c_geo[MAXP];
struct Pt { u64 x, y; bool inf; };
__device__ __forceinline__ u64 mulmod(u64 a, u64 b, u64 p){ return (a*b) % p; }
__device__ __forceinline__ u64 addmod(u64 a, u64 b, u64 p){ u64 s=a+b; return (s>=p)?s-p:s; }
__device__ __forceinline__ u64 submod(u64 a, u64 b, u64 p){ return (a>=b)?a-b:a+p-b; }
__device__ u64 powmod(u64 a, u64 e, u64 p){ u64 r=1; a%=p; while(e){ if(e&1) r=mulmod(r,a,p); a=mulmod(a,a,p); e>>=1; } return r; }
__device__ Pt padd(const Pt& P, const Pt& Q, u64 p, u64 a2, u64 a4){
  if(P.inf) return Q; if(Q.inf) return P; u64 lam;
  if(P.x==Q.x){ if(addmod(P.y,Q.y,p)==0) return Pt{0,0,true}; u64 num=addmod(addmod(mulmod(3,mulmod(P.x,P.x,p),p), mulmod(2,mulmod(a2,P.x,p),p),p), a4,p); lam=mulmod(num, powmod(addmod(P.y,P.y,p),p-2,p),p); }
  else lam=mulmod(submod(Q.y,P.y,p), powmod(submod(Q.x,P.x,p),p-2,p),p);
  u64 x3=submod(submod(submod(mulmod(lam,lam,p), a2,p), P.x,p), Q.x,p); u64 y3=submod(mulmod(lam, submod(P.x,x3,p),p), P.y,p); return Pt{x3,y3,false}; }
__device__ Pt pmul(Pt P, long long n, u64 p, u64 a2, u64 a4){ if(n<0){ n=-n; if(!P.inf) P.y=(P.y==0)?0:p-P.y; } Pt R{0,0,true}; while(n){ if(n&1) R=padd(R,P,p,a2,a4); P=padd(P,P,p,a2,a4); n>>=1; } return R; }
// pos table: per prime, 2*p entries of u32 = (cid<<16)|off, slot 2x for y <= p-y, 2x+1 otherwise; entry for O at index 2p
__global__ void k_rows(const unsigned* __restrict__ postab, const u64* __restrict__ posoff, unsigned np, unsigned nrows, int r, int nt, long long N2, long long N3, unsigned short* rowcid, unsigned short* rowoff){
  unsigned long long item=blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x; if(item>=(unsigned long long)np*nrows) return;
  unsigned j=(unsigned)(item/nrows), row=(unsigned)(item%nrows); const PrimeGeo& g=c_geo[j]; u64 p=g.p;
  int k=row%nt; unsigned q=row/nt; long long n2=(r>=2)?(long long)(q%(2*N2+1))-N2:0; q=(r>=2)?q/(2*N2+1):q; long long n3=(r>=3)?(long long)q-N3:0;
  Pt S{g.bx,g.by,g.binf!=0};
  if(r>=2){ Pt G{g.g2x,g.g2y,g.g2inf!=0}; S=padd(S,pmul(G,n2,p,g.a2,g.a4),p,g.a2,g.a4); }
  if(r>=3){ Pt G{g.g3x,g.g3y,g.g3inf!=0}; S=padd(S,pmul(G,n3,p,g.a2,g.a4),p,g.a2,g.a4); }
  Pt T{g.tx[k],g.ty[k],g.tinf[k]!=0}; S=padd(S,T,p,g.a2,g.a4);
  unsigned idx = S.inf ? (unsigned)(2*p) : (unsigned)(2*S.x + ((S.y> p-S.y)?1:0));
  unsigned v=postab[posoff[j]+idx]; rowcid[(size_t)j*nrows+row]=(unsigned short)(v>>16); rowoff[(size_t)j*nrows+row]=(unsigned short)(v&0xffff);
}

__global__ void k_sieve_chunk(const u64* __restrict__ pats, const unsigned short* __restrict__ rowcid, const unsigned short* __restrict__ rowoff, unsigned np, unsigned nrows, unsigned long long nblocks, unsigned long long len, u64* out, unsigned long long* cnt, unsigned long long maxout, unsigned long long off0, unsigned long long count){
  unsigned long long item=off0+blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x; if(item>=off0+count) return; unsigned long long total=(unsigned long long)nrows*nblocks; if(item>=total) return;
  unsigned row=(unsigned)(item/nblocks); unsigned long long blk=item%nblocks; unsigned long long i0=blk*64; u64 m=~0ULL;
  for(unsigned j=0;j<np;j++){
    unsigned ord=c_ord[j]; unsigned cid=rowcid[(size_t)j*nrows+row]; unsigned off=rowoff[(size_t)j*nrows+row];
    unsigned s=(unsigned)((off + i0) % ord); const u64* pat=pats + c_patoff[j] + (size_t)cid*c_words[j];
    unsigned w=s>>6, o=s&63; u64 lo=pat[w], hi=pat[w+1]; m &= o?((lo>>o)|(hi<<(64-o))):lo;
    if(!m) return;
  }
  if(i0+64>len) { if(len>i0) m &= ((len-i0)==64)?~0ULL:((1ULL<<(len-i0))-1); else m=0; }
  while(m){ unsigned bit=__ffsll((long long)m)-1; m&=m-1; unsigned long long o=atomicAdd(cnt,1ULL); if(o<maxout){ out[2*o]=row; out[2*o+1]=i0+bit; } }
}
int main(int argc,char**argv){
  // usage: mwsieve3 data.bin gpu [maxout]
  if(argc<3){fprintf(stderr,"usage: mwsieve3 data.bin gpu [maxout]\n"); return 1;}
  FILE* f=fopen(argv[1],"rb"); if(!f){fprintf(stderr,"no data\n"); return 1;}
  unsigned np,nrows; unsigned long long len; int r,nt; long long N2,N3; if(fread(&np,4,1,f)!=1||fread(&nrows,4,1,f)!=1||fread(&len,8,1,f)!=1||fread(&r,4,1,f)!=1||fread(&nt,4,1,f)!=1||fread(&N2,8,1,f)!=1||fread(&N3,8,1,f)!=1) return 1;
  std::vector<unsigned> ord(np),words(np),ncos(np); std::vector<u64> patoff(np),posoff(np); std::vector<u64> pats; std::vector<unsigned> postab; std::vector<PrimeGeo> geo(np); u64 off=0, poff=0;
  for(unsigned j=0;j<np;j++){ if(fread(&ord[j],4,1,f)!=1||fread(&words[j],4,1,f)!=1||fread(&ncos[j],4,1,f)!=1) return 1; size_t n=(size_t)ncos[j]*words[j]; patoff[j]=off; pats.resize(off+n); if(fread(pats.data()+off,8,n,f)!=n) return 1; off+=n;
    if(fread(&geo[j],sizeof(PrimeGeo),1,f)!=1) return 1; size_t m=(size_t)2*geo[j].p+1; posoff[j]=poff; postab.resize(poff+m); if(fread(postab.data()+poff,4,m,f)!=m) return 1; poff+=m; }
  fclose(f);
  int gpu=atoi(argv[2]); unsigned long long maxout=argc>3?strtoull(argv[3],0,10):(1ULL<<24); CK(cudaSetDevice(gpu));
  CK(cudaMemcpyToSymbol(c_ord,ord.data(),np*4)); CK(cudaMemcpyToSymbol(c_words,words.data(),np*4)); CK(cudaMemcpyToSymbol(c_patoff,patoff.data(),np*8)); CK(cudaMemcpyToSymbol(c_geo,geo.data(),np*sizeof(PrimeGeo)));
  u64* d_pats; CK(cudaMalloc(&d_pats,pats.size()*8)); CK(cudaMemcpy(d_pats,pats.data(),pats.size()*8,cudaMemcpyHostToDevice));
  unsigned* d_pos; CK(cudaMalloc(&d_pos,postab.size()*4)); CK(cudaMemcpy(d_pos,postab.data(),postab.size()*4,cudaMemcpyHostToDevice)); u64* d_posoff; CK(cudaMalloc(&d_posoff,np*8)); CK(cudaMemcpy(d_posoff,posoff.data(),np*8,cudaMemcpyHostToDevice));
  unsigned short *d_rc,*d_ro; CK(cudaMalloc(&d_rc,(size_t)np*nrows*2)); CK(cudaMalloc(&d_ro,(size_t)np*nrows*2));
  u64* d_out; CK(cudaMalloc(&d_out,maxout*16)); unsigned long long* d_cnt; CK(cudaMalloc(&d_cnt,8)); CK(cudaMemset(d_cnt,0,8));
  double t0=now(); unsigned long long ritems=(unsigned long long)np*nrows; k_rows<<<(unsigned)((ritems+255)/256),256>>>(d_pos,d_posoff,np,nrows,r,nt,N2,N3,d_rc,d_ro); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); double trows=now()-t0;
  unsigned long long nblocks=(len+63)/64; unsigned long long items=(unsigned long long)nrows*nblocks; const unsigned long long CH=1ULL<<28; double t1=now();
  for(unsigned long long off0=0; off0<items; off0+=CH){ unsigned long long cnt_chunk=std::min(CH,items-off0); k_sieve_chunk<<<(unsigned)((cnt_chunk+255)/256),256>>>(d_pats,d_rc,d_ro,np,nrows,nblocks,len,d_out,d_cnt,maxout,off0,cnt_chunk); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
  unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); double dt=now()-t1; double total=(double)nrows*len;
  if(c>maxout){fprintf(stderr,"output overflow\n"); return 3;}
  std::vector<u64> h(2*c); if(c) CK(cudaMemcpy(h.data(),d_out,c*16,cudaMemcpyDeviceToHost));
  fprintf(stderr,"rows %u x %u primes placed in %.4fs; screened %.6g vectors x %u primes in %.4fs (%.3g vectors/s), %llu survivors\n",nrows,np,trows,total,np,dt,total/dt,c);
  for(unsigned long long i=0;i<c;i++) printf("%llu %llu\n",h[2*i],h[2*i+1]);
  return 0; }
