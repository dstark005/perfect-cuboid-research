"""Exact symbolic identities and cancellation controls, separate from rank checks."""
from collections import Counter
from fractions import Fraction as Q
from math import gcd,isqrt
from sympy import I,Symbol,cancel,expand,resultant
from cypari2 import Pari

def identities():
    x=Symbol("x",real=True)
    def f(z):
        return z**3+(-11+10*I)*z**2+(7-4*I)*z+3+2*I
    def F(a,b):
        return a**6+(-11+10*I)*a**4*b**2+(7-4*I)*a**2*b**4+(3+2*I)*b**6
    def norm(r):
        return expand(r*r.conjugate())
    f2=4*x*(1-x*x)/(1+x*x)**2
    f3=x*(3-6*x*x-x**4)**2/(1+6*x*x-3*x**4)**2
    f5=cancel((f3-f2)**2/(x*(1+f3*f2)**2))
    D=(5*x**4-2*x**2+1)*(x**8-12*x**6-26*x**4+52*x**2+1)
    assert cancel((1-x*f2)*(1+x**2)**2-(1-x**2)**2-4*x**4)==0
    assert cancel((1-x*f3)*(1+6*x**2-3*x**4)**2/(1-x*x)-(1+x*x)**4-64*x**4)==0
    assert cancel((1-f2*f3)*((1+x*x)*(1+6*x*x-3*x**4))**2-norm(F(1,x)))==0
    assert cancel((1-x*f5)*D**2/(1-x*x)-norm(F(1-x,1+x)*F(1+x,1-x))/4096)==0
    rev=cancel(f(1/x)*x**3)
    res=[resultant(f(x),g,x) for g in (f(x).conjugate(),rev,rev.conjugate())]
    assert res==[262144*I,524288*(1+I),-262144],res
    for a in range(16):
        for b in range(16):
            if (a|b)%2==0:continue
            r,i=F(a,b).as_real_imag()
            if (a+b)%2:assert r%2==1 and i%2==0
            else:assert r%16==0 and i%16==8
    print("identities 2:1 3:1 3:2 5:1 passed, resultants",res,"and all parity classes passed")

def sq(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator

def controls():
    gp=Pari()
    hist=Counter()
    for m,G in [(5,"[-4,6]"),(6,"[-3,9]"),(7,"[25,120]"),(13,"[-36/25,1938/125]"),
                (21,"[-3,36]"),(23,"[42025/289,8506680/4913]")]:
        E=gp.ellinit([0,0,0,-m*m,0])
        G=gp(G)
        assert E.ellisoncurve(G)
        for W in [G]+[E.elladd(G,[t,0]) for t in (0,m,-m)]+[E.ellmul(G,2)]:
            if not sq(Q(str(W[0]))):continue
            hist['base points']+=1
            vals=[None]+[m/Q(str(E.ellmul(W,j)[0])) for j in range(1,13)]
            x=vals[1]
            assert 0<x<1 and sq(1-x*x)
            assert vals[2]==4*x*(1-x*x)/(1+x*x)**2
            assert vals[3]==x*(3-6*x*x-x**4)**2/(1+6*x*x-3*x**4)**2
            assert vals[5]==(vals[3]-vals[2])**2/(x*(1+vals[2]*vals[3])**2)
            for n in range(2,len(vals)):
                for j in range(1,n):
                    d=gcd(n,j)
                    a,b=vals[n],vals[j]
                    if (a.denominator*b.denominator)%2==0 or not sq((1+a)*(1+b)):continue
                    C=gcd(a.numerator,b.denominator)*gcd(b.numerator,a.denominator)
                    assert gcd(C,2*m)==1 and vals[d].denominator%C==0
                    if ((n//d)*(j//d))%2:
                        assert C==1
                        hist['both odd']+=1
                    elif C>1:hist['nontrivial cancellation']+=1
                    assert (a*b).denominator*C==a.denominator*b.denominator
                    hist['pairs']+=1
    assert hist['nontrivial cancellation'] and hist['both odd']
    print('cyclic checks on twists 5,6,7,13,21,23',dict(hist))

if __name__=="__main__":
    assert __debug__
    identities()
    controls()
