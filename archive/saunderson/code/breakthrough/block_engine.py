#!/usr/bin/env python3
"""
BLOCK ENGINE: omega-independent LP relaxation of the perfect cuboid divisor system.
Setting: a odd edge; b,c,z the three companion legs (b^2+c^2=z^2, z the hypotenuse of that triple);
each element e has canonical a = h_e r_e s_e (gcd(r_e,s_e)=1, r_e<s_e), u_e=h_e r_e^2, v_e=h_e s_e^2,
2*elem = v_e - u_e; h_b,h_c,h_z pairwise coprime.  Every prime p|a gets a JOINT TYPE:
 (assigned element in {-,b,c,z}; for each element the side r/s of its placement; assigned prime p has
  v_p(h_j)=t>=1 with residual alpha-t on side r/s of its own element; in other elements it sits FULLY (alpha) on r or s).
Aggregate log2-variables per type: unassigned x_T; assigned y_T (h-part), w_T (residual).
Validity of every constraint for composite blocks: CRT over the type (formal uniformity), parity of odd halves,
unique factorization for monomial identities, block claims A/B/C/D verified exactly (block_claims_test.py).
Congruence catalogue (operands = monomials in blocks; reduce by coefficientwise-min gcd; max operand known from
the half chain u_z<u_L<u_S<a<v_S<v_L<v_z):
 C1 (T assigned j; modulus Y=y-block^2): Hfree(e1)^2 +- Hfree(e2)^2 == 0 mod Y^2, sum iff j==z.
    sum: quotient == 2 mod 8 (>=2): max_m >= y_T.   diff: quotient == 0 mod 8; if nonzero |m|>=8: max_m >= y_T+3/2;
    m==0 <=> all support blocks trivial (pairwise-coprime monomial identity).
 C2 (T unassigned; modulus X=x-block^2): Hfree(b)^2+Hfree(c)^2-Hfree(z)^2 == 0 mod X^2, quotient == 1 mod 8 => nonzero:
    max_m >= x_T - 4/5.
 C3 (T assigned j; modulus B=(y+w)-block^2): full-block congruence keeping own small half S_j (v_j if residual in r, else u_j):
    j=z: Hfree(b)^2+Hfree(c)^2-S_z^2 == 0 mod B^2 (quotient == 1 mod 8);  j=b or c: Hfree(z)^2-Hfree(other)^2-S_j^2 == 0
    mod B^2 (quotient == 7 mod 8); nonzero either way: max_m >= (y_T+w_T) - 4/5.
"""
import itertools, sys, collections
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog

TYPES=[]
for e in ['-','b','c','z']:
    others=[o for o in 'bcz' if o!=e]
    if e=='-':
        for pl in itertools.product('rs',repeat=3):
            TYPES.append(('-',dict(zip('bcz',pl))))
    else:
        for respl in 'rs':
            for pl in itertools.product('rs',repeat=2):
                d=dict(zip(others,pl)); d[e]=respl
                TYPES.append((e,d))
names=[]
for k,(asg,pl) in enumerate(TYPES):
    if asg=='-': names.append(f'x{k}')
    else: names+=[f'y{k}',f'w{k}']
NV=len(names); idx={n:i for i,n in enumerate(names)}
def v(**kw):
    r=[Fr(0)]*NV
    for k,c in kw.items(): r[idx[k]]+=Fr(c)
    return r
def add(*vs):
    r=[Fr(0)]*NV
    for a in vs:
        for i in range(NV): r[i]+=a[i]
    return r
def sc(a,c): return [Fr(c)*x for x in a]
ZERO=[Fr(0)]*NV
def le(l,r,strict=False,const=0): return ([p-q for p,q in zip(l,r)],Fr(const),strict)

# aggregate log vectors
hlog={e:ZERO for e in 'bcz'}; rlog={e:ZERO for e in 'bcz'}; slog={e:ZERO for e in 'bcz'}
for k,(asg,pl) in enumerate(TYPES):
    if asg=='-':
        xv=v(**{f'x{k}':1})
        for e in 'bcz':
            if pl[e]=='r': rlog[e]=add(rlog[e],xv)
            else: slog[e]=add(slog[e],xv)
    else:
        yv=v(**{f'y{k}':1}); wv=v(**{f'w{k}':1}); full=add(yv,wv)
        hlog[asg]=add(hlog[asg],yv)
        if pl[asg]=='r': rlog[asg]=add(rlog[asg],wv)
        else: slog[asg]=add(slog[asg],wv)
        for e in 'bcz':
            if e==asg: continue
            if pl[e]=='r': rlog[e]=add(rlog[e],full)
            else: slog[e]=add(slog[e],full)
logu={e:add(hlog[e],sc(rlog[e],2)) for e in 'bcz'}
logv={e:add(hlog[e],sc(slog[e],2)) for e in 'bcz'}
loga=add(hlog['b'],rlog['b'],slog['b'])

# C4: global denominator congruence.  a^4 M = u_b^2 u_c^2 u_z^2 (2a^2 - u_b^2 - u_c^2 + u_z^2), M integer,
# so D := prod_p p^{max(0, 4 alpha - 2(e_b+e_c+e_z))} divides LHS := 2a^2-u_b^2-u_c^2+u_z^2;
# LHS odd (== 1 mod 8) and 0 < LHS < 3a^2  =>  D <= 3 a^2 unconditionally.  Per type the exponent is sign-uniform:
# unassigned sss: 4x ; assigned res-r with others all s: 2y ; assigned res-s with others all s: 2y+4w ; else 0.
dlog=ZERO
for _k,(_asg,_pl) in enumerate(TYPES):
    if _asg=='-':
        if all(_pl[_e]=='s' for _e in 'bcz'): dlog=add(dlog,sc(v(**{f'x{_k}':1}),4))
    else:
        _others=[o for o in 'bcz' if o!=_asg]
        if sum(1 for _e in _others if _pl[_e]=='r')==0:
            if _pl[_asg]=='r': dlog=add(dlog,sc(v(**{f'y{_k}':1}),2))
            else: dlog=add(dlog,add(sc(v(**{f'y{_k}':1}),2),sc(v(**{f'w{_k}':1}),4)))


def lp_feasible(cons, ret_point=False):
    A=[[float(x) for x in c] for c,rr,s in cons]; B=[float(rr) for c,rr,s in cons]; St=[s for c,rr,s in cons]
    def certify(lam):
        tot=[Fr(0)]*NV; rhs=Fr(0); sw=Fr(0)
        for (c,rr,s),l in zip(cons,lam):
            if l==0: continue
            for k in range(NV): tot[k]+=l*c[k]
            rhs+=l*rr
            if s: sw+=l
        return all(x==0 for x in tot) and (rhs<0 or (rhs==0 and sw>0))
    A1=[row+[-1.0] for row in A]
    res=linprog([0.0]*NV+[1.0],A_ub=np.array(A1),b_ub=np.array(B),bounds=[(0,1e7)]*NV+[(0,None)],method='highs')
    if res.status==0 and res.fun>1e-9:
        lam=[Fr(-m).limit_denominator(10**7) if -m>1e-12 else Fr(0) for m in res.ineqlin.marginals]
        # bounds x>=0 are implicit; fold their duals: certify allows leftover NONNEGATIVE coefficients? No:
        # we require sum lam*c + mu*(-e_k) = 0 with mu>=0  <=>  tot >= 0 componentwise.
        tot=[Fr(0)]*NV; rhs=Fr(0); sw=Fr(0)
        for (c,rr,s),l in zip(cons,lam):
            if l==0: continue
            for k in range(NV): tot[k]+=l*c[k]
            rhs+=l*rr
            if s: sw+=l
        if all(x>=0 for x in tot) and (rhs<0 or (rhs==0 and sw>0)): return True
        return 'unverified'
    A2=[row+([1.0] if s else [0.0]) for row,s in zip(A,St)]
    res=linprog([0.0]*NV+[-1.0],A_ub=np.array(A2),b_ub=np.array(B),bounds=[(0,1e7)]*NV+[(None,1.0)],method='highs')
    if res.status!=0: return 'unverified'
    if -res.fun>1e-9:
        return (False,res.x[:NV]) if ret_point else False
    lam=[Fr(-m).limit_denominator(10**7) if -m>1e-12 else Fr(0) for m in res.ineqlin.marginals]
    tot=[Fr(0)]*NV; rhs=Fr(0); sw=Fr(0)
    for (c,rr,s),l in zip(cons,lam):
        if l==0: continue
        for k in range(NV): tot[k]+=l*c[k]
        rhs+=l*rr
        if s: sw+=l
    if all(x>=0 for x in tot) and (rhs<0 or (rhs==0 and sw>0)): return True
    return 'unverified'

def lp_max(obj, cons):
    """certified upper bound on obj over cons (with implicit var>=0); returns Fr bound or None"""
    A=[[float(x) for x in c] for c,rr,s in cons]; B=[float(rr) for c,rr,s in cons]
    res=linprog([-float(x) for x in obj],A_ub=np.array(A),b_ub=np.array(B),bounds=[(0,1e7)]*NV,method='highs')
    if res.status!=0: return None
    if -res.fun>1e6: return None
    lam=[Fr(-m).limit_denominator(10**8) if -m>1e-12 else Fr(0) for m in res.ineqlin.marginals]
    tot=[Fr(0)]*NV; rhs=Fr(0)
    for (c,rr,s),l in zip(cons,lam):
        if l==0: continue
        for k in range(NV): tot[k]+=l*c[k]
        rhs+=l*rr
    # need sum lam*c - obj >= 0 componentwise (slack covered by var>=0 duals)
    if all(t-o>=0 for t,o in zip(tot,obj)): return rhs
    return None

def gcd_vec(vecs):
    g=[min(xs) for xs in zip(*vecs)]
    return g
def reduce_ops(ops):
    g=gcd_vec([o[1] for o in ops])
    return [(rank,[a-b for a,b in zip(vec,g)]) for rank,vec in ops]

def half_and_rank(e, side_in_r, L):
    """T-free half of element e when the block sits (fully) in r_e (side_in_r) -> free half is v_e, else u_e.
       rank in chain u_z(0) < u_L(1) < u_S(2) < v_S(4) < v_L(5) < v_z(6)"""
    Sm='c' if L=='b' else 'b'
    ur={'z':0,L:1,Sm:2}; vr={Sm:4,L:5,'z':6}
    if side_in_r: return (vr[e], logv[e])
    else: return (ur[e], logu[e])

def build_congs(L):
    """returns list of congruence dicts"""
    congs=[]
    Sm='c' if L=='b' else 'b'
    ur={'z':0,L:1,Sm:2}; vr={Sm:4,L:5,'z':6}
    for k,(asg,pl) in enumerate(TYPES):
        if asg=='-':
            ops=[half_and_rank(e, pl[e]=='r', L) for e in 'bcz']
            ops=reduce_ops(ops)
            mx=max(ops,key=lambda o:o[0])[1]
            congs.append(dict(kind='C2',k=k,mod=v(**{f'x{k}':1}),maxop=mx,floor=Fr(-4,5)))
        else:
            others=[o for o in 'bcz' if o!=asg]
            ops=[half_and_rank(e, pl[e]=='r', L) for e in others]
            ops2=reduce_ops(ops)
            mx=max(ops2,key=lambda o:o[0])[1]
            is_sum=(asg=='z')
            supp=[i for i in range(NV) if any(o[1][i]!=0 for o in ops2)]
            congs.append(dict(kind='C1s' if is_sum else 'C1d',k=k,mod=v(**{f'y{k}':1}),maxop=mx,
                              floor=Fr(0) if is_sum else Fr(3,2),supp=supp))
            # C3: own small half = v_j if residual in r else u_j; rank from chain
            if pl[asg]=='r': own=(vr[asg],logv[asg])
            else: own=(ur[asg],logu[asg])
            ops3=[half_and_rank(e, pl[e]=='r', L) for e in others]+[own]
            ops3=reduce_ops(ops3)
            mx3=max(ops3,key=lambda o:o[0])[1]
            congs.append(dict(kind='C3',k=k,mod=add(v(**{f'y{k}':1}),v(**{f'w{k}':1})),maxop=mx3,floor=Fr(-4,5)))
    return congs

def base_cons(L):
    Sm='c' if L=='b' else 'b'
    cons=[]
    for e in 'bcz':
        cons.append(le(v(),logu[e],False,Fr(-3,2)))     # u_e >= 3  (v() = zero vec; 0 <= logu - 3/2)
        cons.append(le(logu[e],loga,True))              # u_e < a
        cons.append(le(rlog[e],slog[e],True))           # r_e < s_e
    cons.append(le(logu['z'],logu[L],True))
    cons.append(le(logu[L],add(logu['z'],v()),True,Fr(1,2)))   # u_L < sqrt2 u_z
    cons.append(le(logu[L],logu[Sm],True))
    cons.append(le(loga,add(logu['b'],logu['c'],logu['z']),True,Fr(1,2)))  # u_b u_c u_z > a/sqrt2
    cons.append(le(dlog,sc(loga,2),True,1))   # C4 sharpened: D <= L < 2 a^2 (u_z<u_b,u_c => 0<L<2a^2)
    return cons

def cong_rows(congs, use_diff=True, diff_nonzero=None):
    """round-1 linear rows; diff congruences included per diff_nonzero dict k->True(nonzero)/False(zero-branch)"""
    rows=[]; zero_forced=[]
    for cg in congs:
        if cg['kind']=='C1d':
            if not use_diff: continue
            nz = True if diff_nonzero is None else diff_nonzero.get(cg['k'],None)
            if nz is None: continue
            if nz: rows.append(le(add(cg['mod'],v()),cg['maxop'],False,-cg['floor']))
            else: zero_forced+=cg['supp']
        else:
            rows.append(le(add(cg['mod'],v()),cg['maxop'],False,-cg['floor']))
    for i in set(zero_forced):
        ei=[Fr(0)]*NV; ei[i]=Fr(1)
        rows.append(le(ei,ZERO))    # var <= 0 (with >=0 -> =0)
    return rows

def class_cons(corner_set):
    """corner at e: h_e=1 -> all assigned-to-e types empty; else h_e >= 3"""
    rows=[]
    for e in 'bcz':
        ts=[k for k,(asg,pl) in enumerate(TYPES) if asg==e]
        if e in corner_set:
            for k in ts:
                for nm in (f'y{k}',f'w{k}'):
                    ei=[Fr(0)]*NV; ei[idx[nm]]=Fr(1); rows.append(le(ei,ZERO))
        else:
            rows.append(le(v(),hlog[e],False,Fr(-3,2)))
    return rows

def run_universal():
    print("== UNIVERSAL (all types, diffs dropped) ==")
    for L in 'bc':
        congs=build_congs(L)
        cons=base_cons(L)+cong_rows(congs,use_diff=False)
        f=lp_feasible(cons)
        print(f" L={L}: {'INFEASIBLE(certified)' if f is True else 'feasible' if f is False else f}  ({len(cons)} rows)")

def run_maxima():
    print("== CERTIFIED MAXIMA (loga=1) ==")
    for L in 'bc':
        congs=build_congs(L)
        cons=base_cons(L)+cong_rows(congs,use_diff=False)
        cons.append(le(loga,ZERO,False,1)); cons.append(le(ZERO,loga,False,-1))
        ycorner=add(hlog['b'],hlog['c'],hlog['z'])
        xfree=ZERO
        for k,(asg,pl) in enumerate(TYPES):
            if asg=='-': xfree=add(xfree,v(**{f'x{k}':1}))
        for nm,obj in [('theta = log(h_b h_c h_z)/log a',ycorner),('free part',xfree),
                       ('h_b',hlog['b']),('h_c',hlog['c']),('h_z',hlog['z']),
                       ('log u_z',logu['z']),('-log u_z (=> min)',sc(logu['z'],-1))]:
            m=lp_max(obj,cons)
            print(f"  L={L}: max {nm} = {m if m is not None else 'uncertified/unbounded'} "
                  f"~ {float(m) if m is not None else float('nan'):.4f}")

def run_class(corner_set, branch_diffs=True, cap=200000):
    congs_by_L={L:build_congs(L) for L in 'bc'}
    tot=collections.Counter(); residual=[]
    for L in 'bc':
        congs=congs_by_L[L]
        base=base_cons(L)+class_cons(corner_set)
        # quick: diffs dropped
        f=lp_feasible(base+cong_rows(congs,use_diff=False))
        if f is True: tot['killed-nodiff']+=1; continue
        diffs=[cg['k'] for cg in congs if cg['kind']=='C1d']
        if not branch_diffs: tot['feasible-nodiff']+=1; residual.append((L,'nodiff')); continue
        # branch & bound over diff nonzero/zero
        stack=[({},0)]; n=0
        while stack:
            fix,i=stack.pop(); n+=1
            if n>cap: tot['cap']+=1; break
            rows=cong_rows(congs,use_diff=True,diff_nonzero={**{k:None for k in diffs},**fix})
            f=lp_feasible(base+rows)
            if f is True: tot['killed']+=1; continue
            if i==len(diffs):
                if f is False: tot['residual']+=1; residual.append((L,tuple(sorted(fix.items()))))
                else: tot['unverified']+=1; residual.append((L,'unv',tuple(sorted(fix.items()))))
                continue
            k=diffs[i]
            stack.append(({**fix,k:True},i+1)); stack.append(({**fix,k:False},i+1))
    return tot,residual

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    if mode in ('all','universal'): run_universal()
    if mode in ('all','maxima'): run_maxima()
    if mode in ('all','nocorner'):
        print("== CLASS: NO-CORNER (h_b,h_c,h_z all > 1), full diff branching ==", flush=True)
        tot,res=run_class(frozenset())
        print(" ",dict(tot)," residual",len(res))
        for r in res[:20]: print("   ",r)
    if mode=='classes':
        for cs in [frozenset(s) for s in [[],['b'],['c'],['z'],['b','c'],['b','z'],['c','z'],['b','c','z']]]:
            tot,res=run_class(cs,branch_diffs=True)
            print(f" corners={sorted(cs) if cs else '{}'}: {dict(tot)} residual {len(res)}", flush=True)
