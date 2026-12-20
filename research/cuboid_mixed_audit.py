"""Independent residue enumeration and substitution controls for the two lifts."""
from math import isqrt,gcd,prod
from itertools import combinations
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction as F
from sympy import primerange,factorint
from cuboid_mixed_certify import ints
from cuboid_mixed_curves import forms,det


def sf(n):
    assert n>0
    return prod(int(p) for p,d in factorint(n).items() if d%2)


def divisors(n):
    ds=[1]
    for p in factorint(n):ds.extend([d*int(p) for d in ds])
    return ds


def second(a,b,i,j,h):
    # Derive coefficients directly from the original form matrix, using
    # L_i=L_i(1,1)*u² and L_j=L_j(1,1)*v² after removing a common square.
    f=forms(a,b)
    def pair(k):
        return (sum(f[i])*det(f[k],f[j]),sum(f[j])*det(f[i],f[k]))
    m,n=pair(3)
    assert n==-m
    C=sf(2*a*b*abs(m*det(f[i],f[j])))
    def primitive(k):
        x,y=pair(k)
        g=gcd(x,y)*(1 if x+y>0 else -1)
        return x//g,y//g
    x,y=primitive(h)
    P,Q=isqrt(abs(x)),isqrt(abs(y))
    assert x*y<0 and P*P==abs(x) and Q*Q==abs(y)
    D=sf(x+y)
    qs=[primitive(l) for l in range(8) if l not in (i,j,h,3)]
    possible={(u,sf(u*C),v,sf(v*D)) for u in divisors(2*C) for v in divisors(2*P*Q*D)}
    before=len(possible)
    for p in primerange(3,114):
        sq={j*j%p for j in range(p)}
        def values(c):return {(c*j)%p for j in sq}
        def qvalues(c):return values(sf(c))
        scaled=[(r,t,qvalues(r+t)) for r,t in qs]
        nonsq=next(z for z in range(1,p) if z not in sq)
        masks=[]
        for v in range(p+1):
            u,w=(1,v) if v<p else (0,1)
            if not all((r*u*u+t*w*w)%p in squares for r,t,squares in scaled):continue
            l=(u-w,u+w,(1 if P>Q else -1)*(P*u-Q*w),P*u+Q*w)
            for mult in (1,nonsq):masks.append(tuple(m*mult%p for m in l))
        def ok(c):
            allowed=list(map(values,c))
            return any(all(t in s for t,s in zip(row,allowed)) for row in masks)
        possible={c for c in possible if ok(c)}
    return before,possible


def check():
    certs=defaultdict(set)
    for a,b,i,j,h,*w in ints("second"):certs[a,b,i,j,h].add(tuple(w[:4]))
    total=0
    for key,cs in certs.items():
        n,possible=second(*key)
        assert cs==possible,(key,possible,cs)
        total+=n
    print("second enumeration",len(certs),"ratios",total,"initial",sum(map(len,certs.values())),"final",Counter(k[2:] for k in certs))


def controls():
    n=0
    for l in Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]:
        x,y,z,D=map(int,l.split()[:4])
        w=gcd(x,D)
        a,b=x//w,D//w
        f=forms(a,b)
        for yy,zz in ((y,z),(z,y)):
            g,k=isqrt(D*D-yy*yy),isqrt(D*D-zz*zz)
            t,s=x+g,D+k
            assert (D+g)*(t+k-D)==(x+k)*(t-k+D)
            L=[u*s+v*t for u,v in f]
            assert all(L)
            for i,j,h,l in combinations(range(8),4):
                # Use the exact raw product itself for K. This test does
                # not require the opposite face or the flat-class property.
                K=L[i]*L[j]*L[h]*L[l]
                X=F(K*det(f[i],f[h])*det(f[i],f[l])*L[j],L[i])
                R=-K*det(f[h],f[j])*det(f[i],f[l])
                S=-K*det(f[l],f[j])*det(f[i],f[h])
                Z=F(K*K*det(f[i],f[j])*det(f[i],f[h])*det(f[i],f[l]),L[i]**2)
                assert X*(X-R)*(X-S)==Z**2 and Z!=0 and R*S*(R-S)
                n+=1
    assert n==98*2*70
    print('two-face controls, both orderings, all quartic maps',n)


if __name__=='__main__':
    controls()
    check()
