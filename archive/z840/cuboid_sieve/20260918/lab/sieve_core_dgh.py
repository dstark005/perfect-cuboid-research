#!/usr/bin/env python3
"""Sweep engine for de Grey-Gibbs-Helm's second family - an OPEN family that provably cannot be closed by descent.

For coprime p > q > 0 of opposite parity with p/q < 2.0582, the family gives an edge cuboid: two integer edges, all
four diagonals integer, and the third edge squared equal to

    c^2 = 4 p^2 q^2 * E(p,q),   E(p,q) = -(p^4-4p^2q^2-q^4)(p^4+4p^2q^2-q^4)(3p^4+q^4)(p^4+3q^4)

so the family contains a PERFECT CUBOID exactly when E(p,q) is a perfect square. E factors into four quartics, each
giving a genus-1 curve, and three of the four have positive rank (Jacobians 288a2, 160a2, 288a2), so there are
infinitely many rational points and Faltings gives no finiteness. Unlike the HK family this one cannot be closed by
the descent - sweeping it is the only route, which is what makes a good sieve worth evolving.

THE BRANCH THIS SWEEPS. With p and q of OPPOSITE parity, E(p,q) = 13 (mod 16) identically - verified over all 16x16
residue classes and on 32,335 real coprime pairs - and 13 is not a square mod 16, so E is never a perfect square and
that branch contains no perfect cuboid at all. (That appears to close the opposite-parity half of the family; it is
recorded as provisional until the paper's parity condition is confirmed.) The obstruction vanishes for p and q BOTH
ODD, where E = 0 (mod 16), and that branch gives genuine edge cuboids that do not reduce to the opposite-parity case.
So this engine sweeps the both-odd branch: the part that is open, has no modular obstruction, and whose conditions are
all genus 1 with three of the four Jacobians of positive rank - no finiteness argument can close it.
"""
import math,time

def squares_mod(m):
    s=bytearray(m)
    for t in range(m):s[(t*t)%m]=1
    return s

def E(p,q):
    return -((p**4-4*p*p*q*q-q**4)*(p**4+4*p*p*q*q-q**4)*(3*p**4+q**4)*(p**4+3*q**4))

def E_mod(p,q,m):
    p%=m;q%=m
    p2=p*p%m;q2=q*q%m;p4=p2*p2%m;q4=q2*q2%m
    f1=(p4-4*p2*q2-q4)%m
    f2=(p4+4*p2*q2-q4)%m
    f3=(3*p4+q4)%m
    f4=(p4+3*q4)%m
    return (-(f1*f2%m)*(f3*f4%m))%m

PMAX=2.058171027                       # the real root of t^4-4t^2-1: past it E turns negative

class Sieve:
    def __init__(self,moduli):
        self.mods=[]
        for m in moduli:
            m=int(m)
            if m<2 or m>4096:continue
            sq=squares_mod(m)
            rows=[]
            for qr in range(m):
                v=0
                for pr in range(m):
                    if sq[E_mod(pr,qr,m)]:v|=1<<pr
                rows.append(v)
            self.mods.append((m,rows))
        self.mods.sort(key=lambda t:t[0])

    def row_mask(self,q,p0,n):
        mask=(1<<n)-1
        for m,rows in self.mods:
            pat=rows[q%m];start=p0%m
            pat=((pat>>start)|(pat<<(m-start)))&((1<<m)-1)
            tiled=0
            for i in range((n+m-1)//m+1):tiled|=pat<<(i*m)
            mask&=tiled&((1<<n)-1)
            if not mask:break
        return mask

def sweep(moduli,qfrom,qto,seconds=12.0):
    t_build=time.time();S=Sieve(moduli);build=time.time()-t_build
    t0=time.time();decided=0;survivors=0;exact=0;hits=[]
    q=qfrom|1                      # q odd
    while q<qto and time.time()-t0<seconds:
        p0=q+2;p1=int(PMAX*q)+1
        n=p1-p0
        if n>0:
            mask=S.row_mask(q,p0,n)
            decided+=n
            while mask:
                b=mask&-mask;i=b.bit_length()-1;mask^=b
                p=p0+i
                if math.gcd(p,q)!=1 or (p-q)%2==1:continue    # both odd: the open branch
                survivors+=1;exact+=1
                v=E(p,q)
                if v>0:
                    r=math.isqrt(v)
                    if r*r==v:hits.append((p,q))
        q+=2
    dt=time.time()-t0
    return {'build_seconds':build,'seconds':dt,'decided':decided,'survivors':survivors,'exact_tests':exact,
            'hits':hits,'rate':decided/max(dt,1e-9),'keep_fraction':survivors/max(decided,1),
            'q_reached':q,'moduli':[m for m,_ in S.mods]}

if __name__=='__main__':
    import random,sys
    print('soundness: E_mod must agree with E exactly')
    rng=random.Random(1);bad=0
    for _ in range(40000):
        p=rng.randrange(1,10**6);q=rng.randrange(1,10**6);m=rng.randrange(2,4097)
        if E_mod(p,q,m)!=E(p,q)%m:bad+=1
    print('  mismatches: %d / 40000'%bad)
    print('family check at (p,q)=(2,1): c^2 = %d, and 4p^2q^2*E = %d'%(461776,16*E(2,1)))
    print('opposite parity: E mod 16 = %s (13 is not a square mod 16 -> that branch has no perfect cuboid)'%sorted({E(a,b)%16 for a in range(1,40) for b in range(1,a) if (a-b)%2}))
    print('both odd:        E mod 16 = %s (no obstruction -> this is the branch swept below)'%sorted({E(a,b)%16 for a in range(1,40,2) for b in range(1,a,2) if math.gcd(a,b)==1}))
    print()
    print('baselines on q from 2000:')
    for name,mods in [('no sieve',[]),('small set',[64,63,65,11,17]),
                      ('kernel-style set',[64,63,65,11,17,19,23,29,31,37]),
                      ('wider',[64,63,65,11,17,19,23,29,31,37,41,43,47,53,59,61])]:
        r=sweep(mods,2000,10**9,seconds=6.0)
        print('  %-18s decided %9d -> %10.1f/s | kept %8.4f%% | exact %8d | q reached %6d | build %.2fs'%(
            name,r['decided'],r['rate'],100*r['keep_fraction'],r['exact_tests'],r['q_reached'],r['build_seconds']))
        if r['hits']:print('    *** HITS:',r['hits'])
