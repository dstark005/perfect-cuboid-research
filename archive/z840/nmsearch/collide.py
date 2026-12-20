#!/usr/bin/env python3
"""TARGETED HUNT for a counterexample to (U''):
   distinct points q_b != q_c of E_{q_z}, positive lifts, satisfying LINK*, with P_b+P_c nontorsion.

G1 proved LINK* => v_l(n_b)=v_l(n_c) for every l NOT dividing n_z, i.e. n_b^(z') = n_c^(z').
That COLLISION is the binding constraint (all 34 admissible configs have n^(z')=1; G1's diagonal
counterexample has n^(z')=1417).  So: enumerate many points per curve, bucket them by n^(z'),
and report every collision between DISTINCT points -- then test full LINK* and the group relation.

Usage: collide.py SLO SHI K"""
import subprocess, sys, collections
from fractions import Fraction as F
from math import gcd
from functools import reduce
SLO,SHI=int(sys.argv[1]),int(sys.argv[2]); K=int(sys.argv[3]) if len(sys.argv)>3 else 6
if SLO%2==0: SLO+=1
qs=[(r,s) for s in range(SLO,SHI+1,2) for r in range(1,s,2) if gcd(r,s)==1]
# skip curves already known to have rank 0 (from the completed rank sieve)
import os
RK={}
for fn in ('rank_all.txt', os.path.join(os.path.dirname(os.path.abspath(__file__)),'rank_all.txt')):
    if os.path.exists(fn):
        for line in open(fn):
            f=line.split()
            if len(f)>=4:
                r_,s_,lo,hi=int(f[0]),int(f[1]),int(f[2]),int(f[3])
                RK[(r_,s_)]=(lo,hi)
        break
before=len(qs)
qs=[k for k in qs if RK.get(k,(1,1))!=(0,0)]
print(f"moduli after dropping known rank-0: {len(qs)} of {before}")
body=("P=ellmul(E,G[1],k1);"
      "if(#G>1,P=elladd(E,P,ellmul(E,G[2],k2)));"
      "if(j>0,P=elladd(E,P,ellmul(E,TG[1],j)));"
      "if(#P==2 && A*C-P[1]!=0, p=r/s*(A*C+P[1])/(A*C-P[1]);"
      "if(p>0 && p<1 && p!=r/s && numerator(p)%2==1 && denominator(p)%2==1,"
      "print(\"P \",r,\" \",s,\" \",numerator(p),\" \",denominator(p))))")
S=[]
for (r,s) in qs:
    S.append(f"r={r};s={s};A=s^2+r^2;C=s^2-r^2;E=ellinit([0,-(C^2+A^2),0,C^2*A^2,0]);"
             f"v=ellrank(E);G=v[4];TG=elltors(E)[3];"
             f"if(#G==1,for(k1=-{K},{K},k2=0;for(j=0,3,{body})));"
             f"if(#G>1,for(k1=-{K},{K},for(k2=-{K},{K},for(j=0,3,{body}))));")
out=subprocess.run(['gp','-q'],input="\n".join(S)+"\nquit\n",
                   capture_output=True,text=True,timeout=3000).stdout.split("\n")
pts=collections.defaultdict(set)
for line in out:
    f=line.split()
    if len(f)==5 and f[0]=="P":
        pts[(int(f[1]),int(f[2]))].add(F(int(f[3]),int(f[4])))
def fac(n):
    d={}; x=2
    while x*x<=n:
        while n%x==0: d[x]=d.get(x,0)+1; n//=x
        x+=1 if x==2 else 2
    if n>1: d[n]=d.get(n,0)+1
    return d
def outpart(n,nz):
    o=1
    for p,e in fac(n).items():
        if nz%p!=0: o*=p**e
    return o
def linkstar(ns):
    ps=set()
    for n in ns: ps|=set(fac(n))
    for p in ps:
        vs=sorted((fac(n).get(p,0) for n in ns),reverse=True)
        if vs[0]!=vs[1]: return False
    return True
tot=sum(len(v) for v in pts.values()); ncoll=0; nlink=0; hits=[]
for (r,s),P in pts.items():
    nz=r*s
    buck=collections.defaultdict(list)
    for p in P: buck[outpart(p.numerator*p.denominator,nz)].append(p)
    for key,lst in buck.items():
        if len(lst)<2: continue
        for i in range(len(lst)):
            for j in range(i+1,len(lst)):
                ncoll+=1
                nb=lst[i].numerator*lst[i].denominator; nc=lst[j].numerator*lst[j].denominator
                if linkstar([nb,nc,nz]):
                    nlink+=1; hits.append((r,s,lst[i],lst[j],key))
print(f"moduli {SLO}..{SHI}: {len(qs)}; points generated: {tot} (|k|<={K}, all torsion shifts)")
print(f"n^(z') COLLISIONS between distinct points: {ncoll}")
print(f"   of those satisfying full LINK*: {nlink}")
for h in hits[:12]: print(f"   *** q_z={h[0]}/{h[1]}  q_b={h[2]}  q_c={h[3]}  n^(z')={h[4]}")
if not hits: print("   none -- no distinct LINK* pair in this range")
