"""Verify the finite partition and rational identities used to prove positivity.
Also check the original and the moving cubic agree on every two-face control.
"""
from fractions import Fraction as Q
from collections import Counter
from itertools import combinations
from math import gcd,isqrt,prod
from pathlib import Path
from sympy import symbols,factor,cancel,discriminant,resultant
from cuboid_mixed_curves import forms,det

def orbit(a):
    return (a,-1/a,(a-1)/(a+1),-(a+1)/(a-1))

def keys(z):return tuple(int(i) for i in z)

def groups():
    all4={''.join(I) for I in combinations('01234567',4)}
    pole=set(i for i in all4 if len(set(i)&set('15'))==1)
    unit=set(i for i in all4 if not set(i)&set('15') and len(set(i)&set('04'))==1)
    groups={'single pole':pole,'one even plus three units':unit,
            'opposite units':set('0234 0247 0346 0467'.split()),
            'reciprocal':{'0145','2367'},
            'same twist':set('0246 0347 1256 1357'.split()),
            'leg':set('0125 0135 1456 1457'.split()),
            'quadratic':set('0156 0157 1245 1345'.split()),
            'square':{'1235','1567'},'fourth':{'1257','1356'}}
    assert set.union(*groups.values())==all4 and sum(map(len,groups.values()))==70
    print('index partition',{k:len(v) for k,v in groups.items()})
    return groups

def symbolic():
    G=groups()
    a,b,R,z=symbols('a b R z')
    lines=[(1,0),(0,1),(1,1),(1,-1),(1,-R),(R,1),(1+R,1-R),(1-R,-1-R)]
    V=[u+a*v for u,v in lines]
    def d(i,j):return det(lines[i],lines[j])
    for name in ['reciprocal','same twist','leg','quadratic','square','fourth']:
        for key in sorted(G[name]):
            i,j,k,l=keys(key)
            r=-d(k,j)*d(i,l);s=-d(l,j)*d(i,k)
            q=cancel(r/s)
            opts=[q,1/q,1-q,1/(1-q),q/(q-1),(q-1)/q]
            ref={'reciprocal':[-R**2],
                 'same twist':[(1-1/R**2)/2],
                 'leg':[R,-R],
                 'quadratic':[t*(1-t)/(1+t) for t in (R,-R)],
                 'square':[(1-R)/(1+R)],
                 'fourth':[(1-((1+t)/(1-t))**2)/2 for t in (R,-R)]}[name]
            assert any(cancel(m-y)==0 for m in opts for y in ref),(name,key)
            twist=factor(prod(V[t] for t in (i,j,k,l)).subs(R,(b-a)/(1+a*b)))
            print(key,name,factor(r),factor(s),twist)
    F=orbit(a)+orbit(b)
    for i in (2,3):
        assert cancel((F[i]-F[i+4])/(a-b)-2/((1+(5-2*i)*a)*(1+(5-2*i)*b)))==0
    A=a**3+2*a+1
    B=2*a**3+a**2+2*a-1
    for key in ['0125','1235','1257']:
        x,y=[F[t] for t in keys(key) if t not in (1,5)]
        H=cancel(F[1]-F[5]-x+y).as_numer_denom()[0]
        J=cancel(F[1]-F[5]+x-y).as_numer_denom()[0]
        print('four',key,factor(H),factor(J))
        if key=='1257':
            assert factor(discriminant(H,b))==-7*a**4-12*a**3-6*a**2-4*a+1
            assert cancel(J/((2*a*b-a+b)*(a*b+a-b+1))) in [1,-1]
            t=a/(2*a+1)
            assert cancel((1-((t-a)/(1+a*t))**2)*(a+1)**4+(a**2-2*a-1)*(3*a**2+2*a+1))==0
            continue
        n,d,den=(a*(a+1),A,2*a+1) if key=='0125' else (a*(a-1)*(a+1),B,a*a+2*a-1)
        assert cancel(H/(b*d-n)) in [1,-1]
        t=cancel(n/d)
        W=cancel((t-a)/(1+a*t))
        print('opposite',factor(1-W**2))
        alt=cancel(-J.subs(b,0)/J.coeff(b)) if J.is_polynomial(b) else None
        print('alternate R',factor((alt-a)/(1+a*alt)))
    C=a**3+2*a*a+1
    N=-a*(a+1)
    H=cancel(F[1]+F[5]-F[0]-F[2]).as_numer_denom()[0]
    assert cancel(H/(b*C-N)) in [1,-1]
    assert cancel((N-a*C)/(C+a*N)+a*(a+2))==0
    assert cancel(1-a**2*(a+2)**2-(1+a)**2*(1-2*a-a**2))==0
    print('four same side',factor(H))
    for Fs in [[C,a**3+a**2-a+1,a**3+3*a**2+a+1,a-1],
               [A,a**3-a**2+a+1,a**3+a**2+3*a+1,a-1],
               [B,a**3+a**2+3*a-1,3*a**3+a**2+a-1,a+1,3*a-1]]:
        rr=[abs(int(resultant(s,t,a))) for s,t in combinations(Fs,2)]
        print('resultants',rr)
        for v in rr:
            assert v
            for p in (2,3):
                while v%p==0:v//=p
            assert v==1
    L=(z-1)**3*(z+3)/(16*z)
    X=-8/(z+1)
    assert cancel((X+2)*(X**4+8*X**3-64*X-128)-(1-L**2)*(256*z/(z+1)**4)**2)==0
    X=-((3-z)/(z+1))**2
    assert cancel(X*(X**2+10*X+1)*(X**2+2*X+9)-(L**2-6*L+1)*(128*z*(z-3)/(z+1)**5)**2)==0

def val(n):
    def v(i):
        assert i
        return (i&-i).bit_length()-1
    return v(n.numerator)-v(n.denominator)

def sq(r):
    return r>0 and all(isqrt(k)**2==k for k in (r.numerator,r.denominator))

def controls():
    cases=Counter()
    count=0
    for line in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        x,y,z,D=map(int,line.split()[:4])
        for y,z in ((y,z),(z,y)):
            s,t=D+isqrt(D*D-z*z),x+isqrt(D*D-y*y)
            f=forms(x,D);L=[u*s+v*t for u,v in f]
            q=[Q(v*s-u*t,h) for (u,v),h in zip(f,L)]
            a,b=[t for t in q if val(t)>0]
            assert set(orbit(a)+orbit(b))==set(q)
            R=(b-a)/(1+a*b)
            assert R in (Q(x,D),-Q(D-x,D+x),Q(D+x,D-x))
            if x%2==0:
                assert R==Q(x,D) and sq(a*b) and sq((1-a*a)*(1-b*b))
            else:
                assert sq(-a*b*(1-a*a)*(1-b*b))
            cases[(x%2,val(a)==val(b))]+=1
            for i,j,k,l in combinations(range(8),4):
                r,h,u=[q[m]-q[i] for m in (j,k,l)]
                m0=L[i]*L[j]*L[k]*L[l]
                r1=-m0*det(f[k],f[j])*det(f[i],f[l])
                r2=-m0*det(f[l],f[j])*det(f[i],f[k])
                scale=Q(s*s+t*t,m0)**2
                assert r1*scale==h*u-r*u and r2*scale==h*u-r*h
                count+=1
    print('controls by (x mod 2, equal depth)',dict(cases),'cubic comparisons',count)
    assert count==13720

if __name__=='__main__':
    symbolic()
    controls()
