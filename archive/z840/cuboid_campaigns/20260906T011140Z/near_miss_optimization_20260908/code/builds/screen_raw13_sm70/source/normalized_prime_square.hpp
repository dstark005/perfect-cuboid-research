#ifndef CUBOID_NORMALIZED_PRIME_SQUARE_HPP
#define CUBOID_NORMALIZED_PRIME_SQUARE_HPP

// Necessary square tests only. No hypothesis of six known rational lengths.
// Every input coordinate is an unsigned two-limb integer; production bounds
// x<2^50 and y,z<2^100 are covered. Unknown/out-of-domain/zero tokens pass.
#include <cstdint>
#ifdef __CUDACC__
#define NPS_HD __host__ __device__ __forceinline__
#else
#define NPS_HD inline
#endif

namespace normalized_prime_square {
using U=std::uint64_t;
using Token=std::uint16_t;
struct Wide { U lo,hi; };
constexpr Token unknown=511u; // Invalid residue for every supported modulus; fits9bits.
template<unsigned P> struct Traits {
 static_assert(P==5||P==7||P==11||P==13||P==17,"supported primes:5,7,11,13,17");
 static constexpr unsigned modulus=P*P;
 static constexpr unsigned max_valuation=P==5?43u:P==7?35u:P==11?28u:P==13?27u:24u;
};
NPS_HD bool in_domain(Wide a){return (a.lo||a.hi)&&a.hi<(U(1)<<36);}
NPS_HD bool bypass(unsigned mode,bool enabled,bool diagnostic_dump,bool planted){
 return !enabled||diagnostic_dump||planted||(mode!=0&&mode!=2);
}
NPS_HD constexpr unsigned power16(unsigned m,unsigned e){
 unsigned r=1;for(unsigned i=0;i<e;++i)r=(r*65536u)%m;return r;
}
NPS_HD constexpr unsigned qr_mask(unsigned p){
 unsigned m=0;for(unsigned i=0;i<p;++i)m|=1u<<((i*i)%p);return m;
}
// Eight16-bit chunks. For m<=289 every term<=65535*288 and
// the entire sum<2^28, including full128-bit boundary inputs.
template<unsigned M> NPS_HD unsigned residue(Wide a){
 static_assert(M>=2&&M<=289,"small modulus");
 const unsigned s=unsigned(a.lo&65535u)
  +unsigned((a.lo>>16)&65535u)*power16(M,1)
  +unsigned((a.lo>>32)&65535u)*power16(M,2)
  +unsigned(a.lo>>48)*power16(M,3)
  +unsigned(a.hi&65535u)*power16(M,4)
  +unsigned((a.hi>>16)&65535u)*power16(M,5)
  +unsigned((a.hi>>32)&65535u)*power16(M,6)
  +unsigned(a.hi>>48)*power16(M,7);
 return s%M;
}
// Exact long division; each intermediate is below P*2^32<2^37.
template<unsigned P> NPS_HD Wide divide(Wide a){
 U r=0,t;unsigned q3,q2,q1,q0;
 t=(r<<32)|unsigned(a.hi>>32);q3=unsigned(t/P);r=t%P;
 t=(r<<32)|unsigned(a.hi);q2=unsigned(t/P);r=t%P;
 t=(r<<32)|unsigned(a.lo>>32);q1=unsigned(t/P);r=t%P;
 t=(r<<32)|unsigned(a.lo);q0=unsigned(t/P);
 return {U(q0)|(U(q1)<<32),U(q2)|(U(q3)<<32)};
}
// A unit square modulo p lifts to p²; a nonunit square must be0modp².
template<unsigned P> NPS_HD bool square_residue(unsigned n){
 constexpr unsigned M=Traits<P>::modulus,mask=qr_mask(P);
 n%=M;const unsigned r=n%P;
 return r?bool((mask>>r)&1u):n==0;
}
// token=(valuation<<9)|unit_square_residue. Valid token is never0.
template<unsigned P> NPS_HD Token prepare(U lo,U hi=0){
 Wide a{lo,hi};if(!in_domain(a))return unknown;
 constexpr unsigned M=Traits<P>::modulus;
 unsigned v=0,r=residue<M>(a);
 while(r%P==0){
  a=divide<P>(a);++v;
  if(v>Traits<P>::max_valuation)return unknown; // Conservative guard.
  r=residue<M>(a);
 }
 return Token((v<<9)|((r*r)%M));
}
template<unsigned P> NPS_HD bool known(Token a){
 const unsigned r=a&511u,v=a>>9;
 return r>0&&r<Traits<P>::modulus&&r%P!=0&&v<=Traits<P>::max_valuation&&square_residue<P>(r);
}
template<unsigned P> NPS_HD bool keep_prime(Token x,Token y,Token z,unsigned mode=0,
                                          bool enabled=true,bool diagnostic_dump=false,bool planted=false){
 if(bypass(mode,enabled,diagnostic_dump,planted))return true;
 if(!known<P>(x)||!known<P>(y)||!known<P>(z))return true;
 const unsigned vx=x>>9,vy=y>>9,vz=z>>9;
 const unsigned rx=x&511u,ry=y&511u,rz=z&511u;
 // Divide y²+z² by p^(2min(vy,vz)). Unequal valuations leave
 // a single unit square modulo p², so only equality adds information.
 if(vy==vz&&!square_residue<P>(ry+rz))return false;
 if(mode==2)return true;
 // Divide x²+y²+z² by the common p^(2v). Terms with larger
 // valuation vanish modulo p². No primitive-gcd assumption is needed.
 const unsigned v=vx<vy?(vx<vz?vx:vz):(vy<vz?vy:vz);
 const unsigned s=(vx==v?rx:0u)+(vy==v?ry:0u)+(vz==v?rz:0u);
 return square_residue<P>(s);
}
// Raw-residue comparator for an isolated baseline. Zero residue is valid;
// zero coordinate/out-of-domain is encoded as unknown instead.
template<unsigned P> NPS_HD Token raw_residue_square(U lo,U hi=0){
 Wide a{lo,hi};if(!in_domain(a))return unknown;
 constexpr unsigned M=Traits<P>::modulus;const unsigned r=residue<M>(a);
 return Token((r*r)%M);
}
template<unsigned P> NPS_HD bool keep_raw_prime(Token x,Token y,Token z,unsigned mode=0,
                                              bool enabled=true,bool diagnostic_dump=false,bool planted=false){
 if(bypass(mode,enabled,diagnostic_dump,planted))return true;
 constexpr unsigned M=Traits<P>::modulus;
 if(x>=M||y>=M||z>=M)return true;
 if(!square_residue<P>(unsigned(y)+z))return false;
 return mode==2||square_residue<P>(unsigned(x)+y+z);
}
NPS_HD Token prepare_slot(unsigned slot,U lo,U hi=0){
 switch(slot){case 0:return prepare<5>(lo,hi);case 1:return prepare<7>(lo,hi);
  case 2:return prepare<11>(lo,hi);case 3:return prepare<13>(lo,hi);case 4:return prepare<17>(lo,hi);default:return unknown;}
}
NPS_HD Token raw_slot(unsigned slot,U lo,U hi=0){
 switch(slot){case 0:return raw_residue_square<5>(lo,hi);case 1:return raw_residue_square<7>(lo,hi);
  case 2:return raw_residue_square<11>(lo,hi);case 3:return raw_residue_square<13>(lo,hi);case 4:return raw_residue_square<17>(lo,hi);default:return unknown;}
}
NPS_HD bool keep_slot(unsigned slot,Token x,Token y,Token z,unsigned mode=0,
                     bool enabled=true,bool diagnostic_dump=false,bool planted=false){
 switch(slot){case 0:return keep_prime<5>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 1:return keep_prime<7>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 2:return keep_prime<11>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 3:return keep_prime<13>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 4:return keep_prime<17>(x,y,z,mode,enabled,diagnostic_dump,planted);default:return true;}
}
NPS_HD bool keep_raw_slot(unsigned slot,Token x,Token y,Token z,unsigned mode=0,
                         bool enabled=true,bool diagnostic_dump=false,bool planted=false){
 switch(slot){case 0:return keep_raw_prime<5>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 1:return keep_raw_prime<7>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 2:return keep_raw_prime<11>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 3:return keep_raw_prime<13>(x,y,z,mode,enabled,diagnostic_dump,planted);
  case 4:return keep_raw_prime<17>(x,y,z,mode,enabled,diagnostic_dump,planted);default:return true;}
}
NPS_HD constexpr unsigned slots(unsigned mask){unsigned n=0;for(unsigned i=0;i<5;++i)n+=(mask>>i)&1u;return n;}
template<unsigned MASK> struct Pack {
 static_assert(MASK<32,"mask bits0..4 correspond to5,7,11,13,17");
 Token token[slots(MASK)?slots(MASK):1];
};
template<unsigned MASK> NPS_HD Pack<MASK> prepare_pack(U lo,U hi=0){
 Pack<MASK> out{};unsigned j=0;
 for(unsigned i=0;i<5;++i)if(MASK&(1u<<i))out.token[j++]=prepare_slot(i,lo,hi);
 return out;
}
template<unsigned MASK> NPS_HD bool keep_pack(const Pack<MASK>&x,const Pack<MASK>&y,const Pack<MASK>&z,
 unsigned mode=0,bool enabled=true,bool diagnostic_dump=false,bool planted=false){
 if(bypass(mode,enabled,diagnostic_dump,planted))return true;
 unsigned j=0;for(unsigned i=0;i<5;++i)if(MASK&(1u<<i)){
  if(!keep_slot(i,x.token[j],y.token[j],z.token[j],mode,true,false,false))return false;
  ++j;
 }return true;
}
static_assert(sizeof(Pack<8>)==2&&sizeof(Pack<16>)==2&&sizeof(Pack<31>)==10,"compact token layout");
static_assert((Traits<13>::max_valuation<<9)+168u<16384u,"p13 token fits14bits");
static_assert((Traits<17>::max_valuation<<9)+288u<16384u,"p17 token fits14bits");
} // namespace normalized_prime_square
#undef NPS_HD
#endif
