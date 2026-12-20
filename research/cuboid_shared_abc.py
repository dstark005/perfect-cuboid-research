"""Sage audit of the shared Gaussian twists and six core pairs.
Archived rows have only two faces. Their tested twist includes the missing
face's square class. Formal local tests use a split or inert odd prime.
"""
from collections import Counter
from fractions import Fraction as Q
from math import gcd, prod, isqrt
from pathlib import Path
from sage.all import ZZ, QQ, QuadraticField, Qp
from cuboid_gaussian_abc import gauss_gcd, odd
K = QuadraticField(-1, "ii")
ii = K.gen()


def norm(w):
    return ZZ(K(w).norm())


def common(a, b):
    def pair(z):
        return tuple(int(v) for v in K(z).list())
    c,d = gauss_gcd(pair(a),pair(b))
    return K(c+d*ii)


def radnorm(z):
    return prod(p.norm() for p in K.ideal(z).prime_factors())


def sign_test(x, y, z, D, g, k, f2, N, v, T, S, A, B, sign, ct):
    C = g*k+y*z
    a0,b0 = D*(C+sign*x**2),x*(D**2+sign*C)
    assert a0*b0 == D*x*C*(g+sign*k)**2
    assert a0**2-b0**2 == 2*C*y*z*f2
    a,b = B*S+sign*A*T,B*T+sign*A*S
    assert a and b and a**2 != b**2 and a*b0 == b*a0
    assert a**2-b**2 == (B**2-A**2)*(S**2-T**2)
    rho = common(a,b)
    a,b = a/rho,b/rho
    assert norm(common(a,b))==1
    F = a*b*(a**2-b**2)
    assert (N*F).is_square()
    w = (N*F).sqrt()
    R = radnorm(F)
    assert norm(w)%R==0
    xi = (a/b)**2
    places = {p for c in (xi,xi-1) for p,e in K.fractional_ideal(c).factor() if e}
    assert prod(p.norm() for p in places) == R
    den = prod(p.norm()**(-e) for p,e in K.fractional_ideal(xi).factor() if e<0)
    assert den == norm(b)**2
    H = max(norm(a),norm(b))
    assert norm(w) <= 2*N*H**2
    if v>1:
        for p,h in ZZ(v).factor():
            for P in K.primes_above(p):
                if not K.ideal(rho).valuation(P):
                    e = K.ideal(F).valuation(P)
                    assert e>=4*h
                    assert K.ideal(w).valuation(P)-1 >= 2*h-1+(N%p==0)
                    ct["fourth powers at Gaussian places"] += 1
                else:
                    assert K.ideal(rho).valuation(P) >= 2*h
                    ct["cancellations at Gaussian places"] += 1
    return norm(rho), R, norm(w), H


def examine(box, imag, ct):
    x,y,z,D = map(ZZ,box)
    g,k = ZZ(x*x+z*z).sqrt(), ZZ(x*x+y*y).sqrt()
    f2 = y*y+z*z
    assert g in ZZ and k in ZZ and not f2.is_square()
    N = ZZ(2*x*y*z*D*f2).squarefree_part()
    G = odd(prod(gcd(a,b) for j,a in enumerate(box) for b in box[:j]))
    # Targeting gcd(x,D) uses (X,Y,Z,D')=(y,x,iD,-iz).
    if imag:
        X,Y,Z,d = K(y),K(x),ii*D,-ii*z
        g = ii*g
        F2 = -f2
        u,v = odd(gcd(y,z)),odd(gcd(x,D))
    else:
        X,Y,Z,d = map(K,box)
        F2 = f2
        u,v = odd(gcd(x,D)),odd(gcd(y,z))
    assert X**2+Y**2+Z**2 == d**2
    assert X**2+Z**2==g**2 and X**2+Y**2==k**2 and Y**2+Z**2==F2
    assert X*Y*Z*d==x*y*z*D
    t = QQ(X*d/(g*k+Y*Z))
    assert 1/t-t == 2*Y*Z/(X*d)
    T,S = t.numerator(),t.denominator()
    A,B = X/u,d/u
    assert T and S and A and B and T**2!=S**2
    C = G//(u*v)
    assert C*u*v==G and max(T**2,S**2)*C <= 2*D**2
    assert abs(T*S)*gcd(isqrt(norm(X*d)),2*isqrt(norm(Y*Z))) == isqrt(norm(X*d))
    assert max(norm(A), norm(B))*u**2 <= D**2
    rows = [sign_test(X,Y,Z,d,g,k,F2,N,v,T,S,A,B,s,ct) for s in [1,-1]]
    rv = prod(p for p,_ in ZZ(v).factor())
    gain = v**2//rv*gcd(v,N)
    assert gain%v==0
    assert prod(row[0] for row in rows)%v**4==0
    assert prod(row[2] for row in rows)%(gain**2*prod(row[1] for row in rows))==0
    assert prod(row[3] for row in rows)*(G*u*v)**2 <= 64*D**8
    ct["complex" if imag else "real"] += 1
    if gain>v:
        ct["strict gain"] += 1


def archived():
    ct = Counter()
    data=Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]
    for row in data:
        box=tuple(abs(int(n)) for n in row.split()[:4])
        for imag in (False,True):
            examine(box,imag,ct)
    assert len(data)==98
    assert ct["fourth powers at Gaussian places"]==ct["cancellations at Gaussian places"]>0
    print("modified twists on archived incomplete boxes",dict(ct))


def local():
    ct = Counter()
    # Exact local square roots to 160 p-adic digits, valuation tests
    # only if the precision guarantees the comparison.
    for p in [3,5,7,11,13,17,29,41,73]:
        F = Qp(p,prec=160)
        for h in [1,2,4,9]:
            for excess in [0,1,2,3,5]:
                for z0 in [1,2,3,5,7,8,12,32]:
                    if not z0%p:
                        continue
                    x,y,z = F(1), F(p)**h,F(p)**(h+excess)*z0
                    f2 = y*y+z*z
                    if not f2.is_square():
                        continue
                    d = (1+f2).sqrt()
                    g0,k0 = (1+z*z).sqrt(), (1+y*y).sqrt()
                    for sg in [1,-1]:
                        for sk in [1,-1]:
                            g,k = sg*g0,sk*k0
                            t,r = x*d/(g*k+y*z),x/d
                            assert t.valuation()==0 and r.valuation()==0
                            costs=[]
                            for s in [1,-1]:
                                a,b = 1+s*r*t,t+s*r
                                assert min(a.precision_absolute(),b.precision_absolute())>10*h
                                j = min(a.valuation(),b.valuation())
                                costs.append(j)
                                if j:
                                    assert j>=2*h
                                else:
                                    U = a/b
                                    e=(U**2-1).valuation()
                                    assert 4*h+excess<=e<(U**2-1).precision_absolute()
                                    assert e%2==excess%2
                                    assert (e+e%2)//2-1 >= 2*h-1+excess%2
                                    ct["ramified class" if e%2 else "even class"] += 1
                                    if e>4*h+excess: ct["extra face order"]+=1
                            assert sorted(costs)[0]==0 and max(costs)>=2*h
    print("local signed configurations",dict(ct))
    assert ct["ramified class"] and ct["extra face order"]


def check_budgets():
    for q,goal,index in [(38,Q(1,1000),2490370),(144,Q(124,1000),9437186),
                         (1024,Q(16,100),67108866)]:
        assert (q*65536+2)==index
        g=Q(q-4,q)-Q(7*q-6,100000*q)
        lower=((q+16)*g-48-Q(18*q+24,100000))/(6*q)
        upper=Q(24*q+48,13*q+16)+Q(18*q+24,100000*(13*q+16))
        assert lower>goal
        if q==144:
            assert upper<Q(186,100) and g>Q(972,1000)
        print("q",q,"tower index",index,"lower log N / log D",lower,">",goal)
    assert Q(124,1000)>Q(8,65)
    assert 68+400*(32*10000**2)**2<10**22
    assert 640*1710*(500*65**3)**4<10**40
    print("all shared abc controls passed")


if __name__=="__main__":
    archived()
    local()
    check_budgets()
