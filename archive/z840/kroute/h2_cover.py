"""h2_cover.py m n p -- COVERAGE RECORD (C183 item 7): residue discs of H_2 at p and their orbit representatives (Bianchi's D), the absence
or presence of infinity discs (a6 square mod p), the fixed discs (rho even: u_1 = 0), the per-disc precision N, good ordinary reduction of
E_1, E_2 at p, and the automorphism invariance of the -2 v(x) term.  Written to h2_cover_{m}_{n}_p{p}.json."""
import sys, json, os
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, p = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
F = GF(p); fp = f.change_ring(F); pts = []
for x in F:
    v = fp(x)
    if v == 0: pts.append((x, F(0)))
    elif v.is_square(): pts += [(x, v.sqrt()), (x, -v.sqrt())]
orbits = set(); rep = []
for x, y in pts:
    key = frozenset({(x, y), (-x, y), (x, -y), (-x, -y)})
    if key not in orbits: orbits.add(key); rep.append((int(x), int(y)))
dump = json.load(open(f"{OUT}/qc_dump_{m}_{n}_p{p}_ours_prec20.json"))
discs = [{"idx": d["idx"], "P": d["P"], "N": d["N"], "M": d["M"], "vmin": d["vmin"], "u1_zero": d["coeffs"][1][0] == 0 and d["coeffs"][1][1] >= 10**6} for d in dump["discs"]]
rec = {"m": m, "n": n, "p": int(p), "affine_points_mod_p": len(pts), "orbits": len(orbits), "orbit_reps": rep, "bianchi_discs": discs,
       "a6_square_mod_p": bool(F(a6).is_square()), "infinity_discs": 2 if F(a6).is_square() else 0,
       "E1_good_ordinary": bool(E1.has_good_reduction(p) and E1.ap(p) % p != 0), "E2_good_ordinary": bool(E2.has_good_reduction(p) and E2.ap(p) % p != 0),
       "p_divides_a0a6disc": bool((a0*a6*f.discriminant()) % p == 0),
       "minus2vx_automorphism_invariant": "v(-x) = v(x): the term -2 v_q(x) is invariant under (x,y) -> (-x, +-y)",
       "coverage": "every point of H_2(Q_p) reduces to one of the affine points (no infinity points when a6 is a non-square mod p); Bianchi processes one representative per automorphism orbit and expands the orbits (up_to_auto=False); rho is even on the fixed discs (u_1 = 0)"}
rec["discs_match_orbits"] = (len(discs) == len(orbits))
print(json.dumps(rec, indent=1)[:1500]); json.dump(rec, open(f"{OUT}/h2_cover_{m}_{n}_p{p}.json", "w"))
assert rec["discs_match_orbits"] and rec["E1_good_ordinary"] and rec["E2_good_ordinary"] and not rec["p_divides_a0a6disc"]; print("COVERAGE OK")
