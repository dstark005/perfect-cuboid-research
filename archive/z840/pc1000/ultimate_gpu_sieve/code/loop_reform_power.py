#!/usr/bin/env python3
"""loop_reform_power.py
(a) COMPLETENESS test: condition (1) alone should be equivalent to "Euler brick".  Every primitive
    Euler brick must therefore arise from some (m,n,c,r,s).
(b) STRENGTH of the necessary filter  sf(r^2+s^2) | 4mn  (from condition (2)).
(c) how sparse the admissible (r,s) set is -- i.e. the algorithmic prize.
"""
import math, sys
from sympy import factorint
def issq(v):
    if v<0: return False
    r=math.isqrt(v); return r*r==v
def sf(v):
    o=1
    for p,e in factorint(v).items():
        if e%2: o*=p
    return o

# ---- (a) every primitive Euler brick must be representable
print("== (a) COMPLETENESS: primitive Euler bricks vs condition (1) ==")
bricks=[]
for M_ in range(2,120):
    for N_ in range(1,M_):
        if (M_-N_)%2==0 or math.gcd(M_,N_)!=1: continue
        p,q,rr=M_*M_-N_*N_,2*M_*N_,M_*M_+N_*N_
        x=p*abs(4*q*q-rr*rr); y=q*abs(4*p*p-rr*rr); z=4*p*q*rr
        if 0 in (x,y,z): continue
        g=math.gcd(math.gcd(x,y),z); x,y,z=x//g,y//g,z//g
        if issq(x*x+y*y) and issq(x*x+z*z) and issq(y*y+z*z): bricks.append(tuple(sorted((x,y,z))))
bricks=sorted(set(bricks))[:12]
def represent(X,Y,Z):
    """try to write the brick as X=2M, Y=m*Delta, Z=n*Delta with m^2+n^2=c^2, Delta=r^2-s^2"""
    for (XX,YY,ZZ) in ((X,Y,Z),(Y,X,Z),(Z,X,Y)):
        if XX%2: continue
        g=math.gcd(YY,ZZ); m,n=YY//g,ZZ//g
        if not issq(m*m+n*n): continue
        c=math.isqrt(m*m+n*n); D=g
        # Delta = r^2-s^2 = (r-s)(r+s) with gcd(r,s)=1
        for e in range(1,math.isqrt(D)+1):
            if D%e: continue
            f=D//e
            if (e+f)%2: continue
            r=(e+f)//2; s=(f-e)//2
            if s<=0 or math.gcd(r,s)!=1 or r<=s: continue
            Mv=XX//2
            if Mv*Mv==r*s*(m*r+n*s)*(n*r+m*s): return (m,n,c,r,s,Mv)
    return None
ok=0
for (X,Y,Z) in bricks:
    rep=represent(X,Y,Z)
    print(f"   brick {(X,Y,Z)}  -> {'(m,n,c,r,s,M)='+str(rep) if rep else 'NOT REPRESENTED'}")
    ok+= rep is not None
print(f"   represented: {ok}/{len(bricks)}")

# ---- (b) the filter on those same bricks
print("\n== (b) does the cuboid filter sf(r^2+s^2) | 4mn reject the Euler bricks? ==")
for (X,Y,Z) in bricks:
    rep=represent(X,Y,Z)
    if not rep: continue
    m,n,c,r,s,Mv=rep; R=r*r+s*s; d=sf(R)
    print(f"   (m,n,c)={(m,n,c)} (r,s)={(r,s)}  R={R} sf(R)={d}  4mn={4*m*n}  divides={4*m*n%d==0}")

# ---- (c) sparsity of the admissible (r,s)
print("\n== (c) SPARSITY: fraction of coprime (r,s), r<=A, with sf(r^2+s^2) | 4mn ==")
for (m,n,c) in [(3,4,5),(20,21,29),(65,72,97),(69,260,269)]:
    for A in (200,600):
        tot=0; good=0
        for r in range(2,A+1):
            for s in range(1,r):
                if math.gcd(r,s)!=1: continue
                tot+=1
                if (4*m*n) % sf(r*r+s*s)==0: good+=1
        print(f"   (m,n,c)={(m,n,c)} A={A}: {good}/{tot} = {good/tot:.6f}   (1 in {tot/max(good,1):.0f})")
