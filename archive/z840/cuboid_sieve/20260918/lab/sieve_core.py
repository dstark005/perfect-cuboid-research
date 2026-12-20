#!/usr/bin/env python3
"""Sweep engine for the HK family's open condition, with an evolvable residue sieve.

D(h,k) is a perfect square exactly when the HK brick at (h,k) is a PERFECT CUBOID (verified in hk_open.py). D is a
perfect square only if D mod m is a square modulo every m, so any modulus gives a sound rejection - and because this
module (not the evolved program) does the modular arithmetic, no choice of moduli can discard a real hit. The evolved
program only chooses WHICH moduli to spend time on; correctness is structural.

Speed comes from sweeping a whole row of h at fixed k as a bitmask: for modulus m the admissible h form a union of
residue classes mod m, so the row's mask is one tiled pattern, and the sieve is an AND of those masks. Only the bits
that survive ever reach the exact big-integer test.
"""
import math,time

def squares_mod(m):
    s=bytearray(m)
    for t in range(m):s[(t*t)%m]=1
    return s

def D_mod(h,k,m):
    h%=m;k%=m
    f1=(h*h + 6*h*k + 25*k*k)%m
    f2=(5*h*h + 6*h*k + 5*k*k)%m
    f3=(pow(h,6,m) + 18*pow(h,5,m)*k + 95*pow(h,4,m)*k*k + 28*pow(h,3,m)*pow(k,3,m)
        - 305*h*h*pow(k,4,m) + 50*h*pow(k,5,m) + 625*pow(k,6,m))%m
    f4=(5*pow(h,6,m) + 2*pow(h,5,m)*k - 61*pow(h,4,m)*k*k + 28*pow(h,3,m)*pow(k,3,m)
        + 475*h*h*pow(k,4,m) + 450*h*pow(k,5,m) + 125*pow(k,6,m))%m
    return (f1*f2%m)*(f3*f4%m)%m

def D(h,k):
    return ((h*h + 6*h*k + 25*k*k)
          * (5*h*h + 6*h*k + 5*k*k)
          * (h**6 + 18*h**5*k + 95*h**4*k*k + 28*h**3*k**3 - 305*h*h*k**4 + 50*h*k**5 + 625*k**6)
          * (5*h**6 + 2*h**5*k - 61*h**4*k*k + 28*h**3*k**3 + 475*h*h*k**4 + 450*h*k**5 + 125*k**6))

class Sieve:
    """precomputes, per modulus, the admissible h-residues as a function of k mod m"""
    def __init__(self,moduli,kcap=4096):
        self.mods=[]
        for m in moduli:
            m=int(m)
            if m<2 or m>4096:continue
            sq=squares_mod(m)
            # rows[k mod m] = int bitmask over h mod m of "D(h,k) mod m is a square mod m"
            rows=[]
            for kr in range(m):
                v=0
                for hr in range(m):
                    if sq[D_mod(hr,kr,m)]:v|=1<<hr
                rows.append(v)
            self.mods.append((m,rows))
        self.mods.sort(key=lambda t:t[0])

    def row_mask(self,k,h0,n):
        """bitmask over h in [h0,h0+n) of everything the sieve cannot reject"""
        mask=(1<<n)-1
        for m,rows in self.mods:
            pat=rows[k%m]
            start=h0%m
            pat=((pat>>start)|(pat<<(m-start)))&((1<<m)-1)     # rotate so bit 0 is h0
            reps=(n+m-1)//m+1
            tiled=0
            for i in range(reps):tiled|=pat<<(i*m)
            mask&=tiled&((1<<n)-1)
            if not mask:break
        return mask

def sweep(moduli,kfrom,kto,seconds=20.0,exact_cap=None):
    """decide as many (h,k) of the HK family as possible within a fixed time budget, and return the rate.

    Every survivor gets the exact big-integer test - there is no cap, because letting a weak sieve skip the work it
    should have done would flatter it. A weak sieve simply decides fewer parameters in the budget, which is exactly
    the penalty it deserves. Build time is reported separately: a real sweep pays it once and then runs for days."""
    t_build=time.time()
    S=Sieve(moduli)
    build=time.time()-t_build
    t0=time.time();decided=0;survivors=0;exact=0;hits=[]
    for k in range(kfrom,kto):
        h0=int(0.441519*k)+1;h1=int(2.236067*k)+1
        n=h1-h0
        if n<=0:continue
        mask=S.row_mask(k,h0,n)
        decided+=n
        while mask:
            b=mask&-mask
            i=b.bit_length()-1
            mask^=b
            h=h0+i
            if math.gcd(h,k)!=1 or h==k:continue
            survivors+=1
            exact+=1
            d=D(h,k)
            r=math.isqrt(d)
            if r*r==d:hits.append((h,k))
        if seconds and time.time()-t0>seconds:break
    kdone=k
    dt=time.time()-t0
    return {'build_seconds':build,'seconds':dt,'decided':decided,'survivors':survivors,'exact_tests':exact,
            'hits':hits,'rate':decided/max(dt,1e-9),'keep_fraction':survivors/max(decided,1),
            'k_reached':kdone,'moduli':[m for m,_ in S.mods]}

if __name__=='__main__':
    import sys,json
    print('baseline comparisons on k in [2000,2600):')
    for name,mods in [('no sieve (exact test on every parameter)',[]),
                      ('naive: 2 small moduli',[8,9]),
                      ('hand-picked: the kernel\'s usual set',[64,63,65,11,17,19,23,29]),
                      ('wider set',[64,63,65,11,17,19,23,29,31,37,41,43,47,53])]:
        r=sweep(mods,2000,10**9,seconds=8.0)
        print('  %-44s decided %9d -> %10.1f/s | kept %7.4f%% | exact %7d | k reached %6d | build %.2fs'%(
            name,r['decided'],r['rate'],100*r['keep_fraction'],r['exact_tests'],r['k_reached'],r['build_seconds']))
        if r['hits']:print('    HITS:',r['hits'])
