"""Check the two separate gcd characters, before multiplying them into m."""
from collections import Counter
from pathlib import Path
from math import gcd,isqrt
from cuboid_cosine_sieve import factors,chi,sf,val2

cnt=Counter()
for l in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
    x,y,z,D=map(int,l.split()[:4])
    y,z=abs(y),abs(z)
    for y,z in ((y,z),(z,y)):
        g,k=isqrt(D*D-y*y),isqrt(D*D-z*z)
        a=sf(gcd(x*D,y)*(2 if y%2==0 and val2(x)>val2(y) else 1))
        d=sf(2*(D+g)*(D+k))
        assert a==sf((D+g)*(x+k))
        w=gcd(x,D)
        A,B=x//w,D//w
        h=gcd(x+g,D+k)
        s,t=(D+k)//h,(x+g)//h
        S,T=A*s-B*t,B*s+A*t
        e=gcd(S,T)
        R,U=S//e,T//e
        uz=gcd(z,D)
        az=gcd(x,z)*(2 if z%2==0 and val2(x)>val2(z) else 1)
        assert sf(s*U)==sf(-t*R)==sf(uz)
        assert sf(t*U)==sf(-s*R)==sf(az)
        assert (D+g)*(U+R)==(x+k)*(U-R)
        assert (g-D)*(s+t)==(x+k)*(t-s)
        for p,_ in factors(A):
            if p==2:continue
            assert chi(e*B*uz,p)==1
            cnt['numerator link']+=1
        for p,_ in factors(B):
            assert chi(e*A*az,p)==1
            cnt['denominator link']+=1
        for p,_ in factors(x*x+D*D):
            if p==2:continue
            assert p%4==1 and chi(2*a,p)==1
            cnt["plus"]+=1
            cnt["shared"]+=D%p==0
        for p,_ in factors(D*D-x*x):
            if p%4!=1:continue
            assert chi(2*d*a,p)==1
            cnt["minus split"]+=1
        cnt['ordered cases']+=1
print("separate half classes",dict(cnt))

from cuboid_cosine_halves import divisors_sf
classes=Counter()
for l in Path('cuboid_cosine_labels.txt').read_text().splitlines()[1:]:
    A,B,m,d,roles,dim,upper,flat,end=l.split()
    if flat!='1' or int(upper)<2:continue
    A,B,m,d=map(int,(A,B,m,d))
    P=[p for p,_ in factors(B*B+A*A) if p!=2]
    Q=[p for p,_ in factors(B*B-A*A) if p%4==1]
    assert all(p%8==1 and chi(m,p)==1 for p in P)
    assert all(chi(2*d,p)==chi(m,p)==1 for p in Q)
    possible=[a for a in divisors_sf(m) if all(chi(a,p)==1 for p in P+Q)]
    assert 1 in possible and m in possible
    classes[len(possible)]+=1
print("flat rows by number of possible ordered factors",sorted(classes.items()))
