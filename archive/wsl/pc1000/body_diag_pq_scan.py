#!/usr/bin/env python3
"""Exhaustive scan: can the body diagonal of a primitive perfect cuboid be d = p^alpha q^beta (p<q primes == 1 mod 4)?
Every representation d^2 = X^2 + Y^2 comes from a Gaussian integer G = pi^s conj(pi)^(2alpha-s) rho^r conj(rho)^(2beta-r)
(p = N(pi), q = N(rho)), 0<=s<=2alpha, 0<=r<=2beta, up to units/conjugation.  A perfect cuboid with body diagonal d needs
three representations (a,z), (b,y), (c,x) (edge, opposite face diagonal) with a^2+b^2=x^2, a^2+c^2=y^2, b^2+c^2=z^2.
This enumerates all representations, then all ordered triples of (edge, diagonal) assignments, and tests the three
face relations exactly.  usage: body_diag_pq_scan.py QMAX AMAX
"""
import sys, itertools, math
QMAX=int(sys.argv[1]) if len(sys.argv)>1 else 200
AMAX=int(sys.argv[2]) if len(sys.argv)>2 else 3
def primes1mod4(N):
    s=bytearray([1])*(N+1); s[0]=s[1]=0
    for i in range(2,int(N**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(5,N+1) if s[i] and i%4==1]
def gauss_prime(p):
    for a in range(1,int(math.isqrt(p))+1):
        b2=p-a*a; b=math.isqrt(b2)
        if b*b==b2 and b>0: return (a,b)
def gmul(u,v): return (u[0]*v[0]-u[1]*v[1], u[0]*v[1]+u[1]*v[0])
def gpow(u,e):
    r=(1,0)
    for _ in range(e): r=gmul(r,u)
    return r
def reps(p,al,q,be):
    pi=gauss_prime(p); rho=gauss_prime(q); pic=(pi[0],-pi[1]); rhoc=(rho[0],-rho[1])
    out=set()
    for s in range(2*al+1):
        for r in range(2*be+1):
            G=gmul(gmul(gpow(pi,s),gpow(pic,2*al-s)),gmul(gpow(rho,r),gpow(rhoc,2*be-r)))
            X,Y=abs(G[0]),abs(G[1])
            if X and Y: out.add((min(X,Y),max(X,Y)))
    return sorted(out)
ps=primes1mod4(QMAX); tot=0; sols=[]; nd=0
for i,p in enumerate(ps):
    for q in ps[i+1:]:
        for al in range(1,AMAX+1):
            for be in range(1,AMAX+1):
                d=p**al*q**be; nd+=1
                R=reps(p,al,q,be)
                # each rep (X,Y): either X is the edge and Y the opposite diagonal, or vice versa
                cand=[]
                for (X,Y) in R:
                    cand.append((X,Y)); cand.append((Y,X))
                # choose three (edge, diag) pairs with distinct edges
                for (a,z),(b,y),(c,x) in itertools.permutations(cand,3):
                    if len({a,b,c})<3: continue
                    tot+=1
                    if a*a+b*b==x*x and a*a+c*c==y*y and b*b+c*c==z*z:
                        sols.append((p,al,q,be,d,a,b,c))
print(f"scanned p<q<={QMAX} (==1 mod 4), alpha,beta<={AMAX}: {nd} diagonals, {tot} triples tested, {len(sols)} solutions")
for s in sols[:20]: print("  SOLUTION",s)
