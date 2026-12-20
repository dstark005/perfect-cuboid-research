"""h2_xprime.py m n p1 p2 -- cross-prime coefficient-vector filter (C173 item 5): an Omega value is 'alive' at p if some UNRECOGNISED
p-adic root belongs to it; a rational point beyond the known ones would give the SAME coefficient vector (w_q)_q at every prime, so only
vectors alive at both p1 and p2 can carry an unknown rational point. Reports |V_p1|, |V_p2|, |V_p1 ∩ V_p2| and the surviving vectors."""
import json, sys, os
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
m, n, p1, p2 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
def alive(p):
    d = json.load(open(f"{OUT}/h2_qc_{m}_{n}_p{p}.json"))
    om = list(d["vectors"].keys())            # insertion order = Omega order (dict preserves order; vectors keyed by str(om))
    V = set()
    for i, lst in enumerate(d["unrecognised"]):
        if lst:
            for vec in d["vectors"][om[i]]: V.add(tuple(vec))
    return V, d
V1, d1 = alive(p1); V2, d2 = alive(p2)
print(f"p={p1}: unrecognised roots {d1['n_unrecognised']} in {len(V1)} coefficient vectors; p={p2}: {d2['n_unrecognised']} in {len(V2)}")
both = V1 & V2
print(f"vectors alive at BOTH primes: {len(both)}  (candidates for an unknown rational point; the MW sieve must kill these)")
for v in sorted(both)[:20]: print("  ", v)
json.dump({"p": [p1, p2], "alive_p1": len(V1), "alive_p2": len(V2), "alive_both": sorted(list(v) for v in both)}, open(f"{OUT}/h2_xprime_{m}_{n}_{p1}_{p2}.json", "w"))
