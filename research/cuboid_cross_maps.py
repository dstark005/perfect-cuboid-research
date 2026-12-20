"""Exact checks for all four types of elliptic factors at a source center."""
from fractions import Fraction as F
from math import gcd, isqrt
import sympy as sp


def symbolic():
    y, a, x, k = sp.symbols("y a x k")
    U, V = 1+y*y, 1+(2*a-y)**2
    W = 4*a*a*U-V
    A,B,C,D,E = sp.Poly(U*W,y).all_coeffs()
    I = 12*A*E-3*B*D+C**2
    J = 72*A*C*E+9*B*C*D-27*A*D**2-27*B**2*E-2*C**3
    z = 36*x+12-24*a*a
    assert sp.expand(z**3-27*I*z-27*J-36**3*x*(x*x+(1-2*a*a)*x+a*a*(1+a*a))) == 0
    for roots,lam in [
        ([0,2*k*k-1,k**4],k**4/(2*k*k-1)),
        ([1,0,(k*k-1)**2],-1/(k*k*(k*k-2)))]:
        x0,x1,x2 = roots
        # For the second order, send the third root to 1.
        if x0:
            x1,x2=x2,x1
        assert sp.cancel((x2-x0)/(x1-x0)-lam)==0
    print("UW Jacobian, shift and both genus-two quotient root triples verified.")


def square(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator


def full_neighbors(roots):
    for e in roots:
        a,b = [e-r for r in roots if r!=e]
        if square(a*b):
            b0=F(isqrt((a*b).numerator),isqrt((a*b).denominator))
            yield sorted([F(0),a+b-2*b0,a+b+2*b0])


def test(p,q):
    u,v,w = (p*p+q*q)//2,(p*p-q*q)//2,p*q
    k = F(u,v)
    assert k*k>2 and u*u-v*v==w*w
    assert gcd(u,v)==gcd(u,w)==gcd(v,w)==1 and v%4==0
    assert gcd(u*u-2*v*v,u*u+v*v)==1
    assert not square(u*u-2*v*v) and not square(u*u+v*v)
    assert not square(u*w)
    C = [F(2)-k*k,F(0),F(2)-1/k**2]
    assert not list(full_neighbors(C))
    for roots,t in [
        ([F(0),2*k*k-1,k**4],F(v*v,4*u*w)),
        ([F(0),F(1),(k*k-1)**2],F(v*w,u*u-2*v*v))]:
        assert not square((roots[2]-roots[1])/(roots[1]-roots[0]))
        (neighbor,)=list(full_neighbors(roots))
        A,B,C = neighbor
        h = (C-B)/(B-A)
        assert 4*t*t in (h,1/h)
        assert t.denominator%2 and not square(t.denominator)
        assert (1/(4*t)).denominator%2==0


if __name__=="__main__":
    symbolic()
    count=0
    for q in range(1,500,2):
        for p in range(q+2,2*q+1,2):
            if gcd(p,q)>1 or p%3==0 or q%3==0:
                continue
            test(p,q)
            count+=1
    print(count,"positive parameter controls, both neighboring denominators excluded.")
    print("The controls use abstract successful ratios and assume no perfect cuboid.")
