
#include <cstdio>
__global__ void k(unsigned long long*out){unsigned long long a=0x9E3779B97F4A7C15ULL*(threadIdx.x+1);unsigned __int128 s=(unsigned __int128)a*a;out[threadIdx.x]=(unsigned long long)(s>>64)^(unsigned long long)s;}
int main(){cudaDeviceProp p;cudaGetDeviceProperties(&p,0);printf("%s sm_%d%d SMs %d VRAM %.1f GB\n",p.name,p.major,p.minor,p.multiProcessorCount,p.totalGlobalMem/1e9);
unsigned long long*d;cudaMalloc(&d,256*8);k<<<1,256>>>(d);unsigned long long h[256];cudaMemcpy(h,d,256*8,cudaMemcpyDeviceToHost);printf("kernel ok %llx err=%s\n",h[7],cudaGetErrorString(cudaGetLastError()));return 0;}
