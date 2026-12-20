#include "campaign_hypotenuse_library.hpp"
#include <ctime>
#include <iostream>
#ifndef SIMD_LANES
#define SIMD_LANES 8u
#define SCALAR_KEYS 1
#endif
using namespace campaign_cpu;
__attribute__((noinline,optimize("no-tree-vectorize")))
void key_batch(const U*a,const U*b,U*k,U*h){
#ifdef SCALAR_KEYS
 for(unsigned j=0;j<SIMD_LANES;j++){U q=(a[j]-b[SIMD_LANES-1-j])>>1;k[j]=q*q;h[j]=mix(k[j]);}
#else
 simd_key_batch(a,b,k,h);
#endif
}
static double cpu_now(){timespec t;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(int argc,char**argv){
 U seed=17438991;auto random=[&](){seed=mix(seed+0x9e3779b97f4a7c15ULL);return seed;};
 alignas(64) U a[SIMD_LANES],b[SIMD_LANES],keys[SIMD_LANES],hashes[SIMD_LANES];
 for(unsigned k=0;k<100000;k++){
  for(unsigned j=0;j<SIMD_LANES;j++){a[j]=random();b[j]=random();}
  key_batch(a,b,keys,hashes);
  for(unsigned j=0;j<SIMD_LANES;j++){U q=(a[j]-b[SIMD_LANES-1-j])>>1;require(keys[j]==q*q&&hashes[j]==mix(q*q),"SIMD exact key/hash control");}
 }
 if(argc==1){printf("{\"status\":\"PASS\",\"lanes\":%u,\"exact_lane_controls\":%u}\n",SIMD_LANES,100000*SIMD_LANES);return 0;}
 const unsigned N=32768;unsigned repeat=std::stoul(argv[1]);require(repeat>=1&&repeat<=10000,"bounded repeats");
 std::vector<U> left(N),right(N);for(auto&v:left)v=random();for(auto&v:right)v=random();
 double c0=cpu_now(),t0=now();U checksum=0;
 for(unsigned r=0;r<repeat;r++){
  left[0]^=r;
  for(unsigned i=0;i<N;i+=SIMD_LANES){key_batch(left.data()+i,right.data()+i,keys,hashes);for(unsigned j=0;j<SIMD_LANES;j++)checksum+=hashes[j];}
 }
 double elapsed=now()-t0,cpu=cpu_now()-c0;
 printf("{\"status\":\"complete\",\"lanes\":%u,\"keys\":%llu,\"seconds\":%.9f,\"thread_cpu_seconds\":%.9f,\"checksum\":%llu}\n",SIMD_LANES,(unsigned long long)N*repeat,elapsed,cpu,(unsigned long long)checksum);
}
