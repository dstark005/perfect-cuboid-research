# Standalone VERIFIER for Test D certificates (bodydiag/testD_*.cert): for each line "p q alpha beta count m1,m2,..." regenerate all
# Delta candidates independently (fresh Gaussian arithmetic), check the candidate count matches the code's superset formula
# 28*alpha*beta + 4*alpha + 4*beta, and check that every Delta is nonzero modulo at least one listed modulus.
import sys
from math import isqrt
from sympy import isprime
def gprime(p):
    for a in range(1,isqrt(p)+1,2):
        b2=p-a*a; b=isqrt(b2)
        if b*b==b2: return (a,b)
def imul(a,b): return (a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0])
def ipow(z,n):
    r=(1,0)
    while n:
        if n&1: r=imul(r,z)
        z=imul(z,z); n>>=1
    return r
def deltas(p,q,al,be):
    G={p:gprime(p),q:gprime(q)}
    Pa=ipow(G[p],2*al); Qb=ipow(G[q],2*be); Ua,Va=abs(Pa[0]),abs(Pa[1]); Rb,Sb=abs(Qb[0]),abs(Qb[1])
    A=Ua*Ua-Va*Va; B=Rb*Rb-Sb*Sb; KL=4*Ua*Va*Rb*Sb; out=[]
    for k in range(0,al+1):
        for l in range(0,be+1):
            if (k,l)==(al,be): continue
            h2=p**(2*(al-k))*q**(2*(be-l)); zk=ipow(G[p],2*k); zl=ipow(G[q],2*l)
            for zl2 in (zl,(zl[0],-zl[1])):
                w=imul(zk,zl2); O=abs(w[0]); E=abs(w[1]); out.append(A*B-h2*O*O); out.append(h2*E*E-KL)
            if k<al and l<be:
                for eps in (1,-1):
                    wkb=imul(zk,(Qb[0],eps*Qb[1])); Okb=abs(wkb[0]); Ekb=abs(wkb[1])
                    for de in (1,-1):
                        wal=imul(Pa,(zl[0],de*zl[1])); Oal=abs(wal[0]); Eal=abs(wal[1])
                        for eta in (1,-1):
                            wab=imul(Pa,(Qb[0],eta*Qb[1])); Oab=abs(wab[0]); Eab=abs(wab[1])
                            pt=p**(2*(al-k)); qu=q**(2*(be-l))
                            out.append(Oab*Oab-pt*Okb*Okb-qu*Eal*Eal); out.append(Oab*Oab-qu*Oal*Oal-pt*Ekb*Ekb); out.append(Eab*Eab-pt*Ekb*Ekb-qu*Eal*Eal)
    return out
bad=0; lines=0; cands=0
for line in open(sys.argv[1]):
    p,q,al,be,cnt,mods=line.split(); p,q,al,be,cnt=map(int,(p,q,al,be,cnt)); mods=[int(m) for m in mods.split(',')]
    assert isprime(p) and isprime(q) and p%4==1 and q%4==1 and p!=q
    D=deltas(p,q,al,be); lines+=1; cands+=len(D)
    if len(D)!=cnt or cnt!=28*al*be+4*al+4*be: bad+=1; print("COUNT MISMATCH",p,q,al,be,len(D),cnt); continue
    for d in D:
        if not any(d%m for m in mods): bad+=1; print("UNCERTIFIED DELTA",p,q,al,be); break
print("verified lines",lines,"candidates",cands,"failures",bad)
