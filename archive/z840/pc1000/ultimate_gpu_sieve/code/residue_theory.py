#!/usr/bin/env python3
"""residue_theory.py -- EXACT, independent derivation of every residue-level necessary
condition on a perfect cuboid (x,y,z), from first principles only.

A perfect cuboid needs x^2+y^2, x^2+z^2, y^2+z^2, x^2+y^2+z^2 all squares in Z.
A square in Z is a square modulo EVERY modulus M.  Hence

    A_M := { (x,y,z) in (Z/M)^3 : x^2+y^2, x^2+z^2, y^2+z^2, x^2+y^2+z^2 all in QR(M) }

(where QR(M) = { t^2 mod M }, which INCLUDES 0 and every non-unit square) is an exact,
unconditional necessary condition.  No literature, no conjecture, no hypothesis beyond
"a perfect cuboid is a triple of positive integers with those four sums square".

This script computes A_M by brute force for prime-power M and reports:
  * |A_M| / M^3          (raw density)
  * the derived edge-divisibility corollaries (does A_M force q | some edge?)
  * the slice density for the odd-edge search: for x odd, the (y,z) survivors.
Output: tables/A_<M>.json  and a summary table.
"""
import json, sys, os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(os.path.dirname(HERE), "tables")

def qr_set(M):
    """{ t^2 mod M : t in Z/M } -- the set of residues that a perfect square can have."""
    return set((t*t) % M for t in range(M))

def allowed(M):
    """A_M as a dict: x -> set of (y,z).  Full (Z/M)^3 enumeration, no shortcuts."""
    Q = qr_set(M)
    sq = [(t*t) % M for t in range(M)]
    A = {}
    for x in range(M):
        xx = sq[x]; S = set()
        for y in range(M):
            yy = sq[y]
            if (xx + yy) % M not in Q: continue
            for z in range(M):
                zz = sq[z]
                if (xx + zz) % M not in Q: continue
                if (yy + zz) % M not in Q: continue
                if (xx + yy + zz) % M not in Q: continue
                S.add((y, z))
        A[x] = S
    return A

def report(M):
    A = allowed(M)
    tot = sum(len(v) for v in A.values())
    dens = tot / M**3
    # odd-x slice (the odd-edge search fixes x odd)
    oddx = [x for x in range(M) if (M % 2 == 1) or (x % 2 == 1)]
    odd_tot = sum(len(A[x]) for x in oddx)
    odd_dens = odd_tot / (len(oddx) * M * M) if oddx else 0.0
    # corollary: does q | some edge get forced?  (only meaningful for M = prime)
    forced_edge = all(x % M == 0 or y % M == 0 or z % M == 0
                      for x in range(M) for (y, z) in A[x])
    # corollary: for x coprime to M, must BOTH y,z be == 0?
    both = None
    if M > 1:
        both = all((y % M == 0 and z % M == 0)
                   for x in range(M) if x % M != 0 for (y, z) in A[x])
    return dict(M=M, size=tot, density=dens, odd_density=odd_dens,
                forces_edge_divisible=forced_edge, forces_both_yz=both,
                A={x: sorted(v) for x, v in A.items()})

if __name__ == "__main__":
    Ms = [int(a) for a in sys.argv[1:]] or [3,4,5,7,8,9,11,13,16,17,19,23,25,27,29,31,32,37,41,43,47,49,53,59,61,64,81,121,128,169,243,256]
    rows = []
    for M in Ms:
        if M**3 > 3*10**8:
            print(f"skip M={M} (too big for brute force)", file=sys.stderr); continue
        r = report(M)
        A = r.pop("A")
        rows.append(r)
        json.dump({"M": M, "A": {str(k): v for k, v in A.items()}},
                  open(os.path.join(OUT, f"A_{M}.json"), "w"))
        print(f"M={M:5d} |A|={r['size']:12d} dens={r['density']:.6f} odd_dens={r['odd_density']:.6f} "
              f"forces_edge_div={r['forces_edge_divisible']} forces_both_yz={r['forces_both_yz']}", flush=True)
    json.dump(rows, open(os.path.join(OUT, "residue_summary.json"), "w"), indent=1)
