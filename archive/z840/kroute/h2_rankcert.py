"""h2_rankcert.py m n -- PROOF ARTIFACT for rank(E_1) = rank(E_2) = 1 (C183 item 5): for each of Bianchi's E_i, the 2-descent bounds
(mwrank via Sage rank_bounds) on the minimal model AND on every curve of its Q-isogeny class (rank is an isogeny invariant; the fiber's
quotients E_uV / E2 are members), the explicit isogeny degrees to the fiber curves, the torsion, and the saturation transcript of the
generator used by h2_cosets/h2_sieve.  Written to h2_rankcert_{m}_{n}.json; exits 1 unless both ranks are PROVEN to be 1."""
import sys, json, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
from quartic_iso import quartic_iso
m, n = int(sys.argv[1]), int(sys.argv[2])
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
fiber = {ax: quartic_iso(Q[ax])[0].minimal_model() for ax in ("euv", "e2")}
out = {"m": m, "n": n, "curves": {}}; ok = True
for name, E in (("E1", E1), ("E2", E2)):
    Em = E.minimal_model(); rec = {"minimal_model": [str(c) for c in Em.ainvs()], "conductor": str(Em.conductor()), "torsion": str(Em.torsion_subgroup().invariants())}
    lb, ub = Em.rank_bounds(); rec["rank_bounds_min"] = [int(lb), int(ub)]
    cls = Em.isogeny_class(); rec["isogeny_class_size"] = len(cls.curves); rec["class"] = []
    proven = (lb == ub == 1)
    for C in cls.curves:
        l2, u2 = C.rank_bounds(); iso_to = [ax for ax, F in fiber.items() if C.is_isomorphic(F)]
        deg = cls.matrix()[cls.curves.index(Em), cls.curves.index(C)]
        rec["class"].append({"ainvs": [str(c) for c in C.ainvs()], "rank_bounds": [int(l2), int(u2)], "isogeny_degree_from_min": int(deg), "isomorphic_to_fiber": iso_to})
        if l2 == u2 == 1: proven = True
    rec["rank_one_proven"] = bool(proven)
    # PARI ellrank (2-descent with rigorous upper bound) on the minimal model and on the isogenous fiber curves
    def ellrank(C):
        r = gp(f"ellrank(ellinit({list(C.ainvs())}))"); return [int(r[1]), int(r[2])]
    rec["pari_ellrank_min"] = ellrank(Em)
    rec["pari_ellrank_class"] = [ellrank(C) for C in cls.curves]
    if rec["pari_ellrank_min"] == [1, 1] or any(b == [1, 1] for b in rec["pari_ellrank_class"]): proven = True
    rec["rank_one_proven"] = bool(proven)
    # the generator actually used by h2_cosets/h2_sieve (serialised), transported to the minimal model and saturated THERE
    gj = json.load(open(f"{OUT}/h2_gen_{m}_{n}_{name}.json")); P = E(QQ(gj["P"][0]), QQ(gj["P"][1]))
    phm = E.isomorphism_to(Em); Pm = phm(P); assert Pm.order() == oo, "sieve generator is torsion"
    sat, idx, reg = Em.saturation([Pm])
    rec["sieve_generator"] = gj["P"]; rec["height"] = float(Pm.height()); rec["saturation_index_of_sieve_generator"] = int(idx); rec["regulator"] = float(reg)
    ok = ok and proven and idx == 1
    out["curves"][name] = rec
    print(f"{name}: Sage bounds min {lb},{ub} class {[c['rank_bounds'] for c in rec['class']]}; PARI ellrank min {rec['pari_ellrank_min']} class {rec['pari_ellrank_class']}; fiber matches {[c['isomorphic_to_fiber'] for c in rec['class'] if c['isomorphic_to_fiber']]}; rank 1 proven: {proven}; sieve generator height {rec['height']:.4f} saturation idx {idx}", flush=True)
json.dump(out, open(f"{OUT}/h2_rankcert_{m}_{n}.json", "w")); print("RANK CERTIFICATE:", "OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
