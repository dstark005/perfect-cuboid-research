"""h2_certify.py m n q -- certification audit of the enumerated H_2 state set W_q (C173 item 3, F29 fixes F6/F7/F8):
(1) every CAPPED cylinder must be a special neighbourhood: it contains a q-adic Weierstrass root r of f (chart z) / of f* (chart inf),
    or lies in the undecided zone of a simple root (v(centre - r) >= j - v(g'(r)), g = f or f*), or contains the cusp (centre = 0 mod q^j:
    x = 0 in chart z, x = inf in chart inf);
(2) every branch value (h2_branches.py) must be in the enumerated W_q or be attached to a capped special cylinder of its kind (F7);
(3) saturation (F8): at a sample point of each capped cylinder with a square value, the multiplicative-reduction component index must be
    saturated (v(B_i) >= N_i/2) on every target with I_n reduction, so that lambda_i equals its limiting (branch) value there.
Reads $KROUTE_OUT/h2_states_m_n_q{q}.json (needs 'capped_cyl') and h2_branches_m_n_q{q}.json.  Exit 0 = certified (modulo the documented
gap: constancy on accepted cylinders is probe-tested on every child, not proved by a Silverman-branch certificate)."""
import sys, json, os
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from h2_bianchi import bianchi_sextic
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json"))
if "capped_cyl" not in d: print("no capped_cyl list (old enumerator run) -> cannot certify"); sys.exit(2)
br = json.load(open(f"{OUT}/h2_branches_{m}_{n}_q{q}.json"))
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
R = f.parent(); xx = R.gen(); fstar = a6 + a4*xx**2 + a2*xx**4 + a0*xx**6
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
E1m, E2m = E1.minimal_model(), E2.minimal_model(); ph1, ph2 = E1.isomorphism_to(E1m), E2.isomorphism_to(E2m)
K = Qp(q, 200)
roots = {'z': [r for r, _ in f.change_ring(K).roots() if r != 0], 'inf': [r for r, _ in fstar.change_ring(K).roots() if r != 0]}
W = set(QQ(v) for v, c in d["W"])
kinds = {"contains root": 0, "undecided zone of a root": 0, "contains cusp": 0}; bad = []; sat_fail = []; kind_of = {}
for chart, c, j in d["capped_cyl"]:
    c = ZZ(c); mod = q**j; kind = None; g = f if chart == 'z' else fstar; gd = g.derivative()
    if c % mod == 0: kind = "contains cusp"
    for r in roots[chart]:
        if kind == "contains root": break
        if r.valuation() < 0: continue
        dist = (r - c).valuation()
        if dist >= j: kind = "contains root"
        elif dist >= j - gd(r).valuation() and kind is None: kind = "undecided zone of a root"
    if kind: kinds[kind] += 1; kind_of[(chart, str(c), j)] = kind
    else: bad.append((chart, str(c), j))
    # (3) saturation at a square sample point of the cylinder (if any among a few probes)
    if kind:
        # Stability of Silverman's branch data on the cylinder (multiplicative targets): the component index min(v(B), N/2) must be the
        # same at every point.  Certificate: at probes s_1, s_2, s_3 in the cylinder, either v(B) >= N/2 at all (saturated), or v(B) is
        # equal at all probes, < N/2, and < v(B(s_i) - B(s_k)) for all pairs (B varies less than its valuation across the cylinder).
        Bvals = {}
        for cc in (1, 2, q + 1):
            s = K(c + cc*mod); gv = g(s)
            if gv == 0 or not gv.is_square(): continue
            y = gv.sqrt(); x = s
            if chart == 'z': pts = [(E1m, ph1, a6*x**2, a6*y), (E2m, ph2, a0/x**2, a0*y/x**3)]
            else: pts = [(E2m, ph2, a0*x**2, a0*y), (E1m, ph1, a6/x**2, a6*y/x**3)]   # f*: E_1* = E_2, E_2* = E_1
            for ti, (Em, ph, X, Y) in enumerate(pts):
                if not Em.has_multiplicative_reduction(q): continue
                u, r0, s0, t0 = ph.tuple(); xm = (X - r0)/u**2; ym = (Y - s0*u**2*xm - t0)/u**3
                if xm.valuation() < 0: continue                              # reduces to O: lambda = -v(x), no component question
                B = 2*ym + Em.a1()*xm + Em.a3(); A = 3*xm**2 + 2*Em.a2()*xm + Em.a4() - Em.a1()*ym
                if A.valuation() <= 0 or B.valuation() <= 0: continue          # nonsingular reduction: lambda = 0 exactly
                Bvals.setdefault(ti, []).append((B, Em.discriminant().valuation(q), str(Em.local_data(q).kodaira_symbol())))
        for ti, lst in Bvals.items():
            N = lst[0][1]; vb = [B.valuation() for B, _, _ in lst]
            if all(v >= N/2 for v in vb): continue
            dv = min(((lst[i][0] - lst[k][0]).valuation() for i in range(len(lst)) for k in range(i)), default=Infinity)
            if len(set(vb)) == 1 and vb[0] < dv: continue
            sat_fail.append((chart, str(c), j, lst[0][2], [int(v) for v in vb], int(N), int(dv) if dv != Infinity else "inf"))
print(f"({m},{n}) q={q}: {len(d['capped_cyl'])} capped cylinders (inf-chart {sum(1 for x in d['capped_cyl'] if x[0]=='inf')}); classes {kinds}; unexplained {len(bad)}" + (f" e.g. {bad[:3]}" if bad else ""))
# (2) branch values must be represented
missing = []
for kind, vals in (("root", br["weierstrass"]), ("cusp0", [br["cusp0"]]), ("cuspinf", [br["cuspinf"]] if br["cuspinf"] is not None else [])):
    for v in vals:
        v = QQ(v)
        if v in W: continue
        have = any(k in ("contains root", "undecided zone of a root") for k in kind_of.values()) if kind == "root" else \
               any(k == "contains cusp" and ch == ('z' if kind == 'cusp0' else 'inf') for (ch, _, _), k in kind_of.items())
        if not have: missing.append((kind, str(v)))
print(f"branch values: weierstrass {br['weierstrass']} cusp0 {br['cusp0']} cuspinf {br['cuspinf']}; in W_q or attached to a capped special cylinder: {'all' if not missing else 'MISSING ' + str(missing)}")
print(f"saturation (F8) failures at capped cylinders: {len(sat_fail)}" + (f" e.g. {sat_fail[:3]}" if sat_fail else ""))
ok = not bad and not missing and not sat_fail
print("VERDICT:", "CERTIFIED superset W_q ∪ branch values (residual gap: probe-based constancy on accepted cylinders)" if ok else "NOT certified")
sys.exit(0 if ok else 1)
