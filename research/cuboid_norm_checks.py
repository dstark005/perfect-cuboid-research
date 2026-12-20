"""Polynomial checks, small rational descent, and moving-prime tests.
No earlier cuboid or rank sieve is repeated.
"""
from fractions import Fraction as Q
from collections import Counter
from math import gcd,isqrt
from itertools import product
from sympy import I,Symbol,expand,cancel,discriminant,resultant,fraction,factor_list,factorint
from cypari2 import Pari

def algebra():
    x=Symbol('x',real=True)
    g=x**8+24*x**7+524*x**6-1400*x**5+886*x**4-408*x**3+748*x**2-136*x+17
    f=x**4+(12+20*I)*x**3+(-10-28*I)*x**2+(-20+12*I)*x+1-4*I
    assert expand(f*f.conjugate())==g
    assert discriminant(g,x)==2**112*17**3
    assert resultant(g,expand(x**8*g.subs(x,1/x)),x)==2**132
    diff=g-x**4*(x*x+3*x+5)*(x*x+4*x-3)
    assert all(k%17==0 for k in expand(diff).as_poly().all_coeffs())
    def norm(a,b):
        return sum(g.coeff(x,j)*a**(2*j)*b**(16-2*j) for j in range(9))
    def k(a,b):return 5*a**4-2*a*a*b*b+b**4
    assert resultant(k(x,1),k(1,x),x)==2**18
    assert expand(k(1+x,1-x)*k(1-x,1+x))==expand(16*((1+x*x)**4+64*x**4))
    dup=lambda t:cancel(4*t*(1-t*t)/(1+t*t)**2)
    F2=dup(x)
    F3=x*(3-6*x**2-x**4)**2/(1+6*x*x-3*x**4)**2
    F4=dup(F2)
    F5=cancel(((F3-F2)/(1+F3*F2))**2/x)
    F7=cancel(((F4-F3)/(1+F4*F3))**2/x)
    N4,D4=fraction(cancel(1-x*F4))
    N5,D5=fraction(cancel(1-F3*F5))
    assert expand(N4-norm(1,x))==0
    assert expand(65536*N5-(1-x*x)*norm(1+x,1-x)*norm(1-x,1+x))==0
    # Independent direct proof at 4:3 and 7:1 using only resultants.
    for v,odd in [(1-F4*F3,False),(1-F7*x,True)]:
        N,D=fraction(cancel(v/(1-x*x) if odd else v))
        H=expand(k(1+x,1-x)/4) if odd else k(x,1)
        J=cancel(N/H)
        assert J.is_polynomial(x)
        assert set(factorint(abs(resultant(H,J,x))))<={2,5}
        assert (H.as_poly().LC(),J.as_poly().LC())==((1,1) if odd else (5,5))
        assert all(e%2==0 for _,e in factor_list(D)[1]) and factor_list(D)[0]==1
        print("base 5 resultant",('7:1' if odd else '4:3'),factorint(abs(resultant(H,J,x))))
    print('base 17 identities, discriminant and reciprocal resultant passed')

def rational():
    for d in (1,5):
        b=-16*d**2
        for q in (-10,-5,-2,2,5,10):
            if b%q:continue
            modulus=25 if abs(q)==5 else 16
            sq={a*a%modulus for a in range(modulus)}
            assert not any((q*s**4+4*d*s*s*t*t+(b//q)*t**4)%modulus in sq
               for s,t in product(range(modulus),repeat=2) if gcd(s,t,modulus)==1)
        orders=[1+sum((y*y-X*(X*X-2*d*X+5*d*d))%p==0 for y,X in product(range(p),repeat=2))
                for p in (3,7,11,13)]
        assert orders==([6,6,12,12] if d==1 else [2,10,12,16])
        print('rational twist',d,'orders at 3 7 11 13',orders)
    for a,b in product(range(32),repeat=2):
        if a%2==0:continue
        v=a**6+(-11+10*I)*a**4*b**2+(7-4*I)*a*a*b**4+(3+2*I)*b**6
        r,i=v.as_real_imag()
        if b%2:assert r%32==0 and i%32==8
        else:assert r%4==1 and i%4==0
    print('dyadic norm-13 cases passed')

def controls():
    gp=Pari()
    hist=Counter()
    # Each entry is a primitive triangle leg p/q. No face is assumed square.
    # Compare only odd exponents away from 2 and the selected prime.
    for P,Q0 in [(3,5),(4,5),(5,13),(12,13),(8,17),(15,17),(20,29),(21,29),
                 (24,25),(40,41),(60,61),(80,89),(84,85),(120,169)]:
        s=Q(P,Q0)
        assert isqrt(Q0*Q0-P*P)**2==Q0*Q0-P*P
        m=1
        for p,e in factorint(P*Q0).items():
            if e%2:m*=p
        E=gp.ellinit([0,0,0,-m*m,0])
        X=m/s
        Y2=X**3-m*m*X
        Y=Q(isqrt(Y2.numerator),isqrt(Y2.denominator))
        assert Y*Y==Y2
        W=gp('[%s,%s]'%(X,Y))
        pts=[None]+[tuple(Q(int(t.numerator()),int(t.denominator())) for t in E.ellmul(W,j)) for j in range(1,58)]
        vals=[None]+[m/w[0] for w in pts[1:]]
        def face(a,b):return 1-vals[a]*vals[b]
        for l,even,odd in [(5,(2,1),(3,1)),(13,(3,2),(5,1)),(17,(4,1),(5,3))]:
            for role,(r,t) in enumerate([even,odd]):
                N=face(r,t)
                # In each case there must be an odd obstructing prime outside 2,l.
                primes=[p for p,e in factorint(N.numerator,limit=5000).items()
                        if p not in (2,l) and e%2 and p<5000]
                assert all(p>=2*l and p%4==1 for p in primes)
                if not primes:continue
                for a in range(2,len(vals)):
                    for b in range(1,a):
                        n=a*a+b*b
                        if gcd(a,b)>1 or n%l or (n%2==0)!=bool(role) or (a,b)==(r,t):continue
                        T=face(a,b)
                        for p in primes:
                            # The change in parity depends on the selected
                            # prime over p. Track that sign via the ordinates.
                            h=0
                            u=T.numerator*T.denominator
                            while u%p==0:u//=p;h+=1
                            v=0
                            j=n
                            while j%p==0:j//=p;v+=1
                            signed=b if (r*b-a*t)%l==0 else -b
                            assert (r*signed-a*t)%l==0 and (a*r+signed*t)%l==0
                            xr,yr=pts[r]
                            xt,yt=pts[t]
                            root=-m*m*yr/(xr*xr*yt)
                            imag=root.numerator*pow(root.denominator,-1,p)%p
                            assert (imag*imag+1)%p==0
                            change=v if (a+signed*imag)%p==0 else 0
                            assert (h-change)%2==1,(P,Q0,l,r,t,a,b,p,h,v)
                            hist[l]+=1
                            if v:hist['with prime in quotient']+=1
                            if change%2:hist['parity flipped']+=1
                            elif v%2:hist['other orientation']+=1
    print('moving-prime comparisons',dict(hist))
    assert hist['parity flipped'] and all(hist[t] for t in (5,13,17))
if __name__=='__main__':
    assert __debug__
    algebra()
    rational()
    controls()
