#!/usr/bin/env python3
"""cumulative_power.py -- joint (not just marginal) pruning power of the residue filters,
measured on HEAVY x (many divisors), which is where 85% of the GPU time is spent.

Filter for modulus M, given x:  s = (y^2+z^2) mod M must satisfy
    s in QR(M)  AND  (x^2+s) mod M in QR(M).
Both are exact necessary conditions (a square in Z is a square mod M).
Greedy-selects the modulus order that minimises cumulative survival.
"""
import sys, os, json, random
from collections import Counter

def factor(x):
    fs={}; d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1; x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs

def S_all(x, fs):
    ps=list(fs.items()); legs=[]
    def rec(i,u):
        if i==len(ps):
            v=x*x//u
            if u<v: legs.append((v-u)//2)
            return
        p,e=ps[i]; pw=1
        for f in range(2*e+1): rec(i+1,u*pw); pw*=p
    rec(0,1); return legs

def qr(M): return set((t*t)%M for t in range(M))

CAND=[27,25,49,11,13,17,19,23,29,31,37,41,43,47,53,59,61,64,128,121,169,81,71,73,79,83,89,97,101,103,107,109,113]
QR={M:qr(M) for M in CAND}
GOOD={}   # (M,x2 mod M) -> frozenset of allowed s

def good_set(M, x2m):
    k=(M,x2m)
    if k not in GOOD:
        Q=QR[M]; GOOD[k]=frozenset(s for s in range(M) if s in Q and (x2m+s)%M in Q)
    return GOOD[k]

if __name__=="__main__":
    X0=int(float(sys.argv[1])); NHEAVY=int(sys.argv[2]) if len(sys.argv)>2 else 12
    MINLEGS=int(sys.argv[3]) if len(sys.argv)>3 else 1500
    random.seed(999)
    # find heavy x: x with many divisors, by construction (product of small primes * random cofactor)
    xs=[]; tries=0
    while len(xs)<NHEAVY and tries<400000:
        tries+=1
        x=random.randrange(X0|1, X0+2*10**11, 2)
        fs=factor(x); tot=1
        for e in fs.values(): tot*=2*e+1
        if (tot-1)//2 >= MINLEGS: xs.append((x,fs,tot))
    print(f"# found {len(xs)} heavy x in {tries} tries (>= {MINLEGS} legs)", flush=True)
    # build pair-survival bitsets per modulus, over a capped random pair sample
    NPAIR=400000
    allpairs=[]
    for (x,fs,tot) in xs:
        S=S_all(x,fs); n=len(S)
        rng=random.Random(x)
        prs=[(rng.randrange(n),rng.randrange(n)) for _ in range(NPAIR//len(xs))]
        prs=[(i,j) for i,j in prs if i<j]
        res={M:[s%M for s in S] for M in CAND}
        x2={M:(x*x)%M for M in CAND}
        gs={M:good_set(M,x2[M]) for M in CAND}
        for (i,j) in prs:
            allpairs.append(tuple(1 if ((res[M][i]**2+res[M][j]**2)%M) in gs[M] else 0 for M in CAND))
        print(f"  x={x} legs={n} sampled {len(prs)} pairs", flush=True)
    T=len(allpairs)
    print(f"# total sampled pairs: {T}")
    marg=[sum(p[k] for p in allpairs)/T for k in range(len(CAND))]
    print("\nmarginal survival:")
    for k,M in enumerate(CAND): print(f"  M={M:5d}  {marg[k]:.5f}")
    # greedy cumulative
    alive=list(range(T)); order=[]; used=set()
    print("\ngreedy cumulative pipeline:")
    cum=1.0
    for step in range(len(CAND)):
        best=None
        for k,M in enumerate(CAND):
            if k in used: continue
            c=sum(1 for idx in alive if allpairs[idx][k])
            if best is None or c<best[0]: best=(c,k,M)
        c,k,M=best; used.add(k); alive=[idx for idx in alive if allpairs[idx][k]]
        cum=c/T; order.append((M,cum))
        print(f"  +M={M:5d} -> survivors {c:>9d}/{T}  cum={cum:.3e}  (1/{1/cum:.4g})" if cum>0 else
              f"  +M={M:5d} -> survivors 0 (all pairs killed)")
        if c==0: break
    json.dump(dict(cand=CAND, marginal=marg, order=order, sampled=T),
              open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"tables","cumulative_power.json"),"w"), indent=1)
