#pragma once
#include <cstdint>
#include "factor_label_constants.hpp"
#if defined(__CUDACC__)
#include <cuda_runtime.h>
#define FL_HD __host__ __device__ __forceinline__
#else
#define FL_HD inline
#endif

namespace factor_label {
struct View { const unsigned char* bytes; };
FL_HD unsigned load_byte(const unsigned char* p) {
#if defined(__CUDA_ARCH__)
    return __ldg(p);
#else
    return *p;
#endif
}
FL_HD void swap_if_greater(unsigned& a,unsigned& b) {
    if(a>b) { unsigned t=a; a=b; b=t; }
}
template<unsigned Q> FL_HD bool rejects_prime(View view,std::uint64_t p0,std::uint64_t p1,std::uint64_t p2) {
    unsigned r0=p0%Q,r1=p1%Q,r2=p2%Q;
    if(!r0||!r1||!r2) return false; // Ramified modulus is bypassed.
    const unsigned char* map=view.bytes+Layout<Q>::map_offset;
    unsigned a=2*load_byte(map+r0)+((p0&3)==3);
    unsigned b=2*load_byte(map+r1)+((p1&3)==3);
    unsigned c=2*load_byte(map+r2)+((p2&3)==3);
    swap_if_greater(a,b); swap_if_greater(b,c); swap_if_greater(a,b);
    unsigned mark=(a&1)|((b&1)<<1)|((c&1)<<2);
    a>>=1; b>>=1; c>>=1;
    unsigned index=c*(c+1)*(c+2)/6+b*(b+1)/2+a;
    return ((load_byte(view.bytes+Layout<Q>::table_offset+index)>>mark)&1)==0;
}
template<class Exponent> FL_HD bool in_scope(const Exponent* ex,unsigned count) {
    return count==3&&ex[0]==1&&ex[1]==1&&ex[2]==1;
}
// Precondition: primes/exponents are the complete distinct prime factorization.
// Zero means no exclusion; 1..4 identifies the first excluding table.
// A null view safely bypasses optimization; the host loader refuses bad/missing data.
template<class Prime,class Exponent>
FL_HD unsigned rejection_code(View view,const Prime* primes,const Exponent* ex,unsigned count) {
    if(!view.bytes||!in_scope(ex,count)) return 0;
    const std::uint64_t a=primes[0],b=primes[1],c=primes[2];
    if(rejects_prime<257>(view,a,b,c)) return 1;
    if(rejects_prime<521>(view,a,b,c)) return 2;
    if(rejects_prime<701>(view,a,b,c)) return 3;
    if(rejects_prime<709>(view,a,b,c)) return 4;
    return 0;
}
template<class Prime,class Exponent>
FL_HD unsigned guarded_rejection_code(View view,bool enabled,int mode,bool diagnostic_dump,
                                     std::uint64_t planted_x,std::uint64_t x,
                                     const Prime* primes,const Exponent* ex,unsigned count) {
    if(!enabled||mode!=0||diagnostic_dump||(planted_x&&planted_x==x)) return 0;
    return rejection_code(view,primes,ex,count);
}
} // namespace factor_label
#undef FL_HD
