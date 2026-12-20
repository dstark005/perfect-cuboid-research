# Test D certificate generator (askmath_body_diag5.out §4): for each (p,q,alpha,beta) in the box, enumerate ALL 28(alpha*beta-1)
# candidates (double-(O) 2 signs, double-(E) 2 signs, DM-OE 8 sign triples x 2 orientations, DM-EE 8 sign triples) over all levels
# (k,l) != (alpha,beta) with 0<=k<=alpha, 0<=l<=beta [levels with k=alpha,l=beta excluded; DM uses k<alpha, l<beta],
# compute the exact Delta integers and certify Delta != 0 by exhibiting a small modulus M with Delta mod M != 0.
# Output: one line per (p,q,alpha,beta): number of candidates, number certified nonzero, list of any ZERO Delta (would be a hit).
import sys
from math import isqrt
from sympy import primerange
PMAX=int(sys.argv[1]); AMAX=int(sys.argv[2]); CERT=open(sys.argv[3],'w')
MODS=[10**9+7, 998244353, 10**9+9, 2**61-1, 2**89-1, 2**107-1, 2**127-1]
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
def cert(D):
    if D==0: return None
    for M in MODS:
        if D%M: return M
    # exhaustive fallback: find a prime modulus not dividing D (D != 0 guaranteed); scan primes above 2^40
    from sympy import nextprime
    M=nextprime(2**40)
    while D%M==0: M=nextprime(M)
    return M
ps=[p for p in primerange(5,PMAX) if p%4==1]; G={p:gprime(p) for p in ps}
tot=0; zeros=[]; lines=0
for p in ps:
    for q in ps:
        if q==p: continue
        for al in range(1,AMAX+1):
            for be in range(1,AMAX+1):
                Pa=ipow(G[p],2*al); Qb=ipow(G[q],2*be); Ua,Va=abs(Pa[0]),abs(Pa[1]); Rb,Sb=abs(Qb[0]),abs(Qb[1])
                A=Ua*Ua-Va*Va; B=Rb*Rb-Sb*Sb; KL=4*Ua*Va*Rb*Sb
                cands=0; ok=0; used=set()
                for k in range(0,al+1):
                    for l in range(0,be+1):
                        if (k,l)==(al,be): continue
                        h2=p**(2*(al-k))*q**(2*(be-l)); zk=ipow(G[p],2*k); zl=ipow(G[q],2*l)
                        for zl2 in (zl,(zl[0],-zl[1])):
                            w=imul(zk,zl2); O=abs(w[0]); E=abs(w[1])
                            DO=A*B-h2*O*O; DE=h2*E*E-KL
                            for D in (DO,DE):
                                cands+=1; c=cert(D)
                                if c is None: zeros.append(('common',p,q,al,be,k,l))
                                else: ok+=1; used.add(c)
                        if k<al and l<be:
                            # DM families: O^eps_{k,beta} = |Re(pi^{2k} rho_eps^{2beta})|, E^delta_{alpha,l} = |Im(pi^{2alpha} rho_delta^{2l})|, C = O/E^eta_{alpha,beta}
                            for eps in (1,-1):
                                wkb=imul(zk,(Qb[0],eps*Qb[1])); Okb=abs(wkb[0]); Ekb=abs(wkb[1])
                                for de in (1,-1):
                                    wal=imul(Pa,(zl[0],de*zl[1])); Oal=abs(wal[0]); Eal=abs(wal[1])
                                    for eta in (1,-1):
                                        wab=imul(Pa,(Qb[0],eta*Qb[1])); Oab=abs(wab[0]); Eab=abs(wab[1])
                                        pt=p**(2*(al-k)); qu=q**(2*(be-l))
                                        D1=Oab*Oab-pt*Okb*Okb-qu*Eal*Eal      # DM-OE, p on odd leg
                                        D2=Oab*Oab-qu*Oal*Oal-pt*Ekb*Ekb      # DM-OE reversed
                                        D3=Eab*Eab-pt*Ekb*Ekb-qu*Eal*Eal      # DM-EE
                                        for D in (D1,D2,D3):
                                            cands+=1; c=cert(D)
                                            if c is None: zeros.append(('DM',p,q,al,be,k,l,eps,de,eta))
                                            else: ok+=1; used.add(c)
                tot+=cands; lines+=1
                CERT.write("%d %d %d %d %d %s\n"%(p,q,al,be,cands,",".join(str(m) for m in sorted(used))))
CERT.close(); print("tuples (p,q,alpha,beta):",lines,"candidates:",tot,"certified nonzero:",tot-len(zeros),"ZERO deltas (hits):",zeros, "certificate file written")
