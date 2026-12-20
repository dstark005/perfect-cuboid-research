"""Controls for the gcds on each side of the four forms.
These archived rows each lack the third face."""
from math import gcd, isqrt, prod
from fractions import Fraction as Q
from collections import Counter
from pathlib import Path
from itertools import permutations,product
from functools import lru_cache
from cypari2 import Pari

gp=Pari()


@lru_cache(None)
def sf(x):
    return int(gp(x).core())


def odd(x):
    return x//(x&-x)


def forms(r,w):
    return r,w,r+w,r-w


def roots(v):
    return tuple(isqrt(x//sf(x)) for x in v)


def slots(F,G,D,X,z):
    # F, G are the two pairs for the same side of the two rotations.
    a,b=map(lambda v:odd(sf(v)),F)
    c,d=map(lambda v:odd(sf(v)),G)
    U=sf(odd(gcd(D,z)))
    B=sf(odd(gcd(X,z)))
    assert a*b==c*d==U*B
    U1,U2=gcd(a,U),gcd(b,U)
    B1,B2=gcd(a,B),gcd(b,B)
    assert (a,b,c,d)==(U1*B1,U2*B2,U2*B1,U1*B2)
    assert odd(prod(roots(F+G)))*U*B==odd(z)


def controls():
    counts=Counter()
    for line in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        assert x*x+y*y+z*z==D*D and isqrt(y*y+z*z)**2!=y*y+z*z
        for y,z in permutations((y,z)):
            g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
            assert (g*g,k*k)==(x*x+z*z,x*x+y*y)
            s,t=Q(D+k,x+g).as_integer_ratio()
            p,q=Q(D-k,x+g).as_integer_ratio()
            l=(D+k)//(s*q)
            assert l in (1,2)
            assert (D+k,D-k,g+x,g-x)==(l*s*q,l*t*p,l*t*q,l*s*p)
            assert tuple(l*e*f for e,f in [(s+t,q+p),(s-t,q-p),(s+t,q-p),(s-t,q+p)])==(
                2*(D+g),2*(D-g),2*(k+x),2*(k-x))
            L1,L2=forms(s,t),forms(q,p)
            slots(L1[:2],L2[:2],D,x,z)
            slots(L1[2:],L2[2:],D,x,y)
            J,Jp=prod(roots(L1)),prod(roots(L2))
            assert gcd(J,Jp)%odd(gcd(y,z))==0
            counts["rotations"]+=1
            a,b,c=sorted(i&-i for i in (x,y,z))
            if a!=1 or b<4 or c<4*b: continue
            ux,uy,uz=(gcd(D,i) for i in [x,y,z])
            A=ux*gcd(y,z)
            B=uy*gcd(x,z)
            C=uz*gcd(x,y)
            P=A*B*C
            assert (x*y*z*D)%(2*P**2)==0
            E=x*y*z*D//(2*P**2)
            N=sf(E)
            K=isqrt(E//N)
            eps=2 if x&-x==c else 1
            L,M=Q(g*k+y*z,x*D).as_integer_ratio()
            assert g*k+y*z==eps*B*C*L**2
            assert g*k-y*z==eps*B*C*M**2
            assert sf(prod(L1))==sf(prod(L2))==sf(eps*B*C)
            H=forms(L,M)
            kappa=gcd(sf(H[2]),sf(H[3]))
            assert eps*kappa in (1,2)
            assert eps*kappa*prod(roots(H))==2*K*A
            assert prod(roots(H))%A==0
            counts["e,k",eps,kappa]+=1
    assert counts["rotations"]==196
    print("ordered two-face rows and admissible (epsilon,kappa)",dict(counts))


def valuations():
    count=0
    for s,t,q,p in product(range(20),repeat=4):
        if min(s,t) or min(q,p): continue
        a,b=min(s+q,t+p),min(t+q,s+p)
        assert a+b==min(s+t,q+p)
        if (s+t+q+p)%2: continue
        u1,u2=gcd(2**s,2**a).bit_length()-1,gcd(2**t,2**a).bit_length()-1
        g1,g2=min(s,b),min(t,b)
        assert [(i-j)%2 for i,j in zip([s,t,q,p],[u1+g1,u2+g2,u2+g1,u1+g2])]==[0]*4
        count+=1
    print("even-total primitive valuation patterns",count)
    for a in range(2,40):
        for b in range(a+2,42):
            for e in [1,2]:
                LM=0 if e==1 else b-a-1
                shifts=[1,b+a] if e==1 else [0,0]
                k=2 if min(shifts)==1 and sum(shifts)%2==0 else 1
                if e==1: assert k==(2 if (a+b)%2 else 1)
                assert (2**LM)%2==0 or e==1
    print("both parities of the unit-row 2-adic shifts checked")


def maps():
    # The maps from s:t to q:p interchanging the two pairs of zero sets.
    mod=101
    ref=[(0,1),(1,0),(-1,1),(1,1)]
    maps=set()
    for e,f in product([-1,1],repeat=2):
        target=[]
        for r,w in ref:
            v=forms(r+e*w,f*(r-e*w))
            target.append(next(i for i,z in enumerate(v) if z%mod==0))
        maps.add(tuple(target))
    assert maps=={v for v in permutations(range(4)) if min(v[:2])>=2}
    print("matched permutations",sorted(maps))


def exponents():
    b,s,v=5649,5001,145
    A=2*s-b
    t=b-A
    lo=t+v
    hi=A-2*lo
    small=b-4*t-3*v
    assert (A,t,lo,hi,small)==(4353,1296,1441,1471,30)
    assert Q(113,200)*(20000-2*s)<b
    assert 3*s-Q(5*b,3)<b
    assert 5*(10000-s-2*hi)-3*small>10000
    assert s-3*lo+small<10000-s-2*hi
    assert 4*2*lo>2*s
    assert 2*s-19-Q(3,4)*(b+v)<b
    low=3*(10000-s)+4980-8*Q(A,3)
    assert low==8369 and low+4*b>2*(20000-b)
    lower=4980-2*hi
    upper=s-2*lo
    assert (lower,upper)==(2038,2119)
    assert 3*(2*lower-small)>10000
    z=2*lower-(2*hi+small)
    assert z==1104
    assert 4*lower+z+4*lo-(20000-b)==669
    assert 20000-3*b-z==1949
    assert (1949+upper-lower)<2*lo
    assert (2-2*Q(113,213))*Q(113,200)==Q(113,213)
    print("tail target",Q(b,10000),"large primes",Q(lo,10000),Q(hi,10000))


if __name__=='__main__':
    if not __debug__: raise RuntimeError("enable assertions")
    controls()
    valuations()
    maps()
    exponents()
    print('all opposite checks passed')
