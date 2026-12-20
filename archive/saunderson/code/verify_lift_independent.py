"""INDEPENDENT lift-count verifier (no PARI hyperellratpoints, no E.rank()).

For an eliminated fiber (m,n): the E_uV quartic is V^2 = f(u) where
    f(u) = (V2^2 u^2 + 4(U2^2 - V2^2)) (W2^2 u^2 - 4 V2^2)
has ONLY even powers. Independently enumerate rational u = p/q in lowest terms
with |p|,|q| <= B and test whether f(u) is a rational square. For a rank-0 curve
the affine rational points are exactly the torsion points minus the 2 at infinity,
i.e. 6 of them, all of small height. Recompute the H-preimage count from scratch
and check completeness (6 affine + 2 at infinity = 8 = |tors|).

This is independent of BOTH the worker's PARI hyperellratpoints enumeration AND the
L-ratio/rank computation (the rank-0 part is the worker's, verified by exact
modular symbols; here we only re-verify the lift-count + completeness).
"""
from math import isqrt, gcd
from fractions import Fraction

def f_uv(m, n):
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    a = (V2*V2, 4*(U2*U2 - V2*V2))          # f(u) = a1*u^4 + a0*u^2 ... see below
    # f(u) = (V2^2 u^2 + 4(U2^2 - V2^2)) * (W2^2 u^2 - 4 V2^2)
    #      = V2^2 W2^2 u^4 + (4(U2^2-V2^2) W2^2 - 4 V2^2*V2^2) u^2 + 4(U2^2-V2^2)(-4 V2^2)
    A = V2*V2 * W2*W2
    B = 4*(U2*U2 - V2*V2)*W2*W2 - 4*V2*V2*V2*V2
    C = 4*(U2*U2 - V2*V2)*(-4*V2*V2)
    return A, B, C

def is_rat_square(fr: Fraction):
    if fr < 0:
        return False, None
    num, den = fr.numerator, fr.denominator
    rn = isqrt(num); rd = isqrt(den)
    if rn*rn == num and rd*rd == den:
        return True, Fraction(rn, rd)
    return False, None

def enumerate_affine(m, n, B):
    A, Bc, C = f_uv(m, n)
    pts = set()
    for q in range(1, B+1):
        for p in range(-B, B+1):
            if gcd(p, q) != 1:
                continue
            u = Fraction(p, q)
            val = A*u*u*u*u + Bc*u*u + C   # rational
            ok, V = is_rat_square(val)
            if ok:
                pts.add((u, V))
                pts.add((u, -V))
    return pts

def preimage_count(aff_pts):
    # each distinct (u, V); but V and -V are two points on the curve at same u.
    # The reference counts over distinct (u,V) points. Preimage rule:
    #   u = +-2 -> 1 preimage each (these have V=0, so (u,0) counted once)
    #   else -> 2 preimages iff u^2-4 is a non-negative rational square
    # Count each (u,V) curve-point once. For V!=0, (u,V) and (u,-V) are two curve
    # points but SAME u -> the reference iterates affine_pts as a set of (u,V) and
    # for u=+-2 adds 1, else adds 2 if square. Note reference adds per (u,V) pair.
    h = 0
    for (u, V) in aff_pts:
        if u == 2 or u == -2:
            h += 1
        else:
            d = u*u - 4
            if d >= 0:
                ok, _ = is_rat_square(d)
                if ok:
                    h += 2
    return h

if __name__ == "__main__":
    import sys, json
    for arg in sys.argv[1:]:
        m, n, B = arg.split(",")
        m, n, B = int(m), int(n), int(B)
        pts = enumerate_affine(m, n, B)
        # distinct u-values
        us = set(u for (u, V) in pts)
        h = preimage_count(pts)
        # The 2 points at infinity add 4 preimages (leading coeff square).
        total = h + 4
        complete = (len(pts) + 2) == 8
        print(json.dumps({"m": m, "n": n, "B": B,
                          "n_affine_curve_pts": len(pts), "n_distinct_u": len(us),
                          "u_values": [str(u) for u in sorted(us, key=lambda x: (x.numerator, x.denominator))],
                          "h_affine": h, "total_h": total, "complete": complete,
                          "VERDICT": (total == 8 and complete)}))
