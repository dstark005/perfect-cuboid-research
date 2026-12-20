#!/usr/bin/env python3
"""Standing TARGETED constructive lane: cycles the viable structural regions defined by the audited residue
(17 surface classes + realizable-pair 428 families), extending decision windows each pass.  Append-only log."""
import time, sys
sys.path.insert(0,'code/breakthrough')
from sympy import primerange, isprime, factorint, divisors
from math import isqrt
LOG=open('targeted_lane.log','a')
def log(s): LOG.write(s+"\n"); LOG.flush(); print(s,flush=True)
qlo=40000
wlo=5*10**7
while True:
    # [9] deepening
    qhi=qlo+20000
    hits=0; n=0
    for Q in range(qlo|1,qhi,2):
        if not isprime(Q) or Q%8!=1: continue
        n+=1
        N=Q**4+1
        try: f=factorint(N,limit=10**6)
        except Exception: continue
        ds=[1]
        for pr,e in f.items():
            ds=[d*pr**i for d in ds for i in range(e+1)]
        for nn in ds:
            if not (Q*Q//2 < nn < Q*Q) or nn%16!=2: continue
            dd=Q*Q-nn
            if dd%16!=15 or (dd*dd+1)%nn: continue
            mm=(dd*dd+1)//nn; R2=Q*Q+dd+mm; rr=isqrt(R2)
            if rr*rr==R2 and isprime(rr): log(f"[9] STRUCTURE HIT q={Q} r={rr} (check full T,S,p)"); hits+=1
    log(f"[9] window [{qlo},{qhi}): {n} primes, structure-hits {hits}")
    qlo=qhi
    time.sleep(2)
    if qlo>2*10**6: break
