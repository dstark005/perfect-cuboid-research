#!/usr/bin/env python3
"""Extend the verification of (U): sweep odd a, find ADMISSIBLE double near-misses (kernels pairwise
coprime, a=lcm), and check q_c = phi(q_b) with
    phi = q(p^2+(q^2+1)p+1-w)/(q^2p^2+(q^2+1)p+q^2+w),  w^2=(p^2-q^2)(1-p^2q^2).
Any admissible config with q_c != phi(q_b) REFUTES (U) and is the single most important object to
find.  Usage: ucheck.py LO HI OUT"""
import sys, time
from math import isqrt, gcd
from fractions import Fraction as F
from collections import defaultdict
from functools import reduce
LO,HI,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def issq(x):
    if x<0: return False
    r=isqrt(x); return r*r==x
def sqrtF(fr):
    n,d=fr.numerator,fr.denominator
    if n<0 or not issq(n) or not issq(d): return None
    return F(isqrt(n),isqrt(d))
def fac(n):
    f={}; d=2
    while d*d<=n:
        while n%d==0: f[d]=f.get(d,0)+1; n//=d
        d+=1 if d==2 else 2
    if n>1: f[n]=f.get(n,0)+1
    return f
def lcm(a,b): return a*b//gcd(a,b)
def phi(p,w,q): 
    den=q*q*p*p+(q*q+1)*p+q*q+w
    return None if den==0 else q*(p*p+(q*q+1)*p+1-w)/den
N=HI
import array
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
        p=spf[n] or n; e=0
        while n%p==0: n//=p; e+=1
        f[p]=e
    return f
t0=time.time(); nadm=0; nU=0; viol=[]
out=open(OUT,'w')
for a in range(LO if LO%2 else LO+1, HI, 2):
    f=factor(a)
    if len(f)<3: continue
    ds=[1]
    for p_,e in f.items(): ds=[x*p_**i for x in ds for i in range(2*e+1)]
    a2=a*a; X={}
    for u in ds:
        if u>=a: continue
        if (a2//u-u)%2: continue
        X[u]=(a2//u-u)>>1
    us=sorted(X,key=lambda u:X[u]); L=len(us)
    if L<2: continue
    hub=defaultdict(list)
    for i2 in range(L):
        ub=us[i2]; xb2=X[ub]*X[ub]
        for j in range(i2+1,L):
            uz=us[j]; d2=X[uz]*X[uz]-xb2
            if d2<=0 or not issq(d2): continue
            hub[uz].append(ub)
    for uz,v in hub.items():
        if len(v)<2: continue
        for i3 in range(len(v)):
            for j3 in range(i3+1,len(v)):
                ub,uc=v[i3],v[j3]
                def nh(u):
                    g=gcd(u,a); r,s=u//g,a//g; return r,s,r*s,a//(r*s)
                rb,sb,nb,hb=nh(ub); rc,sc,nc,hc=nh(uc); rz,sz,nz,hz=nh(uz)
                if not (gcd(hb,hc)==1 and gcd(hb,hz)==1 and gcd(hc,hz)==1): continue
                if reduce(lcm,[nb,nc,nz])!=a: continue
                nadm+=1
                qb,qc,qz=F(rb,sb),F(rc,sc),F(rz,sz)
                w=sqrtF((qb*qb-qz*qz)*(1-qb*qb*qz*qz))
                ok=False
                if w is not None:
                    for sg in (1,-1):
                        ph=phi(qb,sg*w,qz)
                        if ph==qc or (ph is not None and ph!=0 and 1/ph==qc): ok=True
                if ok: nU+=1
                else:
                    viol.append((a,qb,qc,qz))
                    out.write(f"VIOLATION a={a} q_b={qb} q_c={qc} q_z={qz}\n"); out.flush()
                out.write(f"ADM {a} {qb} {qc} {qz} U={int(ok)}\n")
out.write(f"# [{LO},{HI}) admissible={nadm} satisfy_U={nU} violations={len(viol)} secs={time.time()-t0:.0f}\n")
out.close()
print(f"[{LO},{HI}) admissible={nadm} satisfy_U={nU} VIOLATIONS={len(viol)} {time.time()-t0:.0f}s",flush=True)
