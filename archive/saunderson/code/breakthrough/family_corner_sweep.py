#!/usr/bin/env python3
"""Symbolic ALL-DEPTH family corner sweep (C257 mechanization).
For each of the 428 branches: build the block equation over the six block symbols
P=p^{2t0},Q=q^{2t1},R=r^{2t2},U=p^{2w0},V=q^{2w1},W=r^{2w2}; for each assigned variable X in {P,Q,R}
form the quadratic; test A2<0<C0 and E(1)<0 by factored-dominance over the aggregate 6-var log cone
(rows: logs>=3 or =0 per wpat; the certified window rows in block-log space).
A certified triple (A2<0, C0>0, E(1)<0) proves the family empty FOR ALL DEPTHS (root<1<=X/9)."""
import sys, re, math
sys.path.insert(0,'code/breakthrough')
from block_engine import TYPES
from fm_forced import fm_inf_n as fm_inf
from fractions import Fraction as F
import sympy as s
SY=s.symbols("BP BQ BR BU BV BW",positive=True)
BP,BQ,BR,BU,BV,BW=SY
# log-space: variables (lP,lQ,lR,lU,lV,lW) with u_e etc linear
def lam_exponents(types,wpat):
    """u_e exponent vectors over (P,Q,R,U,V,W): contribution of block i:
       to u_e: t-part: 1_{e=asg} * (1 in X_i-slot ... but exponents are in terms of X=p^{2t}: u_e has p^{lambda}
       with lambda = 1_{e=asg} t + 2*(w if e=asg&r) or 2(t+w) if e!=asg&r.
       In block symbols: p^{t}=X^{1/2}, p^{w}=Wsym^{1/2} => u_e = prod X_i^{a_i} Usym_i^{b_i} with
       a,b in halves. Return exponent 6-vectors (halves as Fractions)."""
    out={}
    for e in 'bcz':
        vec=[F(0)]*6
        for i,k in enumerate(types):
            asg,pl=TYPES[k]
            tslot=i; wslot=3+i
            if e==asg:
                vec[tslot]+=F(1,2)
                if pl[asg]=='r': vec[wslot]+=F(1)
            else:
                if pl[e]=='r':
                    vec[tslot]+=F(1); vec[wslot]+=F(1)
        out[e]=vec
    return out
def build_logcons(types,L,wpat):
    ue=lam_exponents(types,wpat)
    la=[F(1,2)]*3+[F(1,2)]*3  # log a = sum (t_i+w_i) log p_i = 1/2(logX_i+logW_i)
    def le(l,r,strict=False,const=0): return ([a-b for a,b in zip(l,r)],-F(const),strict)
    cons=[]
    for i in range(3):
        v=[F(0)]*6; v[i]=F(1)
        cons.append(le([F(0)]*6,v,False,-F(3)))   # logX_i>=3  (p>=3,t>=1 => 2 t log p >= 2 log 3 > 3)
        w=[F(0)]*6; w[3+i]=F(1)
        if wpat[i]==0:
            cons.append(le(w,[F(0)]*6,False))     # logW<=0
            cons.append(le([F(0)]*6,w,False))     # logW>=0  => =0
        else:
            cons.append(le([F(0)]*6,w,False,-F(3)))
    Sm='c' if L=='b' else 'b'
    for e in 'bcz':
        cons.append(le(ue[e],la,True))
        # r_e<s_e rows: r/s split logs
    # r/s logs
    rl={e:[F(0)]*6 for e in 'bcz'}; sl={e:[F(0)]*6 for e in 'bcz'}
    for i,k in enumerate(types):
        asg,pl=TYPES[k]
        for e in 'bcz':
            if e==asg:
                slot=3+i
                if pl[asg]=='r': rl[e][slot]+=F(1,2)
                else: sl[e][slot]+=F(1,2)
            else:
                if pl[e]=='r': rl[e][i]+=F(1,2); rl[e][3+i]+=F(1,2)
                else: sl[e][i]+=F(1,2); sl[e][3+i]+=F(1,2)
    for e in 'bcz': cons.append(le(rl[e],sl[e],True))
    cons.append(le(ue['z'],ue[L],True))
    cons.append(le(ue[L],ue['z'],True,F(1,2)))
    cons.append(le(ue[L],ue[Sm],True))
    cons.append(le(la,[a+b+c for a,b,c in zip(ue['b'],ue['c'],ue['z'])],True,F(1,2)))
    return cons,ue
def forced_gt6(cons,v1,v2,margin=F(0)):
    neg=([a-b for a,b in zip(v1,v2)],-F(margin),False)
    return fm_inf(cons+[neg])
def sign6(cons,ex):
    ex=s.factor(ex)
    if ex.is_number: return ('+' if ex>0 else '-') if ex!=0 else '0'
    sgn=1
    for fac in s.Mul.make_args(ex):
        base,expo=fac.as_base_exp()
        if expo%2==0: continue
        if base.is_number:
            if base<0: sgn=-sgn
            continue
        poly=s.Poly(s.expand(base),*SY)
        terms=list(zip(poly.monoms(),poly.coeffs()))
        pos=[(m,c) for m,c in terms if c>0]; neg=[(m,c) for m,c in terms if c<0]
        if not neg: continue
        if not pos: sgn=-sgn; continue
        def dom(A,B):
            nA=len(A)
            for mB,cB in B:
                ok=True
                for mA,cA in A:
                    ratio=float(nA)*abs(cA)/abs(cB)
                    marg=F(int(math.ceil(math.log2(ratio)*1000)),1000) if ratio>1 else F(0)
                    if not forced_gt6(cons,[F(x) for x in mB],[F(x) for x in mA],marg): ok=False; break
                if ok: return True
            used=set()
            for mA,cA in A:
                f=False
                for j,(mB,cB) in enumerate(B):
                    if j in used: continue
                    marg=F(int(math.ceil(math.log2(float(abs(cA)/abs(cB)))*1000)),1000) if abs(cA)>abs(cB) else F(0)
                    if forced_gt6(cons,[F(x) for x in mB],[F(x) for x in mA],marg):
                        used.add(j); f=True; break
                if not f: return False
            return True
        if dom(pos,neg): sgn=-sgn; continue
        if dom(neg,pos): continue
        return '?'
    return '+' if sgn>0 else '-'
def family_verdict(types,L,wpat):
    cons,ue=build_logcons(types,L,wpat)
    if fm_inf(cons): return ('CONE-EMPTY',)
    # block equation over the six symbols
    A_=s.sqrt(BP*BQ*BR*BU*BV*BW)  # a = sqrt(prod)
    def mono(vec): return BP**vec[0]*BQ**vec[1]*BR**vec[2]*BU**vec[3]*BV**vec[4]*BW**vec[5]
    subs0={BU:1} if wpat[0]==0 else {}
    if wpat[1]==0: subs0[BV]=1
    if wpat[2]==0: subs0[BW]=1
    Us=[mono(ue[e]) for e in 'bcz']
    Eexpr=s.together((A_**2/Us[0]-Us[0])**2+(A_**2/Us[1]-Us[1])**2-(A_**2/Us[2]-Us[2])**2)
    Enum=s.expand(s.powsimp(s.fraction(s.cancel(Eexpr))[0],force=True))
    Enum=Enum.subs(subs0)
    res=[]
    for xi,X in enumerate((BP,BQ,BR)):
        try: Ep=s.Poly(Enum,X)
        except Exception: continue
        degs=sorted({m[0] for m in Ep.monoms()})
        if len(degs)<2: continue
        g=degs[1]-degs[0]
        co={(d-degs[0])//g:c for (d,),c in zip(Ep.monoms(),Ep.coeffs())}
        if max(co)!=2 or (len(degs)==3 and degs[2]-degs[1]!=g): continue
        A2,B1,C0=co.get(2,0),co.get(1,0),co.get(0,0)
        sA=sign6(cons,A2); sC=sign6(cons,C0)
        if not (sA=='-' and sC=='+'): res.append((xi,'signs',sA,sC)); continue
        sE1=sign6(cons,s.expand(A2+B1+C0))
        if sE1=='-': return ('KILLED-ALL-DEPTHS','pqr'[xi])
        res.append((xi,'E1',sE1))
    return ('open',res)
if __name__=="__main__":
    branches=[]
    for line in open('data/breakthrough/regen/surv428.txt'):
        m=re.match(r'SURV (\d+) (\d+) (\d+) ([bc]) \(([\d, ]+)\)',line)
        if m: branches.append((int(m.group(1)),int(m.group(2)),int(m.group(3)),m.group(4),tuple(int(x) for x in m.group(5).split(','))))
    lo,hi=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,len(branches))
    nk=0
    for bi in range(lo,min(hi,len(branches))):
        Tb,Tc,Tz,L,wpat=branches[bi]
        v=family_verdict((Tb,Tc,Tz),L,wpat)
        if v[0]=='KILLED-ALL-DEPTHS':
            nk+=1
            print(f"[{bi}] ({Tb},{Tc},{Tz}){L}{wpat}: {v}",flush=True)
        elif v[0]=='CONE-EMPTY':
            print(f"[{bi}] ({Tb},{Tc},{Tz}){L}{wpat}: CONE-EMPTY",flush=True)
    print(f"SWEEP {lo}..{hi}: {nk} families killed-all-depths",flush=True)
