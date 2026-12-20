"""Exact controls for the six Gaussian factors and both coefficient parities.
Uses SageMath. The archive has only two faces on each box. No rank replays.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
from sage.all import EllipticCurve, QuadraticField, QQ, ZZ


def odd(n):
    assert n > 0
    return n // (n & -n)


def mul(u, v):
    a,b = u
    c,d = v
    return a*c-b*d, a*d+b*c


def norm(z):
    return z[0]**2+z[1]**2


def gauss_gcd(u, v):
    while v != (0,0):
        n = norm(v)
        q = tuple((2*t+n)//(2*n) for t in mul(u,(v[0],-v[1])))
        r = tuple(x-y for x,y in zip(u,mul(q,v)))
        assert norm(r) < n
        u,v = v,r
    return u


def divexact(u, v):
    n = norm(v)
    a,b = mul(u,(v[0],-v[1]))
    assert a%n == b%n == 0
    return a//n,b//n


def chart(u,v):
    a,b = u
    c,d = v
    raw = norm(v)-norm(u),2*(a*c+b*d),2*(b*c-a*d),norm(u)+norm(v)
    delta = gcd(*raw)
    assert delta in (1,2)
    x,y,z,D = (r//delta for r in raw)
    assert D**2 == x*x+y*y+z*z and 2*norm(v) == delta*(D+x)
    factors = [(2*r,2*s) for r,s in [mul(u,v)]]
    for sign in (-1,1):
        factors.append(tuple(r+sign*s for r,s in zip(mul(v,v),mul(u,u))))
    assert mul(mul(*factors[:2]),factors[2]) == mul(factors[0],tuple(
        r-s for r,s in zip(mul(mul(v,v),mul(v,v)),mul(mul(u,u),mul(u,u)))))
    for (i,j,k),F in zip([(x,y,z),(y,x,z),(z,x,y)],factors):
        assert norm(F) == delta**2*(D**2-i**2)
        assert odd(gcd(*F)) == odd(gcd(D,i)*gcd(j,k))
    return (x,y,z,D),delta,factors


def grid():
    ct = Counter()
    for a,b,c,d in product(range(-6,7),repeat=4):
        u,v = (a,b),(c,d)
        if not (0 < norm(u) < norm(v)) or not (a*c+b*d)*(b*c-a*d):
            continue
        if norm(gauss_gcd(u,v)) != 1:
            continue
        box,delta,_ = chart(u,v)
        ct[delta] += 1
    assert min(ct[1],ct[2]) > 0
    print("coprime Gaussian charts by scale",dict(ct))


def face_checks(box, K, ii, ct):
    x,y,z,D = box
    U,V = (y,z),(D+x,0)
    w = gauss_gcd(U,V)
    u,v = divexact(U,w),divexact(V,w)
    data,delta,fs = chart(u,v)
    assert data == box
    t = (y+ii*z)/(D+x)
    assert abs(t.norm()) < 1
    def as_gauss(z):
        return K(z[0]+ii*z[1])
    F = prod(map(as_gauss,fs))
    assert F == as_gauss(v)**6 * 2*t*(1-t**2)*(1+t**2)
    places = {p for a in (t**4,t**4-1) for p,n in K.fractional_ideal(a).factor() if n}
    assert places - set(K.ideal(F).prime_factors()) == set()
    assert not ZZ(D*D-x*x).is_square()
    for i,j,k,Z in [(y,x,z,fs[1]), (z,x,y,fs[2])]:
        face = ZZ(D*D-i*i).sqrt()
        assert face in ZZ
        mu = ZZ(odd(gcd(D,i)*gcd(j,k))).squarefree_part()
        z0 = as_gauss(Z)
        R = prod(p.norm() for p in K.ideal(z0).prime_factors())
        rho = mu if (mu*z0).is_square() else 2*mu
        assert (rho*z0).is_square()
        assert R <= rho*delta*face
        ct["single face radicals"] += 1
    m = ZZ(odd(gcd(D,y)*gcd(x,z)*gcd(D,z)*gcd(x,y))).squarefree_part()
    z0 = as_gauss(fs[1])*as_gauss(fs[2])
    rho = m if (m*z0).is_square() else 2*m
    assert (rho*z0).is_square()
    assert prod(p.norm() for p in K.ideal(z0).prime_factors()) <= rho*ZZ(z0.norm()).sqrt()
    ct["two face radicals"] += 1


def parity_checks(box,ct):
    x,y,z,D = box
    g,k = isqrt(x*x+z*z),isqrt(x*x+y*y)
    assert g*g == x*x+z*z and k*k == x*x+y*y
    c,v = [QQ(g*k+s*y*z)/D**2 for s in (1,-1)]
    assert c.denominator()*v.denominator() == D**2
    m = (c.numerator()*c.denominator()).squarefree_part()
    E = EllipticCurve(QQ,[-m*m,0])
    def point(r):
        X = m/r
        return E(X, (X**3-m**2*X).sqrt())
    P,V = point(c),point(v)
    A,B = odd(gcd(x,y*z)),odd(gcd(D,y*z))
    d,e = odd(gcd(x,D)),odd(gcd(y,z))
    total = A*B*d*e
    if d>1: ct["nontrivial (x,D)"] += 1
    if e>1: ct["nontrivial (y,z)"] += 1
    for a,b in product(range(-4,5),repeat=2):
        if gcd(a,b)!=1 or a<0 or (a==0 and b<0):
            continue
        R = a*P+b*V
        if not R:
            ct["zero"] += 1
            continue
        s = m/R[0]
        r,q = s.numerator(),s.denominator()
        assert 0 < r < q and (q*q-r*r).is_square()
        w = (q*q-r*r).sqrt()
        if a*b%2:
            assert r%(A*B*e**2)==0 and q%(d**2)==0
            assert q**3 >= total**2
            ct["odd-odd"] += 1
        else:
            assert r%A==0 and q%B==0 and w%e==0
            assert (r*q)%(A*B*d**2)==0
            assert q**3 >= total
            ct["mixed"] += 1


def controls():
    K = QuadraticField(-1,"ii")
    rows = Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]
    ct = Counter()
    for row in rows:
        box = tuple(abs(int(n)) for n in row.split()[:4])
        face_checks(box,K,K.gen(),ct)
        parity_checks(box,ct)
    assert len(rows)==98 and ct["nontrivial (x,D)"] and ct["nontrivial (y,z)"]
    print("two-face controls only",len(rows),dict(ct))


def budgets():
    for t,goal,idx in [(3,Q(19,100),327682),(4,Q(32,100),393218),(9,Q(62,100),720898),(54,Q(926,1000),3670018)]:
        p = t+1
        A = 65536*(t+2)
        assert A+2 == idx
        # K >= 1 and log2 D >= 100000 K. No tower is evaluated.
        effective = (p-3-Q(7*p+1,100000))/(p+1)
        assert effective > goal
        print("parameter",t,"tower index",idx,"lower coefficient",effective,">",goal)
    assert 3*Q(289,5000)**2*100 > 1 and 3*Q(74,1000)**2*64 > 1
    assert Q(289,2500)*9 > 1 and Q(289,5000)*36 > 2
    assert 3*Q(3,20)*9 > 4
    assert 5*Q(62,100)/3>1 and 17*Q(19,100)/3>1
    print("all Gaussian abc controls passed")


if __name__=="__main__":
    grid()
    controls()
    budgets()
