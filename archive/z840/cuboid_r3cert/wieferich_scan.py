#!/usr/bin/env python3
"""Minimal-depth (t=w=1) Wieferich-instance decision scan over the 428 uniform families.
For each family, instantiate t_i=1, w_i=1 (alpha=(2,2,2)); pick the condition whose modulus-prime is bounded
by its operand (any '1 +- M' sum/diff condition bounds that prime by sqrt|M^2 +- 1|); enumerate square divisors;
check the other two conditions exactly.  Zero hits across all families = comprehensive emptiness evidence;
any hit is a near-solution of the block system (E != 0 check separates it from an actual cuboid).
Usage: wieferich_scan.py shard nshards [Pmax]"""
import sys, re
from sympy import primerange, factorint, isprime
sys.path.insert(0,'code/breakthrough')
shard,nsh=int(sys.argv[1]),int(sys.argv[2])
Pmax=int(sys.argv[3]) if len(sys.argv)>3 else 150
# parse the explicit systems
branches=[]
cur=None
for line in open('data/breakthrough/regen/surv428_congs_v2.txt'):
    if line.startswith('BRANCH'):
        cur={'head':line.strip(),'conds':[]}; branches.append(cur)
    elif line.strip() and cur is not None:
        m=re.match(r'([pqr])\^\(2\*t(\d)\) \| \((.+)\)\^2 ([+-]) \((.+)\)\^2',line.strip())
        if m: cur['conds'].append((m.group(1),int(m.group(2)),m.group(3),m.group(4),m.group(5)))
def ev(expr, P,Q,R):
    # expr like 'r^(t2)*q^(w1*2)' with t=w=1 -> exponent per prime = count occurrences with multipliers
    if expr=='1': return 1
    val=1
    for part in expr.split('*'):
        part=part.strip()
        mm=re.match(r'([pqr])\^\((t|w)(\d)(?:\*(\d+))?\)',part)
        if not mm: return None
        base={'p':P,'q':Q,'r':R}[mm.group(1)]
        e=int(mm.group(4) or 1)   # t=w=1
        val*=base**e
    return val
hits=[]
mine=[b for i,b in enumerate(branches) if i%nsh==shard]
for b in mine:
    conds=b['conds']
    if len(conds)!=3: continue
    # choose a condition with '1' as an operand to bound its modulus prime
    pick=None
    for ci,(mp,ti,A,sg,B) in enumerate(conds):
        if A=='1' or B=='1': pick=ci; break
    if pick is None: continue
    mp,ti,A,sg,B=conds[pick]
    others=[c for i,c in enumerate(conds) if i!=pick]
    prm='pqr'
    freeps=[c for c in prm if c!=mp]
    for P1 in primerange(3,Pmax):
        for P2 in primerange(3,Pmax):
            if P2==P1: continue
            vals={freeps[0]:P1,freeps[1]:P2,mp:1}
            M=ev(A if B=='1' else B, vals.get('p',1),vals.get('q',1),vals.get('r',1))
            if M is None: break
            N=M*M+1 if sg=='+' else abs(M*M-1)
            if N<=1: continue
            try: f=factorint(N,limit=100000)
            except Exception: continue
            for rr,e in f.items():
                if e>=2 and rr>2 and isprime(rr) and rr!=P1 and rr!=P2:
                    vals[mp]=rr
                    ok=True
                    for (mp2,ti2,A2,sg2,B2) in others:
                        mod=vals[mp2]**2
                        a2=ev(A2,vals.get('p',1),vals.get('q',1),vals.get('r',1))
                        b2=ev(B2,vals.get('p',1),vals.get('q',1),vals.get('r',1))
                        if a2 is None or b2 is None: ok=False; break
                        v=(a2*a2+b2*b2) if sg2=='+' else (a2*a2-b2*b2)
                        if v% mod: ok=False; break
                    if ok: hits.append((b['head'],vals))
print(f"shard{shard}: families {len(mine)}, hits {len(hits)}")
for h in hits[:5]: print("HIT",h)
