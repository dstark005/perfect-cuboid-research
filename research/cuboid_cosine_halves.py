"""Second Kummer test, including the projective cases at good primes."""
from functools import cache
from itertools import product
from math import isqrt,gcd
from collections import Counter
from pathlib import Path
from sympy import primerange
from cuboid_cosine_sieve import factors,chi,sf


def divisors_sf(m):
    r=[1]
    for p,_ in factors(m):
        r+=[p*d for d in r]
    return r


def loc(a,p):
    b=0
    while a%p==0:
        b^=1
        a//=p
    return (b,chi(a,p))


def bad(m,a,b):
    for p,_ in factors(m):
        if p==2:continue
        if (loc(a,p),loc(b,p)) not in {(loc(x,p),loc(y,p)) for x,y in ((1,1),(-1,m),(m,2*m),(-m,2))}:
            return False
    return True


@cache
def kernel(m):
    return [(a,b) for a,b in product(divisors_sf(m),divisors_sf(2*m)) if bad(m,a,b)]


@cache
def points(p,t):
    # Keys are X/m, with p as infinity. Values are Kummer signs.
    out={p:(1,1),0:(chi(-1,p),t),1:(t,t*chi(2,p)),p-1:(t*chi(-1,p),chi(2,p))}
    for x in range(2,p-1):
        if chi(x*(x*x-1),p)==t:
            out[x]=(t*chi(x,p),t*chi(x+1,p))
    return out


@cache
def allowed(p,t,r,z):
    pts=points(p,t)
    ok=set()
    for u,(a,b) in pts.items():
        if u==p:v=r
        elif (u+r)%p==0:
            if (r*u-1)%p==0:
                if (a*chi(-1,p),b*t*z) in pts.values():ok.add((a,b))
                continue
            v=p
        else:v=((r*u-1)*pow(u+r,-1,p))%p
        if pts.get(v)==(a*chi(-1,p),b*t*z):
            ok.add((a,b))
    return ok


def filter_pair(A,B,m,d):
    # Choose U on the positive real component, allowing either sign of R.
    # U -> U+T0, V -> V+T0 flips the component while preserving both sums.
    # Swapping U,V flips R. Keep signs separate all the way through.
    pairs={(a,b,s) for a,b in kernel(m) for s in (-1,1)}
    for p,e in factors(A*A+B*B):
        if p==2:continue
        assert p%4==1 and m%p
        def possible(a,b,s):
            r=s*A*pow(B,-1,p)%p
            return ((chi(a,p),chi(b,p))==(chi(-m*r,p),chi(m*(1-r),p)) or
                    (chi(-a,p),chi(b*m*d,p))==(chi(m*r,p),chi(m*(1+r),p)))
        pairs={x for x in pairs if possible(*x)}
        if not pairs:return 'M',[]
    for p in small:
        if B*m%p==0:continue
        t,z=chi(m,p),chi(d,p)
        r=A*pow(B,-1,p)%p
        pairs={(a,b,s) for a,b,s in pairs if (chi(a,p),chi(b,p)) in allowed(p,t,s*r%p,z)}
        if not pairs:return 'small',[]
    return 'pass',sorted(pairs)


small=tuple(int(p) for p in primerange(3,1000))


def main():
    controls=0
    for l in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(int,l.split()[:4])
        C=isqrt(D*D-y*y)*isqrt(D*D-z*z)+y*z
        u=gcd(x,D)
        stage,ok=filter_pair(x//u,D//u,sf(C),sf(D*D+C))
        assert ok,(x,y,z,D,stage)
        controls+=1
    print("two-face positive controls",controls)
    count=Counter()
    reached=Counter()
    with Path("cuboid_cosine_halves.txt").open("w") as out:
        print("A B m d old_roles outcome number_of_choices",file=out)
        for l in Path('cuboid_cosine_labels.txt').read_text().splitlines()[1:]:
            a,b,m,d,rs,sel,rank,flat,live=l.split()
            if flat=='1':continue
            A,B,m,d=map(int,(a,b,m,d))
            stage,ok=filter_pair(A,B,m,d)
            count[stage]+=1
            if live!='-':reached[stage]+=1
            print(A,B,m,d,live,stage,len(ok),file=out)
    print("before rank test",dict(count),"after rank test",dict(reached))


if __name__=='__main__':main()
