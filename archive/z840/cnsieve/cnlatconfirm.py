#!/usr/bin/env python3
"""Exact bignum confirmation of cnlat lattice survivors, with the frontier-mandated similarity
filter: C403 says the half-hypotenuse H is a COMPLETE similarity invariant, so two lattice points
give the same triangle iff their hypotenuses are equal.  Filter by that invariant, never by a list."""
import sys
from fractions import Fraction as F
from math import isqrt, gcd
def sq_rat(q):
    if q<0: return False
    return isqrt(q.numerator)**2==q.numerator and isqrt(q.denominator)**2==q.denominator
def dbl(P,d):
    x,y=P
    if y==0: return None
    l=(3*x*x-d*d)/(2*y); x3=l*l-2*x; return (x3,l*(x-x3)-y)
def add(P,Q,d):
    if P is None: return Q
    if Q is None: return P
    (x1,y1),(x2,y2)=P,Q
    if x1==x2: return dbl(P,d) if y1==y2 else None
    l=(y2-y1)/(x2-x1); x3=l*l-x1-x2; return (x3,l*(x1-x3)-y1)
def mul(k,P,d):
    if k==0: return None
    neg=k<0; k=abs(k); R=None; B=P
    while k:
        if k&1: R=add(R,B,d)
        B=dbl(B,d); k>>=1
        if B is None: break
    if R and neg: R=(R[0],-R[1])
    return R
def hyp(P,d):
    x,y=P
    if y==0: return None
    return (x*x+d*d)/y
wits=[]
for ln in open(sys.argv[1]):
    if ln.startswith('W '):
        _,m1,n1,m2,n2,s1,s2=ln.split(); wits.append(tuple(map(int,(m1,n1,m2,n2,s1,s2))))
real=0; checked=0; degen=0
for ln in sys.stdin:
    if not ln.startswith('L '): continue
    _,wi,a,b=ln.split(); wi,a,b=int(wi),int(a),int(b)
    m1,n1,m2,n2,s1,s2=wits[wi]
    A1=m1*n1*(m1*m1-n1*n1)
    d=A1//(s1*s1)
    a1,b1,c1=m1*m1-n1*n1,2*m1*n1,m1*m1+n1*n1
    a2,b2,c2=m2*m2-n2*n2,2*m2*n2,m2*m2+n2*n2
    P1=(F(d*(a1+c1),b1), F(2*d*d*(a1+c1)*s1,b1*b1))
    P2=(F(d*(a2+c2),b2), F(2*d*d*(a2+c2)*s2,b2*b2))
    R=add(mul(a,P1,F(d)),mul(b,P2,F(d)),F(d))
    if R is None: continue
    h1=hyp(P1,F(d)); hR=hyp(R,F(d))
    if hR is None: continue
    checked+=1
    if abs(hR)==abs(h1):                    # C403: equal hypotenuse <=> SAME similarity class
        degen+=1; continue                  # (C3) violated -- not a distinct triangle
    val=(h1*hR)**2-16*F(d)**2
    if sq_rat(val):
        real+=1
        print(f"*** REAL SPC HIT: witness {wi} ({m1},{n1})x({m2},{n2}) a={a} b={b} d={d}")
        with open("FOUND_CUBOID_CN","a") as f:
            f.write(f"LATTICE SPC HIT witness=({m1},{n1})x({m2},{n2}) a={a} b={b} d={d}\n")
print(f"checked {checked}; degenerate (same similarity class, C3 fails) {degen}; REAL SPC hits {real}")
sys.exit(2 if real else 0)
