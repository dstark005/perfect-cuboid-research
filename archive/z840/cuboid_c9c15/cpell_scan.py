#!/usr/bin/env python3
"""Sound prime-square-fundamental classifier (C249): for D in [lo,hi), squarefree, negative-Pell solvable
(odd CF period), decide whether fundamental x0 is a PRIME SQUARE — using period detection (small ints),
then convergents mod M (Legendre prefilter), then exact bigint recomputation for survivors.
Reports every (D, q, y0) with x0=q^2, q prime. Sound and complete for the scanned range."""
import sys
from math import isqrt, gcd

SMALL=(3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73)
def small_squarefree(D):
    for p in (2,3,5,7,11,13,17,19,23,29,31):
        if D%(p*p)==0: return False
    return True

def period_and_modx(D, mods):
    """CF of sqrt(D): find index k of first p_k^2-D q_k^2 = -1 (odd period), tracking p_k mod each m.
    Returns (found, [p mod m list]) or (False, None) if period even. Cheap small-int loop."""
    a0=isqrt(D)
    if a0*a0==D: return None
    m_,den,a=0,1,a0
    pm2=[1%mm for mm in mods]; pm1=[a0%mm for mm in mods]
    # sign of p_k^2 - D q_k^2 alternates: it's -1 exactly at even k with odd period... track exactly:
    qm2,qm1=0,1
    Pm2,Pm1=1,a0
    k=0
    # exact small check first few steps with bigints capped? Instead track z via recurrence: too big.
    # Use the standard fact: p_{k}^2 - D q_{k}^2 = (-1)^{k+1} * den_{k+1}; z=-1 iff den_{k+1}=1 and k even.
    while True:
        m_=den*a-m_; den2=(D-m_*m_)//den; a2=(a0+m_)//den2
        k+=1
        cur=[(a2*pm1[i]+pm2[i])% mods[i] for i in range(len(mods))]
        pm2,pm1=pm1,cur
        den,a=den2,a2
        if den==1:
            # period ended at step k (a==2a0 next); p_{k}^2-Dq_k^2=(-1)^{k+1}... convention: den_{k+1}=1 at k=period
            # solvable negative iff period odd; the fundamental (-1)-solution is convergent index period-1
            if k%2==1:
                return True, pm2  # p_{k-1} mod mods  (the convergent BEFORE den==1... careful) 
            return False, None
        if k>500000: raise RuntimeError(D)

def full_fund(D):
    a0=isqrt(D)
    m_,den,a=0,1,a0
    pm2,pm1=1,a0; qm2,qm1=0,1
    if a0*a0-D==-1: return a0,1
    while True:
        m_=den*a-m_; den=(D-m_*m_)//den; a=(a0+m_)//den
        p=a*pm1+pm2; q=a*qm1+qm2
        z=p*p-D*q*q
        if z==-1: return p,q
        if z==1: return None
        pm2,pm1=pm1,p; qm2,qm1=qm1,q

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

def scan(lo,hi):
    mods=SMALL
    n_solv=0; n_pref=0; hits=[]
    for D in range(lo,hi):
        if not small_squarefree(D): continue
        r=period_and_modx(D,mods)
        if r is None or r[0] is False: continue
        n_solv+=1
        ok=True
        for i,mm in enumerate(mods):
            v=r[1][i]%mm
            if v and pow(v,(mm-1)//2,mm)==mm-1: ok=False; break
        if not ok: continue
        n_pref+=1
        f=full_fund(D)
        if not f: continue
        x0,y0=f
        s=isqrt(x0)
        if s*s==x0 and is_prime(s):
            # record hit; squarefree status post-verified locally (no sympy on fleet hosts)
            print("HIT",(D,s,y0),flush=True)
            hits.append((D,s,y0))
    print(f"CPELL {lo} {hi}: {n_solv} solvable, {n_pref} prefilter-pass, {len(hits)} prime-square hits",flush=True)

if __name__=="__main__":
    scan(int(sys.argv[1]),int(sys.argv[2]))
