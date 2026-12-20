#!/usr/bin/env python3
"""Class-[21] per-fiber decision scan (C244): for every window pair (p,q) — p,q odd primes,
p<q, q^4<2p^4, 8|q^2-p^2 — the class equation has a unique positive root Z; an integer point
exists iff disc/4 = (q^4-p^4)(p^4+1)(q^4-1) is a perfect square and Z=(sqrt-P)/(C-1) is a
positive integer; then Z must be an odd prime square r^2, r not in {p,q}. Exact and complete
per fiber (verified algebra, C244). Report any survivor; expect none."""
import sys
from math import isqrt

def primes_upto(n):
    sv=bytearray([1])*(n+1); sv[0:2]=b'\x00\x00'
    for i in range(2,isqrt(n)+1):
        if sv[i]: sv[i*i::i]=bytearray(len(sv[i*i::i]))
    return [i for i in range(3,n+1) if sv[i]]

_MR=(2,3,5,7,11,13,17,19,23,29,31,37)
def is_prime(n):
    if n<41: return n in (2,3,5,7,11,13,17,19,23,29,31,37)
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    for a in _MR:
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True

# quadratic-residue prefilter moduli (odd primes; disc must be a QR mod each if square)
QRM=[2731, 4021, 4801, 5501]  # arbitrary odd primes for cheap rejection
def scan(plo, phi, qmax_factor=1.1892071150027210667):
    # need q up to 2^{1/4} * phi
    qmax=int(phi*qmax_factor)+3
    ps=primes_upto(qmax)
    import bisect
    lo_i=bisect.bisect_left(ps,plo)
    npairs=0; nsq=0; surv=[]
    for i in range(lo_i,len(ps)):
        p=ps[i]
        if p>=phi: break
        p4=p**4; lim2=2*p4
        P=None
        for j in range(i+1,len(ps)):
            q=ps[j]
            q2=q*q
            if q2*q2>=lim2: break
            if (q2-p*p)%8: continue
            npairs+=1
            C=q2*q2-p4
            disc=C*(p4+1)*(q2*q2-1)
            # prefilter
            rej=False
            for m in QRM:
                dm=disc%m
                if dm and pow(dm,(m-1)//2,m)==m-1: rej=True; break
            if rej: continue
            s=isqrt(disc)
            if s*s!=disc: continue
            nsq+=1
            Pv=p*p*q2
            num=s-Pv
            if num<=0 or num%(C-1): continue
            Z=num//(C-1)
            r=isqrt(Z)
            if r*r!=Z or r%2==0 or not is_prime(r) or r in (p,q): continue
            # exact final check
            if (Pv-Z)**2==C*(Z*Z-1):
                print("SURVIVOR",(p,q,r),flush=True)
                surv.append((p,q,r))
    print(f"C21RANGE {plo} {phi}: {npairs} fibers, {nsq} square-disc, {len(surv)} survivors",flush=True)

if __name__=="__main__":
    scan(int(sys.argv[1]),int(sys.argv[2]))
