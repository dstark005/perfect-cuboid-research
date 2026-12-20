"""Replays for the unrestricted cover. No height or rank sweep.
Test the exact congruences, including singular interpolation examples.
"""
from math import gcd, prod, isqrt, factorial
from fractions import Fraction as Q
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from sympy import Symbol, Poly, resultant, factorint, discriminant
from cypari2 import Pari
gp = Pari()
rng = Random(1237439)

def sf(x):
    assert x>0
    return prod(p for p,e in factorint(x).items() if e%2)

def rows():
    seen=Counter()
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(abs,map(int,line.split()[:4]))
        g,k=isqrt(D*D-y*y),isqrt(D*D-z*z)
        C,V=g*k+y*z,g*k-y*z
        m,N=sf(C),sf(2*x*y*z*D)
        assert 0<V<C<D*D and V*C==(x*D)**2
        A,B=isqrt(C//m),isqrt(V//m)
        assert C==m*A*A and V==m*B*B
        t=Q(x*D,C)
        assert t==Q(B,A)
        h,l=t.denominator,t.numerator
        assert sf(h*l*(h*h-l*l))==N
        assert Q(C,D*D).denominator*Q(V,D*D).denominator==D*D
        if m>D:
            assert h*h<=D
            seen['short shared parameter']+=1
            if N<=D:seen['also small shared label']+=1
        else:
            a=Q(D+k,x+g)
            b=Q(x+g,D-k)
            r,w=min((v.as_integer_ratio() for v in (a,b)),key=lambda v:sum(x*x for x in v))
            assert r*r+w*w<=3*D and sf(r*w*(r*r-w*w))==m
            seen['short edge parameter']+=1
    print('archived two-face rows',dict(seen))
    # These checks are per row.  The nine large-large combinations
    # on two-face examples need the other two actual rows for the dichotomy.
    assert sum(seen[k] for k in ('short edge parameter','short shared parameter'))==98

def four_forms():
    # Small-scale sensitivity test for det uniqueness and shift multiplicity.
    # Reduce the factor 4 from the theorem and enlarge the shifts for this test.
    limit=1250
    sq=[0]+[isqrt(n//sf(n)) for n in range(1,2*limit+1)]
    unique={}
    fibers=defaultdict(list)
    for r in range(2,limit+1):
        for w in range(1,r):
            if gcd(r,w)!=1:continue
            x,y,d,e=[sq[n] for n in (r,w,r+w,r-w)]
            if min(x,y,d,e)<2 or x*y*d*e<=limit:continue
            assert gcd(d,e)==1
            key=(x,y,d,e)
            assert key not in unique
            unique[key]=r,w
            for t in range(8):
                fibers[x+t,y+t,d,e].append((t,r//(x*x),w//(y*y)))
    assert len(unique)>0 and sum(map(len,fibers.values()))==8*len(unique)
    for (u,v,d,e),vals in fibers.items():
        assert len({t for t,a,b in vals})==len(vals)
        for t,a,b in vals:
            assert (a*(u-t)**2+b*(v-t)**2)%(d*d)==0
            assert (a*(u-t)**2-b*(v-t)**2)%(e*e)==0
    print('rescaled shift test',len(unique),'tuples',len(fibers),'keys, maximum fiber',max(map(len,fibers.values())))

def det(rows):
    assert len(rows)==26
    mat=gp.matrix(26,26,[m*t**j for t,a,b in rows for m in (a,b) for j in range(13)])
    return int(mat.matdet())

def det_check():
    # Manufacture exact congruences in both signs, including composite moduli.
    counts=Counter()
    for d,e in ((5,7),(7,8),(9,10),(11,13),(15,14),(25,21)):
        D,E=d*d,e*e
        for repeat in range(8):
            u,v=rng.randrange(6000,8000),rng.randrange(4000,5000)
            if D*E%2==0:
                v+=(u-v)%2
            rows=[]
            for t in range(3500):
                if gcd((u-t)*(v-t),D*E)>1:continue
                b=rng.randrange(1,100000)
                j=b*(v-t)**2*pow((u-t)**2,-1,D*E)
                a=-j%D
                a+=D*((j-a)*pow(D,-1,E)%E)
                a+=D*E*rng.randrange(1,20)
                if gcd(a,b)>1:continue
                assert (a*(u-t)**2+b*(v-t)**2)%D==0
                assert (a*(u-t)**2-b*(v-t)**2)%E==0
                rows.append((t,a,b))
                if len(rows)==32:break
            assert len(rows)==32
            # Verify both recurrences separately even when starting moments are nonzero.
            c=[rng.randrange(-90,91) for _ in rows]
            x,y=([sum(a[i]*a[0]**j*w for a,w in zip(rows,c)) for j in range(32)] for i in (1,2))
            for k in range(30):
                L=x[k+2]-2*u*x[k+1]+u*u*x[k]
                R=y[k+2]-2*v*y[k+1]+v*v*y[k]
                assert (L+R)%D==(L-R)%E==0
                counts['moments']+=2
            value=abs(det(rows[:26]))
            assert value and value%(D*E)**11==0
            assert value<=factorial(26)*max(max(a,b) for _,a,b in rows)**26*rows[-1][0]**156
            counts['nonzero determinants']+=1
    print('manufactured modular tests',dict(counts))

def interpolate():
    # Test factor cancellation and group the common divisor by the resultant.
    T=Symbol('T')
    u,v=4571,4569
    D,E=5**2,7**2
    A=(D+E)//2*(v-T)**2
    B=(D-E)//2*(u-T)**2
    # Both signs are divisible, before cancellation. Keep the groups
    # where cancellation leaves the divisibilities intact.
    R=abs(int(resultant(A,B,T)))
    groups=defaultdict(list)
    for t in range(1800):
        a,b=int(A.subs(T,t)),int(B.subs(T,t))
        g=gcd(a,b)
        assert R%g==0
        a,b=a//g,b//g
        if (a*(u-t)**2+b*(v-t)**2)%D or (a*(u-t)**2-b*(v-t)**2)%E:continue
        groups[g].append((t,a,b))
    assert len(groups)>1
    big=0
    for g,rows in groups.items():
        if len(rows)<210:continue
        big+=1
        assert det(rows[:26])==0
        zs=[t for t,a,b in rows[:210]]
        delta=prod(y-x for x,y in combinations(zs,2))
        for sign,mod in ((1,D),(-1,E)):
            P=Poly(A*(u-T)**2+sign*B*(v-T)**2,T)
            assert P.degree()<=14
            cont=abs(int(P.content()))
            dif=g*mod//gcd(g*mod,cont)
            assert delta%dif**1470==0
            assert abs(int(P.LC()))*(zs[-1]+1)**15>=g*mod
    assert big
    print('singular determinants, resultant',R,'gcd groups',len(groups),'large groups',big)

def content_stress():
    T=Symbol('T')
    # Fixed divisors not visible in the content. The square-related examples
    # exercise both powers of two and odd primes.
    for start,step in ((0,1),(11,6),(4,35),(12,121)):
        roots=[start+j*step for j in range(14)]
        zs=[start+j*step for j in range(210)]
        h=prod(T-r for r in roots)
        F=Poly(h,T)
        assert F.content()==1
        m=factorial(14)*step**14
        assert all(F.eval(z)%m==0 for z in zs)
        delta=prod(y-x for x,y in combinations(zs,2))
        assert delta%m**1470==0 and m<=(zs[-1]+1)**15
    print('degree-14 fixed divisor stress passed for four 210-point sets')

def constants():
    b=Q(41,72)
    assert 4*(1-b)/3-b==Q(1,216)
    assert 2*b-1==Q(5,36)
    assert Q(3,2)-Q(5,3)*b==Q(119,216)<b
    assert 14*sum(range(15))==1470 and Q(210*209,2*1470)<15
    for v in (0,Q(1,216)):
        assert 22*(Q(5,18)+2*v)-26*(Q(2,9)-2*v)-156*v>=Q(1,18)
        assert Q(5,18)+2*v-15*v-(Q(2,9)-2*v)>=Q(1,216)
    assert 26==2*13 and 2*sum(range(13))==156
    assert (factorial(26)*2**26)**18<2**4096
    assert (factorial(25)*2**25)**108<2**(4096*29)
    assert 52**216<2**4096
    assert 2*(5832+2160+12*96*64*5**5+2*8*4**3*221)<2**40
    assert b+Q(836,10**10)<Q(569445,10**6)
    print('exponent and constant checks passed')

def audit_old_field():
    # Use the absolute resultant, avoiding the intermediate Gaussian norm.
    t,z=Symbol('t'),Symbol('z')
    i=(1-t*t)/4
    f=t**4-2*t*t+17
    A=6*i*t+10*i+6
    C=(2*i+4)*t-2*i+9
    g=resultant(f,z*z+A*z+C,t)
    assert g==z**8+24*z**7+524*z**6-1400*z**5+886*z**4-408*z**3+748*z**2-136*z+17
    assert discriminant(g,z)==2**112*17**3
    assert [j for j in range(17) if g.subs(z,j)%17==0]==[0]
    assert Poly(f,t,modulus=3).is_irreducible
    Y=(t**3+t**2-5*t-13)/4
    assert Poly(Y**2-1-A-C,t).rem(Poly(f,t)).is_zero
    print('prior quartic field norm by absolute resultant and inert-prime prerequisites passed')

if __name__=='__main__':
    assert __debug__
    constants()
    audit_old_field()
    rows()
    four_forms()
    det_check()
    interpolate()
    content_stress()
    print('all moment-cover checks passed')
