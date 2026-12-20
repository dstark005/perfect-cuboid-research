#!/usr/bin/env python3
"""Exact-FM factor-split/pin prover for nc_smallmult residual branches (depth patterns).
FIXED: the printed modulus exponent IS the full 2t (no doubling)."""
import re, sys
from fractions import Fraction as F
L3=F(3,2)
def fm_inf(cons):
    cons=[(list(c),F(k),bool(s)) for c,k,s in cons]
    for var in range(3):
        pos=[];neg=[];zer=[]
        for c,k,s in cons:
            if c[var]>0: pos.append((c,k,s))
            elif c[var]<0: neg.append((c,k,s))
            else: zer.append((c,k,s))
        new=zer+[[[-cn[var]/cp[var]*a+b for a,b in zip(cp,cn)],-cn[var]/cp[var]*kp+kn,sp or sn]
                 for cp,kp,sp in pos for cn,kn,sn in neg]
        best={}
        for c,k,s in new:
            g=None
            for x in list(c)+[k]:
                if x!=0: g=abs(x) if g is None else min(g,abs(x))
            if g: c=[x/g for x in c]; k=k/g
            key=tuple(c)
            if key not in best or k>best[key][0] or (k==best[key][0] and s and not best[key][1]): best[key]=(k,s)
        cons=[(list(k2),v[0],v[1]) for k2,v in best.items()]
    return any(k>0 or (k==0 and s) for c,k,s in cons)
def mono(s):
    v=[0,0,0]; s=s.strip()
    if s=='1': return v
    s2=s.replace('**','^')
    for part in s2.split('*'):
        part=part.strip()
        if not part: return None
        m=re.match(r'^([pqr])(?:\^(\d+))?$',part)
        if m is None: return None
        v['pqr'.index(m.group(1))]+=int(m.group(2) or 1)
    return v
def le_fixed(l,r2,strict=False,const=0):
    # row: l - r2 <= const  (fm convention: coeffs, C, strict with sum c x + C <= 0 -> C = -const)
    return ([a-b for a,b in zip(l,r2)],-__import__('fractions').Fraction(const),strict)

def run(logpath, alpha):
    loga=[F(x) for x in alpha]
    branches=[]; cur=None
    for line in open(logpath):
        if line.startswith('RESIDUAL:'):
            m=re.match(r'RESIDUAL: hyp \(([\d, ]+)\)\|\(([\d, ]+)\) legs \(([\d, ]+)\)\|\(([\d, ]+)\) \(([\d, ]+)\)\|\(([\d, ]+)\) orient \(([\d, ]+)\) Lmax (\d)',line)
            g=[tuple(int(x) for x in m.group(i).split(',')) for i in range(1,7)]
            orient=tuple(int(x) for x in m.group(7).split(','))
            uu=[g[0] if orient[0]==0 else g[1], g[2] if orient[1]==0 else g[3], g[4] if orient[2]==0 else g[5]]
            cur={'u':uu,'Lmax':int(m.group(8)),'conds':[]}; branches.append(cur)
        elif line.startswith('AUTO'): cur=None
        elif cur is not None and line.strip().startswith(('p^','q^','r^')):
            c=line.strip().split(' : ')[0]
            m=re.match(r'^([pqr])\^(\d+) \| (.+?)\^2 ([+-]) (.+?)\^2$',c)
            if m:
                i='pqr'.index(m.group(1)); tt=int(m.group(2))   # tt = full 2t exponent
                X=mono(m.group(3)); Y=mono(m.group(5))
                if X is not None and Y is not None: cur['conds'].append((i,tt,X,Y,m.group(4)))
    nk=0
    for bi,b in enumerate(branches):
        uH,uL1,uL2=[[F(x) for x in e] for e in b['u']]
        uL,uS=(uL1,uL2) if b['Lmax']==0 else (uL2,uL1)
        le=le_fixed
        base=[]
        for i in range(3):
            e=[F(0)]*3; e[i]=F(-1); base.append((e,L3,False))
        for u in (uH,uL1,uL2): base.append(le(u,loga,True))
        base.append(le(uH,uL,True)); base.append(le(uL,uH,True,F(1,2))); base.append(le(uL,uS,True))
        base.append(le(loga,[a+b+c for a,b,c in zip(uH,uL1,uL2)],True,F(1,2)))
        dexp=[max(F(0),4*loga[i]-2*(uH[i]+uL1[i]+uL2[i])) for i in range(3)]
        base.append(le(dexp,[2*x for x in loga],True,1))    # C4 sharpened: D <= L < 2a^2
        killed=False; how=None
        for (i,tt,X,Y,sgn) in b['conds']:
            lp=[F(0)]*3; lp[i]=F(tt)
            lX=[F(x) for x in X]; lY=[F(x) for x in Y]
            if sgn=='-':
                allsub=True
                for fsum in (False,True):
                    for order in (0,1):
                        big,small=(lX,lY) if order==0 else (lY,lX)
                        rows=[le(small,big), le(lp,big,False,1 if fsum else 0)]
                        if not fm_inf(base+rows): allsub=False; break
                    if not allsub: break
                if allsub: killed=True; how=f"{'pqr'[i]}^{tt} diff-split"; break
            else:
                allsub=True
                for order in (0,1):
                    big,small=(lX,lY) if order==0 else (lY,lX)
                    rows10=[le(small,big), le(lp,[2*x for x in big],False,F(-232,100))]
                    rows2=[le(small,big), le(lp,[2*x for x in big]), le([2*x for x in big],lp,False,1)]
                    if not (fm_inf(base+rows10) and fm_inf(base+rows2)): allsub=False; break
                if allsub: killed=True; how=f"{'pqr'[i]}^{tt} sum-pins"; break
        if killed: nk+=1
        print(f"  branch {bi}: {'KILLED '+how if killed else 'OPEN'}")
    print(f"{logpath}: killed {nk}/{len(branches)}")
    return nk,len(branches)
if __name__=='__main__':
    tot=[0,0]
    for pat,al in [('2_1_1',(2,1,1)),('3_1_1',(3,1,1)),('2_2_1',(2,2,1))]:
        # log a coefficients = alpha
        k,n=run(f'data/breakthrough/regen/nc_smallmult_{pat}.log',al)
        tot[0]+=k; tot[1]+=n
    print("TOTAL:",tot[0],"/",tot[1])
