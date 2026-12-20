"""Independent small exhaustive controls and large input counts for direct_pair."""
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path
import re

import sympy as sp


def signed_table(p, pairs):
    # Parametrize signed unit circles, retaining e^2 together with e*f.
    # The omitted point (-1,0) has the same data as (1,0).
    by_edge = {}
    for t in range(p):
        d = pow(1+t*t,-1,p)
        e,f = (1-t*t)*d%p,2*t*d%p
        by_edge.setdefault(e*e%p,set()).add(e*f%p)
    single=set()
    allowed=bytearray(p*p) if pairs else None
    for i,si in by_edge.items():
        for j,sj in by_edge.items():
            sk=by_edge.get((1-i-j)%p)
            if not sk:
                continue
            for a in si:
                for b in sj:
                    for c in sk:
                        first=(a+b+c)%p
                        single.add(first)
                        if pairs:
                            second=(b+c-a)%p
                            allowed[p*first+second]|=1
                            allowed[p*first+(-second)%p]|=2
    return single,allowed


def raw(n):
    count=0
    for m in range(1,n+1,4):
        factors=sp.factorint(m)
        if any(p%4!=1 for p in factors):
            continue
        limit=isqrt(2*m**4)
        count+=sum(int(sp.mobius(d))*(limit//d) for d in sp.divisors(m))
    return count


def small(n,primes,single,pairs,bits):
    labels=[]
    exact=[]
    count=0
    for m in range(1,n+1,4):
        if any(p%4!=1 for p in sp.factorint(m)):
            continue
        inv=[pow(m*m,-1,p) for p in primes]
        # Deliberately skip the CRT wheel.
        for u in range(24,isqrt(2*m**4)+1,24):
            if gcd(m,u)!=1:
                continue
            if any(u*x%p not in s for x,p,s in zip(inv,primes,single)):
                continue
            count+=1
            factors=sp.factorint(2*m**4-u*u)
            if any(factors.get(p,0)%2 for p in primes):
                continue
            labels.append([u*x%p for x,p in zip(inv,primes)])
            exact.append((m,u))
    stages=[0,0,0]
    for a,b in combinations(labels,2):
        for j,k in enumerate(bits):
            if not pairs[k][primes[k]*a[k]+b[k]]:
                break
            if j==3:
                stages[0]+=1
            if j==7:
                stages[1]+=1
        else:
            stages[2]+=1
    assert (count,len(labels),stages)==(1003,770,[46,0,0])
    print("Independent check m <=",n,"single, slack, after four, eight, all",count,len(labels),stages)
    # Compute 1 +/- (t_i +/- t_j) directly. No Gaussian enumeration.
    exact_hits=0
    for (m,u),(r,v) in combinations(exact,2):
        n2=(m*r)**2
        for e in (-1,1):
            A=abs(u*r*r+e*v*m*m)
            if 0<A<n2 and isqrt(n2-A)**2==n2-A and isqrt(n2+A)**2==n2+A:
                exact_hits+=1
    assert exact_hits==15
    print("Exhaustive signed hits from integer square roots",exact_hits)


if __name__=="__main__":
    text=Path(__file__).with_name("cuboid_direct_pair.cpp").read_text()
    primes=list(map(int,re.search(r"primes\[\]=\{([^}]+)",text)[1].split(",")))
    bits=list(map(int,re.search(r"blocks\[\]=\{([^}]+)",text)[1].split(",")))
    assert len(set(primes))==len(primes)==86 and all(p%4==3 and sp.isprime(p) for p in primes)
    assert len(set(bits))==len(bits)==8
    single,pairs=zip(*(signed_table(p,i in bits) for i,p in enumerate(primes)))
    for p,s in zip(primes,single):
        if p%24==7:
            assert all(t*t%p!=2 for t in s)
    print("Unit circle tables verified for",len(primes),"primes. First eight",[primes[i] for i in bits])
    small(625,primes,single,pairs,bits)
    for n,expected in [(625,13057154),(12500,88646286853),(20000,355180639939)]:
        c=raw(n)
        assert c==expected
        print("m <=",n,"initial fractions",c,"initial pairs",c*(c-1)//2)
    c=raw(60000)
    print("m <= 60000 initial fractions",c,"initial pairs",c*(c-1)//2)
