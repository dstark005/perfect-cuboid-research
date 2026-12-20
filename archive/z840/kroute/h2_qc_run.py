"""h2_qc_run.py m n p n_prec -- quadratic Chabauty on H_2 (Bianchi even-sextic model) of fiber (m,n) with OUR local state sets.
Per bad prime q: W_q = enumerated states (data/kroute/iso/h2_states_m_n_q{q}.json, Bianchi's Wqprime convention, C173 item 1)
UNION the certified branch values (h2_branches.branch_values: Weierstrass roots, cusps x=0, x=inf; C173 item 3).
Omega = Minkowski sum as p-adic numbers sum_q w_q log_p(q); the COEFFICIENT VECTOR (w_q)_q of every Omega value is kept (C173 item 5).
Runs the INSTRUMENTED Bianchi code (qc_g2_bielliptic_dump.sage) so the per-disc rho series and Bianchi's roots are dumped for the GPU
engine validation. Outputs data/kroute/iso/h2_qc_{m}_{n}_p{p}.json. Usage: python h2_qc_run.py m n p n_prec"""
import sys, json, itertools, time, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
from h2_branches import branch_values
load(D + "/ext/QC_bielliptic/qc_g2_bielliptic_dump.sage")
m, n, p, prec = int(sys.argv[1]), int(sys.argv[2]), ZZ(sys.argv[3]), ZZ(sys.argv[4])
f, Q = bianchi_sextic(m, n)
a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
bad = sorted(set(q for q, _ in factor(f.discriminant())) | set(q for q, _ in factor(a0*a6)))
K = Qp(p, prec)
assert p not in bad and E1.has_good_reduction(p) and E2.has_good_reduction(p) and E1.ap(p) % p and E2.ap(p) % p, "p must be good ordinary for both and prime to a0 a6 disc(f) (F10)"
def rank_proven_one(name, E):
    """rank(E) = 1 PROVEN: tight 2-descent bounds on some curve of the isogeny class (rank is an isogeny invariant), or the K-census
    certificate (exact descent / GZK L'(E,1) != 0) for the isogenous fiber quotient."""
    Em = E.minimal_model(); lb, ub = Em.rank_bounds()
    if lb == ub == 1: print(f"{name}: rank 1 proven by 2-descent", flush=True); return True
    try:
        for C in Em.isogeny_class().curves:
            l2, u2 = C.rank_bounds()
            if l2 == u2 == 1: print(f"{name}: rank 1 proven by 2-descent on the isogenous curve {C.ainvs()}", flush=True); return True
    except Exception as e: print(f"{name}: isogeny-class descent failed: {e}", flush=True)
    from quartic_iso import quartic_iso
    for ax in ("euv", "e2"):
        Eax = quartic_iso(Q[ax])[0].minimal_model()
        if Em.is_isogenous(Eax):
            for l in open("/home/researcher/kroute/qc_k_census.jsonl"):
                r = json.loads(l)
                if (r["m"], r["n"]) == (m, n):
                    src = str(r["sources"].get(ax, "")); rk = r["ranks"].get(ax)
                    if rk == 1 and (src.startswith("exact") or src.startswith("L")):
                        print(f"{name}: isogenous to the fiber's {ax}; rank 1 proven by the census ({src})", flush=True); return True
    print(f"{name}: rank 1 NOT proven (bounds {lb},{ub})", flush=True); return False
for name, E in (("E1", E1), ("E2", E2)):
    assert rank_proven_one(name, E), f"{name}: rank not PROVEN to be 1 -- QC_bielliptic needs rank 1 (F11)"
Wq, capped = {}, {}
for q in bad:
    d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); enum = [QQ(v) for v, c in d["W"]]; capped[q] = d["capped"]
    br = branch_values(m, n, q); extra = [QQ(v) for v in br["weierstrass"]] + [QQ(br["cusp0"])] + ([QQ(br["cuspinf"])] if br["cuspinf"] is not None else [])
    Wq[q] = sorted(set(enum) | set(extra))
    print(f"q={q}: enumerated {[str(v) for v in enum]} (capped cylinders {d['capped']}) + branches {[str(v) for v in extra]} -> |W_q| = {len(Wq[q])}", flush=True)
size = prod(len(Wq[q]) for q in bad); print(f"product of |W_q| = {size}", flush=True)
assert size <= 10**6, "refusing to materialise Omega above 1e6 (CLAUDE.md NEVER-OOM rule)"
logs = {q: log(K(q)) for q in bad}
vals, vecs = [], {}
for combo in itertools.product(*[Wq[q] for q in bad]):
    om = sum(K(w)*logs[q] for w, q in zip(combo, bad)) + O(K(p)**prec); key = str(om)
    if key not in vecs: vecs[key] = []; vals.append(om)
    vecs[key].append([str(w) for w in combo])
Omega = vals
print(f"|Omega| = {len(Omega)} distinct values (collisions: {sum(len(v) > 1 for v in vecs.values())})", flush=True)
path = f"{OUT}/qc_dump_{m}_{n}_p{p}_ours.json"; globals()["QC_DUMP_PATH"] = path
t0 = time.time()
E1m, E2m = E1.minimal_model(), E2.minimal_model()
def pari_point(C, effort=0):
    r = gp(f"ellrank(ellinit({list(C.ainvs())}), {effort})"); pts = r[4]
    if int(r[1]) >= 1 and len(pts) >= 1:
        P = pts[1]; return C(QQ(str(P[1])), QQ(str(P[2])))
    return None
def transfer_point(Em, name):
    """a non-torsion point on Em from (i) a point found by h2_findgen.py on a curve of the isogeny class, or (ii) a known point on an
    isogenous fiber quotient (E_uV or E2 models), via a chain of prime-degree isogenies"""
    from quartic_iso import quartic_iso
    sources = []
    fn = f"{OUT}/h2_gen_found_{m}_{n}_{name}.json"
    if os.path.exists(fn):
        gj = json.load(open(fn)); C = EllipticCurve([QQ(c) for c in gj["curve"]]); sources.append((C, C(QQ(gj["P"][0]), QQ(gj["P"][1]))))
    for ax in ("euv", "e2"):
        F = quartic_iso(Q[ax])[0].minimal_model()
        if not Em.is_isogenous(F): continue
        PF = None
        try: PF = F.gens(proof=False)[0]
        except Exception: PF = pari_point(F, 0) or pari_point(F, 3)
        if PF is not None: sources.append((F, PF))
    for F, PF in sources:
        frontier = [(F, PF)]; seen = {F.ainvs()}                          # BFS over prime-degree isogenies to a curve isomorphic to Em
        for depth in range(4):
            nxt = []
            for C, P in frontier:
                if C.is_isomorphic(Em): return C.isomorphism_to(Em)(P)
                for ell in (2, 3, 5, 7):
                    for phi in C.isogenies_prime_degree(ell):
                        C2 = phi.codomain()
                        if C2.ainvs() in seen: continue
                        seen.add(C2.ainvs()); nxt.append((C2, phi(P)))
            frontier = nxt
    return None
def generator(Em, name):
    """a saturated generator of Em(Q)/torsion (rank 1): Sage gens(), else PARI ellrank (effort 0, 3), else a point transferred from an
    isogenous fiber quotient; then Sage saturation (full, max_prime=0) -- the returned basis point generates the free quotient."""
    g = None
    try: g = Em.gens(proof=False)[0]
    except Exception as e: print(f"{name}: Sage gens failed ({str(e)[:60]}); fallbacks", flush=True)
    if g is None: g = pari_point(Em, 0)
    if g is None: g = pari_point(Em, 3)
    if g is None: g = transfer_point(Em, name); print(f"{name}: point transferred through the isogeny class: {g is not None}", flush=True)
    assert g is not None and g.order() == oo, f"{name}: no non-torsion point found"
    sat, idx, _ = Em.saturation([g]); assert len(sat) == 1, f"{name}: saturation failed"
    print(f"{name}: generator height {sat[0].height():.4f} (saturation index of the found point {idx})", flush=True)
    return sat[0]
gens_used = {"E1": generator(E1m, "E1"), "E2": generator(E2m, "E2")}; globals()["QC_GENS"] = gens_used
print("gens heights:", [gens_used["E1"].height()], [gens_used["E2"].height()], f"({time.time()-t0:.0f}s)", flush=True)
t0 = time.time()
rat, other = quadratic_chabauty_bielliptic(f, p, prec, Omega=Omega, omega_info=True)
print(f"QC done in {time.time()-t0:.0f}s", flush=True)
nrat = sum(len(l) for l in rat); nother = sum(len(l) for l in other)
print(f"rational points recognised: {nrat}; UNRECOGNISED p-adic points: {nother}")
known = {(0, 4*(m*m-n*n)**2), (0, -4*(m*m-n*n)**2), (1, 0), (-1, 0)}
found = set()
for i, l in enumerate(rat):
    for P in l:
        found.add((QQ(P[0]), QQ(P[1]))); print(f"  Omega[{i}] vectors {vecs[str(Omega[i])]}: rational point {P}")
for i, l in enumerate(other):
    if l: print(f"  Omega[{i}] vectors {vecs[str(Omega[i])]}: UNRECOGNISED", [str(P) for P in l][:4], "..." if len(l) > 4 else "")
missing = [k for k in known if k not in found]
print("KNOWN-POINT CHECK:", "all four known rational points recovered" if not missing else f"MISSING {missing}  <-- HARD REFUTATION of the enumeration/normalisation (C173)")
json.dump({"m": m, "n": n, "p": int(p), "prec": int(prec), "bad": [int(q) for q in bad], "W": {str(q): [str(v) for v in Wq[q]] for q in bad},
           "capped": {str(q): int(c) for q, c in capped.items()}, "Omega_size": len(Omega), "vectors": vecs,
           "n_rational": nrat, "n_unrecognised": nother, "missing_known": [list(map(str, k)) for k in missing],
           "unrecognised": [[str(P) for P in l] for l in other], "rational": [[str(P) for P in l] for l in rat]},
          open(f"{OUT}/h2_qc_{m}_{n}_p{p}.json", "w"))
