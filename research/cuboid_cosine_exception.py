"""Independent direct residue certificates on the sparse exceptional rows.
All eight forms are tested with raw A and B. No elliptic reductions are used.
"""
from itertools import product
from math import gcd,isqrt
from pathlib import Path
from sys import argv
from sympy import primerange
from cuboid_cosine_sieve import factors,chi,sf


def split(m):
    result=[(1,1,1,1)]
    for q,r in factors(m):
        assert r==1
        result=[tuple(d*q if j==i else d for j,d in enumerate(v)) for v in result for i in range(4)]
    if m%2:result+=[(a,b,2*c,2*d) for a,b,c,d in result]
    return result


def scales(n):
    r=[1]
    for q,_ in factors(n):r+=[q*t for t in r]
    return r


def perms(A,B,m):
    # Odd factors move as a rotation or identity. All possible two-parts
    # of the second vector are included, even when the parity cannot work.
    for l in split(m):
        j=[a//gcd(2,a) for a in l]
        w=[gcd(j[i],B)*gcd(j[i^1],A) for i in range(4)]
        for c in split(gcd(2,m)):
            yield l,tuple(k*v*t for k,v,t in zip(w,c,(-1,1,1,-1)))


def codes(A,B,p):
    squares={j*j%p for j in range(p)}
    allowed=set()
    simple=A*B%p==0 and A*B%(p*p)!=0
    for z in range(p+1):
        s,t=(z,1) if z<p else (1,0)
        S,T=A*s-B*t,B*s+A*t
        fields=(s,t,s+t,s-t,S,T,S+T,S-T)
        # If p exactly divides A or B and is absent from m, then a
        # vanishing form and its rotated partner would both be 0 mod p^2.
        # Their difference forces p^2 into that simple coefficient.
        if simple and any(x%p==0 for x in fields):continue
        options=[0]
        for i,x in enumerate(fields):
            if x%p==0:options+=[a+(1<<i) for a in options]
            elif x%p not in squares:options=[a+(1<<i) for a in options]
        for a in options:
            allowed.add(a)
            allowed.add(255-a)
    return allowed


def verify(A,B,m,limit):
    assert 0<A<B and gcd(A,B)==1 and sf(m)==m and A*B%m==0
    assert isqrt(B*B-A*A)**2==B*B-A*A and sf(A*B)!=m
    M=A*A+B*B
    for p,_ in factors(M):
        if p!=2 and chi(m,p)==-1:
            return 'pole',p
    for p,_ in factors(B*B-A*A):
        if p%4==1 and chi(m,p)==-1:
            return 'face',p
    # Store remaining choices as a set of eight actual signed classes plus
    # a positive factor e. A sparse list of allowed e is shared per pair.
    E=scales(M)
    live=None
    for p in primerange(3,limit+1):
        if m*M%p==0:continue
        allowed=codes(A,B,p)
        if len(allowed)==256:continue
        signs={}
        def bit(x):
            if x not in signs:signs[x]=int(chi(x,p)==-1)
            return signs[x]
        items=((l+w,E) for l,w in perms(A,B,m)) if live is None else iter(live)
        out=[]
        for v,es in items:
            mask=sum(bit(n)<<i for i,n in enumerate(v))
            if mask not in allowed and (mask^240) not in allowed:continue
            here=[e for e in es if (mask^(240*bit(e))) in allowed]
            if here:out.append((v,here))
        live=out
        if not live:return 'eight',p
    print("possible patterns",live[:3])
    return 'open',len(live)


if __name__=='__main__':
    rows=[tuple(map(int,l.split())) for l in Path(argv[1]).read_text().splitlines()]
    assert len(set(rows))==len(rows)
    for row in sorted(rows):
        print(*row,*verify(*row, int(argv[2])),flush=True)
