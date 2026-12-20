"""Replay the upper-bound encoding on saved tuples. No denominator search."""
from math import isqrt, gcd, prod
from pathlib import Path
from collections import Counter,defaultdict
from sympy import factorint

def sf(n):
    return prod(p for p,a in factorint(n).items() if a%2)

def odd(n):
    return n//(n&-n)

def encode(A,B,m):
    assert A*B%m==0 and m==sf(m) and gcd(A,B)==1 and 0<A<B
    f=isqrt(B*B-A*A)
    assert f*f==B*B-A*A
    leg=A if A%2 else f
    u,v=isqrt((B+leg)//2),isqrt((B-leg)//2)
    assert 0<v<u and u*u+v*v==B and u*u-v*v==leg and gcd(u,v)==1
    delta=1+A%2
    assert (2*u*v if delta==1 else u*u-v*v)==A
    h,b=odd(gcd(m,A)),gcd(m,B)
    c,g=sf(odd(A)//h),sf(B//b)
    D,E=min(h,c),min(b,g)
    assert D*D<=A and E*E<=B and gcd(D,E)==1
    flipD,flipE=c<h,g<b
    orient=delta,flipD,flipE,m%2==0
    eta=1 if flipE else delta
    assert (sf(odd(A)//D) if flipD else D)*(sf(B//E) if flipE else E)*(2 if not m%2 else 1)==m
    dirs=[]
    for p in factorint(D):
        assert pow(eta*E,(p-1)//2,p)==1
        if delta==1:
            assert u*v%p==0
            dirs.append(u%p==0)
        else:
            assert (u*u-v*v)%p==0
            dirs.append((u-v)%p==0)
    root=v*pow(u,-1,E)%E if E>1 else 0
    assert (root*root+1)%E==0
    return (orient,D,E,tuple(dirs),root),u,v

if __name__=='__main__':
    assert __debug__
    H=10**8
    groups=defaultdict(list)
    orientations=Counter()
    labels=set()
    for line in Path('cuboid_cutoff_linear_100m.txt').read_text().splitlines():
        A,B,m=map(int,line.split())
        assert B<=H
        key,u,v=encode(A,B,m)
        orientations[key[0]]+=1
        groups[key].append((u,v))
        labels.add((A,B))
    collisions=0
    for (_,D,E,_,_),pairs in groups.items():
        h=D*E
        bins=sorted((v*H//(u*h),u,v) for u,v in pairs)
        assert len(bins)<=H//h+1 and bins[-1][0]<=H//h
        for (i,a,b),(j,c,d) in zip(bins,bins[1:]):
            assert i<j and a*d-b*c>=h and (a*d-b*c)%h==0
            collisions+=1
    print('encoded triples',sum(orientations.values()),'ratios',len(labels),'orientations',len(orientations))
    print('occupied buckets',len(groups),'noninitial slopes',collisions,'largest bucket',max(map(len,groups.values())))
    print('shell constant',432*272**2,'<',2**25)
    assert 432*272**2<2**25 and sum(orientations.values())==16891
