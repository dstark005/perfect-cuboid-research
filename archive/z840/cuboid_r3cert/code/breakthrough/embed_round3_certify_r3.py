#!/usr/bin/env python3
"""Certified re-verification of the round-3 embed sweep: every claimed kill must have ALL E3-branches
exact-Farkas infeasible; run after embed_round3_run completes."""
import sys, itertools, collections
sys.path.insert(0,'code/breakthrough')
import block_engine as BE
from block_engine import TYPES, Fr
import block_round3 as R3
from block_round3 import ext, ZERO, NV, idx, base3, branches_E3, lp_feasible3, lp_feasible3_cert
CUTS=[(0.05,1.9503),(0.1,1.4748),(0.2,1.0231),(0.3,0.7777),(0.4,0.6162)]
# caps g(c)=c-0.5*log2(2^{2c}-1) rounded UP-safe? g must be an UPPER bound: rounded UP is safe for validity of
# sig<=cap.  Values above are g(c) rounded up at 4 decimals.
def main():
  shard,nsh=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1)
  res=collections.Counter(); n=0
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
              verdict='killed'
              for dpat in itertools.product([True,False],repeat=len(diffs)):
                  rows=[(ext(c),Fr(k2),s) for c,k2,s in BE.cong_rows(congs,use_diff=True,diff_nonzero=dict(zip(diffs,dpat)))]
                  # singleton-factor row (ask-math q590 S1): for a singleton prime w assigned with depth t,
                  # w^{2t} | (A-B)(A+B) with w | exactly one factor, that factor even => 2 w^{2t} <= A+-B < 2A
                  # => w^{2t} < A: strict row 2*y_T < log2(maxop).  Valid at omega=3 embed (all types singleton).
                  for cg in congs:
                      if cg['kind']=='C1d' and dict(zip(diffs,dpat)).get(cg['k'],False):
                          rows.append((ext([2*x for x in cg['mod']]),Fr(0),True) if False else
                                      tuple([[a-b for a,b in zip(ext([2*x for x in cg['mod']]),ext(cg['maxop']))],Fr(0),True]))
                  for ebr in branches_E3():
                      f=lp_feasible3_cert(base+wrows+rows+ebr)
                      if f is not True:
                          verdict='residual' if f is False else 'unverified'
                          break
                  if verdict!='killed': break
              res[verdict]+=1; n+=1
              if n%256==0: print(f"...{n} {dict(res)}",flush=True)
  print(f"CERTIFIED-SHARD{shard} FINAL:",dict(res))

if __name__=='__main__': main()
