"""Exact checks of rotated positive forms and modified determinant profiles."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product, combinations, permutations
from math import gcd, isqrt, factorial, prod
from pathlib import Path
from random import Random
from cuboid_opposite import sf, odd
from cuboid_conic_count import det


def root(x):
    d = isqrt(x//sf(x))
    assert d*d*sf(x)==x
    return d


def rotations():
    counts = Counter()
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D = map(abs,map(int,line.split()[:4]))
        assert x*x+y*y+z*z==D*D and isqrt(y*y+z*z)**2!=y*y+z*z
        for y,z in permutations((y,z)):
            g,k = isqrt(x*x+z*z),isqrt(x*x+y*y)
            assert g*g==x*x+z*z and k*k==x*x+y*y
            r,w = Q(g+z,k+y).as_integer_ratio()
            t,s = Q(g-z,k+y).as_integer_ratio()
            l = gcd(gcd(g+z,g-z),gcd(k+y,k-y))
            assert l in (1,2)
            counts['content',l] += 1
            assert (g+z,g-z,k+y,k-y)==(l*r*s,l*w*t,l*w*s,l*r*t)
            assert x*x==l*l*r*w*s*t
            assert (r*r+w*w)*(s*s+t*t)*l*l==4*D*D
            C,V = g*k+y*z,g*k-y*z
            assert C*V==(x*D)**2 and 2*C==l*l*r*w*(s*s+t*t)
            assert 2*V==l*l*s*t*(r*r+w*w)
            m = sf(C)
            assert m==sf(V)
            G = sf(odd(gcd(x,y)*gcd(x,z)))
            U = sf(odd(gcd(y,D)*gcd(z,D)))
            assert odd(m)==G*U
            prodlin = prodnorm = 1
            for a,b in [(r,w),(t,s)]:
                n = a*a+b*b
                assert sf(2*a*b*n)==m and odd(sf(a*b))==G and odd(sf(n))==U
                j = root(a)*root(b)*root(n)
                assert j*j*sf(a*b*n)==a*b*n
                assert j%gcd(x,D)==0
                assert a*b*n*2*D*D>=x*x*n*n
                for h in [1,gcd(x,D),j]:
                    comp = j//h
                    assert (a*b*n)%(comp*comp)==0
                    # Split the complementary divisor among all three forms.
                    p1,p2,p3 = [gcd(comp,root(c)) for c in (a,b,n)]
                    assert p1*p2*p3==comp
                    assert a%p1**2==0 and b%p2**2==0 and n%p3**2==0
                    if p3>1:
                        u = a*pow(b,-1,p3*p3)%(p3*p3)
                        assert (u*u+1)%(p3*p3)==0
                assert x%(root(a)*root(b)*G)==0
                prodlin *= root(a)*root(b)
                prodnorm *= root(n)
                counts['rotations']+=1
                if gcd(x,D)>1:
                    counts['nontrivial common scale']+=1
            assert odd(prodlin)*G == odd(x)
            assert odd(prodnorm)*U == D
            n1,n2=r*r+w*w,s*s+t*t
            h1,h2=root(n1),root(n2)
            assert h1*h2*U==D and odd(gcd(n1,n2))==gcd(D,y)*gcd(D,z)
            # Check both matchings of the common scale between a linear
            # product on one side and the square root of the other norm.
            ux=gcd(x,D)
            z1=gcd(ux,root(r)*root(w))
            z2=gcd(ux,root(s)*root(t))
            assert z1*z2==ux and gcd(z1,z2)==1
            assert h2%z1==0 and h1%z2==0
            L,M=Q(C,x*D).as_integer_ratio()
            assert L%(z1*z1)==0 and M%(z2*z2)==0
            if z1>1 and z2>1:
                counts["common scale on both norms"]+=1
            assert min(r*r+w*w,t*t+s*s)<=2*D
    assert counts['rotations']==392
    print('archived two-face rotations', dict(counts))


def directions():
    by = defaultdict(list)
    for a in range(2,301):
        for b in range(1,a):
            if gcd(a,b)>1:
                continue
            c = root(a*a+b*b)
            if c<=1:
                continue
            assert c%2 and gcd(c,a*b)==1
            t = a*pow(b,-1,c*c)%(c*c)
            assert (t*t+1)%(c*c)==0
            for i in {root(a),1}:
                for j in {root(b),1}:
                    by[i,j,c,t].append((a,b))
    count = 0
    for (i,j,c,t), lst in by.items():
        for (a,b),(u,v) in combinations(lst[:20],2):
            value=a*v-b*u
            assert value and value%(i*j*c)**2==0
            count+=1
    assert count>0
    print('plus directions',len(by),'nonzero determinants',count)


def profiles():
    n=x=y=t=d=0
    for a in range(2001):
        size=2860+2*a
        n+=size
        x+=a*size
        y+=(2000-a)*size
        t+=sum(range(size))
        d+=sum(min(a,b//2) for b in range(size))
    assert (n,x,y,t,d)==(9724860,11060194000,8389526000,24961881370,8389526000)
    assert n<2**24 and 24*n==233396640
    assert factorial(12)<2**29 and factorial(10)<2**22
    print('first profile',n,x,y,t,d)
    for mode, b, s, v, i in [('all',5604,5000,25734,10016),('cut',5603,5001,25100,9840)]:
        beta=Q(b,10000)
        sig=Q(s,10000)
        theta=2*beta-2*sig
        rmax=Q(v,10**6)
        extra=Q(i,10**6)
        if mode=='all':
            assert (4*(2*sig-beta)-3*beta)/3<rmax
        rows=[]
        for r,w,c in product([0,rmax],[0,Q(1,10**6)],[0,Q(1,2*10**6)]):
            X=4*c+sig-2*theta-2*r
            YD=8*c-theta-2*r
            W=c+r+extra
            rows.append((-(24*n*c+(x-y)*X+y*YD+t*W),
                         66*extra-(29*c+2*X+5*YD+31*W),
                         -(22*c+2*(X+128*w)+4*(8*c-2*theta+256*w)+21*r),
                         theta-10*c-256*w-2*r,
                         beta/2-(X+2*r+256*w+c),
                         3*theta-(X+2*r+256*w+c),
                         Q(9,2)-52*c-13*Q(26,100)-42*r,
                         1000-6859*W-2000*Q(26,100)))
        mins=[min(gap) for gap in zip(*rows)]
        assert min(mins)>0
        print(mode,'normalized minimum margins high, local, second, lattice, d, e, graph, entries')
        print(' '.join(map(str,mins)))


def second():
    rng = Random(840)
    check = 0
    for d,e in [(9,25),(25,9),(121,64),(49,169)]:
        for sign in [1,-1]:
            for P in [357,5741,1000007]:
                A = []
                for t in range(10):
                    x = rng.randint(1,10**5)
                    y = -x*(P-t)**2
                    y += d*((x*(P-t)**2-y)*pow(d,-1,e)%e)
                    y += rng.randint(-30,30)*d*e
                    y *= sign
                    assert (x*(P-t)**2+sign*y)%d==0 and (x*(P-t)**2-sign*y)%e==0
                    A.append([y*t**j for j in range(4)]+[x*t**j for j in range(6)])
                value=det(A)
                assert value and value%(d*e)**4==0
                check+=1
    print('nonzero 10 by 10 determinants',check)


if __name__=='__main__':
    assert __debug__
    rotations()
    directions()
    profiles()
    second()
    classes=Counter()
    for a,b,c,d in product(range(3),repeat=4):
        if a+b!=2 or c+d>2 or a+c>2 or b+d>2: continue
        if (not c and a!=2) or (not d and b!=2): continue
        assert (c+d==1 and ((a==2 and d==1) or (b==2 and c==1))) or (
            c+d==2 and a+c==b+d==2)
        classes[c+d]+=1
    assert classes=={1:2,2:3}
    print('large norm allocations by residual prime count', dict(classes))
    print('all complement controls passed')
