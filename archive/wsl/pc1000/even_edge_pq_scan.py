#!/usr/bin/env python3
"""Exhaustive small-parameter scan for an even edge e = 2^m p^alpha q^beta (p<q odd primes) of a primitive perfect cuboid.
Partners of e: odd ones |R d - PQ/d|, even one |2^i d - 2^(T-i) PQ/d| with d | PQ = p^(2alpha) q^(2beta), R = 2^T, T = 2m-2.
Condition: a0^2 + f^2 = y^2 with a0, y odd-form (distinct), f even-form. Prints every solution.
usage: even_edge_pq_scan.py QMAX AMAX MMAX
"""
import sys, itertools
QMAX=int(sys.argv[1]) if len(sys.argv)>1 else 60
AMAX=int(sys.argv[2]) if len(sys.argv)>2 else 3
MMAX=int(sys.argv[3]) if len(sys.argv)>3 else 6
def primes(N):
    s=bytearray([1])*(N+1); s[0]=s[1]=0
    for i in range(2,int(N**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(3,N+1) if s[i]]
ps=primes(QMAX); tot=0; sols=[]
for pi,p in enumerate(ps):
    for q in ps[pi+1:]:
        for al in range(1,AMAX+1):
            for be in range(1,AMAX+1):
                PQ=p**(2*al)*q**(2*be)
                divs=[p**s*q**r for s in range(2*al+1) for r in range(2*be+1)]
                for m in range(2,MMAX+1):
                    T=2*m-2; R=1<<T
                    odd=set()
                    for d in divs:
                        v=abs(R*d-PQ//d)
                        if v: odd.add(v)
                    even=set()
                    for i in range(1,T):
                        A=1<<i; B=1<<(T-i)
                        for d in divs:
                            v=abs(A*d-B*(PQ//d))
                            if v: even.add(v)
                    oddsq={v*v:v for v in odd}
                    for a0 in odd:
                        a2=a0*a0
                        for f in even:
                            tot+=1
                            t=a2+f*f
                            if t in oddsq and oddsq[t]!=a0: sols.append((p,q,al,be,m,a0,f,oddsq[t]))
print(f"scanned p<q<={QMAX}, alpha,beta<={AMAX}, m<={MMAX}: {tot} pairs, {len(sols)} solutions")
for s in sols[:20]: print("  SOLUTION",s)
