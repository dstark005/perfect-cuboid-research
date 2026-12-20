"""h2_capcert2.py m n q -- ALL-ORDER certificates for the CAPPED cylinders of W_q (C183 items 1-2), driver over h2_certlib.
Root neighbourhoods (a capped cylinder within q^-(j-NEED) of a simple Q_q-root r): PEELING. For k = L, L+1, ..., L'-1 (L = j - NEED) the
annulus {v(x - r) = k} is the union of the decided cylinders r + q^k u + q^(k+NEED) Z_q (u a unit mod q^NEED), each certified by the
accepted-cylinder machinery (state constant, and required to lie in W_q).  The remaining ball {v(x - r) >= L'} is certified through the
y-uniformiser: G(s) = g(r+s), linear dominance v(a_n) + (n-1)L' > e for n >= 2 (so G/a_1 is an isometry of q^L' Z_q, v(G(s)) = e + v(s)),
the approximate root r (v(g(r)) >= P, exact root within q^-(P-e)), the ball = {v(y) >= v0}, v0 = ceil((e+L')/2), y = q^v0 y', and
s = (w/a_1)(1 + Psi) with sup = Gauss norm of Psi <= q^-mu (mu = min_n v(a_n) - e + (n-1)L'); L' is increased until the ball test passes.
Cusps: the target tending to O has lambda = -v(x_m) exactly (certified v(x_m) < 0 on the ball), cancelling -2v(x); the other target's
lambda is certified by the ball test.  Every certified state must lie in W_q."""
import sys, json, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_certlib import Ctx, source_hash, BSeries, dominance, _prune, BIG
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); W = set(QQ(v) for v, c in d["W"]); caps = d["capped_cyl"]
C = Ctx(m, n, q, d["maxdepth"], int(os.environ.get("H2_ORD", "12")), extra_prec=160); K = C.K; NEED = C.NEED; ORD = C.ORD
SRC = source_hash(__file__, D + "/h2_certlib.py", D + "/pseries_cert.py")
def cusp(chart, j):
    T = BSeries.var(K, ORD, q**j); g = C.g(chart); G = T.poly([K(c) for c in g.list()])
    if not G.c[0].is_square(): return None, "empty"
    g0, H = G.unit_part()
    if H.n1_bound() < NEED: return f"cusp: sqrt not decided (n1={H.n1_bound()})", None
    y = H.sqrt_of_one_plus(NEED)*g0.sqrt(); a0, a6 = C.a0, C.a6
    if chart == 'z':
        lam, reason = C.lam_const(C.E1m, C.N1, *C.transport(C.E1m, C.ph1, T**2*a6, y*a6)); u2 = QQ(C.ph2.tuple()[0])
        if reason: return reason, None
        if not (a0.valuation(q) - 2*u2.valuation(q) - 2*j < 0): return "E2 image not near O on the whole ball", None
        return None, -lam - (a0.valuation(q) - 2*u2.valuation(q))
    lam, reason = C.lam_const(C.E2m, C.N2, *C.transport(C.E2m, C.ph2, T**2*a0, y*a0)); u1 = QQ(C.ph1.tuple()[0])
    if reason: return reason, None
    if not (a6.valuation(q) - 2*u1.valuation(q) - 2*j < 0): return "E1 image not near O on the whole ball", None
    return None, lam + (a6.valuation(q) - 2*u1.valuation(q))
def y_ball(chart, r, L, Delta):
    """certified state on the x-ball {v(x - r) >= L + 2 Delta} via the y-uniformiser: the isometry G/a_1 on the OUTER ball q^L Z_q
    (linear dominance mu = min_n v(a_n) - e + (n-1)L > 0), y = q^(v_out + Delta) y' with v_out = ceil((e+L)/2); the inverse s = (w/a_1)(1+Psi)
    with sup=Gauss norm of Psi <= q^-mu on the outer w-disc, hence coefficient pairs (mu, Delta) in y'.  Returns (reason, None) or (None, state)."""
    g = C.g(chart); gK = g.change_ring(K); GS = gK(r + PolynomialRing(K, 's').gen()); a = [GS[k] for k in range(GS.degree() + 1)]; e = a[1].valuation()
    vg0 = a[0].valuation() if a[0] != 0 else BIG
    if not (vg0 - e > L + 2*Delta + 5): return f"approximate root too coarse (v(g(r))={vg0}, e={e})", None
    if not (r.valuation() < L): return "v(x) not constant on the ball", None
    mu = min((a[k].valuation() - e + (k - 1)*L) for k in range(2, len(a)) if a[k] != 0)
    if not (mu > 0): return f"linear term not dominant on q^{L} Z_q (mu={mu})", None
    v_out = ceil((e + L)/2); v_t = v_out + Delta
    if 2*v_t + 20 > C.PREC: return "precision exhausted", None
    Y = BSeries.var(K, ORD, q**v_t); w = Y*Y; s = w*(1/a[1])
    for _ in range(ORD + 2):
        corr = BSeries.const(K, ORD, 0)
        for k in range(2, len(a)):
            if a[k] != 0: corr = corr + s**k*a[k]
        s = (w - corr)*(1/a[1])
    Psi = BSeries(K, ORD, [K(0)], [(mu, QQ(Delta) + QQ(2*v_out - e - L)/2)]); s.bnd = _prune(((BSeries.const(K, ORD, 1) + Psi)*(w*(1/a[1]))).bnd)
    xs = s + K(r); lams = []
    for Em, ph, N, X, Yv in C.targets(chart, xs, Y):
        lam, reason = C.lam_const(Em, N, *C.transport(Em, ph, X, Yv))
        if reason: return f"y-ball (L={L}, Delta={Delta}): {reason}", None
        lams.append(lam)
    st = -lams[0] + lams[1] - 2*r.valuation()
    return None, (st if chart == 'z' else -st)
def root_neighbourhood(chart, r, L):
    """peel annuli k = L..L+2Delta-1 as decided cylinders; certify the ball {v(x-r) >= L + 2 Delta}; returns (reason, set of states)"""
    states = set()
    for Delta in [4, 8, 12, 20, 30]:
        reason, st = y_ball(chart, r, L, Delta)
        if reason is None: break
    else: return f"y-ball never certified up to Delta={Delta}: {reason}", None
    states.add(QQ(st)); Lp = L + 2*Delta
    for k in range(L, Lp):
        for u in range(1, q**NEED):
            if u % q == 0: continue
            x0 = r + q**k * K(u)
            st2, reason = C.certify_cylinder(chart, x0, k + NEED)
            if reason is not None and "not a nonzero square" in reason: continue          # no points on this piece (class decided: non-square)
            if reason is not None: return f"annulus k={k} piece u={u}: {reason}", None
            states.add(QQ(st2))
    return None, states
results = []; bad = 0
for chart, c, j in caps:
    c = ZZ(c); gK = C.g(chart).change_ring(K); kind = None; states = None; reason = None
    if c % q**j == 0:
        reason, st = cusp(chart, j); kind = "cusp x=0" if chart == 'z' else "cusp x=inf"; states = None if st is None else ({QQ(st)} if st != "empty" else set())
        if st == "empty": reason = None; states = set()
    else:
        L = j - NEED; roots = [r for r, _ in gK.roots() if r != 0 and (r - c).valuation() >= L]
        if not roots: reason = "unexplained capped cylinder (no root within q^-L)"
        else: reason, states = root_neighbourhood(chart, roots[0], L); kind = f"root (peeled from L={L})"
    ok = reason is None and states is not None and all(s in W for s in states)
    if not ok: bad += 1
    results.append({"chart": chart, "c": str(c), "j": int(j), "kind": kind, "states": sorted(str(s) for s in states) if states is not None else None, "reason": reason, "ok": bool(ok)})
    print(f"  {chart} c={str(c)[:18]} depth {j}: {kind} states {sorted(str(s) for s in states) if states else states} -> {'OK' if ok else 'FAIL: ' + str(reason)}")
print(f"({m},{n}) q={q}: {len(caps)} capped cylinders, {bad} NOT certified; ORD={ORD}; source {SRC}")
json.dump({"q": int(q), "results": results, "n_bad": bad, "ORD": ORD, "all_order": True, "source_sha256_16": SRC, "states_version": d.get("version")}, open(f"{OUT}/h2_capcert2_{m}_{n}_q{q}.json", "w"))
print("CAPCERT (all-order):", "ALL CAPPED CYLINDERS CERTIFIED" if not bad else "INCOMPLETE"); sys.exit(0 if not bad else 1)
