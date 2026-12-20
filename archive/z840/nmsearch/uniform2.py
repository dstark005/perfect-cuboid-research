#!/usr/bin/env python3
"""uniform2.py -- the (U'') falsification test, repaired.

Same experiment as ~/nmsearch/uniform.py on the Z840 (2026-08-31), which stalled forever because
its LINK* test trial-divided 40-digit integers (see UNIFORM_PY_BUG.md).  Repairs:
  * LINK* computed WITHOUT factoring:  for n1,n2,n3,
        LINK*  <=>  lcm(n1,n2,n3) == lcm(gcd(n1,n2), gcd(n1,n3), gcd(n2,n3))
    (v_p of the left side is the max valuation, of the right side the second-largest; LINK* says
    they agree at every p).
  * one gp call per modulus (r,s) with a timeout, and a durable progress line per modulus;
  * the DIAGONAL q_b == q_c is excluded (it is the known counterexample family to (U)/(U'));
    what is tested is (U''): LINK* with q_b != q_c forces ord(P_b+P_c) = 4.
Usage: uniform2.py SLO SHI K [TIMEOUT]
"""
import subprocess, sys, collections, time
from fractions import Fraction as F
from math import gcd
def lcm(a,b): return a//gcd(a,b)*b
SLO=int(sys.argv[1]); SHI=int(sys.argv[2]); K=int(sys.argv[3]) if len(sys.argv)>3 else 4
TMO=int(sys.argv[4]) if len(sys.argv)>4 else 900
if SLO%2==0: SLO+=1
qs=[(r,s) for s in range(SLO,SHI+1,2) for r in range(1,s,2) if gcd(r,s)==1]
def linkstar(ns):
    L=lcm(lcm(ns[0],ns[1]),ns[2])
    R=lcm(lcm(gcd(ns[0],ns[1]),gcd(ns[0],ns[2])),gcd(ns[1],ns[2]))
    return L==R
tab=collections.Counter(); npair=0; viol=[]; nmod=0; ntimeout=0; t0=time.time()
for (r,s) in qs:
    body=("P=ellmul(E,G[1],k);"
          "if(j>0,P=elladd(E,P,ellmul(E,TG[1],j)));"
          "if(#P==2 && P[1]!=A*C, p=r/s*(A*C+P[1])/(A*C-P[1]);"
          "if(p>0 && p<1 && p!=r/s && numerator(p)%2==1 && denominator(p)%2==1,"
          "listput(pts,[p,P])))")
    script=(f"r={r};s={s};A=s^2+r^2;C=s^2-r^2;E=ellinit([0,-(C^2+A^2),0,C^2*A^2,0]);"
      f"v=ellrank(E);G=v[4];TG=elltors(E)[3];pts=List();"
      f"print(\"R \",r,\" \",s,\" \",v[1],\" \",v[2],\" \",#G);"
      f"if(#G>0,for(k=-{K},{K},for(j=0,3,{body})));"
      f"for(i=1,#pts,for(m=i,#pts,"
      f"print(\"X \",r,\" \",s,\" \",numerator(pts[i][1]),\" \",denominator(pts[i][1]),\" \","
      f"numerator(pts[m][1]),\" \",denominator(pts[m][1]),\" \","
      f"ellorder(E,elladd(E,pts[i][2],pts[m][2])))));\nquit\n")
    try:
        out=subprocess.run(['gp','-q'],input=script,capture_output=True,text=True,timeout=TMO).stdout.split("\n")
    except subprocess.TimeoutExpired:
        ntimeout+=1; print(f"T {r} {s} timeout",flush=True); continue
    nmod+=1; here=0; hereL=0; hereV=0; rk="?"
    for line in out:
        f_=line.split()
        if len(f_)==6 and f_[0]=="R": rk=f"{f_[3]}..{f_[4]} gens={f_[5]}"; continue
        if len(f_)!=8 or f_[0]!="X": continue
        rr,ss,nb,db,nc,dc,o=map(int,f_[1:])
        if F(nb,db)==F(nc,dc): continue          # diagonal excluded: (U'') only
        npair+=1; here+=1
        ns=[nb*db, nc*dc, rr*ss]
        L=linkstar(ns)
        tab[(L,o)]+=1
        if L: hereL+=1
        if L and o!=4:
            hereV+=1; viol.append((rr,ss,F(nb,db),F(nc,dc),o))
            print(f"V {rr} {ss} {nb}/{db} {nc}/{dc} ord={o}",flush=True)
    print(f"M {r} {s} rank={rk} pairs={here} link={hereL} viol={hereV} t={time.time()-t0:.0f}s",flush=True)
print(f"# moduli scanned: {nmod}/{len(qs)} (s in [{SLO},{SHI}]), |k|<={K}, timeouts={ntimeout}")
print(f"# off-diagonal point pairs: {npair}")
for k in sorted(tab, key=lambda t:(-tab[t])): print(f"#   (LINK*={k[0]}, ord={k[1]}): {tab[k]}")
nl=sum(v for (L,o),v in tab.items() if L); n4=sum(v for (L,o),v in tab.items() if L and o==4)
print(f"# pairs satisfying LINK*: {nl}; of those ord=4: {n4}; VIOLATIONS of (U''): {len(viol)}")
for v in viol[:20]: print("#   ***",v)
