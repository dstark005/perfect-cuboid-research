"""Projection lower-bound controls, all arithmetic integral or rational."""
from fractions import Fraction as Q
from math import gcd, isqrt, prod


def square(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator


def check(c):
    a,b = 3-6*c*c-c**4, 1+6*c*c-3*c**4
    f,g = 1-6*c*c+c**4, 4*c*(1+c*c)
    assert 0<c<Q(1,10) and 1<=b<a<=3
    x = c*a/b
    v = x*x/c
    assert c<v<1 and square(v*(1-v*v)/(c*(1-c*c)))
    e1,e2 = ((1-c*c)*(j/b)**2 for j in (f,g))
    assert e1>0 and e2>0 and e1+e2+x*x==1
    assert e1*e2==((v-c)/2)**2 and x*x+e1*e2==((v+c)/2)**2
    assert square(1-e1) and square(1-e2)
    assert (1-x*x)*b*b/(1-c*c) == (1+c*c)**4+(8*c*c)**2
    assert x.denominator <= 10*c.denominator**5
    assert v.denominator <= 100*c.denominator**9
    return x,v,e1,e2,a*b


def raw():
    counts = {}
    eligible = 0
    for r in range(11,321):
        for w in range(1,(r-1)//10+1):
            if gcd(r,w)!=1:
                continue
            c = Q(w,r)
            x,v,e1,e2,_ = check(c)
            counts[x] = counts.get(x,0)+1
            eligible += 1
    assert max(counts.values())<=5
    print(f'raw slopes={eligible} distinct ratios={len(counts)} largest fibre={max(counts.values())}')


def local(primes):
    M = 68*prod(primes)
    rows = set()
    for k in range(110,131):
        s = k*M+1
        for j in range(1,6):
            t = j*M
            if gcd(s,t)!=1:
                continue
            c = Q(2*s*t,s*s+t*t)
            x,v,e1,e2,ab = check(c)
            assert square(e1) and square(e2) and not square(1-x*x)
            r = c.denominator
            D = r**5*(1+6*c*c-3*c**4)
            assert D.denominator==1 and D<=10*r**5
            assert (D*x).denominator==1
            for e in (e1,e2,1-e1,1-e2):
                assert (D*D*e).denominator==1 and square(e)
            assert ab.numerator*pow(ab.denominator,-1,17)%17==3
            for p in set(primes+[17,2]):
                assert x.denominator%p and x.numerator%p==0
                q = 8 if p==2 else p
                z = 1-x*x
                assert z.numerator*pow(z.denominator,-1,q)%q == 1
            rows.add(x)
    print(f'primes={primes} modulus={M} distinct two-face controls={len(rows)}')
    assert rows


if __name__=='__main__':
    assert __debug__
    raw()
    for p in [[],[2,3,5,7,11,13,17],[19,23,29,31,37,41,43,47,53]]:
        local(p)
    print('all projection lower-bound controls passed')
