#pragma once
#include <stdint.h>

#ifdef __CUDACC__
#define NEAR_HD __host__ __device__ __forceinline__
#else
#define NEAR_HD inline
#endif

namespace near_pair_math {
using U=uint64_t;
static constexpr U label_limit=U(1)<<50;
static constexpr U label_mask=label_limit-1;

// For odd x, partner L(u)=(x*x/u-u)/2 with odd 0<u<x.
// A perfect cuboid's physical labels a>=b require an odd target t with
// ab/(a+b)<t<b. Thus 2a>=b(b-2) excludes the entire physical pair.
// Inputs outside the reviewed positive odd label domain are conservative passes.
NEAR_HD bool gap_reject(U a,U b,bool odd_refinement=true){
    if(!a||!b||a>=label_limit||b>=label_limit||!(a&1)||!(b&1))return false;
    if(a<b){U t=a;a=b;b=t;}
    if(b==1)return true; // avoid unsigned underflow at b-2.
    // If b>=2^26, b(b-2)>2^51>2a for the reviewed domain.
    if(b>=(U(1)<<26))return false;
    return odd_refinement?2*a>=b*(b-2):a>=b*(b-1);
}

NEAR_HD bool less(U lo1,U hi1,U lo2,U hi2){
    return hi1<hi2||(hi1==hi2&&lo1<lo2);
}

// Strict triangle inequalities for the emitted target. Natural coordinates
// are <2^100; a generic full128 overflow conservatively retains the tuple.
NEAR_HD bool target_size_reject(U yl,U yh,U zl,U zh,U cl,U ch){
    if((!yl&&!yh)||(!zl&&!zh)||(!cl&&!ch))return false;
    if(!less(yl,yh,cl,ch)||!less(zl,zh,cl,ch))return true;
    U lo=yl+zl,carry=lo<yl,hi=yh+zh;
    if(hi<yh)return false;
    U sumhi=hi+carry;if(sumhi<hi)return false;
    return !less(cl,ch,lo,sumhi);
}
}
#undef NEAR_HD
