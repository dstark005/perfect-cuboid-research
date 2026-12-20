#!/usr/bin/env python3
"""Can the EVEN face diagonal z (z^2 = e^2 + f^2, e,f the even edges) of a primitive perfect cuboid be z = 2^m p^k?
z is a leg-partner of the odd edge a (z^2 + a^2 = d^2), so z = (a^2/u - u)/2 for a divisor u | a^2, u < a (Theorem R2, Lemma 1).
Writing u = g s^2, a^2/u = g t^2 (gcd(s,t)=1, a = g s t): g (t-s)(t+s) = 2^(m+1) p^k with gcd(t-s,t+s) = 2, so
   g = p^i,  {t-s, t+s} = {2 p^(i1), 2^m p^(i2)}  with min(i1,i2) = 0, i + i1 + i2 = k,
hence  a = p^i * |4^(m-1) p^(2 i2) - p^(2 i1)|.
Then e, f must both lie in S_a = {(a^2/v - v)/2 : v | a^2, v < a} with e^2 + f^2 = z^2.  This scans all (p, m, k, i, i1|i2).
usage: even_face_diag_scan.py PMAX MMAX KMAX
"""
import sys, math
from sympy import factorint
PMAX=int(sys.argv[1]) if len(sys.argv)>1 else 100
MMAX=int(sys.argv[2]) if len(sys.argv)>2 else 6
KMAX=int(sys.argv[3]) if len(sys.argv)>3 else 4
def primes(N):
    s=bytearray([1])*(N+1); s[0]=s[1]=0
    for i in range(2,int(N**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(3,N+1) if s[i]]
def S_a(a):
    fs=factorint(a); ps=list(fs.items()); legs=set()
    def rec(i,u):
        if i==len(ps):
            v=a*a//u
            if u<v: legs.add((v-u)//2)
            return
        p,e=ps[i]; pw=1
        for f in range(2*e+1): rec(i+1,u*pw); pw*=p
    rec(0,1); return legs
tot=0; sols=[]; nA=0
for p in primes(PMAX):
    for m in range(2,MMAX+1):
        for k in range(1,KMAX+1):
            z=(1<<m)*p**k; z2=z*z
            for i in range(0,k+1):
                rest=k-i
                for (i1,i2) in {(rest,0),(0,rest)}:
                    a=p**i*abs((1<<(2*m-2))*p**(2*i2)-p**(2*i1))
                    if a<=1 or a%2==0: continue
                    nA+=1
                    S=S_a(a)
                    if z not in S: continue          # z must itself be a partner of a (consistency check of the derivation)
                    for e in S:
                        if e>=z or e%2: continue
                        tot+=1
                        f2=z2-e*e; f=math.isqrt(f2)
                        if f*f==f2 and f in S and f!=e:
                            sols.append((p,m,k,i,i1,i2,a,e,f,z))
print(f"scanned p<={PMAX}, m<={MMAX}, k<={KMAX}: {nA} candidate odd edges a, {tot} (e) tests, {len(sols)} solutions")
for s in sols[:20]: print("  SOLUTION",s)
