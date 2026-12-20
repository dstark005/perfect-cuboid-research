#!/usr/bin/env python3
"""gen_bricks.py -- generate PRIMITIVE Euler bricks with a prescribed |S_x|, for end-to-end
witness tests of each kernel tier.

Saunderson's family: from a Pythagorean triple p^2+q^2=r^2,
    (x,y,z) = ( p|4q^2-r^2| , q|4p^2-r^2| , 4pqr )
is an Euler brick (x^2+y^2, x^2+z^2, y^2+z^2 all squares).  With (p,q,r)=(3,4,5) it gives the
classical (117,44,240).  We keep only bricks with gcd(x,y,z)=1 (primitive) and report |S_x|
so a witness can be chosen for the light / medium / giant tier.
"""
import math, sys
def issq(v):
    r=math.isqrt(v); return r*r==v
def factor(x):
    fs={};d=3
    while d*d<=x:
        while x%d==0: fs[d]=fs.get(d,0)+1;x//=d
        d+=2
    if x>1: fs[x]=fs.get(x,0)+1
    return fs
def nlegs(x):
    t=1
    for e in factor(x).values(): t*=2*e+1
    return (t-1)//2
out=[]
LIM=int(float(sys.argv[1])) if len(sys.argv)>1 else 10**13
for m in range(2,260):
    for n in range(1,m):
        if (m-n)%2==0 or math.gcd(m,n)!=1: continue
        p=m*m-n*n; q=2*m*n; r=m*m+n*n
        x=p*abs(4*q*q-r*r); y=q*abs(4*p*p-r*r); z=4*p*q*r
        if x==0 or y==0 or z==0: continue
        if x%2==0: continue
        if math.gcd(math.gcd(x,y),z)!=1: continue
        if not(issq(x*x+y*y) and issq(x*x+z*z) and issq(y*y+z*z)): continue
        if x>LIM: continue
        out.append((x,y,z,m,n))
print(f"# primitive Euler bricks found: {len(out)}")
seen=set(); picks={}
for (x,y,z,m,n) in sorted(out):
    if x in seen: continue
    seen.add(x)
    L=nlegs(x)
    tier = 'light' if L<=128 else ('med' if L<=4096 else 'giant')
    if tier not in picks or L>picks[tier][3]:
        picks[tier]=(x,y,z,L,m,n)
for t,(x,y,z,L,m,n) in picks.items():
    c=math.isqrt(y*y+z*z)
    assert c*c==y*y+z*z
    print(f"{t:6s} x={x} y={y} z={z} c={c} |S_x|={L}  (from p,q,r of m,n={m},{n})  "
          f"gcd={math.gcd(math.gcd(x,y),z)} bodydiag_square={issq(x*x+y*y+z*z)}")
    print(f"       PLANT: --plant {x} {c%(1<<64)} {c>>64}   range [{x-2},{x+2})")
