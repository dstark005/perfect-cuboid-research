#!/usr/bin/env python3
"""Certified upper bounds on the SUM-condition quotient m = (A^2+B^2)/modulus^2 for each of the 428 survivors
under the strengthened system.  Bounded m => the branch reduces to finitely many negative-Pell families."""
import sys, itertools, re
sys.path.insert(0,'code/breakthrough')
import block_engine as BE
from block_engine import TYPES, Fr
import block_round3 as R3
from block_round3 import ext, ZERO, NV, idx, base3, branches_E3, lp_feasible3
import numpy as np
from scipy.optimize import linprog
def lp_max3c(obj,cons):
    A=[[float(x) for x in c] for c,k,s in cons]; B=[float(k) for c,k,s in cons]
    res=linprog([-float(x) for x in obj],A_ub=np.array(A),b_ub=np.array(B),bounds=[(0,1e7)]*NV,method='highs')
    if res.status!=0: return None
    from fractions import Fraction as Fx
    lam=[Fx(-m).limit_denominator(10**9) if -m>1e-12 else Fx(0) for m in res.ineqlin.marginals]
    tot=[Fx(0)]*NV; rhs=Fx(0)
    for (c,k,s),l in zip(cons,lam):
        if l==0: continue
        for i2 in range(NV): tot[i2]+=l*c[i2]
        rhs+=l*k
    if all(t-o>=0 for t,o in zip(tot,obj)) and all(l>=0 for l in lam): return rhs
    return ('float',-res.fun)
def main():
  shard,nsh=int(sys.argv[1]),int(sys.argv[2])
  rows=[l.split() for l in open('data/breakthrough/regen/surv428.txt') if l.startswith('SURV')]
  mine=rows[shard::nsh]
  for t in mine:
    Tb,Tc,Tz=int(t[1]),int(t[2]),int(t[3]); L=t[4]
    m=re.match(r".*\(([\d, ]+)\) \(([TrueFals, ]+)\)"," ".join(t))
    wp=tuple(int(x) for x in m.group(1).split(','))
    dpat=tuple(x.strip()=='True' for x in m.group(2).split(','))
    chosen={Tb,Tc,Tz}
    fixr=[]
    for k,(asg,pl) in enumerate(TYPES):
        for nm in ([f'x{k}'] if asg=='-' else [f'y{k}',f'w{k}']):
            if k not in chosen:
                e=[Fr(0)]*NV; e[idx[nm]]=Fr(1); fixr.append((e,Fr(0),False))
    for k in chosen:
        e=[Fr(0)]*NV; e[idx[f'y{k}']]=Fr(-1); fixr.append((e,Fr(-3,2),False))
    for k in R3.split_types['b']+R3.split_types['c']:
        if k not in chosen:
            for nm in (f'yP{k}',f'yM{k}'):
                e=[Fr(0)]*NV; e[idx[nm]]=Fr(1); fixr.append((e,Fr(0),False))
    wrows=[]
    for k,wpb in zip((Tb,Tc,Tz),wp):
        e=[Fr(0)]*NV; e[idx[f'w{k}']]=Fr(1 if wpb==0 else -1)
        wrows.append((e,Fr(0) if wpb==0 else Fr(-3,2),False))
    congs=[cg for cg in BE.build_congs(L) if cg['k'] in chosen and cg['kind']!='C2']
    diffs=[cg['k'] for cg in congs if cg['kind']=='C1d']
    rws=[(ext(c),Fr(k2),s) for c,k2,s in BE.cong_rows([c for c in congs if c['kind']=='C1d'],use_diff=True,diff_nonzero=dict(zip(diffs,dpat)))]
    for cg in congs:
        if cg['kind']=='C1d' and dict(zip(diffs,dpat)).get(cg['k'],False):
            rws.append(([a-b for a,b in zip(ext([2*x for x in cg['mod']]),ext(cg['maxop']))],Fr(0),True))
    best=None
    for ebr in branches_E3():
        cons=base3(L)+fixr+wrows+rws+ebr
        if lp_feasible3(cons)!='feasible': continue
        dsel=[cg for cg in congs if cg['kind']=='C1d' and dict(zip(diffs,dpat)).get(cg['k'],False)]
        for cg in dsel:
            obj=[a-b for a,b in zip(ext(cg['maxop']),[Fr(1,2)*x for x in ext([2*x for x in cg['mod']])])]
            # log m <= 2*maxop + 1 - 2*mod: objective = 2*maxop - 2*mod, bound m-log = val+1
            obj=[2*a-2*b for a,b in zip(ext(cg['maxop']),ext(cg['mod']))]
            v=lp_max3c(obj,cons)
            if v is None: continue
            val=(v[1] if isinstance(v,tuple) else float(v))+1
            best=val if best is None else max(best,val)
    print(f"DIFQ {Tb} {Tc} {Tz} {L} {wp} {'inf' if best is None else round(best,2)}",flush=True)
if __name__=='__main__': main()
