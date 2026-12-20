#!/usr/bin/env python3
"""Direction-safe FM helpers for window-row proofs (C237-C242 kill gates).
Convention (depth_split_prover.fm_inf): a constraint row (vec, c, strict) asserts vec.x + c (<|<=) 0,
where x = (log2 p, log2 q, log2 r).
forced_gt(cons, v1, v2, margin): TRUE iff the system FORCES v1.x > v2.x + margin,
proved by adding the NEGATION v1.x <= v2.x + margin and checking infeasibility."""
from fractions import Fraction as F
from depth_split_prover import fm_inf

def forced_gt(cons, v1, v2, margin=F(0)):
    # negation row: v1 - v2 - margin <= 0  ->  (v1-v2, -margin, False)
    neg = ([a-b for a,b in zip(v1,v2)], -F(margin), False)
    return fm_inf(cons + [neg])

def forced_lt(cons, v1, v2, margin=F(0)):
    return forced_gt(cons, v2, v1, -F(margin))

def _selftest():
    # toy system: x>1.5 (all vars >= 3/2 in the standard base rows), and q < r  (lq - lr < 0)
    def le(l,r,strict=False,const=0): return ([a-b for a,b in zip(l,r)],-F(const),strict)
    Vp=[F(1),F(0),F(0)]; Vq=[F(0),F(1),F(0)]; Vr=[F(0),F(0),F(1)]; Z=[F(0)]*3
    cons=[le(Z,v,False,-F(3,2)) for v in (Vp,Vq,Vr)]
    cons.append(le(Vq,Vr,True))            # q < r
    assert forced_gt(cons,Vr,Vq) is True   # r > q forced
    assert forced_gt(cons,Vq,Vr) is False  # q > r NOT forced
    assert forced_lt(cons,Vq,Vr) is True   # q < r forced
    assert forced_gt(cons,Vp,Vq) is False  # unrelated: not forced
    # margin: r > q is forced but r > 2q is not (no gap in reals)
    assert forced_gt(cons,Vr,Vq,F(1)) is False
    print("fm_forced selftest OK")

if __name__=="__main__":
    _selftest()

def fm_inf_n(rows):
    """Generic exact Fourier-Motzkin infeasibility over n variables.
    rows: (vec, c, strict) meaning vec.x + c (<|<=) 0. Returns True iff infeasible."""
    from fractions import Fraction as F
    rows=[([F(x) for x in v],F(c),bool(st)) for v,c,st in rows]
    if not rows: return False
    n=len(rows[0][0])
    for i in range(n):
        pos=[]; neg=[]; zero=[]
        for v,c,st in rows:
            if v[i]>0: pos.append((v,c,st))
            elif v[i]<0: neg.append((v,c,st))
            else: zero.append((v,c,st))
        new=zero
        for vp,cp,sp in pos:
            for vn,cn,sn in neg:
                a=vp[i]; b=-vn[i]
                v2=[b*vp[j]+a*vn[j] for j in range(n)]
                c2=b*cp+a*cn
                new.append((v2,c2,sp or sn))
        rows=new
        if not rows: return False
    for v,c,st in rows:
        if c>0 or (st and c==0): return True
    return False

def _selftest_n():
    from fractions import Fraction as F
    r1=[([F(-1),F(0),F(0),F(0),F(0),F(0)],F(3),False),([F(0),F(0),F(0),F(-1),F(0),F(0)],F(3),False)]
    assert fm_inf_n(r1) is False
    r2=r1+[([F(1),F(0),F(0),F(0),F(0),F(0)],F(-2),False)]  # x0<=2 with x0>=3
    assert fm_inf_n(r2) is True
    r3=[([F(-1),F(1)],F(0),True),([F(1),F(-1)],F(0),True)]  # x0<x1 and x1<x0
    assert fm_inf_n(r3) is True
    print("fm_inf_n selftest OK")

if __name__=="__main__":
    _selftest()
    _selftest_n()
