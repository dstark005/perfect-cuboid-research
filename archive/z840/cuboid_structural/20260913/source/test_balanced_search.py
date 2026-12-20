#!/usr/bin/env python3
"""Independent exact intermediate-set controls; no production imports or scans."""
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from balanced_search import search, quadratic_roots, verify_edges, prime64, Incomplete


def divisors(n):
    low = [d for d in range(1,isqrt(n)+1) if n%d == 0]
    return sorted(set(low+[n//d for d in low]))


def primes(n):
    return [p for p in range(3,n+1,2) if all(p%d for d in range(2,isqrt(p)+1))]


def independent_roots(a,b,c):
    assert a != 0
    D = b*b-4*a*c
    if D < 0:
        return []
    d = isqrt(D)
    if d*d != D:
        return []
    out=[]
    for sign in (-1,1):
        t=Fraction(-b+sign*d,2*a)
        if t <= 0:
            continue
        n,q = isqrt(t.numerator),isqrt(t.denominator)
        if n*n == t.numerator and q*q == t.denominator:
            out.append(Fraction(n,q))
    return sorted(set(out))


def independently_check(result):
    domain = result['domain']; m=domain['m']; M=m*m
    lo,hi=domain['p_min'],domain['p_max_after_proved_bound']
    ds=divisors(M)
    assert len(ds)==result['divisors']
    # Primitive support checked by exact gcds, not the optimized bit masks.
    content={d:gcd(d,M//d) for d in ds}
    templates=set(); roots=set(); bseeds=set(); dseeds=set(); actual=set()
    amin,amax=result['alpha_bounds']
    for i,j in combinations(range(len(ds)),2):
        if gcd(content[ds[i]],content[ds[j]])!=1:
            continue
        for k in range(len(ds)):
            if k in (i,j) or gcd(content[ds[k]],content[ds[i]]*content[ds[j]])!=1:
                continue
            a=ds[i]**2+ds[j]**2-ds[k]**2
            c=(M//ds[i])**2+(M//ds[j])**2-(M//ds[k])**2
            if amin<=a<=amax:
                templates.add((i,j,k,a,-2*M,c))
            # Solve ALL old endpoint quadratics, not just interval-generated ones.
            for p in independent_roots(a,-2*M,c):
                if lo<=p<=hi:
                    roots.add((i,j,k,str(p)))
    assert templates==set(map(tuple,result['audit']['A_templates']))
    assert roots==set(map(tuple,result['audit']['A_rational_roots']))
    ps=[p for p in primes(hi) if p>=lo and m%p]
    # Independent actual constant-pair enumeration. No small-complement generator.
    for Aj,Ai in combinations(ds,2):
        h=gcd(Ai,Aj);r,s=Ai//h,Aj//h
        if gcd(content[Ai],content[Aj])!=1:
            continue
        for p in ps:
            if (Ai*Ai-Aj*Aj)%(p*p)==0:
                bseeds.add((r,s,p));actual.add(('B',p,Ai,Aj))
            if Aj>p and (Ai*Ai+Aj*Aj)%(p*p)==0:
                actual.add(('D',p,Ai,Aj))
    # D ratio seeds can have no admissible restored common content. Keep that
    # weaker set distinct from actual endpoint-pair seeds.
    for s,r in combinations(ds,2):
        if gcd(r,s)!=1 or M%(r*s):
            continue
        for p in ps:
            if p<r and r*p<M and (r*r+s*s)%(p*p)==0:
                dseeds.add((r,s,p))
    assert bseeds==set(map(tuple,result['audit']['B_ratio_prime_seeds']))
    assert dseeds==set(map(tuple,result['audit']['D_ratio_prime_seeds']))
    assert actual==set(map(tuple,result['audit']['mixed_content_seeds']))
    # All mixed quadratics, independently solved, must yield no missed genuine
    # prime parameter; diagnostic composite/rational roots are not this domain.
    prime_joins=[]
    for Aj,Ai in combinations(ds,2):
        if gcd(content[Ai],content[Aj])!=1:
            continue
        for t in ds:
            if t>=m or gcd(content[t],content[Ai]*content[Aj])!=1:
                continue
            ai,aj=M//Ai,M//Aj
            mid=(M//t-t)**2
            polys=[('D',ai*ai+aj*aj,-4*M-mid,Ai*Ai+Aj*Aj),
                   ('B',ai*ai-aj*aj,mid,Ai*Ai-Aj*Aj),
                   ('B',aj*aj-ai*ai,mid,Aj*Aj-Ai*Ai)]
            for kind,a,b,c in polys:
                for p in independent_roots(a,b,c):
                    if p.denominator==1 and p.numerator in ps:
                        assert (kind,p.numerator,Ai,Aj) in actual
                        prime_joins.append((kind,Ai,Aj,t,int(p)))
    assert not prime_joins or result['hits']
    return {'m':m,'lo':lo,'hi':hi,'A_templates':len(templates),
            'A_full_reference_rational_roots':len(roots),'B_ratio_seeds':len(bseeds),
            'D_ratio_seeds':len(dseeds),'actual_mixed_pair_seeds':len(actual),
            'seed_sha256':hashlib.sha256(repr(sorted(actual)).encode()).hexdigest()}


def partner_controls():
    checked=0
    for m in (3,9,15,21,35,45,105):
        M=m*m
        for p in (3,5,7,11,13):
            if m%p==0:
                continue
            x=m*p
            direct={(x*x//t-t)//2 for t in divisors(x*x) if t<x}
            modeled={abs((M//b)*p*p-b)//2 for b in divisors(M)}
            modeled|={p*(M//b-b)//2 for b in divisors(M) if b<m}
            assert direct==modeled and 0 not in modeled
            for y in direct:
                assert isqrt(x*x+y*y)**2==x*x+y*y
            checked+=1
    return checked


def main():
    assert quadratic_roots(0,2,-4)==(Fraction(2),)
    assert quadratic_roots(0,0,1)==()
    assert quadratic_roots(1,-2,1)==(Fraction(1),)
    assert quadratic_roots(1,0,1)==()
    try:
        quadratic_roots(0,0,0)
    except Incomplete:
        pass
    else:
        raise AssertionError('identity silently skipped')
    for n in range(20000):
        reference=n>=2 and all(n%d for d in range(2,isqrt(n)+1))
        assert prime64(n)==reference
    assert verify_edges(44,117,240) is None  # Euler brick, not a perfect cuboid.
    checks=[]
    for fs in ([(3,1)],[(3,1),(5,1)],[(3,1),(7,1)],[(3,1),(5,1),(7,1)],
               [(3,1),(7,1),(11,1)],[(3,2),(5,1),(7,1)]):
        for ratio in (2,4,8):
            checks.append(independently_check(search(fs,ratio=ratio,audit=True)))
    # Boundary and inverse-chart controls: inclusive singleton prime/composite
    # intervals, a lower bound below3, and arbitrary non-ratio endpoints.
    for lo,hi in ((3,3),(5,5),(6,7),(7,11),(13,29),(1,100)):
        checks.append(independently_check(search([(3,1),(7,1)],lo=lo,hi=hi,audit=True)))
    # These nonempty fixtures prevent an all-reject implementation passing.
    assert sum(c['A_full_reference_rational_roots'] for c in checks)>0
    assert sum(c['B_ratio_seeds'] for c in checks)>0
    assert sum(c['D_ratio_seeds'] for c in checks)>0
    assert sum(c['actual_mixed_pair_seeds'] for c in checks)>0
    try:
        search([(3,1),(5,1),(7,1)],max_work=1)
    except Incomplete:
        pass
    else:
        raise AssertionError('work limit did not mark incomplete')
    result={'status':'PASS','partner_set_checks':partner_controls(),
            'prime_trial_controls':20000,'exact_intermediate_set_checks':checks}
    if len(sys.argv)==3 and sys.argv[1]=='--out':
        Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
        print('PASS',sys.argv[2])
    else:
        print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
