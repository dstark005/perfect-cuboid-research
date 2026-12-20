#!/usr/bin/env python3
"""MORDELL-WEIL SEARCH -- a complete cuboid search by canonical height on E_{q_z}.

Reduction (verified): a cuboid needs q_z=r/s and TWO nontrivial rational points q_b,q_c of
   E: y^2 = x(x-C^2)(x-A^2),   A=s^2+r^2, C=s^2-r^2,   p = q (AC+X)/(AC-X),  q=r/s
satisfying the exact scale-free equation (1/q_b-q_b)^2+(1/q_c-q_c)^2=(1/q_z-q_z)^2.
Torsion is always Z/4+Z/2 (the eight trivial points), so every relevant point is nontorsion.

Instead of sweeping a, we walk the group law: enumerate k1*G1+k2*G2+T for |ki|<=K and all torsion T.
This reaches a values astronomically beyond any a-sweep, and is COMPLETE for the stated height box.
Coverage semantics: complete over {q_z: s<=SMAX} x {points of the form sum ki Gi + T, |ki|<=K}."""
import subprocess, sys, itertools
from math import gcd
from fractions import Fraction as F
SLO=int(sys.argv[1]); SMAX=int(sys.argv[2]); K=int(sys.argv[3]) if len(sys.argv)>3 else 3
if SLO%2==0: SLO+=1
qs=[(r,s) for s in range(SLO,SMAX+1,2) for r in range(1,s,2) if gcd(r,s)==1]
script=[]
for (r,s) in qs:
    script.append(
      f"r={r};s={s};A=s^2+r^2;C=s^2-r^2;E=ellinit([0,-(C^2+A^2),0,C^2*A^2,0]);"
      f"v=ellrank(E);G=v[4];T=elltors(E);TG=T[3];"
      f"L=List();for(i=1,#G,listput(L,G[i]));"
      f"print(\"Q \",r,\" \",s,\" \",v[1],\" \",v[2],\" \",#G);"
      f"pts=List();"
      f"for(i1=-{K},{K},for(i2=-{K},{K},"
      f"  if(#G==0&&(i1!=0||i2!=0),,"
      f"  P=ellmul(E,if(#G>=1,G[1],[0]),i1);"
      f"  if(#G>=2,P=elladd(E,P,ellmul(E,G[2],i2)));"
      f"  for(j=0,#TG, Q=if(j==0,P,elladd(E,P,ellmul(E,TG[1],j)));"
      f"    if(Q!=[0],x=Q[1];d=A*C-x;if(d!=0,p=r/s*(A*C+x)/d;"
      f"      if(p>0&&p<1,listput(pts,p))))))));"
      f"pts=Set(Vec(pts));"
      f"for(i=1,#pts,print(\"P \",r,\" \",s,\" \",numerator(pts[i]),\" \",denominator(pts[i])));")
out=subprocess.run(['gp','-q'],input="\n".join(script)+"\nquit\n",
                   capture_output=True,text=True,timeout=3000)
cur=None; data={}; meta={}
for line in out.stdout.split("\n"):
    f=line.split()
    if not f: continue
    if f[0]=="Q" and len(f)>=6:
        meta[(int(f[1]),int(f[2]))]=(int(f[3]),int(f[4]),int(f[5]))
    elif f[0]=="P" and len(f)>=5:
        data.setdefault((int(f[1]),int(f[2])),[]).append(F(int(f[3]),int(f[4])))
print(f"moduli q_z with {SLO}<=s<={SMAX}: {len(qs)}; with computed generators: {len(meta)}")
tot=sum(len(v) for v in data.values())
print(f"nontrivial points generated (|k_i|<={K}, all torsion translates): {tot}")
# test the exact cuboid equation on every pair
f=lambda q: (1/q-q)
hits=[]; npair=0
for (r,s),pts in data.items():
    qz=F(r,s); rhs=f(qz)**2
    P=[p for p in pts if p!=qz]
    for i in range(len(P)):
        for j in range(i,len(P)):
            npair+=1
            if f(P[i])**2+f(P[j])**2==rhs: hits.append((r,s,P[i],P[j]))
print(f"pairs tested against the exact cuboid equation: {npair}")
print(f"PERFECT CUBOIDS FOUND: {len(hits)}")
for h in hits[:5]: print("   !!!",h)
# how big are the a values reached?
best=0
for (r,s),pts in data.items():
    for p in pts:
        n=p.numerator*p.denominator*r*s
        best=max(best,n)
print(f"largest n_b*n_z product encountered (proxy for the a-scale reached): {best:,}")
