"""h2_extra_points.py m n p -- turn the extra root balls of h2_complete.py (unmatched/ambiguous residue classes t mod p^J per (disc, omega))
into p-adic points of H_2 using Bianchi's own disc parametrisation (Q_lift + local_coord, the same code path that produced the QC points),
and write h2_qc_{m}_{n}_p{p}_complete.json = the QC result JSON with these points appended to their omega lists (so h2_cosets/h2_sieve run
on the COMPLETE candidate set).  Each ball is represented by its centre; its radius p^-J (J >= 15) makes the sieve coset well defined."""
import sys, json, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
load(D + "/ext/QC_bielliptic/qc_g2_bielliptic_dump.sage")
m, n, p = int(sys.argv[1]), int(sys.argv[2]), ZZ(sys.argv[3])
comp = json.load(open(f"{OUT}/h2_complete_{m}_{n}_p{p}.json")); qc = json.load(open(f"{OUT}/h2_qc_{m}_{n}_p{p}.json")); prec = qc["prec"]
dump = json.load(open(f"{OUT}/qc_dump_{m}_{n}_p{p}_ours_prec20.json"))
f, Q = bianchi_sextic(m, n); K = Qp(p, prec); HK = HyperellipticCurve(f.change_ring(K)); Hp = HyperellipticCurve(f.change_ring(GF(p)))
# disc representatives exactly as Bianchi's code builds them: Hp.points() with the automorphism reduction; we map by the stored P strings
reps = {}
for disc in dump["discs"]:
    xs, ys, zs = [GF(p)(c) for c in disc["P"].strip("()").split(" : ")]
    P = Hp(xs, ys, zs); Qp_ = Q_lift(HK, P, p); xx, yy = HK.local_coord(Qp_, prec=prec)
    reps[disc["idx"]] = (xx, yy)
added = 0; unrec = qc["unrecognised"]
for e in comp["extra"]:
    xx, yy = reps[e["disc"]]; t0 = K(p) * K(e["t"]) + O(K(p)**(e["J"] + 1))       # Bianchi's parameter is p*t
    x, y = xx(t0), yy(t0)
    assert (y**2 - f.change_ring(K)(x)) == 0 or (y**2 - f.change_ring(K)(x)).valuation() >= min(x.precision_absolute(), y.precision_absolute()) - 3, "point not on the curve"
    s = f"({x} : {y} : 1 + O({p}^{prec}))"
    unrec[e["omega"]].append(s); added += 1
    # automorphism images are not needed for the sieve (S_l is automorphism-symmetric), but add them for consistency with Bianchi's lists
    unrec[e["omega"]].extend([f"({x} : {-y} : 1 + O({p}^{prec}))", f"({-x} : {y} : 1 + O({p}^{prec}))", f"({-x} : {-y} : 1 + O({p}^{prec}))"]); added += 3
qc["n_unrecognised"] = sum(len(l) for l in unrec); qc["extra_added"] = added
json.dump(qc, open(f"{OUT}/h2_qc_{m}_{n}_p{p}_complete.json", "w"))
print(f"added {added} points ({len(comp['extra'])} balls x 4 automorphism images) -> {qc['n_unrecognised']} candidates in h2_qc_{m}_{n}_p{p}_complete.json")
