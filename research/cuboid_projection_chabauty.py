"""Exact mod p^2 Chabauty differentials for the three rank-at-most-one curves.
Use with cuboid_projection_jac.gp and the argument in cuboid_projection_ranks.md.
"""
from sage.all import QQ, GF, ZZ, PolynomialRing, HyperellipticCurve

R=PolynomialRing(QQ,'x')
x=R.gen()
f=(x+2)*(x**4+8*x**3-64*x-128)
g=x*(x**2+10*x+1)*(x**2+2*x+9)

def tangent(poly,point,p,m,i,target):
    C=HyperellipticCurve(poly)
    P=C.jacobian()(QQ)(C(*point))
    F=GF(p)
    V=HyperellipticCurve(poly.change_ring(F))
    J=V.jacobian()(F)
    U=J(V(*point))
    assert m*U==J(0) and all((m//l)*U!=J(0) for l in ZZ(m).prime_divisors())
    A=i*U
    u,h=A[0],A[1]
    assert u.degree()==2 and u.is_squarefree() and u.gcd(h).degree()==0
    B,D=i*P,(i-m)*P
    for v in [B,D]:
        assert v[0].change_ring(F)==u and v[1].change_ring(F)==h
    diff=((B[0]-D[0])/p).change_ring(F)
    z=u.parent().gen()
    q=(-diff*(2*h*u.derivative()).inverse_mod(u))%u
    def tr(y):return 2*y[0]-u[1]*y[1]
    a,b=tr(q),tr((q*z)%u)
    assert (a,b)==target
    print('p',p,'order',m,'i',i,'u',u,'h',h,'du/p',diff,'direction',a,b)
    bad=[Q for Q in V.points() if (a==0 if Q[2]==0 else a*Q[0]==b)]
    print('points',len(V.points()),'annihilator zeros',bad)
    return V,J,U,bad

def first():
    C=HyperellipticCurve(f)
    J0=C.jacobian()(QQ)
    P=J0(C(-4,16))
    T=J0(C(-2,0))
    assert 3*P+T==J0(C(4,48))
    for p,m,i,v in [(7,30,14,(0,3)),(11,34,15,(5,6))]:
        V,J,U,bad=tangent(f,(-4,16),p,m,i,v)
        assert len(bad)==(1 if p==7 else 0)
        if bad:assert bad[0][2]==0
        W=J(V(-2,0))
        assert W!=(m//2)*U and W!=J(0) and 2*W==J(0)
        order=ZZ(V.frobenius_polynomial()(1))
        assert order==(60 if p==7 else 136)
        # Explicit images for classes nP+jT. Parity is well defined.
        table={str(n*U+j*W):(n,j) for n in range(m) for j in (0,1)}
        assert len(table)==2*m
        print("Jacobian order",order,"index",order//len(table))
        live=[]
        known=[V(-4,16),V(-4,-16),V(4,48),V(4,-48),V(-2,0),V(0,1,0)]
        for Q in V.points():
            k=table.get(str(J(Q) if Q[2] else J(0)))
            if k is None:continue
            if Q in known and Q not in bad:continue
            if Q[2]!=0 and Q[1]==0 and Q not in bad:continue
            live.append((str(Q),k))
        print("remaining discs",live)
        assert live and all(j==(0 if p==7 else 1) for _,(_,j) in live)

def second():
    V,J,U,bad=tangent(g,(-1,8),7,24,10,(5,1))
    assert not bad
    known=[V(0,1,0),V(0,0)]+[V(t,s*y) for t,y in [(-1,8),(-9,72),(1,12)] for s in (1,-1)]
    assert len(set(map(str,known)))==8 and len(V.points())==8
    for t,y in [(-1,8),(-9,72),(1,12),(0,0)]:assert g(t)==y*y
    print("eight distinct rational lifts account for all discs")

def third():
    poly=(x**2-24*x+72)*(x**3-24*x**2+288*x-864)
    V,J,U,bad=tangent(poly,(4,16),5,38,18,(2,4))
    assert not bad and poly(4)==16**2
    assert {int(Q[0]) for Q in V.points() if Q[2]}=={1,3,4}
    for t in [1,3]:
        a=1-12/GF(5)(t)
        assert not (1-2*a-a*a).is_square()
    print("third curve plus conic leaves only infinity and (4,+/-16)")

if __name__=='__main__':
    first()
    second()
    third()
