"""Moving-prime checks on 98 two-face controls and independent local samples.
Run in the Z840 project with the Sage Python environment. Each sample has its
own prime. Local square roots at different primes are not global rational roots.
"""
from collections import Counter
from fractions import Fraction
from pathlib import Path
from math import isqrt,gcd
from itertools import product
from sage.all import Qp,prime_range
from cuboid_cosine_sieve import factors


def square_at(v,p):
    m=v.numerator*v.denominator
    assert m
    while m%(p*p)==0:m//=p*p
    return pow(m,(p-1)//2,p)==1


def controls():
    counts=Counter()
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        j,a,b,D=map(abs,map(int,line.split()[:4]))
        for i,k in ((a,b),(b,a)):
            fi,fk=isqrt(D*D-i*i),isqrt(D*D-k*k)
            assert fi*fi==D*D-i*i and fk*fk==D*D-k*k
            t=Fraction(j*D,fi*fk+i*k)
            u=gcd(i,D)
            B=D//u
            g=gcd(j,k)
            for p,_ in factors(u):
                assert p%4==1
                assert square_at(t*B*(1+i%2),p)
                counts['scale',B%p==0,(i//u)%p==0]+=1
            for p,_ in factors(g):
                if p%4==1:
                    assert square_at(t*(j//g)*(2-j//g%2),p)
                    counts['edge', (j//g)%p==0,(k//g)%p==0]+=1
    print('two-face controls, prime checks by type and excess',dict(counts))


def local():
    # Choose local lengths so the body and the two required faces are squares.
    # The primitive triangle corrections (1 or 2) are represented by a
    # nonvanishing shift instead of imposing a global parity at a local prime.
    counts=Counter()
    for p in prime_range(5,110):
        if p%4!=1:continue
        K=Qp(p,prec=100)
        for typ,(e,h) in product(('scale','edge'),((1,1),(1,2),(2,1),(2,4),(4,2))):
            for n in range(1,p):
                if typ=='scale':
                    D,i,j=K(p)**e,K(p)**h*n,K(1)
                    k2=D*D-i*i-j*j
                    if not k2.is_square():continue
                    k=k2.sqrt()
                else:
                    i,j,k=K(1),K(p)**e,K(p)**h*n
                    D2=i*i+j*j+k*k
                    if not D2.is_square():continue
                    D=D2.sqrt()
                f2=j*j+k*k
                if not f2 or not f2.is_square():continue
                fi,fk=f2.sqrt(),(i*i+j*j).sqrt()
                g=K(p)**min(e,h)
                if typ=='scale':
                    C,A,B=fi/g,i/g,D/g
                    shift=next(s for s in (B+C,B-C) if not s.valuation())
                    model=2*B*shift
                else:
                    C,J,L=fi/g,j/g,k/g
                    shift=next(s for s in (C+L,C-L) if not s.valuation())
                    model=J*shift
                for sign in (1,-1):
                    t=j*D/(sign*fi*fk+i*k)
                    assert (t*model).is_square()
                    if typ=='scale':
                        tk=k*D/(sign*fi*(i*i+k*k).sqrt()+i*j)
                        assert (tk*model).is_square()
                    counts[typ,(e>h)-(e<h),bool(model.is_square())]+=1
    # When e<h the local expressions reduce to 4*B^2 and +/-J^2.
    # Minus one is square at these primes. Only ten bins can occur.
    assert set(counts)=={(typ,z,sq) for typ in ('scale','edge')
                         for z in (-1,0,1) for sq in (False,True) if z!=-1 or sq}
    print('local signed samples by type, valuation comparison and square',dict(counts))
    print('total local samples',sum(counts.values()))


if __name__=='__main__':
    assert __debug__
    controls()
    local()
