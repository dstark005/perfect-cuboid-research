"""Simultaneously partial cancellation on both sides of the denominator.
The residue obstruction uses the exact odd gcd across the two rows.
"""
from math import gcd,prod
from fractions import Fraction as F
from sympy import primerange,isprime
from cuboid_cutoff_pairs import local


def val(n,p):
    assert n
    v=0
    while n%p==0:n//=p;v+=1
    return v


def control(H,p,q):
    assert p>H and q>H and p<q and isprime(p) and isprime(q) and p%8==q%8==1
    ps=list(primerange(2,H+1))
    r=8*prod(ps)*abs(q**5-p**7)
    J=abs(q**4-p**4*r*r)
    assert gcd(r*J,p*q)==1
    base=r*J
    k=next(base*t for t in range(1,p*q+1)
           if all(pow(1+(base*t)**2,(s-1)//2,s)==s-1 for s in (p,q)))
    W=1+k*k
    L,Q=W*p**3,W*q**3
    M,P=L-q*r**2,Q-p*r**4
    assert gcd(M,L)==gcd(P,Q)==1
    assert 0<M<L and 0<P<Q and gcd(M*L,P*Q)==W
    U,V=M*Q+P*L,L*Q-M*P
    assert U>V>0
    A,C=L*L-M*M,Q*Q-P*P
    assert (val(M*L,p),val(C,p),val(P*Q,q),val(A,q))==(3,1,3,1)
    # The three integer tests and reconstructed six squared lengths.
    tests=(A*P*Q*U*V,C*M*L*U*V,(U*U-V*V)*M*L*P*Q)
    a,b,c=F(M,L),F(P,Q),F(V,U)
    assert a*b+b*c+c*a==1 and (1-a)*(1-b)==F(r**6,W**2*p**2*q**2)
    d,e,f=((1-t*t)/(2*t) for t in (a,b,c))
    lengths=[d*e,d*f,e*f]
    assert sum(lengths)==1 and all(0<t<1 for t in lengths)
    lengths+= [1-y for y in lengths]
    for v in ps+[p,q]:
        assert all(local(x,v) for x in tests)
        assert all(local(x,v) for x in lengths)
        assert local(W,v)==(v in ps)
        assert local((1+a)*(1+b)*(1+c),v)
    print('fixed places',len(ps),'through',H,'partial primes',p,q,
          'valuation pairs (3,1), (3,1)','bits of W',W.bit_length(),'multiplier',k//base)
    print('all three integer tests and six length squares locally at',len(ps)+2,
          'places, residual character fails at both partial primes')


if __name__=='__main__':
    assert __debug__
    control(13,17,41)
    control(997,1009,1033)
