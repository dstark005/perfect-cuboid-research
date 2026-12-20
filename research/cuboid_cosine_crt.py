"""A control for any fixed set of local character tests.
These labels are not asserted to pass all tests at variable primes.
"""
from math import gcd,prod
from sympy import primerange,nextprime
from cuboid_cosine_sieve import chi


def same(x,d,p):
    assert x*d
    x*=d
    while x%(p*p)==0:x//=p*p
    return x%8==1 if p==2 else chi(x,p)==1


def example(limit):
    primes=list(primerange(2,limit+1))
    q=int(nextprime(max(23,limit)))
    L=2*7*23*prod(primes)**12
    n=15+L*((8+q-15)*pow(L,-1,q*q)%(q*q))
    assert n>15
    A=n*n-64
    B=n*n+64
    M=A*A+B*B
    r=M*L
    K=B*r+1
    s=K*K+322*r*r
    t=K*K
    S=A*s-B*t
    T=B*s+A*t
    w=(s*s+t*t)//2
    assert A*A+(16*n)**2==B*B and gcd(A,B)==1
    assert A%161==0 and gcd(B,161)==1 and A%q==0 and A%(q*q)!=0 and B%q
    assert gcd(s,t)==1 and gcd(S,T)==2 and s>t and -T<S<0
    assert (S//2)**2+(T//2)**2==w*(M//2)
    for p in primes:
        assert same(A*B,161,p) and same((B+A)*B,2,p) and same((B-A)*B,2,p)
        for x,d in zip((s,t,s+t,s-t,S//2,T//2,(S+T)//2,(S-T)//2),
                       (1,1,2,322,-1,1,161,-1)):
            assert same(x,d,p)
    print("largest fixed prime",primes[-1],"places",len(primes),"new mismatch prime",q,
          "bits of B",B.bit_length(),"bits of scale",w.bit_length())


if __name__=='__main__':
    example(101)
    example(997)
