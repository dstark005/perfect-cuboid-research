"""Elementary upper bound on the 2-descent image on a split cubic.
All local vectors of actual rational points are included.  No assumption of
BSD, no sample-based estimate of a rank, no search for generators.
"""
from functools import lru_cache
from itertools import product
from math import gcd,prod,isqrt
from sympy import factorint, primerange
from collections import Counter
from cuboid_mixed_curves import curves,rows,core


def basis(xs):
    v={}
    for x in xs:
        while x:
            j=x.bit_length()
            if j not in v:
                v[j]=x
                break
            x^=v[j]
    return tuple(v[j] for j in sorted(v))


def reduce(v,x):
    for j in reversed(v):x=min(x,x^j)
    return x


def val_unit(a,p):
    assert a
    n=0
    while not a%p:n+=1;a//=p
    return n,a


@lru_cache(maxsize=200000)
def unit(a,p):
    if p==2:return {1:0,3:2,5:4,7:6}[a%8]
    return 2*int(pow(a%p,(p-1)//2,p)!=1)


def loc(x,p):
    n,t=val_unit(x,p)
    return (n&1)|unit(t,p)


def local2(r,s):
    # Use scale 4 to allow denominator up to 2^2 at 2. Higher poles
    # give all equal classes, whose product must be trivial.
    roots=(0,4*r,4*s)
    top=max(val_unit(abs(z),2)[0] for z in (4*r,4*s,4*(s-r)))
    vals={0}
    for a in roots:
        for k in range(top+5):
            for i in (1,3,5,7):
                x=a+(i<<k)
                if any((x-b)%(2<<k)==0 for b in roots):continue
                q,w,e=[loc(x-b,2) for b in roots]
                if q^w^e==0:vals.add(q|(w<<3))
    return basis(vals)


def localodd(r,s,p):
    # Closest-root partition. At a tie allow both unit characters per
    # residue class, even if they are not realized simultaneously.
    roots=(0,r,s)
    vals={0}
    for a in roots:
        diff=[(None,None) if b==a else val_unit(a-b,p) for b in roots]
        top=max(n for n,t in diff if n is not None)
        for k in range(top+3):
            fixed=[None]*3
            names={}
            for i,(n,t) in enumerate(diff):
                if n is not None and n<k:
                    fixed[i]=(n&1)|unit(t,p)
                else:
                    key=t%p if n==k else 0
                    names.setdefault(key,[]).append(i)
            for signs in product((0,2),repeat=len(names)):
                for which,sig in zip(names.values(),signs):
                    for i in which:fixed[i]=sig|(k&1)
                q,w,e=fixed
                if q^w^e==0:vals.add(q|(w<<2))
    return basis(vals)


@lru_cache(maxsize=40000)
def primes(x):
    return tuple(int(p) for p in factorint(x))


def upper(r,s):
    # x>=0 on the real curve. x-r may have either sign.
    ps=sorted(set((2,)+primes(r)+primes(s)+primes(s-r)))
    n=len(ps)
    equations=[]
    for p in ps:
        d=3 if p==2 else 2
        W=local2(r,s) if p==2 else localodd(r,s,p)
        assert len(W)>=d,(r,s,p,W)
        images=[loc(q,p) for q in ps]
        cols=[reduce(W,x) for x in images]+[reduce(W,x<<d) for x in images+[loc(-1,p)]]
        for j in range(2*d):
            equations.append(sum(1<<i for i,v in enumerate(cols) if (v>>j)&1))
    result=2*n+1-len(basis(equations))-2
    assert result>=0
    return result


@lru_cache(maxsize=50000)
def numpoints(p,r,s):
    return p+1+sum(0 if (y:=x*(x-r)*(x-s)%p)==0 else (1 if pow(y,(p-1)//2,p)==1 else -1) for x in range(p))


def torsion4(r,s):
    # At odd good primes reduction is injective on rational torsion
    # because the formal kernel is torsion-free. A gcd of 4 suffices.
    g=0
    for p in small:
        if r*s*(s-r)%p==0:continue
        g=gcd(g,numpoints(p,r%p,s%p))
        if g==4:return True
    return False


small=tuple(int(p) for p in primerange(3,110))


def flat(a,b,c):
    # A known degenerate solution for optimization only.
    one=(1,1,2,2*a*b,a-b,a+b,2*a,-2*b)
    M=a*a+b*b
    two=(b,a,b+a,b-a,-a*b*M,M,M,-M)
    for i,ref in ((3,one),(4,two)):
        if all(x*y>0 and isqrt(x*y)**2==x*y for x,y in zip(c,ref)):return i
    return None


def targets(a,b,c):
    root=flat(a,b,c)
    d=curves(a,b,c)
    # For a flat input only try subsets which have no known non-branch
    # point. This choice can lose efficiency, never exclude a solution.
    return tuple(sorted((k for k,v in d.items() if root is None or all(root in j for j in v)),key=lambda v:v[::-1]))


if __name__=='__main__':
    from time import monotonic
    start=monotonic()
    data=list(rows())
    print("flat status",Counter(flat(*row) for row in data))
    assert [flat(*row) for row in data].count(3)==2374
    assert [flat(*row) for row in data].count(4)==2374
    hist=Counter()
    for row in data[:100]:
        for p,q in targets(*row):
            hist[upper(p,q)]+=1
    print(hist,monotonic()-start)
