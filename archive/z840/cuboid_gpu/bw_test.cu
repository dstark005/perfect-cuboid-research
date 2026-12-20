// bw_test.cu -- Z840 memory-engine facts: H2D/D2H (pageable/pinned), P2P per pair, unified-memory oversubscription, zero-copy, copy/compute overlap.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <chrono>
#include <cuda_runtime.h>
#define CK(x) do{cudaError_t e=(x); if(e!=cudaSuccess){printf("CUDA error %s line %d: %s\n",#x,__LINE__,cudaGetErrorString(e)); return 1;}}while(0)
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
__global__ void touch(const unsigned long long* p, size_t n, unsigned long long* out){ size_t i=blockIdx.x*(size_t)blockDim.x+threadIdx.x, st=(size_t)gridDim.x*blockDim.x; unsigned long long s=0; for(size_t j=i;j<n;j+=st) s+=p[j]; if(s==0xdeadbeefULL) *out=s; }
int main(){
  int nd; CK(cudaGetDeviceCount(&nd)); std::vector<int> devs;
  for(int d=0;d<nd;d++){ cudaDeviceProp pr; cudaGetDeviceProperties(&pr,d); cudaSetDevice(d); size_t fr=0,tot=0; cudaMemGetInfo(&fr,&tot);
    printf("dev %d: %s total %.1f GB FREE %.1f GB pci %02x:%02x.0 sm_%d%d\n",d,pr.name,tot/1e9,fr/1e9,pr.pciBusID,pr.pciDeviceID,pr.major,pr.minor); if(tot>16e9) devs.push_back(d); }
  const size_t N=1ull<<30; unsigned long long* dummy;
  for(int d:devs){ CK(cudaSetDevice(d)); void* db; CK(cudaMalloc(&db,N)); CK(cudaMalloc(&dummy,8)); void* hp=malloc(N); memset(hp,1,N); void* hpin; CK(cudaHostAlloc(&hpin,N,cudaHostAllocDefault)); memset(hpin,1,N);
    double bw[3]={0,0,0}; for(int rep=0;rep<3;rep++){ double t0=now(); CK(cudaMemcpy(db,hp,N,cudaMemcpyHostToDevice)); double t1=now(); CK(cudaMemcpy(db,hpin,N,cudaMemcpyHostToDevice)); double t2=now(); CK(cudaMemcpy(hpin,db,N,cudaMemcpyDeviceToHost)); double t3=now(); if(rep){bw[0]+=N/1e9/(t1-t0)/2; bw[1]+=N/1e9/(t2-t1)/2; bw[2]+=N/1e9/(t3-t2)/2;} }
    printf("dev %d: H2D pageable %.2f GB/s | H2D pinned %.2f GB/s | D2H pinned %.2f GB/s\n",d,bw[0],bw[1],bw[2]); cudaFree(db); cudaFree(dummy); free(hp); cudaFreeHost(hpin); }
  for(int a:devs) for(int b:devs) if(a!=b){ int can=0; CK(cudaDeviceCanAccessPeer(&can,a,b)); CK(cudaSetDevice(a)); void* pa; CK(cudaMalloc(&pa,N)); CK(cudaSetDevice(b)); void* pb; CK(cudaMalloc(&pb,N));
    if(can){ CK(cudaSetDevice(a)); cudaError_t e=cudaDeviceEnablePeerAccess(b,0); if(e!=cudaSuccess&&e!=cudaErrorPeerAccessAlreadyEnabled) printf("  enablePeer %d->%d: %s\n",a,b,cudaGetErrorString(e)); cudaGetLastError(); }
    CK(cudaSetDevice(a)); double bw=0; for(int rep=0;rep<3;rep++){ double t0=now(); CK(cudaMemcpyPeer(pb,b,pa,a,N)); CK(cudaDeviceSynchronize()); double t1=now(); if(rep) bw+=N/1e9/(t1-t0)/2; }
    printf("P2P %d->%d: canAccessPeer=%d  cudaMemcpyPeer %.2f GB/s%s\n",a,b,can,bw,can?"":" (staged through host)"); CK(cudaSetDevice(a)); cudaFree(pa); CK(cudaSetDevice(b)); cudaFree(pb); }
  { int d=devs[0]; CK(cudaSetDevice(d)); size_t fr=0,tot=0; cudaMemGetInfo(&fr,&tot); size_t M=(size_t)12ull<<30; unsigned long long* um; unsigned long long* out; CK(cudaMalloc(&out,8));
    cudaError_t e=cudaMallocManaged(&um,M); if(e!=cudaSuccess) printf("managed alloc %.1f GB failed: %s\n",M/1e9,cudaGetErrorString(e)); else {
      double t0=now(); for(size_t i=0;i<M/8;i+=512) um[i]=i; double t1=now(); printf("UM %.1f GB (free HBM %.1f GB -> oversubscribed %.1fx): host first-touch %.2f GB/s\n",M/1e9,fr/1e9,(double)M/fr,M/1e9/(t1-t0));
      for(int rep=0;rep<2;rep++){ t0=now(); touch<<<2048,256>>>(um,M/8,out); CK(cudaDeviceSynchronize()); t1=now(); printf("UM GPU streaming pass %d: %.2f GB/s (page-fault migration)\n",rep,M/1e9/(t1-t0)); }
      CK(cudaMemAdvise(um,M,cudaMemAdviseSetReadMostly,d)); t0=now(); touch<<<2048,256>>>(um,M/8,out); CK(cudaDeviceSynchronize()); t1=now(); printf("UM GPU pass with ReadMostly advice: %.2f GB/s\n",M/1e9/(t1-t0));
      cudaFree(um);} cudaFree(out); }
  { int d=devs[0]; CK(cudaSetDevice(d)); size_t M=4ull<<30; unsigned long long* hm; CK(cudaHostAlloc((void**)&hm,M,cudaHostAllocMapped)); for(size_t i=0;i<M/8;i+=512) hm[i]=i; unsigned long long* dm; CK(cudaHostGetDevicePointer((void**)&dm,hm,0)); unsigned long long* out; CK(cudaMalloc(&out,8));
    for(int rep=0;rep<2;rep++){ double t0=now(); touch<<<2048,256>>>(dm,M/8,out); CK(cudaDeviceSynchronize()); double t1=now(); if(rep) printf("zero-copy: GPU streaming read of 4 GB pinned host memory: %.2f GB/s\n",M/1e9/(t1-t0)); } cudaFreeHost(hm); cudaFree(out); }
  { int d=devs[0]; CK(cudaSetDevice(d)); size_t C=256ull<<20; int nch=16; unsigned long long *h; CK(cudaHostAlloc((void**)&h,C*nch,0)); memset(h,1,C*nch); unsigned long long *dv[2]; CK(cudaMalloc(&dv[0],C)); CK(cudaMalloc(&dv[1],C)); unsigned long long* out; CK(cudaMalloc(&out,8)); cudaStream_t s[2]; cudaStreamCreate(&s[0]); cudaStreamCreate(&s[1]);
    double t0=now(); for(int i=0;i<nch;i++){ int k=i&1; CK(cudaMemcpyAsync(dv[k],h+i*(C/8),C,cudaMemcpyHostToDevice,s[k])); for(int r=0;r<10;r++) touch<<<1024,256,0,s[k]>>>(dv[k],C/8,out);} CK(cudaDeviceSynchronize()); double t1=now();
    double t2=now(); for(int i=0;i<nch;i++){ CK(cudaMemcpy(dv[0],h+i*(C/8),C,cudaMemcpyHostToDevice)); for(int r=0;r<10;r++) touch<<<1024,256>>>(dv[0],C/8,out); CK(cudaDeviceSynchronize());} double t3=now();
    printf("copy/compute overlap, 4 GB in 16 chunks x 10 read passes: 2 streams %.2f s vs serial %.2f s\n",t1-t0,t3-t2); }
  printf("done\n"); return 0; }
