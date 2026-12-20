#ifndef SPEEDUP_SUPPORT_UINT256_HPP
#define SPEEDUP_SUPPORT_UINT256_HPP
#include <array>
#include <cstdint>
using Support256=std::array<uint64_t,4>;
inline Support256 support_square128(__uint128_t v){
  uint64_t a[2]={(uint64_t)v,(uint64_t)(v>>64)};Support256 out{};
  for(unsigned i=0;i<2;i++){
    __uint128_t carry=0;
    for(unsigned j=0;j<2;j++){
      __uint128_t t=(__uint128_t)a[i]*a[j]+out[i+j]+carry;
      out[i+j]=(uint64_t)t;carry=t>>64;
    }
    out[i+2]=(uint64_t)carry;
  }
  return out;
}
inline bool support_norm_equal(__uint128_t y,__uint128_t z,__uint128_t c){
  auto a=support_square128(y),b=support_square128(z),target=support_square128(c);
  __uint128_t carry=0;
  for(unsigned i=0;i<4;i++){
    __uint128_t t=(__uint128_t)a[i]+b[i]+carry;a[i]=(uint64_t)t;carry=t>>64;
  }
  return carry==0 && a==target;
}
#endif
