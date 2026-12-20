#include <cstdio>
#include <cuda_runtime.h>
int main(){ int n; cudaGetDeviceCount(&n); for(int i=0;i<n;i++){ cudaDeviceProp p; cudaGetDeviceProperties(&p,i); printf("cuda %d: %s cc %d.%d sms %d mem %.1f GB\n", i, p.name, p.major, p.minor, p.multiProcessorCount, p.totalGlobalMem/1e9);} return 0; }
