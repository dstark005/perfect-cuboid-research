#!/usr/bin/env python3
"""THE DECISIVE TEST: does (LINK*) force ord(P_b+P_c) = 4 ?

Candidate uniform invariant (U):  any pair of nontrivial points q_b,q_c of E_{q_z} whose products
n_e=r_e s_e satisfy (LINK*) has P_b+P_c of order 4.
VERIFIED SEPARATELY: a cuboid does NOT satisfy that relation (60-digit test on the real cuboid
locus, 32 sign/parameter combinations, 0 landed on a torsion x-coordinate).
So (U) => no perfect cuboid exists.

Here we generate MANY point pairs on many curves by the group law, classify each pair by
ord(P_b+P_c), and test (LINK*).  If (LINK*) ever holds with ord(P_b+P_c) not 4, (U) is FALSE.
Usage: uniform.py SLO SHI K"""
import subprocess, sys, collections
from fractions import Fraction as F
from math import gcd
SLO=int(sys.argv[1]); SHI=int(sys.argv[2]); K=int(sys.argv[3]) if len(sys.argv)>3 else 4
if SLO%2==0: SLO+=1
qs=[(r,s) for s in range(SLO,SHI+1,2) for r in range(1,s,2) if gcd(r,s)==1]
script=[]
for (r,s) in qs:
    body=("P=ellmul(E,G[1],k);"
          "if(j>0,P=elladd(E,P,ellmul(E,TG[1],j)));"
          "if(#P==2 && P[1]!=A*C, p=r/s*(A*C+P[1])/(A*C-P[1]);"
          "if(p>0 && p<1 && p!=r/s && numerator(p)%2==1 && denominator(p)%2==1,"
          "listput(pts,[p,P])))")
    script.append(
      f"r={r};s={s};A=s^2+r^2;C=s^2-r^2;E=ellinit([0,-(C^2+A^2),0,C^2*A^2,0]);"
      f"v=ellrank(E);G=v[4];TG=elltors(E)[3];pts=List();"
      f"if(#G>0,for(k=-{K},{K},for(j=0,3,{body})));"
      f"for(i=1,#pts,for(m=i,#pts,"
      f"print(\"X \",r,\" \",s,\" \",numerator(pts[i][1]),\" \",denominator(pts[i][1]),\" \","
      f"numerator(pts[m][1]),\" \",denominator(pts[m][1]),\" \","
      f"ellorder(E,elladd(E,pts[i][2],pts[m][2])))));"
    )
out=subprocess.run(['gp','-q'],input="\n".join(script)+"\nquit\n",
                   capture_output=True,text=True,timeout=3000).stdout.split("\n")
def fac(n):
    f={}; d=2
    while d*d<=n:
        while n%d==0: f[d]=f.get(d,0)+1; n//=d
        d+=1 if d==2 else 2
    if n>1: f[n]=f.get(n,0)+1
    return f
def linkstar(ns):
    ps=set()
    for n in ns: ps|=set(fac(n))
    for p in ps:
        vs=sorted((fac(n).get(p,0) for n in ns),reverse=True)
        if vs[0]!=vs[1]: return False
    return True
tab=collections.Counter(); npair=0; viol=[]
for line in out:
    f_=line.split()
    if len(f_)!=8 or f_[0]!="X": continue
    r,s,nb,db,nc,dc,o=map(int,f_[1:])
    npair+=1
    ns=[nb*db, nc*dc, r*s]
    L=linkstar(ns)
    tab[(L,o)]+=1
    if L and o!=4: viol.append((r,s,F(nb,db),F(nc,dc),o,ns))
print(f"moduli scanned: {len(qs)} (s in [{SLO},{SHI}]), |k|<={K}")
print(f"point pairs generated: {npair}")
print("\n(LINK* holds?, ord(P_b+P_c))  ->  count      [ord 0 = infinite order]")
for k in sorted(tab, key=lambda t:(-tab[t])): print(f"   {k}: {tab[k]}")
nl=sum(v for (L,o),v in tab.items() if L)
n4=sum(v for (L,o),v in tab.items() if L and o==4)
print(f"\npairs satisfying (LINK*): {nl}")
print(f"   of those with ord(P_b+P_c)=4: {n4}")
print(f"   VIOLATIONS of (U) (LINK* holds but ord != 4): {len(viol)}")
for v in viol[:10]: print("     ***",v)
