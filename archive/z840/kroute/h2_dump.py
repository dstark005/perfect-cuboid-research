"""h2_dump.py m n p prec [omega_mode] -- run Bianchi's bielliptic QC on H_2(m,n) with the INSTRUMENTED code and dump, per residue disc,
the rho power series (p-adic coefficients), the Omega used, and Bianchi's own p-adic roots per (disc, omega) -> data/kroute/iso/qc_dump_m_n_p{p}[_mode].json.
omega_mode: 'ours' (default: Minkowski sum of our W_q from h2_states JSONs -- must all exist) or 'zero' (Omega = [0], cheap: rho only).
Also records the product-construction factor sets W'_q (Bianchi's Omega_set internals) and their product size WITHOUT forming the product."""
import sys, json, os, itertools, time
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
load(D + "/ext/QC_bielliptic/qc_g2_bielliptic_dump.sage")
m, n, p, prec = int(sys.argv[1]), int(sys.argv[2]), ZZ(sys.argv[3]), ZZ(sys.argv[4])
mode = sys.argv[5] if len(sys.argv) > 5 else "ours"
f, Q = bianchi_sextic(m, n)
a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
E1m, E2m = E1.minimal_model(), E2.minimal_model()
bad = sorted(set(q for q, _ in factor(f.discriminant())) | set(q for q, _ in factor(a0*a6)))
K = Qp(p, prec)
t0 = time.time()
bp, Wl = Omega_factors(f, p, prec, Es=[E1, E2], Emins=[E1m, E2m], potential_good_primes=True)
sizes = {int(q): len(w) for q, w in zip(bp, Wl)}
print(f"product-construction factor sizes {sizes}; |product| = {prod(sizes.values())} (NOT formed)  [{time.time()-t0:.0f}s]", flush=True)
Wq = {}
if mode == "ours":
    for q in bad:
        d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); Wq[q] = [QQ(v) for v, c in d["W"]]
    size = prod(len(Wq[q]) for q in bad); print(f"our |W_q| = { {q: len(Wq[q]) for q in bad} }, product {size}", flush=True)
    assert size <= 10**6, "refusing to materialise Omega above 1e6 (CLAUDE.md NEVER-OOM rule)"
    Omega = f7([sum(K(w)*log(K(q)) for w, q in zip(combo, bad)) + O(K(p)**prec) for combo in itertools.product(*[Wq[q] for q in bad])])
else:
    Omega = [K(0) + O(K(p)**prec)]
print(f"|Omega| = {len(Omega)}", flush=True)
path = f"{OUT}/qc_dump_{m}_{n}_p{p}_{mode}.json"
globals()["QC_DUMP_PATH"] = path
t0 = time.time()
rat, other = quadratic_chabauty_bielliptic(f, p, prec, Omega=Omega, omega_info=True)
print(f"QC done in {time.time()-t0:.0f}s: rational {sum(len(l) for l in rat)}, unrecognised {sum(len(l) for l in other)}", flush=True)
d = json.load(open(path))
d.update({"m": m, "n": n, "mode": mode, "bad": [int(q) for q in bad],
          "logq": {str(q): [int(log(K(q)).lift()), int(log(K(q)).precision_absolute())] for q in bad},
          "Wq_ours": {str(q): [str(v) for v in Wq[q]] for q in Wq},
          "Wq_product": {str(q): [[int(w.lift()) if w != 0 else 0, int(w.precision_absolute())] for w in wl] for q, wl in zip(bp, Wl)},
          "product_size": int(prod(sizes.values()))})
json.dump(d, open(path, "w"))
print("dumped", path, "discs", len(d["discs"]), "root records", len(d["roots"]))
