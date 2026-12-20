"""h2_capcert.py m n q -- BALL CERTIFICATES FOR THE CAPPED CYLINDERS of W_q (C182 gap 1, root/cusp neighbourhoods).
Every capped cylinder of the enumeration (depth 40) contains a Weierstrass root r of g (g = f in chart z, f* in chart inf) or a cusp.
 * Root cylinder {v(x - r) >= j}: uniformiser y (y^2 = g(x)); x = r + G^{-1}(y^2) with G(s) = g(r+s) (compositional inverse over Q_q);
   the cylinder is {v(y) >= v0}, v0 = ceil((e_r + j)/2), e_r = v(g'(r)); substitute y = q^v0 y' and apply the exact ball test
   v(h_0) < inf_{n>=1} v(h_n) to Silverman's data (X_i, A_i, B_i, C_i on the minimal models) as power series in y' -- the constant terms are
   the values at the Weierstrass point, so the state on the whole cylinder equals the branch value w(r,0).
 * Cusp cylinder (chart z, x = q^j t; chart inf symmetric): the E-side target that tends to O has lambda = -v(x_m) exactly (Sage normalisation)
   once v(x_m) < 0 on the whole cylinder, and -2 v(x) cancels it: the state is -lambda_other - v(a0) + 2 v(u) (chart z) -- constant iff
   lambda_other is constant, certified by the ball test on the other target's series in t.
Exit 0 iff every capped cylinder is certified and its certified state is in W_q."""
import sys, json, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
from local_states import silverman_local_height
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); W = set(QQ(v) for v, c in d["W"]); caps = d["capped_cyl"]
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
R0 = f.parent(); xx = R0.gen(); fstar = a6 + a4*xx**2 + a2*xx**4 + a0*xx**6
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
E1m, E2m = E1.minimal_model(), E2.minimal_model(); ph1, ph2 = E1.isomorphism_to(E1m), E2.isomorphism_to(E2m)
N1, N2 = E1m.discriminant().valuation(q), E2m.discriminant().valuation(q)
PREC = d["maxdepth"] + 80; K = Qp(q, PREC); ORD = 12
PS = PowerSeriesRing(K, 'y', default_prec=ORD + 1); yv = PS.gen()
def vmin_tail(S):
    c = S.padded_list(ORD + 1); v0 = c[0].valuation() if c[0] != 0 else Infinity
    vt = min((ci.valuation() for ci in c[1:] if ci != 0), default=Infinity); return v0, vt
def transport(Em, ph, X, Y):
    u, r_, s_, t_ = ph.tuple(); xm = (X - r_)/u**2; ym = (Y - s_*u**2*xm - t_)/u**3
    a1, a2_, a3, a4_, a6_ = Em.a_invariants(); b2, b4, b6, b8 = Em.b_invariants()
    return xm, ym, 3*xm**2 + 2*a2_*xm + a4_ - a1*ym, 2*ym + a1*xm + a3, 3*xm**4 + b2*xm**3 + 3*b4*xm**2 + 3*b6*xm + b8
def lam_const(Em, N, xm, ym, A, B, C):
    """certified constant Sage-normalised local height on the ball, or None with a reason"""
    v0, vt = vmin_tail(xm)
    if v0 < 0: return (-v0, None) if v0 < vt else (None, f"v(xm)={v0} tail {vt}")
    vA, tA = vmin_tail(A); vB, tB = vmin_tail(B)
    if (vA <= 0 and vA < tA) or (vB <= 0 and vB < tB): return (QQ(0), None)
    if not (vA >= 1 and tA >= 1 and vB >= 1 and tB >= 1): return (None, f"branch not constant: v(A)={vA}/{tA} v(B)={vB}/{tB}")
    if Em.has_multiplicative_reduction(q):
        if vB >= N/2 and tB >= N/2: al = QQ(1)/2
        elif vB < tB: al = QQ(vB)/N if vB < N/2 else QQ(1)/2
        else: return (None, f"mult: v(B)={vB} tail {tB}")
        return (2*(-al*(1-al)*N/2 + QQ(N)/12) - QQ(N)/6, None)
    vC, tC = vmin_tail(C)
    if not (vB < tB and vC < tC): return (None, f"add: v(B)={vB}/{tB} v(C)={vC}/{tC}")
    sil = (-QQ(vB)/3 + QQ(N)/12) if vC >= 3*vB else (-QQ(vC)/8 + QQ(N)/12)
    return (2*sil - QQ(N)/6, None)
results = []; bad = 0
for chart, c, j in caps:
    c = ZZ(c); g = f if chart == 'z' else fstar; gK = g.change_ring(K)
    kind = None; state = None; reason = None
    if c % q**j == 0:                                                        # cusp cylinder: x = q^j t (chart z) / s = q^j t (chart inf)
        t = yv; xt = q**j * t
        if chart == 'z':
            G = PS(gK(xt)); c0 = G[0]; assert c0.is_square()
            H = G/c0 - 1; S = PS(1); term = PS(1); bn = QQ(1)
            for k in range(1, ORD + 1): bn = bn*(QQ(1)/2 - (k-1))/k; term = term*H; S += bn*term
            y = c0.sqrt()*S
            xm1, ym1, A1, B1, C1 = transport(E1m, ph1, a6*xt**2, a6*y)
            l1, reason = lam_const(E1m, N1, xm1, ym1, A1, B1, C1)
            u2 = QQ(ph2.tuple()[0])
            if reason is None:
                # E2 side: X2 = a0/x^2 -> v(xm2) = v(a0) - 2 v(u2) - 2j - 2v(t) < 0 for all t iff v(a0) - 2v(u2) - 2j < 0; then lambda_2 = -v(xm2)
                if a0.valuation(q) - 2*u2.valuation(q) - 2*j < 0: state = -l1 - (a0.valuation(q) - 2*u2.valuation(q)); kind = "cusp x=0"
                else: reason = "E2 image not near O on the whole cusp cylinder"
        else:
            G = PS(gK(xt)); c0 = G[0]                                          # f*(s) near s=0: constant a6 must be a square (else no points: the cylinder is empty of square points)
            if not c0.is_square(): kind = "cusp x=inf (a6 non-square: no points)"; state = "empty"
            else:
                H = G/c0 - 1; S = PS(1); term = PS(1); bn = QQ(1)
                for k in range(1, ORD + 1): bn = bn*(QQ(1)/2 - (k-1))/k; term = term*H; S += bn*term
                y = c0.sqrt()*S
                xm2, ym2, A2, B2, C2 = transport(E2m, ph2, a0*xt**2, a0*y)   # E_1* = E_2 side (finite limit T2)
                l2, reason = lam_const(E2m, N2, xm2, ym2, A2, B2, C2)
                u1 = QQ(ph1.tuple()[0])
                if reason is None:
                    if a6.valuation(q) - 2*u1.valuation(q) - 2*j < 0: state = l2 + (a6.valuation(q) - 2*u1.valuation(q)); kind = "cusp x=inf"
                    else: reason = "E1 image not near O on the whole cusp cylinder"
    else:                                                                    # root cylinder: find the root inside
        NEED = 3 if q == 2 else 1
        roots = [r for r, _ in gK.roots() if r != 0 and (r - c).valuation() >= j - NEED]   # the cylinder is inside the undecided zone {v(x-r) >= j-NEED}
        if not roots: kind = "capped but no root/cusp inside"; reason = "unexplained capped cylinder"
        else:
            r = roots[0]; e = int(gK.derivative()(r).valuation()); jz = j - NEED; v0 = ceil((e + jz)/2)     # ball {v(x-r) >= jz} = {v(y) >= v0} covers the cylinder
            Sring = PowerSeriesRing(K, 's', default_prec=ORD + 1); s = Sring.gen()
            G = Sring(gK(r + s)); G = G - G[0]                                   # r is a root to working precision: drop the O(q^PREC) constant term
            Ginv = G.reverse()                                                  # s = G^{-1}(y^2)
            y = q**v0 * yv; xt = r + Ginv(y**2)                               # x on the cylinder as a series in y' (v(y') >= 0)
            if chart == 'z': pts = [(E1m, ph1, N1, a6*xt**2, a6*y), (E2m, ph2, N2, a0/xt**2, a0*y/xt**3)]
            else: pts = [(E2m, ph2, N2, a0*xt**2, a0*y), (E1m, ph1, N1, a6/xt**2, a6*y/xt**3)]
            lams = []
            for Em, ph, N, X, Y in pts:
                lam, reason = lam_const(Em, N, *transport(Em, ph, X, Y))
                if reason: break
                lams.append(lam)
            if reason is None:
                vx = r.valuation()                                           # v(x) = v(r) on the cylinder (v(x - r) >= j > v(r))
                if r.valuation() >= j: reason = "root at 0?"
                else:
                    st = -lams[0] + lams[1] - 2*vx
                    state = st if chart == 'z' else -st; kind = f"root (e={e}, ball v(x-r)>={jz}, v(y)>={v0})"
    ok = reason is None and (state == "empty" or QQ(state) in W)
    if not ok: bad += 1
    results.append({"chart": chart, "c": str(c), "j": int(j), "kind": kind, "state": str(state), "reason": reason, "in_W": bool(ok)})
    print(f"  {chart} c={str(c)[:20]} depth {j}: {kind} state {state} -> {'OK' if ok else 'FAIL: ' + str(reason)}")
print(f"({m},{n}) q={q}: {len(caps)} capped cylinders, {bad} NOT certified")
json.dump({"q": int(q), "results": results, "n_bad": bad}, open(f"{OUT}/h2_capcert_{m}_{n}_q{q}.json", "w"))
print("CAPCERT:", "ALL CAPPED CYLINDERS CERTIFIED" if not bad else "INCOMPLETE"); sys.exit(0 if not bad else 1)
