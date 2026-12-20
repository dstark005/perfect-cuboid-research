#!/usr/bin/env python3
"""fiber_math.py -- exact verification of the master-tuple identities and the projective wheel,
before any of it goes into a GPU kernel.

C1: for coprime opposite-parity (a,b),(m,n):
    U1=a^2-b^2, V1=2ab, W1=a^2+b^2 ; U2=m^2-n^2, V2=2mn, W2=m^2+n^2 ; g=gcd(U1,U2)
    X=U1U2/g, Y=V1U2/g, Z=U1V2/g   ->  X^2+Y^2 and X^2+Z^2 are ALWAYS squares.
C2: the remaining two conditions are that
    P*(a,b) = V2^2 b^4 + (4U2^2-2V2^2) a^2 b^2 + V2^2 a^4      is a square   (<=> Y^2+Z^2 square)
    Q*(a,b) = W2^2 b^4 + 2(U2^2-V2^2) a^2 b^2 + W2^2 a^4       is a square   (<=> X^2+Y^2+Z^2 square)
ask-math's identity:  P* = g^2 (Y^2+Z^2) / ??? -- verified numerically below.
"""
import math, sys, random
def issq(v):
    if v<0: return False
    r=math.isqrt(v); return r*r==v
def tup(a,b,m,n):
    U1,V1,W1=a*a-b*b,2*a*b,a*a+b*b
    U2,V2,W2=m*m-n*n,2*m*n,m*m+n*n
    g=math.gcd(U1,U2)
    X,Y,Z=U1*U2//g, V1*U2//g, U1*V2//g
    return X,Y,Z,U2,V2,W2,g
def Pstar(a,b,U2,V2): return V2*V2*b**4 + (4*U2*U2-2*V2*V2)*a*a*b*b + V2*V2*a**4
def Qstar(a,b,U2,V2,W2): return W2*W2*b**4 + 2*(U2*U2-V2*V2)*a*a*b*b + W2*W2*a**4

random.seed(5)
print("== C1 identity check on random tuples ==")
bad=0; tot=0
for _ in range(4000):
    a=random.randrange(2,400); b=random.randrange(1,a)
    m=random.randrange(2,400); n=random.randrange(1,m)
    if math.gcd(a,b)!=1 or (a-b)%2==0: continue
    if math.gcd(m,n)!=1 or (m-n)%2==0: continue
    X,Y,Z,U2,V2,W2,g=tup(a,b,m,n); tot+=1
    if not(issq(X*X+Y*Y) and issq(X*X+Z*Z)): bad+=1
print(f"  {tot-bad}/{tot} tuples have X^2+Y^2 and X^2+Z^2 square  ({'OK' if bad==0 else 'FAIL'})")

print("== C2: P* square <=> Y^2+Z^2 square ; Q* square <=> X^2+Y^2+Z^2 square ==")
bad=0; tot=0; hits=0
for _ in range(20000):
    a=random.randrange(2,200); b=random.randrange(1,a)
    m=random.randrange(2,200); n=random.randrange(1,m)
    if math.gcd(a,b)!=1 or (a-b)%2==0: continue
    if math.gcd(m,n)!=1 or (m-n)%2==0: continue
    X,Y,Z,U2,V2,W2,g=tup(a,b,m,n); tot+=1
    p=issq(Pstar(a,b,U2,V2)); q=issq(Qstar(a,b,U2,V2,W2))
    if p!=issq(Y*Y+Z*Z): bad+=1
    if q!=issq(X*X+Y*Y+Z*Z): bad+=1
    if p: hits+=1
print(f"  {tot} tuples, {bad} equivalence failures ({'OK' if bad==0 else 'FAIL'}); P*-square (Euler brick) hits: {hits}")

print("== the known brick (44,117,240) has master tuple (a,b)=(11,2), (m,n)=(8,5) ==")
X,Y,Z,U2,V2,W2,g=tup(11,2,8,5)
print(f"  X,Y,Z = {X},{Y},{Z}   g={g}")
print(f"  P*(11,2) = {Pstar(11,2,U2,V2)}  square={issq(Pstar(11,2,U2,V2))}  sqrt={math.isqrt(Pstar(11,2,U2,V2))}")
print(f"  Q*(11,2) = {Qstar(11,2,U2,V2,W2)}  square={issq(Qstar(11,2,U2,V2,W2))}")

print("== projective wheel: for l in {7,11,19} with l nmid U2 V2 W2, must l | a b (a^2-b^2)? ==")
for l in (5,7,11,13,19,23):
    ok=True; tested=0; viol=0
    for m in range(2,60):
        for n in range(1,m):
            if math.gcd(m,n)!=1 or (m-n)%2==0: continue
            U2,V2,W2=m*m-n*n,2*m*n,m*m+n*n
            if (U2*V2*W2)%l==0: continue
            tested+=1
            # enumerate P^1(F_l): t = a/b, plus infinity
            for t in list(range(l))+['inf']:
                if t=='inf': P=V2*V2%l; Q=W2*W2%l         # b=0 -> a=1
                else:        P=(V2*V2*pow(t,4,l)+(4*U2*U2-2*V2*V2)*t*t+V2*V2)%l; Q=(W2*W2*pow(t,4,l)+2*(U2*U2-V2*V2)*t*t+W2*W2)%l
                sq=set((z*z)%l for z in range(l))
                if P%l in sq and Q%l in sq:
                    deg = (t=='inf') or (t%l==0) or (t%l==1%l) or (t%l==(l-1)%l)
                    if not deg: viol+=1; ok=False
    print(f"  l={l:3d}: fibers tested {tested:4d}  non-degenerate passing classes: {viol}  -> "
          f"{'WHEEL HOLDS (only t=0,+-1,inf pass)' if viol==0 else 'wheel does NOT hold'}")
