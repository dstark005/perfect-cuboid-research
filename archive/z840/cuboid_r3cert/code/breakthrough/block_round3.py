#!/usr/bin/env python3
"""Round-3 block extension: element-log variables + square-splitting rows.
New variables (appended to block_engine's 56): zb, zc, zz = log2 of the elements b, c, z; and for every type
assigned to b or c, a sign-split y_T = yP_T + yM_T (the h-part sub-blocks dividing z-elem or z+elem).
Valid rows (derivations in reports/BLOCK_FRAMEWORK.md §8):
  E1: elem < v/2:  zeta_e <= logv_e - 1        E2: hypotenuse: zc? -> zeta_z > zeta_L, zeta_z <= zeta_L + 1/2
  E3: 2*zeta_e >= ... via branch on u_e <= a/2: [logu_e <= loga-1 AND zeta_e >= logv_e - 3/2] OR
      [logu_e >= loga-1 AND zeta_e <= loga]     (both sound; branch handled as disjunction -> 2 cases)
  S1 (split, T assigned to b): prod_+ p^{2t} | z-c and prod_- p^{2t} | z+c (CRT over sub-blocks; each p | h_b
      divides exactly one of z∓c), z-c = b^2/(z+c) <= b^2/z:
        2*YP_b <= 2 zeta_b - zeta_z          2*YM_b <= zeta_z + 1        YP_b + YM_b = sum y_T (b-assigned)
      and same for c with b<->c.
All constraints degrade safely for empty blocks."""
import sys, itertools
sys.path.insert(0,'code/breakthrough')
import block_engine as BE
from block_engine import TYPES, Fr, le, add, sc, v as bev, ZERO as BZERO, idx as bidx, names as bnames
import numpy as np
from scipy.optimize import linprog

names=list(bnames)+['zb','zc','zz']
split_types={'b':[],'c':[]}
for k,(asg,pl) in enumerate(TYPES):
    if asg in ('b','c'):
        split_types[asg].append(k)
        names+=[f'yP{k}',f'yM{k}']
NV=len(names); idx={n:i for i,n in enumerate(names)}
def ext(vec56):
    return [Fr(x) for x in vec56]+[Fr(0)]*(NV-len(vec56))
def ev(**kw):
    r=[Fr(0)]*NV
    for k,c in kw.items(): r[idx[k]]+=Fr(c)
    return r
ZERO=[Fr(0)]*NV
def eadd(*vs):
    r=[Fr(0)]*NV
    for a in vs:
        for i in range(NV): r[i]+=a[i]
    return r
def esc(a,c): return [Fr(c)*x for x in a]
def ele(l,r,strict=False,const=0): return ([p-q for p,q in zip(l,r)],Fr(const),strict)
logu={e:ext(BE.logu[e]) for e in 'bcz'}; logv={e:ext(BE.logv[e]) for e in 'bcz'}
loga=ext(BE.loga)
zeta={'b':ev(zb=1),'c':ev(zc=1),'z':ev(zz=1)}
def base3(L):
    Sm='c' if L=='b' else 'b'
    cons=[ (ext(c),Fr(k),s) for c,k,s in BE.base_cons(L) ]
    for cg in BE.build_congs(L):
        pass
    cons+=[ (ext(c),Fr(k),s) for c,k,s in BE.cong_rows(BE.build_congs(L),use_diff=False) ]
    for e in 'bcz':
        cons.append(ele(zeta[e],logv[e],False,-1))                 # elem <= v/2
        cons.append(ele(bZ3:=ZERO,zeta[e],False,-Fr(2)))           # elem == 0 mod 4 (lemma 2c) -> elem >= 4 -> zeta >= 2
    cons.append(ele(zeta[L],zeta['z'],True))                       # L < z
    cons.append(ele(zeta['z'],zeta[L],False,Fr(1,2)))              # z <= sqrt2 L
    cons.append(ele(zeta[Sm],zeta[L],True))                        # S < L
    # splits
    for eL,other in (('b','c'),('c','b')):
        Ysum=ZERO
        for k in split_types[eL]:
            Ysum=eadd(Ysum,ev(**{f'y{k}':-1}),ev(**{f'yP{k}':1}),ev(**{f'yM{k}':1}))
        # yP+yM = y per type
        for k in split_types[eL]:
            row=eadd(ev(**{f'yP{k}':1}),ev(**{f'yM{k}':1}),ev(**{f'y{k}':-1}))
            cons.append((row,Fr(0),False)); cons.append(([-x for x in row],Fr(0),False))
        YP=ZERO; YM=ZERO
        for k in split_types[eL]:
            YP=eadd(YP,ev(**{f'yP{k}':1})); YM=eadd(YM,ev(**{f'yM{k}':1}))
        cons.append(ele(esc(YP,2),eadd(esc(zeta[eL],2),esc(zeta['z'],-1))))   # 2YP <= 2 zeta_e - zeta_z
        cons.append(ele(esc(YM,2),zeta['z'],False,1))                          # 2YM <= zeta_z + 1
    return cons
def branches_E3():
    # disjunction per element: (u <= a/2 & zeta >= logv - 3/2) OR (u >= a/2 & zeta <= loga)
    out=[]
    for combo in itertools.product([0,1],repeat=3):
        rows=[]
        for e,c in zip('bcz',combo):
            if c==0:
                rows.append(ele(logu[e],loga,False,-1))
                rows.append(ele(logv[e],zeta[e],False,Fr(3,2)))
            else:
                rows.append(ele(loga,logu[e],False,1))
                rows.append(ele(zeta[e],loga,False,0))
        out.append(rows)
    return out
def lp_feasible3(cons):
    A=[[float(x) for x in c] for c,k,s in cons]; B=[float(k) for c,k,s in cons]; St=[s for c,k,s in cons]
    A2=[r+([1.0] if s else [0.0]) for r,s in zip(A,St)]
    res=linprog([0.0]*NV+[-1.0],A_ub=np.array(A2),b_ub=np.array(B),bounds=[(0,1e7)]*NV+[(None,1.0)],method='highs')
    if res.status!=0: return 'unknown'
    return res.fun<-1e-9 and 'feasible' or 'infeasible(float)'
def lp_max3(obj,cons):
    A=[[float(x) for x in c] for c,k,s in cons]; B=[float(k) for c,k,s in cons]
    res=linprog([-float(x) for x in obj],A_ub=np.array(A),b_ub=np.array(B),bounds=[(0,1e7)]*NV,method='highs')
    return (-res.fun) if res.status==0 else None
if __name__=='__main__':
    ycorner=ext(add(BE.hlog['b'],BE.hlog['c'],BE.hlog['z']))
    for L in 'bc':
        base=base3(L)
        for bi,ebr in enumerate(branches_E3()):
            cons=base+ebr
            st=lp_feasible3(cons)
            if st!='feasible':
                print(f"L={L} E3-branch {bi}: {st}"); continue
            consn=cons+[ele(loga,ZERO,False,100),ele(ZERO,loga,False,-100)]
            th=lp_max3(ycorner,consn)
            print(f"L={L} E3-branch {bi}: feasible; max theta*100 = {th if th is None else round(th,2)}")

def lp_feasible3_cert(cons):
    """certified: True = exact-Farkas-verified infeasible; False = feasible; 'unverified' otherwise"""
    from fractions import Fraction as Fx
    A=[[float(x) for x in c] for c,k,s in cons]; B=[float(k) for c,k,s in cons]; St=[s for c,k,s in cons]
    A1=[r+[-1.0] for r in A]
    res=linprog([0.0]*NV+[1.0],A_ub=np.array(A1),b_ub=np.array(B),bounds=[(0,1e7)]*NV+[(0,None)],method='highs')
    def certify(lam):
        tot=[Fx(0)]*NV; rhs=Fx(0); sw=Fx(0)
        for (c,k,s),l in zip(cons,lam):
            if l==0: continue
            for i in range(NV): tot[i]+=l*c[i]
            rhs+=l*k
            if s: sw+=l
        return all(x>=0 for x in tot) and (rhs<0 or (rhs==0 and sw>0))
    if res.status==0 and res.fun>1e-9:
        lam=[Fx(-m).limit_denominator(10**9) if -m>1e-12 else Fx(0) for m in res.ineqlin.marginals]
        if all(l>=0 for l in lam) and certify(lam): return True
        return 'unverified'
    A2=[r+([1.0] if s else [0.0]) for r,s in zip(A,St)]
    res=linprog([0.0]*NV+[-1.0],A_ub=np.array(A2),b_ub=np.array(B),bounds=[(0,1e7)]*NV+[(None,1.0)],method='highs')
    if res.status!=0: return 'unverified'
    if -res.fun>1e-9: return False
    lam=[Fx(-m).limit_denominator(10**9) if -m>1e-12 else Fx(0) for m in res.ineqlin.marginals]
    if all(l>=0 for l in lam) and certify(lam): return True
    return 'unverified'
