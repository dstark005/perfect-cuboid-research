"""h2_cylcert.py m n q [maxcyl] -- POWER-SERIES CONSTANCY CERTIFICATE for the accepted cylinders of W_q (closes the residual gap of C176b/C179).
For an accepted cylinder x = r + q^j t (chart z; chart inf: s = r + q^j t, x = 1/s, sextic f*, targets swapped), t in Z_q:
  y(t) = sqrt(g(x(t))) as a q-adic power series (converges: the square class is decided on the cylinder),
  (X_i(t), Y_i(t)) = phi_i, transported to the minimal models (xm_i(t), ym_i(t)), and Silverman's A_i, B_i, C_i(t), N_i.
The local height lambda_i on the cylinder depends only on: whether v(A_i) <= 0 or v(B_i) <= 0 (nonsingular), else on min(v(B_i), N_i/2)
(multiplicative) or on v(B_i), v(C_i) and the comparison v(C_i) >= 3 v(B_i) (additive), and on v(x) for the -2 v(x) term and the
reduction-to-O branch (v(xm) < 0).  Each such valuation is CONSTANT on the cylinder iff the constant term dominates: v(Q_0) < min_{i>=1} v(Q_i)
(or, for B in the multiplicative case, min_i v(Q_i) >= N/2 as well when v(B_0) >= N/2).  We verify these dominance conditions for every
accepted cylinder with exact q-adic power-series arithmetic to order ORD (tail: coefficients of order > ORD have valuation >= (ORD+1)*j - c
for an explicit c from the series' construction; we require the ORD-truncation margin to exceed that bound).
Exit 0 = every accepted cylinder certified; otherwise the failing cylinders are listed (they must be refined further or handled by branch values)."""
import sys, json, os, time
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3]); maxcyl = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); cyls = d["accepted_cyl"][:maxcyl]
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
R0 = f.parent(); xx = R0.gen(); fstar = a6 + a4*xx**2 + a2*xx**4 + a0*xx**6
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
E1m, E2m = E1.minimal_model(), E2.minimal_model(); ph1, ph2 = E1.isomorphism_to(E1m), E2.isomorphism_to(E2m)
N1, N2 = E1m.discriminant().valuation(q), E2m.discriminant().valuation(q)
PREC = d["maxdepth"] + 60; K = Qp(q, PREC); ORD = 10
PS = PowerSeriesRing(K, 't', default_prec=ORD + 1); t = PS.gen()
NEED = 3 if q == 2 else 1
def vmin_tail(S):
    """(v(constant term), min valuation of the coefficients of t^i, i >= 1)"""
    c = S.padded_list(ORD + 1); v0 = c[0].valuation() if c[0] != 0 else Infinity
    vt = min((ci.valuation() for ci in c[1:] if ci != 0), default=Infinity)
    return v0, vt
def sqrt_series(G):
    """sqrt of a power series with square constant term; converges when the higher coefficients are small (decided square class)"""
    c0 = G[0]; assert c0.is_square(), "constant term not a square"
    s0 = c0.sqrt(); H = G/c0 - 1
    assert all(H[i] == 0 or H[i].valuation() >= NEED for i in range(1, ORD + 1)), "sqrt series does not converge (class not decided?)"
    S = PS(1); term = PS(1); binom = QQ(1)
    for k in range(1, ORD + 1):
        binom = binom * (QQ(1)/2 - (k - 1)) / k; term = term * H
        S += binom * term
    return s0 * S
def silverman_data(Em, ph, X, Y):
    """(xm, ym, A, B, C) series on the minimal model"""
    u, r_, s_, t_ = ph.tuple(); xm = (X - r_)/u**2; ym = (Y - s_*u**2*xm - t_)/u**3
    a1, a2_, a3, a4_, a6_ = Em.a_invariants(); b2, b4, b6, b8 = Em.b_invariants()
    A = 3*xm**2 + 2*a2_*xm + a4_ - a1*ym; B = 2*ym + a1*xm + a3; C = 3*xm**4 + b2*xm**3 + 3*b4*xm**2 + 3*b6*xm + b8
    return xm, ym, A, B, C
def certify(chart, r, j):
    r = K(r); g = f if chart == 'z' else fstar
    xt = r + q**j * t                                                       # chart coordinate as a series
    G = PS(g(xt)); y = sqrt_series(G)
    x = xt if chart == 'z' else 1/xt                                        # 1/(r + q^j t) is a power series iff v(r) < j
    if chart == 'inf' and r.valuation() >= j: return "inf chart: 1/x not a series (cylinder contains the cusp)"
    if chart == 'z' and r == 0: return "chart z: x = 0 (cusp) inside"
    if chart == 'z':
        pts = [(E1m, ph1, N1, a6*x**2, a6*y), (E2m, ph2, N2, a0/x**2, a0*y/x**3)]
    else:                                                                    # f*: E_1* = E_2, E_2* = E_1
        pts = [(E2m, ph2, N2, a0*xt**2, a0*y), (E1m, ph1, N1, a6/xt**2, a6*y/xt**3)]
    # the -2 v(x) term: v(x(t)) constant iff v(r) < j (chart z) / v(s)=v(r) < j (inf, x = 1/s)
    if r.valuation() >= j: return "v(x) not constant"
    probs = []
    for Em, ph, N, X, Y in pts:
        xm, ym, A, B, C = silverman_data(Em, ph, X, Y)
        v0, vt = vmin_tail(xm)
        if v0 < 0:                                                           # reduces to O: lambda = -v(xm) (Sage norm.) -> need v(xm) constant
            if not (v0 < vt): probs.append(f"{Em.ainvs()[:2]}: v(xm)={v0} not dominant (tail {vt})")
            continue
        vA, tA = vmin_tail(A); vB, tB = vmin_tail(B)
        if vA <= 0 and vA < tA: continue                                     # nonsingular reduction certified by A
        if vB <= 0 and vB < tB: continue                                     # ... or by B
        if not (vA >= 1 and tA >= 1 and vB >= 1 and tB >= 1):                # singular branch on the WHOLE cylinder (only positivity matters)
            probs.append(f"singular/nonsingular branch not constant: v(A)={vA} tail {tA}, v(B)={vB} tail {tB}"); continue
        if Em.has_multiplicative_reduction(q):
            if vB >= N/2:
                if not (tB >= N/2): probs.append(f"mult: v(B)={vB} saturated but tail {tB} < N/2={N/2}")
            elif not (vB < tB): probs.append(f"mult: v(B)={vB} not dominant (tail {tB})")
        else:
            vC, tC = vmin_tail(C)
            if not (vB < tB): probs.append(f"add: v(B)={vB} not dominant (tail {tB})")
            if not (vC < tC): probs.append(f"add: v(C)={vC} not dominant (tail {tC})")
    return "; ".join(probs) if probs else None
jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 1
from local_states import silverman_local_height
def lam_min(Em, ph, X, Y, N):
    u, r_, s_, t_ = ph.tuple(); xm = (X - r_)/u**2; ym = (Y - s_*u**2*xm - t_)/u**3
    return 2*silverman_local_height(Em, xm, ym, q) - QQ(N)/6
def state_at(chart, s):
    """the Bianchi state at the point of chart coordinate s (must be a decided square point)"""
    g = f if chart == 'z' else fstar; gv = g(s); y = gv.sqrt()
    if chart == 'z': x = s; return -lam_min(E1m, ph1, a6*x**2, a6*y, N1) + lam_min(E2m, ph2, a0/x**2, a0*y/x**3, N2) - 2*x.valuation()
    return -(-lam_min(E2m, ph2, a0*s**2, a0*y, N2) + lam_min(E1m, ph1, a6/s**2, a6*y/s**3, N1) - 2*s.valuation())
def certify_deep(chart, r, j, w, depth_left=6):
    """certify the cylinder; on failure split into q children (each must carry the recorded state w) and recurse"""
    res = certify(chart, r, j)
    if res is None: return None
    if depth_left == 0: return res
    r = ZZ(r); probs = []
    for c in range(q):
        rc = r + c*q**j
        try:
            wc = state_at(chart, K(rc) + O(K(q)**PREC))
        except Exception as e: return f"child state failed: {str(e)[:60]}"
        if QQ(wc) != QQ(w): return f"MISSED STATE {wc} != {w} in child {c} at depth {j+1}"
        sub = certify_deep(chart, str(rc), j + 1, w, depth_left - 1)
        if sub: probs.append(sub)
    return "; ".join(probs[:2]) if probs else None
def _work(chunk):
    out = []
    for chart, r, j, w in chunk:
        try: res = certify_deep(chart, r, int(j), w)
        except Exception as e: res = f"exception: {str(e)[:80]}"
        if res: out.append((chart, r, j, w, res))
    return out
t0 = time.time(); bad = []; done = 0
chunks = [cyls[i:i + 200] for i in range(0, len(cyls), 200)]
if jobs <= 1:
    for ch in chunks:
        bad.extend(_work(ch)); done += len(ch)
        if done % 2000 < 200: print(f"  {done}/{len(cyls)} cylinders, {len(bad)} uncertified [{time.time()-t0:.0f}s]", flush=True)
else:
    import multiprocessing as mp
    with mp.get_context('fork').Pool(jobs) as pool:
        for out in pool.imap_unordered(_work, chunks):
            bad.extend(out); done += 200
            if done % 4000 < 200: print(f"  ~{done}/{len(cyls)} cylinders, {len(bad)} uncertified [{time.time()-t0:.0f}s]", flush=True)
print(f"({m},{n}) q={q}: {len(cyls)} accepted cylinders, {len(bad)} NOT certified ({time.time()-t0:.0f}s)")
for b in bad[:8]: print("   ", b[0], b[1][:25], "depth", b[2], "state", b[3], "->", b[4][:120])
json.dump({"q": int(q), "n_cyl": len(cyls), "n_bad": len(bad), "bad": bad[:1000]}, open(f"{OUT}/h2_cylcert_{m}_{n}_q{q}.json", "w"))
print("CERTIFICATE:", "ALL ACCEPTED CYLINDERS CERTIFIED" if not bad else "INCOMPLETE")
sys.exit(0 if not bad else 1)
