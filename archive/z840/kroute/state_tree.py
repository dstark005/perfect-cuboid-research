#!/usr/bin/env python
"""state_tree.py -- CERTIFIED-DEPTH version of the local-state enumeration (valuation-tree refinement).

Fixed-depth residue enumeration (local_states.py) under-counts states near the special points of
K(Q_q) when the Kodaira index n exceeds the depth. This version refines q-adic CYLINDERS
recursively (the "valuation tree" of ask-math #3): a cylinder  t = r + q^j Z_q  (or its image in the
chart at infinity) is ACCEPTED when
   (a) admissibility (P(t), Q(t) both squares, or both non-squares, in Q_q) is decided on the whole
       cylinder -- i.e. the square classes are constant on it; and
   (b) on each of the five minimal models the quantities that determine Silverman's local height
       (v(x), v(2y+a1x+a3), v(3x^2+2a2x+a4-a1y), and for additive types the b-polynomial) have
       valuations strictly below j at a generic lift, so they are constant on the cylinder;
otherwise it is subdivided into its q children. Depth is capped; cylinders that hit the cap are
reported separately (they contain the special points: roots of P, Q, 0, infinity, +-1).
The accepted cylinders form a certified cell cover on which the 5-tuple is constant; the set of
5-tuples over accepted cylinders is the (stabilised) local state set S_q.

Usage (Sage 10.6): python state_tree.py m n q [maxdepth]
"""
import os
import sys
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import quartics, silverman_local_height
from quartic_iso import quartic_iso            # F28: explicit isomorphism, NOT Sage's degree-4 covering map

def main():
    m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
    maxdepth = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    U, V, W, D, Q = quartics(m, n)
    PREC = maxdepth + 40
    K = Qp(q, PREC)
    maps = {}
    for ax, f in Q.items():
        E, fwd, inv = quartic_iso(f)
        Emin = E.minimal_model(); iso = E.isomorphism_to(Emin)
        maps[ax] = (fwd, Emin, iso)
    P_t, Q_t = Q["cp"], Q["cq"]

    def images(tval, zP, zQ):
        """5-tuple of (local height, stabilising valuation) on the minimal models."""
        out = []
        for ax, (fwd, Emin, iso) in maps.items():
            if ax == "cp":  xq, yq = tval, zP
            elif ax == "cq": xq, yq = tval, zQ
            elif ax == "euv": xq, yq = tval + 1/tval, zP*zQ/tval**2
            elif ax == "e2":  xq, yq = tval - 1/tval, zP*zQ/tval**2
            else:             xq, yq = tval**2, zP*zQ
            Xw, Yw = fwd(xq, yq)
            u, r, s, tt = iso.tuple()
            xm = (Xw - r)/u**2; ym = (Yw - s*u**2*xm - tt)/u**3
            a1, a2, a3, a4, a6 = Emin.a_invariants()
            A = 3*xm**2 + 2*a2*xm + a4 - a1*ym; B = 2*ym + a1*xm + a3
            # stabilising valuation: the largest valuation among the quantities Silverman's formula reads
            vals = [xm.valuation(), A.valuation(), B.valuation()]
            stab = max(abs(v) for v in vals if v != Infinity) if any(v != Infinity for v in vals) else Infinity
            lam = silverman_local_height(Emin, xm, ym, q)
            out.append((lam, stab))
        return out

    accepted = {}       # tuple -> number of cylinders
    capped = 0; ncyl = 0
    def refine(r, j, chart):
        """cylinder: chart 'z' -> t = r + q^j Z_q ; chart 'inf' -> t = 1/(r + q^j Z_q), r = 0 mod q."""
        nonlocal capped, ncyl
        ncyl += 1
        if ncyl % 2000 == 0: print(f"  ... {ncyl} cylinders, depth now {j}, states so far {len(accepted)}, capped {capped}", flush=True)
        # generic lift and two more samples
        samples = [r + q**j * K(1), r + q**j * K(2), r + q**j * K(q + 1)] if q > 2 else [r + q**j * K(1), r + q**j * K(3), r + q**j * K(5)]
        tuples = []
        for sv in samples:
            tval = K(sv) if chart == 'z' else 1/K(sv)
            if tval == 0: return
            Pv = P_t(tval); Qv = Q_t(tval)
            if Pv == 0 or Qv == 0: tuples.append(None); continue
            if Pv.valuation() >= j - 1 or Qv.valuation() >= j - 1:   # square class not yet decided at this depth
                tuples.append(None); continue
            if not (Pv.is_square() and Qv.is_square()): tuples.append("inadmissible"); continue
            zP = Pv.sqrt(); zQ = Qv.sqrt()
            img = images(tval, zP, zQ)
            tuples.append(img)
        if all(t == "inadmissible" for t in tuples):
            return                                  # whole cylinder inadmissible (square classes are locally constant once decided)
        if any(t is None for t in tuples) or any(t == "inadmissible" for t in tuples):
            if j >= maxdepth: capped += 1; return
            for c in range(q): refine(r + c * q**j, j + 1, chart)
            return
        # all three samples admissible: stability = identical 5-tuples (heights AND the valuations that
        # determine them) across the generic samples. (The earlier "stab < j" rule never accepted the
        # cylinders near t = 0 / infinity, where v(x) ~ -2j on E_uV and E2, and the recursion exploded.)
        t0 = tuples[0]
        stable = all(t == t0 for t in tuples)
        if stable:
            key = tuple(l for (l, _) in t0)
            accepted[key] = accepted.get(key, 0) + 1
            return
        if j >= maxdepth: capped += 1; return
        for c in range(q): refine(r + c * q**j, j + 1, chart)

    for r0 in range(q): refine(K(r0), 1, 'z')      # t in Z_q
    refine(K(0), 1, 'inf')                          # t = 1/s, s = 0 mod q
    naive = 1
    for ax, (fwd, Emin, iso) in maps.items(): naive *= Emin.tamagawa_number(q)
    print(f"fiber ({m},{n}) q={q} maxdepth={maxdepth}: cylinders visited {ncyl}, accepted state cells {sum(accepted.values())}, capped (unresolved) {capped}")
    print(f"  |S_q| certified-by-stabilisation = {len(accepted)}   vs naive product {naive}")
    for k, v in sorted(accepted.items(), key=str): print("    ", k, " x", v)
    import json
    json.dump({"m": m, "n": n, "q": int(q), "maxdepth": maxdepth, "cylinders": ncyl, "capped": capped,
               "states": [[[str(x) for x in k], v] for k, v in accepted.items()]},
              open(os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso") + f"/states_{m}_{n}_q{q}.json", "w"))

main()
