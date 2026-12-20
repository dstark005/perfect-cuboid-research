#!/usr/bin/env python3
"""DOUBLE NEAR-MISS STRUCTURE SCAN.

A perfect cuboid must be a DOUBLE near-miss: two divisors u_b,u_c of a^2 sharing one (a,u_z) with
X_z^2-X_b^2 and X_z^2-X_c^2 both perfect squares.  Every primitive double near-miss found so far
(a<30000: only 5) satisfies  h_z=1,  a = n_b n_c,  h_b=n_c,  h_c=n_b,  where n_e=r_e s_e and
q_e=r_e/s_e = u_e/a in lowest terms.  This scan tests that conjecture at scale.

Also reports any cuboid witness (a^2+Y^2 square) -- a complete search over the a-range covered.
Usage: dblscan.py LO HI OUT"""
import sys, time
from math import isqrt, gcd
from collections import defaultdict
LO,HI,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def sqset(m): return frozenset((i*i)%m for i in range(m))
MODS=[(64,sqset(64)),(63,sqset(63)),(65,sqset(65)),(11,sqset(11))]
# smallest-prime-factor sieve over [0,HI)
N=HI
spf=bytearray(0 for _ in range(0))
import array
spf=array.array('i',[0])*0
spf=array.array('i',[0]*N)
i=2
while i*i<N:
    if spf[i]==0:
        for j in range(i*i,N,i):
            if spf[j]==0: spf[j]=i
    i+=1
def factor(n):
    f={}
    while n>1:
        p=spf[n] or n
        e=0
        while n%p==0: n//=p; e+=1
        f[p]=e
    return f
t0=time.time(); nm=0; ndbl=0; nbad=0; wit=0
fout=open(OUT,'w')
for a in range(LO if LO%2 else LO+1, HI, 2):
    f=factor(a)
    if len(f)<3: continue
    ds=[1]
    for p,e in f.items(): ds=[x*p**i for x in ds for i in range(2*e+1)]
    a2=a*a; X={}
    for u in ds:
        if u>=a: continue
        d=a2-u*u
        if (d//u)&1: continue
        X[u]=(a2//u-u)>>1
    us=sorted(X,key=lambda u:X[u])       # ascending X
    L=len(us)
    if L<2: continue
    hub=defaultdict(list)
    for i in range(L):
        ub=us[i]; xb2=X[ub]*X[ub]
        for j in range(i+1,L):
            uz=us[j]; d2=X[uz]*X[uz]-xb2
            ok=True
            for m,S in MODS:
                if d2%m not in S: ok=False; break
            if not ok: continue
            y=isqrt(d2)
            if y*y!=d2: continue
            nm+=1; hub[uz].append((ub,y))
            t=a2+y*y; r=isqrt(t)
            if r*r==t:
                wit+=1; print(f"!!!!! CUBOID WITNESS a={a} u_b={ub} u_z={uz} Y={y}",flush=True)
                fout.write(f"WITNESS {a} {ub} {uz} {y}\n")
    for uz,v in hub.items():
        if len(v)<2: continue
        ndbl+=1
        for i in range(len(v)):
            for j in range(i+1,len(v)):
                ub,uc=v[i][0],v[j][0]
                def nh(u):
                    g=gcd(u,a); r,s=u//g,a//g; return r*s, a//(r*s)
                nb,hb=nh(ub); nc,hc=nh(uc); nz,hz=nh(uz)
                pat=(hz==1 and a==nb*nc and hb==nc and hc==nb)
                if not pat: nbad+=1
                fout.write(f"DBL {a} {ub} {uc} {uz} n={nb},{nc},{nz} h={hb},{hc},{hz} pat={int(pat)}\n")
fout.write(f"# range [{LO},{HI}) nm={nm} dbl_hubs={ndbl} pattern_violations={nbad} witnesses={wit} "
           f"secs={time.time()-t0:.1f}\n")
fout.close()
print(f"[{LO},{HI}) near-misses={nm} double-hubs={ndbl} pattern_violations={nbad} witnesses={wit} "
      f"{time.time()-t0:.1f}s",flush=True)
