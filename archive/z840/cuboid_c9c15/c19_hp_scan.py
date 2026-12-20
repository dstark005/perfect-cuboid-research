#!/usr/bin/env python3
"""Class-[19] H_P-square scan (C237): for prime q in [qlo,qhi), every prime r in (q^2, sqrt2 q^2),
check H_P=(X-Q^2)(X^2-1)(Q^2 X+1) for squareness (X=r^2, Q=q^2). A square H_P is the gate for any
recovered [19] point. Expect zero. Prefilter: 2-adic square test + Legendre mod small primes."""
import sys
from math import isqrt

def primes_upto(n):
    sv=bytearray([1])*(n+1)
    sv[0:2]=b'\x00\x00'
    for i in range(2,isqrt(n)+1):
        if sv[i]: sv[i*i::i]=bytearray(len(sv[i*i::i]))
    return [i for i in range(2,n+1) if sv[i]]

def rprimes(lo,hi,base):
    n=hi-lo
    a=bytearray([1])*n
    for p in base:
        if p*p>hi: break
        st=(-lo)%p
        if lo+st==p: st+=p
        a[st::p]=bytearray(len(a[st::p]))
    st=(lo%2==0)
    for i in range(1-lo%2,n,2):
        if a[i]: yield lo+i

def q2sq(n):
    a=(n & -n).bit_length()-1
    return a%2==0 and ((n>>a)&7)==1

SM=(7,11,13,17,19,23,29,31,37,41)
def scan(qlo,qhi):
    base=primes_upto(isqrt(2)*qhi*qhi//isqrt(2)//1 and isqrt(2*qhi*qhi*qhi*qhi)+2 and 200000)
    # base primes up to sqrt(sqrt2*qhi^2) needed: qhi<=10^4 -> sqrt(1.42e8)~12e3; 200000 is plenty
    qs=[x for x in primes_upto(qhi) if x>=qlo and x>2]
    tested=0; squares=0
    for q in qs:
        Q=q*q; Q2=Q*Q
        hi=isqrt(2*Q2)
        for r in rprimes(Q+1,hi+1,base):
            X=r*r
            tested+=1
            HP=(X-Q2)*(X*X-1)*(Q2*X+1)
            if not q2sq(HP): continue
            ok=True
            for l in SM:
                h=HP%l
                if h and pow(h,(l-1)//2,l)!=1: ok=False; break
            if not ok: continue
            if isqrt(HP)**2==HP:
                squares+=1
                print("HP-SQUARE", q, r, flush=True)
    print(f"C19RANGE {qlo} {qhi}: {tested} pairs, {squares} squares", flush=True)

if __name__=="__main__":
    scan(int(sys.argv[1]),int(sys.argv[2]))
