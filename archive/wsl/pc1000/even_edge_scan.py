#!/usr/bin/env python3
"""Even-edge analogue of Theorem R2: can an edge e = 2^m q^n (q odd prime) occur in a primitive perfect cuboid?
e is a leg of three Pythagorean triples: with the odd edge a, with the other even edge f, and with the odd face
diagonal y (y^2 = a^2 + f^2).  Writing e^2 = (X-Y)(X+Y) = 4 u' v' with u'v' = 2^(2m-2) q^(2n):
  odd partner  Y = |2^(2m-2) q^s - q^(2n-s)|                  (all the 2-power on one side), 0<=s<=2n
  even partner Y = |2^i q^s - 2^(2m-2-i) q^(2n-s)|, 1<=i<=2m-3  (both sides even)
Necessary: a, y of the odd form, f of the even form, a^2 + f^2 = y^2, a != y, f>0, and (Korec) f !≡ 2 mod 4.
Exhaustive over q<=QMAX, m<=MMAX, n<=NMAX.  Prints every solution (there should be none if the extension holds).
"""
import sys, math
QMAX=int(sys.argv[1]) if len(sys.argv)>1 else 300
MMAX=int(sys.argv[2]) if len(sys.argv)>2 else 10
NMAX=int(sys.argv[3]) if len(sys.argv)>3 else 8
def primes(N):
    s=bytearray([1])*(N+1); s[0]=s[1]=0
    for i in range(2,int(N**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(3,N+1) if s[i]]
tot=0; sols=[]
for q in primes(QMAX):
    for m in range(2,MMAX+1):
        E=1<<(2*m-2)
        for n in range(1,NMAX+1):
            Q=q**(2*n)
            odd={abs(E*q**s-q**(2*n-s)) for s in range(0,2*n+1)}
            odd.discard(0)
            even=set()
            for i in range(1,2*m-2):
                for s in range(0,2*n+1):
                    v=abs((1<<i)*q**s-(1<<(2*m-2-i))*q**(2*n-s))
                    if v and v%4==0: even.add(v)
            oddl=sorted(odd)
            oddsq={v*v:v for v in oddl}
            for a in oddl:
                for f in even:
                    t=a*a+f*f; tot+=1
                    if t in oddsq and oddsq[t]!=a:
                        sols.append((q,m,n,a,f,oddsq[t]))
print(f"scanned q<={QMAX}, m<={MMAX}, n<={NMAX}: {tot} (a,f) pairs tested, {len(sols)} solutions")
for s in sols[:20]: print("  SOLUTION", s)
