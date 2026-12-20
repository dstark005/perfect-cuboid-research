"""Recheck three independent boxes sharing all six gcds.
No factorization or rank heuristics are required. Run with assertions enabled.
"""
from fractions import Fraction as Q
from math import gcd, isqrt, prod
from itertools import combinations
from collections import Counter
from pathlib import Path
from sympy import symbols, sympify, cancel
from cuboid_mixed_curves import forms, rowdata

rows=[
 (461967621442301, 223122575971701, 277561297664660, 294262001270160),
 (504770078770305067469, 171988531785554657019, 107353759547750953700, 462263937233906349360),
 (2291384852057389710394281467962282623854097064661369795796881250062452901,
  1412951190752837089209376598081474031106790918019836585887450203104447901,
  1777258609913692670651808089376246009609078005812720167438346325928879460,
  308812736582956202034361511807332129174895419808458942701342202716659280)]
scales=(1,1,29)
m=(609,145,210)
shift=(58,29,1)
pair=(1,21,20)
def square(n):
    return n>=0 and isqrt(n)**2==n
def val(n):
    return (n&-n).bit_length()-1
def non_torsion(q):
    a,b,c,d=q
    u,v,w=b+c-d-a,b+d-c-a,c+d-b-a
    assert u*v*w
    assert all(u*v+i*u*w+j*v*w for i in (-1,1) for j in (-1,1))
    A,B,C=(u*v)**2,(u*w)**2,(v*w)**2
    assert min(A,B,C)>0 and A+B+C!=2*max(A,B,C)

def check(i,row):
    D,*legs=row
    assert gcd(*legs)==1 and sum(a*a for a in legs)==D*D
    assert tuple(val(a) for a in legs)==(0,2,4)
    assert tuple(gcd(a,D) for a in legs)==scales
    assert tuple(gcd(a,b) for a,b in combinations(legs,2))==pair
    x=legs[i]
    j,k=[v for v in range(3) if v!=i]
    y,z=legs[j],legs[k]
    g,h=isqrt(x*x+z*z),isqrt(x*x+y*y)
    assert g*g==x*x+z*z and h*h==x*x+y*y and not square(y*y+z*z)
    assert square(m[i]*(g*h+y*z)) and square(2*shift[i]*(D+g)*(D+h))
    prods=[(D+g)*(x+h),(D+h)*(x+g)]
    for r,t in zip((j,k),prods):
        expect=gcd(x,legs[r])*scales[r]*(2 if i==2 and r==1 else 1)
        assert square(t*expect)
    assert not square(m[i]*D*x) and not square(2*m[i]*D*x)
    counts=[]
    for u,v in ((y,z),(z,y)):
        s,t=D+isqrt(D*D-v*v),x+isqrt(D*D-u*u)
        F=forms(x,D)
        L=[a*s+b*t for a,b in F]
        assert square(m[i]*prod(L[:4])) and square(m[i]*prod(L[4:]))
        q=[Q(b*s-a*t,l) for (a,b),l in zip(F,L)]
        assert len(set(q))==8
        counts.append(sum(non_torsion(sel) is None for sel in combinations(q,4)))
    assert counts==[70,70]
    print('row',i,'D digits',len(str(D)),'m',m[i],'d',shift[i],'non-torsion',counts)
    return Q(x,D)

def shapes():
    t=symbols('t')
    js=Counter()
    for *_,r,s in rowdata(t,1):
        r,s=sympify(r),sympify(s)
        j=cancel(256*(r*r-r*s+s*s)**3/(r*s*(r-s))**2)
        js[j]+=1
    print('generic j functions',len(js),'multiplicities',sorted(js.values()),
          'constants',[(j,k) for j,k in js.items() if not j.free_symbols])
    assert sum(js.values())==70 and {j for j in js if not j.free_symbols}=={1728}

def join(x,y,z,D):
    g,f=isqrt(x*x+z*z),isqrt(y*y+z*z)
    assert g*g==x*x+z*z and f*f==y*y+z*z
    r,s=Q(z,x+g),Q(z,y+f)
    a,b=r.numerator,r.denominator
    c,d=s.numerator,s.denominator
    H,J=(a*c)**2+(b*d)**2,(a*d)**2+(b*c)**2
    assert H+J==(a*a+b*b)*(c*c+d*d)
    assert H-J==(b*b-a*a)*(d*d-c*c)
    assert z*z*H*J==(2*a*b*c*d)**2*(x*x+y*y+z*z)
    common=(1+z%2)*gcd(x,D)*gcd(y,D)
    return H,J,common,z*z*H*J==(2*a*b*c*d*D)**2

def shared():
    stats=Counter()
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        z,x,y,D=map(abs,map(int,line.split()[:4]))
        for a,b in ((x,y),(y,x)):
            H,J,d,ok=join(a,b,z,D)
            assert ok and gcd(H,J)==d and square(H//d) and square(J//d)
            stats[z%2,d>2]+=1
    assert sum(stats.values())==196
    print('shared norms on controls by (z odd, gcd > 2)',dict(stats))
    # Two independent centre rows actually sharing D, z and k.
    D,z=3485,2640
    for x,y in ((252,2261),(1771,1428)):
        g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
        assert k==2275 and k*k==x*x+y*y and g*g==x*x+z*z and k*k+z*z==D*D
        u,v=Q(D+k,x+g),Q(k-D,x+g)
        assert -u/v==Q(24,11)**2
        for w,t in ((z,y),(y,z)):
            s,h=D+isqrt(D*D-w*w),x+isqrt(D*D-t*t)
            q=[Q(b*s-a*h,a*s+b*h) for a,b in forms(x,D)]
            assert len(set(q))==8
            for sel in combinations(q,4):non_torsion(sel)
    H,J,d,ok=join(252,1771,z,D)
    assert not ok and not square(H*J)
    print('shared D,z,k and abscissa ratio, all 2 x 2 x 70 non-torsion')
    print('incompatible central edges, norms',H,J,'product square',square(H*J))

if __name__=='__main__':
    shapes()
    shared()
    print('shared gcds',scales,pair,'product of m = 2 *',isqrt(prod(m)//2),'^2')
    assert square(2*prod(m))
    ratios=[check(i,row) for i,row in enumerate(rows)]
    assert sum(r*r for r in ratios)!=1
    assert all(not square(a[0]*b[0]) for a,b in combinations(rows,2))
    print('distinct global scale classes and failed sum of squared ratios, as expected')
