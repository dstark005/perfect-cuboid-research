#!/usr/bin/env python3
"""Targeted lane 2: (A) three-corner window scan: primes q<r<sqrt2 q, test H=(q^4-1)(r^4-1)(q^4+r^4)=square
(cheap mod-filters then exact isqrt); (B) realizable-pair witness deepening with third-condition test."""
import sys
from sympy import primerange, isprime, mod_inverse
from sympy.ntheory.residue_ntheory import sqrt_mod
from sympy.ntheory.modular import crt
from math import isqrt
LOG=open('targeted_lane2.log','a')
def log(s): LOG.write(s+"\n"); LOG.flush(); print(s,flush=True)
# (A) three-corner window
def sqfilter(n):
    for m in (63,64,65,11,13,17,19):
        if pow(n%m, (m//2)+1 if False else 1, m) not in {x*x%m for x in range(m)}: return False
    return True
cnt=0; pairs=0
prs=list(primerange(3,20000))
import bisect
for i,q in enumerate(prs):
    lo,hi=q+1,int(q*1.41421356)+1
    j0=bisect.bisect_right(prs,q); j1=bisect.bisect_left(prs,hi)
    q4=q**4
    for r in prs[j0:j1]:
        pairs+=1
        H=(q4-1)*(r**4-1)*(q4+r**4)
        if not sqfilter(H): continue
        s=isqrt(H)
        if s*s==H: log(f"[3corner] SQUARE HIT q={q} r={r}")
    if i%500==0: log(f"[3corner] progress q={q} pairs={pairs}")
log(f"[3corner] DONE q<20000: pairs={pairs}")
# (B) realizable-pair deepening: q^2|(pr)^2-1, r^2|(pq)^2+1, third p^2|r^2-q^2, p up to 1e10
hits=0
for q_ in primerange(3,80):
    q2=q_*q_
    for r_ in primerange(5,5000):
        if r_==q_ or r_%4!=1: continue
        r2=r_*r_
        try: J=sqrt_mod(r2-1,r2)
        except Exception: continue
        if J is None: continue
        for s1 in (1,-1):
            a1=s1*mod_inverse(r_,q2)%q2
            for s2 in (1,-1):
                a2=s2*J*mod_inverse(q_,r2)%r2
                res=crt([q2,r2],[a1,a2])
                if res is None: continue
                p0,mod=res
                p_=p0 if p0%2 else p0+mod
                k=0
                while p_<10**10 and k<5:
                    if p_>2 and p_ not in (q_,r_) and isprime(p_):
                        k+=1
                        if (r2-q2)%(p_*p_)==0: log(f"[pair] TRIPLE HIT p={p_} q={q_} r={r_}"); hits+=1
                    p_+=mod
log(f"[pair] DONE: triple hits {hits}")
