"""Exact determinant and projection-count controls. No cuboid interval search."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import factorial, gcd, isqrt, prod
from random import Random


def profile():
    # Generate the support rather than using closed formulas for the sums.
    cols = {(a, b) for a in range(201) for b in range(286+2*a)}
    for a, b in cols:
        if a and b >= 2:
            assert all(q in cols for q in ((a-1,b-2),(a,b-2),(a,b-1)))
    n = len(cols)
    x = sum(a for a,b in cols)
    y = sum(200-a for a,b in cols)
    t = sum(b for a,b in cols)
    d = sum(min(a,b//2) for a,b in cols)
    assert (n,x,y,t,d) == (97686,11122000,8415200,25042255,8415200)
    assert n < 2**17 and n*17 == 1660662
    small = [(a,b) for a in range(2) for b in range(5+2*a)]
    assert (sum(a for a,b in small),sum(1-a for a,b in small),
            sum(b for a,b in small),sum(min(a,b//2) for a,b in small)) == (7,5,31,5)
    assert factorial(12) < 2**29 and sum(range(12)) == 66
    print(f'columns={n} powers={x,y,t,d} local=12')
    beta = Q(1121,2000)
    theta = 2*beta-1
    vmax = (4-7*beta)/3
    i = Q(247,25000)
    # Normalized by U. Include rounding and factorial costs on all corners.
    gaps = []
    for r,w,c in product([0,vmax],[0,Q(1,10**6)],[0,Q(1,2*10**6)]):
        X = 4*c+Q(1,2)-2*theta-2*r
        xy = 8*c-theta-2*r
        width = c+r+i
        gaps.append((
            -(17*n*c+(x-y)*X+y*xy+t*width),
            66*i-(29*c+2*X+5*xy+31*width),
            -(29*c+2*(X+128*w)+5*(8*c-2*theta+256*w)+31*r),
            theta-10*c-256*w-2*r,
            beta/2-5*c-(Q(1,2)-2*theta)-256*w,
            2*theta-5*c-(Q(1,2)-3*theta)-256*w,
            Q(9,2)-52*c-13*Q(26,100)-42*r,
            80-685*width-200*Q(26,100)))
    mins = [min(g) for g in zip(*gaps)]
    assert all(g > 0 for g in mins)
    print('positive normalized margins high,local,second,lattice,d,e,graph,minor:',
          ' '.join(str(g) for g in mins))
    assert 57*Q(694,999)+Q(1,10) < 40
    assert 44+2*6+1 == 57
    assert beta+Q(57,10**10) == Q(5605000057,10**10)


def parts(n):
    r, p, fs = 1, 2, []
    while p*p <= n:
        while n%(p*p) == 0:
            n //= p*p
            r *= p
        if n%p == 0:
            n //= p
            fs.append(p)
        p += 1
    if n > 1:
        fs.append(n)
    return prod(fs),r,fs


def vol(u,v,w):
    a,b,c = u
    d,e,f = v
    g,h,i = w
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def conics():
    # A+B=C in each of the four triples, with indexed multipliers.
    triples = ((0,1,2,(1,1,1)),(1,3,0,(1,1,1)),
               (2,3,0,(1,1,2)),(1,3,2,(2,1,1)))
    limit = 360
    cache = [None] + [parts(n) for n in range(1,2*limit+1)]
    groups = defaultdict(list)
    odd, same2, eligible = 0,0,0
    for r in range(2,limit+1):
        for w in range(1,r):
            if gcd(r,w)!=1:
                continue
            forms = [r,w,r+w,r-w]
            for k,(i,j,l,mults) in enumerate(triples):
                seq = [i,j,l]
                a,u,ps = zip(*(cache[forms[z]] for z in seq))
                A,B,C = (forms[z]*m for z,m in zip(seq,mults))
                assert A+B == C
                F = prod(a)
                if prod(u) >= limit//2:
                    assert F <= 64*(limit//2)
                    eligible += 1
                if sum(2 in row for row in ps) == 2:
                    same2 += 1
                signs = []
                for t,row in enumerate(ps):
                    for p in row:
                        if p == 2:
                            continue
                        s,h = [j for j in range(3) if j!=t]
                        assert all(forms[seq[j]]%p for j in (s,h))
                        z = u[s]*pow(u[h],-1,p)%p
                        lin = [mults[0]*a[0],mults[1]*a[1],-mults[2]*a[2]]
                        assert (lin[s]*z*z+lin[h])%p == 0
                        signs.append(z)
                        odd += 1
                groups[k,a,tuple(signs)].append(u)
    # Additional families with many points on the same conic, F=5,13,17,29.
    for a,b in ((1,2),(2,3),(1,4),(2,5)):
        F = a*a+b*b
        for x in range(2,36):
            for y in range(1,x):
                r = abs(a*(x*x-y*y)-b*2*x*y)
                w = abs(b*(x*x-y*y)+a*2*x*y)
                if not r or not w or gcd(r,w)!=1:
                    continue
                assert r*r+w*w==F*(x*x+y*y)**2
                r,w = max(r,w),min(r,w)
                groups[4,(1,1,F),(r*pow(w,-1,F)%F,)].append((r,w,x*x+y*y))
    count = nontriv = 0
    for (k,a,s),us in groups.items():
        if len(us)<3:
            continue
        F = prod(a)
        mod = F//(F & -F)
        for u,v,w in combinations(sorted(set(us))[:36],3):
            value = vol(u,v,w)
            assert value and value%mod == 0
            count += 1
            nontriv += int(mod>1)
    assert min(count,nontriv,same2,eligible) > 0
    print(f'conic groups={len(groups)} odd ratios={odd} shared two={same2} '
          f'above threshold={eligible} volumes={count} with odd modulus>1={nontriv}')


def det(A):
    # Exact fraction-free elimination.
    A = [r[:] for r in A]
    s = d = 1
    for i in range(len(A)-1):
        if A[i][i]==0:
            j = next(j for j in range(i+1,len(A)) if A[j][i])
            A[i],A[j] = A[j],A[i]
            s = -s
        for j in range(i+1,len(A)):
            for k in range(i+1,len(A)):
                a = A[j][k]*A[i][i]-A[i][k]*A[j][i]
                assert a%d==0
                A[j][k] = a//d
        d = A[i][i]
    return s*A[-1][-1]


def local():
    rng = Random(840)
    count = 0
    for m in [2,4,7,11,13,17]:
        for d,e in [(9,25),(25,9),(81,25)]:
            P = 10**5+37
            c = 49
            A = []
            for j in range(12):
                t = 1+m*(2+j)
                while gcd(P-t,d*e)!=1 or any(a[1]==a[0]*t for a in A):
                    t += m
                y = 1+m*rng.randint(1,100)
                x = y*(3+t**9+t**11)
                for h,sign in [(d,-1),(e,1)]:
                    base = m**66*(1 if h==d else d)
                    target = sign*c*y*pow(P-t,-2,h)
                    x += base*((target-x)*pow(base,-1,h)%h)
                assert (x*(P-t)**2+c*y)%d==0 and (x*(P-t)**2-c*y)%e==0
                assert (x-y*(3+t**9+t**11))%m**66==0
                A.append([y*t**i for i in range(5)]+[x*t**i for i in range(7)])
            z = det(A)
            assert z and z%((d*e)**5*m**66)==0
            count += 1
    print(f'nonzero 12 by 12 joint determinants={count}')


if __name__ == '__main__':
    assert __debug__
    profile()
    conics()
    local()
    print('all conic and count checks passed')
