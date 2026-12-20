"""h2_branches.py -- CERTIFIED branch values of the H_2 state w^B_q (C173 item 3, ask-math #4) for the unresolved cylinders of the
valuation tree: Weierstrass branches (q-adic roots r of the even sextic f): w = -l1(phi1(r,0)) + l2(phi2(r,0)) - 2 v_q(r);
cusp x = 0: w = -l1(T1) - v_q(c0), T1 = (0, a6*sqrt(a0)) on E1, X_2min(phi2 z(s)) = c0 s^-2 + ...;
cusp x = inf (only if a6 is a q-adic square): w = l2(T2) + v_q(c_inf), T2 = (0, a0*sqrt(a6)) on E2.
Local heights in Sage's normalisation on the minimal models (2*Silverman - N/6, C168), units of log q.
Usage: python h2_branches.py m n q   -> prints and returns {"weierstrass": [...], "cusp0": w, "cuspinf": w|None}"""
import sys, json, os
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import silverman_local_height
from h2_bianchi import bianchi_sextic

def branch_values(m, n, q, prec=60):
    q = Integer(q); f, Q = bianchi_sextic(m, n)
    a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
    E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
    E1m, E2m = E1.minimal_model(), E2.minimal_model(); ph1, ph2 = E1.isomorphism_to(E1m), E2.isomorphism_to(E2m)
    N1, N2 = E1m.discriminant().valuation(q), E2m.discriminant().valuation(q)
    K = Qp(q, prec)
    def lam(Em, ph, X, Y, N):
        u, r, s, tt = ph.tuple(); xm = (X - r)/u**2; ym = (Y - s*u**2*xm - tt)/u**3
        return 2*silverman_local_height(Em, xm, ym, q) - QQ(N)/6
    out = {"q": int(q), "weierstrass": [], "cusp0": None, "cuspinf": None}
    # Weierstrass branches: q-adic roots of f (f is even: roots come in +-pairs; lambda(P) = lambda(-P) so one per pair suffices, but list all)
    fK = f.change_ring(K)
    roots = [r for r, mult in fK.roots()]
    for r in roots:
        if r == 0: continue
        w = -lam(E1m, ph1, a6*r**2, K(0), N1) + lam(E2m, ph2, a0/r**2, K(0), N2) - 2*r.valuation()
        out["weierstrass"].append(str(QQ(w)))
    out["weierstrass"] = sorted(set(out["weierstrass"]), key=lambda s: QQ(s))
    # cusp x = 0: phi1 -> T1 = (0, a6*sqrt(a0)) (a0 = 16 U^4 is a rational square), phi2 -> O with X = a0/s^2
    sa0 = a0.sqrt() if a0.is_square() else K(a0).sqrt()
    u2 = ph2.tuple()[0]
    out["cusp0"] = str(QQ(-lam(E1m, ph1, K(0), K(a6*sa0), N1) - (a0.valuation(q) - 2*QQ(u2).valuation(q))))
    # cusp x = inf: phi2 -> T2 = (0, a0*sqrt(a6)) if a6 is a q-adic square, phi1 -> O with X = a6/s^2
    if K(a6).is_square():
        sa6 = K(a6).sqrt(); u1 = ph1.tuple()[0]
        out["cuspinf"] = str(QQ(lam(E2m, ph2, K(0), a0*sa6, N2) + (a6.valuation(q) - 2*QQ(u1).valuation(q))))
    return out

if __name__ == "__main__":
    m, n, q = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    o = branch_values(m, n, q); print(json.dumps(o))
    OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
    json.dump(o, open(f"{OUT}/h2_branches_{m}_{n}_q{q}.json", "w"))
