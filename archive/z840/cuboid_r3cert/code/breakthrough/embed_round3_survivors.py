#!/usr/bin/env python3
"""List the 428 strengthened-certification survivors with structure (types, wpat, first surviving dpat)."""
import sys, itertools, collections
sys.path.insert(0,'code/breakthrough')
import block_engine as BE
from block_engine import TYPES, Fr
import block_round3 as R3
from block_round3 import ext, ZERO, NV, idx, base3, branches_E3, lp_feasible3_cert
def main():
  shard,nsh=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1)
  items=list(itertools.product(range(8,16),range(16,24),range(24,32)))[shard::nsh]
  for Tb,Tc,Tz in items:
    chosen={Tb,Tc,Tz}
    fixr=[]
    for k,(asg,pl) in enumerate(TYPES):
        nm=[f'x{k}'] if asg=='-' else [f'y{k}',f'w{k}']
        for nn in nm:
            if k not in chosen:
                e=[Fr(0)]*NV; e[idx[nn]]=Fr(1); fixr.append((e,Fr(0),False))
    for k in chosen:
        e=[Fr(0)]*NV; e[idx[f'y{k}']]=Fr(-1); fixr.append((e,Fr(-3,2),False))
    for k in R3.split_types['b']+R3.split_types['c']:
        if k not in chosen:
            for nn in (f'yP{k}',f'yM{k}'):
                e=[Fr(0)]*NV; e[idx[nn]]=Fr(1); fixr.append((e,Fr(0),False))
    for L in 'bc':
        base=base3(L)+fixr
        congs=[cg for cg in BE.build_congs(L) if cg['k'] in chosen and cg['kind']=='C1d']
        diffs=[cg['k'] for cg in congs]
        for wpat in itertools.product([0,1],repeat=3):
            wrows=[]
            for k,wp in zip((Tb,Tc,Tz),wpat):
                e=[Fr(0)]*NV; e[idx[f'w{k}']]=Fr(1 if wp==0 else -1)
                wrows.append((e,Fr(0) if wp==0 else Fr(-3,2),False))
            surv=None
            for dpat in itertools.product([True,False],repeat=len(diffs)):
                rows=[(ext(c),Fr(k2),s) for c,k2,s in BE.cong_rows(congs,use_diff=True,diff_nonzero=dict(zip(diffs,dpat)))]
                for cg in congs:
                    if cg['kind']=='C1d' and dict(zip(diffs,dpat)).get(cg['k'],False):
                        rows.append(([a-b for a,b in zip(ext([2*x for x in cg['mod']]),ext(cg['maxop']))],Fr(0),True))
                allk=True
                for ebr in branches_E3():
                    if lp_feasible3_cert(base+wrows+rows+ebr) is not True: allk=False; break
                if not allk: surv=dpat; break
            if surv is not None:
                print(f"SURV {Tb} {Tc} {Tz} {L} {wpat} {surv}",flush=True)
if __name__=='__main__': main()
