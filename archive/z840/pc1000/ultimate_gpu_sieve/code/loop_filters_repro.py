#!/usr/bin/env python3
"""loop_filters_repro.py -- INDEPENDENT reproduction of the research loop's measured filter table
(loop_control/GLOBAL_FRONTIER.md, "FILTER STRENGTHS, MEASURED PROPERLY").

Loop's claim: over 157 solutions of condition (1) with U<=35, r<500 (255 primitive directions),
  condition (4) `sf(R) | rad(2mn)` rejects 151;
  the square-class predicate, shown equivalent to `R/gcd(R,2mn)` being a perfect square, rejects 152;
  4 survive everything.

Condition (1):  r*s*(m*r+n*s)*(n*r+m*s) = M^2,  m^2+n^2=c^2 primitive, gcd(r,s)=1, r>s>0.
Condition (2):  R*Q = N^2 with R=r^2+s^2, Q=A^2+B^2  (equivalently c^2(r^2-s^2)^2+4M^2=N^2).
"""
import math, sys
from sympy import factorint
def issq(v):
    if v<0: return False
    t=math.isqrt(v); return t*t==v
def sf(v):
    o=1
    for p,e in factorint(v).items():
        if e%2: o*=p
    return o
def rad(v):
    o=1
    for p in factorint(v): o*=p
    return o

UMAX=int(sys.argv[1]) if len(sys.argv)>1 else 35
RMAX=int(sys.argv[2]) if len(sys.argv)>2 else 500
dirs=[]
for u in range(2,UMAX+1):
    for v in range(1,u):
        if (u-v)%2==0 or math.gcd(u,v)!=1: continue
        m,n,c=u*u-v*v,2*u*v,u*u+v*v
        dirs.append((m,n,c))
print(f"# primitive directions with U<={UMAX}: {len(dirs)}")
sols=[]
for (m,n,c) in dirs:
    for r in range(2,RMAX):
        for s in range(1,r):
            if math.gcd(r,s)!=1: continue
            P=r*s*(m*r+n*s)*(n*r+m*s)
            if issq(P): sols.append((m,n,c,r,s,math.isqrt(P)))
print(f"# solutions of condition (1) with r<{RMAX}: {len(sols)}")
f4=0; fsq=0; fc_rs=0; fc_R=0; surv=[]
for (m,n,c,r,s,M) in sols:
    R=r*r+s*s; A=m*r+n*s; B=n*r+m*s; Q=A*A+B*B
    ok4  = rad(2*m*n) % sf(R) == 0                        # condition (4)
    oksq = issq(R // math.gcd(R, 2*m*n))                  # square-class predicate
    # c-support: for every p|c, v_p(rs) even  (from (1) alone) and v_p(R) even (needs (2))
    okc_rs = all(factorint(r*s).get(p,0)%2==0 for p in factorint(c))
    okc_R  = all(factorint(R).get(p,0)%2==0 for p in factorint(c))
    f4  += not ok4
    fsq += not oksq
    fc_rs += not okc_rs
    fc_R  += not okc_R
    if ok4 and oksq and okc_rs and okc_R: surv.append((m,n,c,r,s,M,R,Q))
print(f"\n  condition (4)  sf(R) | rad(2mn)          rejects {f4:4d} / {len(sols)}")
print(f"  square class   R/gcd(R,2mn) is a square  rejects {fsq:4d} / {len(sols)}")
print(f"  c-support (r,s half, from (1) alone)     rejects {fc_rs:4d} / {len(sols)}")
print(f"  c-support (R half, needs (2))            rejects {fc_R:4d} / {len(sols)}")
print(f"  SURVIVE EVERYTHING                       {len(surv)}")
for t in surv:
    m,n,c,r,s,M,R,Q=t
    print(f"    (m,n,c)={(m,n,c)} (r,s)={(r,s)} M={M} R={R} Q={Q} R*Q square={issq(R*Q)}")
