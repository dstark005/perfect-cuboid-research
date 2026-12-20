#!/usr/bin/env python3
"""Exact residual test (27) for the even face diagonal z = 2^m p^k of a primitive perfect cuboid (round-2 reduction):
for p == 1 mod 4, m >= 2, k >= 2, 1 <= i <= k-1, i1 = k-i, L = 2^(m-1), A = p^i1, a = p^i |A^2 - L^2|, and U + iV = pi^(2k)
(pi = u0 + i v0, p = u0^2 + v0^2), a hit is  a^2 + 4^m U^2  and  a^2 + 4^m V^2  both perfect squares.
The parameter windows (21)/(25) are applied as REPORTED filters only (counts printed); the square test runs on ALL rows,
so the scan is exhaustive for the box regardless of the windows.   usage: PMAX MMAX KMAX
"""
import sys, math
PMAX=int(sys.argv[1]) if len(sys.argv)>1 else 1000
MMAX=int(sys.argv[2]) if len(sys.argv)>2 else 12
KMAX=int(sys.argv[3]) if len(sys.argv)>3 else 10
def primes1(N):
    s=bytearray([1])*(N+1); s[0]=s[1]=0
    for i in range(2,int(N**0.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(5,N+1) if s[i] and i%4==1]
def gp(p):
    for a in range(1,math.isqrt(p)+1):
        b2=p-a*a; b=math.isqrt(b2)
        if b*b==b2 and b>0: return (a,b)
def issq(n): r=math.isqrt(n); return r*r==n
rows=0; inwin=0; hits=[]
for p in primes1(PMAX):
    u0,v0=gp(p)
    # powers of pi
    pw={}; cur=(1,0)
    for e in range(1,2*KMAX+1):
        cur=(cur[0]*u0-cur[1]*v0, cur[0]*v0+cur[1]*u0); pw[e]=cur
    for k in range(2,KMAX+1):
        U,V=abs(pw[2*k][0]),abs(pw[2*k][1])
        for m in range(2,MMAX+1):
            L=1<<(m-1); F=1<<(2*m)
            for i in range(1,k):
                i1=k-i; A=p**i1; q=p**i
                a=q*abs(A*A-L*L)
                rows+=1
                if A<L: win=(i>2*i1) and (L*L<2*q<2*(L+A)**2)
                else:   win=(i<=2*i1) and (q*L**4>2*A*A) and (q*A*A>16*L*L)
                if win: inwin+=1
                if issq(a*a+F*U*U) and issq(a*a+F*V*V): hits.append((p,m,k,i,a,U,V))
print(f"box p<={PMAX}, m<={MMAX}, k<={KMAX}: rows {rows}, in windows {inwin}, HITS {len(hits)}")
for h in hits[:20]: print("  HIT",h)
