#!/usr/bin/env python3
"""Prepare rank>=2 collision witnesses for the GPU lattice search.
For a triangle with area A and area class d, A = d*s^2; scaling it to area exactly d puts it on
E_d : y^2 = x^3 - d^2 x at  P = (d(a+c)/b, 2d^2(a+c)s/b^2).  s <= M^2 fits u64, and the kernel
recovers d mod p as A*(s^2)^-1, so nothing big has to cross the boundary."""
import sys
from math import gcd, isqrt
def sf_of(v):
    d=1; f=2
    while f*f<=v:
        if v%f==0:
            e=0
            while v%f==0: v//=f; e+=1
            if e&1: d*=f
        f+=1 if f==2 else 2
    return d*(v if v>1 else 1)
seen=set(); out=[]
for ln in sys.stdin:
    if not ln.startswith('C '): continue
    _,m1,n1,m2,n2,d = ln.split(); m1,n1,m2,n2,d = int(m1),int(n1),int(m2),int(n2),int(d)
    key=(m1,n1,m2,n2)
    if key in seen: continue
    seen.add(key)
    A1=m1*n1*(m1*m1-n1*n1); A2=m2*n2*(m2*m2-n2*n2)
    q1,q2 = A1//d, A2//d
    s1,s2 = isqrt(q1), isqrt(q2)
    if s1*s1!=q1 or s2*s2!=q2 or A1%d or A2%d:
        print(f"# skip ({m1},{n1})x({m2},{n2}): area class inconsistent", file=sys.stderr); continue
    # verify both really sit on E_d with area d
    from fractions import Fraction as F
    for (m,n,s) in ((m1,n1,s1),(m2,n2,s2)):
        a,b,c = m*m-n*n, 2*m*n, m*m+n*n
        x = F(d*(a+c), b); y = F(2*d*d*(a+c)*s, b*b)
        assert y*y == x**3 - F(d)**2*x, f"point not on E_{d} for ({m},{n})"
    out.append((m1,n1,m2,n2,s1,s2))
print(f"# verified {len(out)} rank>=2 witnesses, both points exactly on E_d", file=sys.stderr)
for r in out: print("W %d %d %d %d %d %d"%r)
