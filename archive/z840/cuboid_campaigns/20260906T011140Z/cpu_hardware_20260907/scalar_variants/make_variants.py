#!/usr/bin/env python3
"""Freeze exact CPU-only arithmetic variants; never edit campaign files."""
from pathlib import Path
import hashlib,json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE=ROOT/'campaigns/20260906T011140Z/optimization_20260906/code/cpu_hybrid_v6'
HEAD='campaign_hypotenuse_library.hpp'
WIDE='campaign_hypotenuse_uint256.hpp'
EXPECTED='844044657d8a607f2fe8d1b0b42ccaeaf40247e5badd17b9c33546a6960b5183'
base=(SOURCE/HEAD).read_text()
assert hashlib.sha256(base.encode()).hexdigest()==EXPECTED

DIVQ=r'''static U modmul(U a,U b,U n){
 // All private callers provide n>0 and reduced a,b<n. Thus high(a*b)<n,
 // exactly the x86 DIVQ precondition; its quotient fits one unsigned64 word.
 W product=(W)a*b;U quotient,remainder;
 __asm__("divq %[divisor]" : "=&a"(quotient),"=&d"(remainder)
         : "0"((U)product),"1"((U)(product>>64)),[divisor]"r"(n) : "cc");
 return remainder;
}'''

MONT=r'''struct HardwareMontgomery {
 U n,negative_inverse,one;
 explicit HardwareMontgomery(U modulus):n(modulus){
  U inverse=1;for(unsigned k=0;k<6;k++)inverse*=2-n*inverse;
  negative_inverse=0-inverse;one=(U)(((W)1<<64)%n);
 }
 U reduce(W t)const{
  // n<2^63 and t<n^2 (or t<n on decode), so this128-bit sum cannot overflow.
  U m=(U)t*negative_inverse;U high=(U)((t+(W)m*n)>>64);
  return high>=n?high-n:high;
 }
 U mul(U a,U b)const{return reduce((W)a*b);}
 U encode(U a)const{return (U)((W)(a%n)*one%n);}
};
static U modpow(U a,U e,U n){
 // Keep the generic behavior for n=1, even n and the upper unsigned64 half.
 if(n<=1||!(n&1)||n>=(1ULL<<63)){
  U r=1;for(;e;e>>=1,a=modmul(a,a,n))if(e&1)r=modmul(r,a,n);return r;
 }
 HardwareMontgomery context(n);U r=context.one,b=context.encode(a);
 for(;e;e>>=1,b=context.mul(b,b))if(e&1)r=context.mul(r,b);
 return context.reduce(r);
}'''

RHO='  auto step=[&](U z){U t=modmul(z,z,n)+c;return t>=n?t-n:t;};'
changes={
 'inline_divq':('static U modmul(U a,U b,U n){return (W)a*b%n;}',DIVQ),
 'mont_pow':('static U modpow(U a,U e,U n){U r=1;for(;e;e>>=1,a=modmul(a,a,n))if(e&1)r=modmul(r,a,n);return r;}',MONT),
 'rho_add':('  auto step=[&](U z){return (modmul(z,z,n)+c)%n;};',RHO),
}
variants={'baseline':[], 'inline_divq':['inline_divq'], 'mont_pow':['mont_pow'],
          'rho_add':['rho_add'], 'combined':['inline_divq','mont_pow','rho_add']}
records={}
for name,edits in variants.items():
 text=base
 for edit in edits:
  old,new=changes[edit];assert text.count(old)==1,(name,edit)
  text=text.replace(old,new,1)
 path=HERE/name;path.mkdir(exist_ok=False)
 (path/HEAD).write_text(text);(path/WIDE).write_bytes((SOURCE/WIDE).read_bytes())
 records[name]={'edits':edits,'header_sha256':hashlib.sha256(text.encode()).hexdigest(),
                'wide_sha256':hashlib.sha256((path/WIDE).read_bytes()).hexdigest()}
manifest={'status':'isolated_exact_scalar_variants','source':str(SOURCE/HEAD),'source_sha256':EXPECTED,
          'x_exclusive_limit':1<<47,'GPU_executed':False,'campaign_sources_modified':False,'variants':records}
with (HERE/'source_manifest.json').open('x') as f:json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({'status':'PASS','variants':list(variants),'source_sha256':EXPECTED}))
