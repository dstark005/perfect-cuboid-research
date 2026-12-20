#!/usr/bin/env python3
"""Exact bignum confirmation of cnmod survivors. Modular survival is only a filter; this decides."""
import sys
from fractions import Fraction as F
from math import isqrt
def sq_rat(q):
    if q<0: return False
    return isqrt(q.numerator)**2==q.numerator and isqrt(q.denominator)**2==q.denominator
def dbl(P,A):
    x,y=P; l=(3*x*x-A*A)/(2*y); x3=l*l-2*x; return (x3,l*(x-x3)-y)
def add(P,Q,A):
    (x1,y1),(x2,y2)=P,Q
    if x1==x2: return dbl(P,A)
    l=(y2-y1)/(x2-x1); x3=l*l-x1-x2; return (x3,l*(x1-x3)-y1)
def hyp(P,A):
    x,y=P; return (x*x+A*A)/y
real=0; checked=0
for ln in sys.stdin:
    if not ln.startswith('S '): continue
    _,m,n,mask=ln.split(); m,n,mask=int(m),int(n),int(mask)
    a,b,c=m*m-n*n,2*m*n,m*m+n*n; A=F(a*b,2)
    P1=(A*(a+c)/b, 2*A*A*(a+c)/(b*b)); c1=hyp(P1,A)
    P=P1
    for k in range(1,61):
        if mask>>(k-1)&1 and k>=2:
            ck=hyp(P,A); checked+=1
            val=(c1*ck)**2-16*A*A
            ok=sq_rat(val)
            print(f"  seed=({m},{n}) k={k}: exact SPC square? {ok}")
            if ok:
                real+=1
                print(f"  *** REAL SPC HIT -- PERFECT CUBOID: seed=({m},{n}) k={k} A={A}")
                with open("FOUND_CUBOID_CN","a") as f:
                    f.write(f"SPC HIT (exact) seed=({m},{n}) k={k} A={A}\n")
        P=add(P,P1,A)
print(f"survivors confirmed exactly: {checked} checked, {real} REAL")
sys.exit(2 if real else 0)
