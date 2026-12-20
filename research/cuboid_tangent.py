"""Finite-characteristic controls for the last two Witt slots. Use Sage Python."""
from math import comb, factorial
from sage.all import GF, PolynomialRing, matrix
from gmpy2 import mpz


def iterate(D,f,n):
    for _ in range(n):
        f=D(f)
    return f


def prod_fact(m):
    r=1
    for i in range(1,m+1):r*=factorial(m)//factorial(m-i)
    return r


def controls(p):
    K=GF(p)
    R=PolynomialRing(K,names=('x','y','U','V','Z'))
    x,y,U,V,Z=R.gens()
    dx=lambda f:f.derivative(x)-x**(p-1)*f.derivative(U)
    dy=lambda f:f.derivative(y)-y**(p-1)*f.derivative(V)
    h=U**2*V+x**p*V+y*U**2+Z**p*(V-U)
    assert iterate(dx,h,p)==h.derivative(U)
    assert iterate(dy,h,p)==h.derivative(V)
    assert dx(dy(h))==dy(dx(h))
    for l in [2,3,4]:
        f=x**l+x**2+2*x
        z=f.derivative(x)
        # Tangent derivation after restriction to y=f(x).
        T=lambda H:H.derivative(x)-x**(p-1)*H.derivative(U)-z*f**(p-1)*H.derivative(V)
        hh=h(y=f)
        assert (dx(h)+z*dy(h))(y=f)==T(hh)
        assert iterate(T,hh,p)==hh.derivative(U)+z**p*hh.derivative(V)
        # The lift from an identity modulo g to one modulo g^p.
        for g in (y-f,y**2-f):
            F=x+y+g*(h+U*y**(p-1))
            c=x+y
            gp=g.derivative(y)
            for j in range(1,p):
                F=j*gp*F-g*dy(F)
                c=j*gp*c-g*dy(c)
                assert (F-c)%(g**(j+1))==0 and c%g!=0
            assert (F-c)%g**p==0
        # The second Witt slot of Y-X^l. Its constant combinations can
        # disappear at low derivative orders on g=0, even for a smooth g.
        g=y-x**l
        z=l*x**(l-1)
        carry=-sum((comb(p,i)//p)*y**i*(-x**l)**(p-i) for i in range(1,p))
        slot=V-z**p*U+carry
        assert dy(slot)==-g**(p-1)
        assert all(iterate(dy,slot,i)%g==0 for i in range(1,p))
        assert iterate(dy,slot,p)==1
        # Relative to the lifted tangent Z=z, the top tangent coefficient
        # is a polynomial in one normal coordinate. Use its Wronskian.
        for m in (1,2,3):
            # Take H=U^2*slot^m, forcing tangent multiplicity m.
            candidate=(U**2*slot**m)(V=V+z**p*U)
            B=(V+carry)**m
            assert candidate==U**2*B
            terms=[iterate(dy,B,j) for j in range(m+1)]
            M=matrix(R,[[a.coefficient({V:i}) for i in range(m+1)] for a in terms])
            det=M.det()
            assert det and not det.derivative(V)
            assert det%g==0
            order=m*(m+1)//2
            # For m>1 the determinant has a true common Frobenius factor.
            # These are small g, outside the high degree exclusion.
            assert det==g**((p-1)*order)*prod_fact(m)
            assert any(a%g!=0 for a in component_list(det,p)) == (m==1)
            # Ordinary derivative of the determinant equals the sum of row
            # replacements by the connection, even though dy acts on V.
            for D,t in [(dx,x),(dy,y)]:
                total=R.zero()
                for j in range(m+1):
                    W=matrix(R,M)
                    w=D(terms[j])
                    W.set_row(j,[w.coefficient({V:i}) for i in range(m+1)])
                    total+=W.det()
                assert total==det.derivative(t)
    # A nonlinear direction equation, with a nontrivial extension in z.
    # A=Z^2-x, H=(V^2-x^p U^2)^2 + U^2.  The top T coefficient has
    # N-degree 2 and A-multiplicity 2.  Reduce only after forming it.
    A=Z**2-x
    base=4*x**p*V**2+1
    terms=[iterate(dy,base,i) for i in range(3)]
    det=matrix(R,[[a.coefficient({V:i}) for i in range(3)] for a in terms]).det()
    assert det and det% A != 0
    orig=(V**2-x**p*U**2)**2+U**2
    lift=orig(V=V+Z**p*U)
    assert (lift.coefficient({U:2})-base) % A**p == 0
    assert all(lift.coefficient({U:i}) % A**p == 0 for i in [3,4])
    print('p',p,'3 curved tangencies, 6 scalar lifts, 9 repeated leading roots, 1 quadratic direction')


def component_list(h,p):
    R=h.parent()
    out={}
    for (i,j,a,b,c),t in h.dict().items():
        assert not (a or b or c%p)
        out.setdefault((i%p,j%p),{})[(i//p,j//p,0,0,c//p)] = t
    return [R(v) for v in out.values()]


def params():
    a=mpz(6999950000)
    for _ in range(9):
        a *= ((a+1)*(a+2))//2
    assert a.bit_length()<=650000 and (4*a*a).bit_length()<=1300002
    print('penultimate input bound bits',a.bit_length(),'quadratic bound bits',(4*a*a).bit_length())
    b,k,n=5000000,1300002,530000000
    assert 650000*6+20<b and k==2*650000+2
    assert (k+10)*2000000000+16*k+10<b*n
    assert (k+10)*40000000000000000+10<b*10**17
    r=b*(n+300)
    print('standard and modified log2 log2 K',r*286*1001*4+1,18*r)
    assert r*286*1001*4+10<3100000000000000000000 and 18*r+9<48000000000000000
    # Keep an interval search with the same height ceiling.
    for n in [1250000000]:
        other=1950000*(n+300)
        assert 600000*4000000000+4<1950000*n
        assert 18*other+9+600000<48000000000000000
        assert other*286*1001*4+10+600000<3100000000000000000000


if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for p in [13,17,29,41]:
        controls(p)
    params()
    print('all tangent controls passed')
