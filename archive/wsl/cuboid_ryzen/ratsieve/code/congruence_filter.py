#!/usr/bin/env python3
"""congruence_filter.py -- the C69 universal congruence as an exact search filter.

THEOREM (C69, proved by exhaustive residue-class check): for l in {7,11,19} with
l not dividing U*V*W, any perfect cuboid t = b/a satisfies t == 0, 1 or -1 mod l,
i.e.  l | b*(b^2 - a^2).
l = 23 gives a PARTIAL condition: 176 of 440 (U,V,W) classes force the same
degeneracy, so for a fiber landing in one of those classes the l=23 test also
applies (computed per fiber here, not assumed).

This is UNCONDITIONAL and HEIGHT-INDEPENDENT: unlike a height-bounded search it
constrains every cuboid at every height. Density of surviving (a,b) is about
(3/7)(3/11)(3/19) ~ 1.8%, so it removes ~98% of candidates a priori.

Usage:
    python3 congruence_filter.py <m> <n>        -- report which primes apply
    python3 congruence_filter.py --check <m> <n> <a> <b>   -- test one pair
    python3 congruence_filter.py --density <m> <n> [A]     -- measure the cut
"""
import sys, math

UNIVERSAL = (7, 11, 19)


def legendre(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p-1)//2, p) == 1 else -1)


def forces_degenerate(U, V, W, l):
    """Does this (U,V,W) class mod l force t in {0,+-1}? (exact check)"""
    U %= l; V %= l; W %= l
    if U == 0 or V == 0 or W == 0:
        return False
    D = (U*U - V*V) % l
    for t in range(2, l-1):
        P = (V*V*pow(t, 4, l) + (4*U*U - 2*V*V)*pow(t, 2, l) + V*V) % l
        Q = (W*W*pow(t, 4, l) + 2*D*pow(t, 2, l) + W*W) % l
        if legendre(P, l) >= 0 and legendre(Q, l) >= 0:
            return False
    return True


def applicable_primes(m, n, extra=(23,)):
    """Primes whose congruence applies to this fiber."""
    U = m*m - n*n; V = 2*m*n; W = m*m + n*n
    out = []
    for l in UNIVERSAL:
        if (U*V*W) % l:
            out.append(l)          # universal: guaranteed by C69
    for l in extra:
        if (U*V*W) % l and forces_degenerate(U, V, W, l):
            out.append(l)          # partial: verified for THIS fiber
    return out


def passes(m, n, a, b, primes=None):
    """Could t=b/a be a cuboid on fiber (m,n)? (necessary condition only)

    CORRECTED 2026-08-28 (self-audit): the condition must be stated
    PROJECTIVELY.  The point at infinity (l | a) ALWAYS passes the local test,
    because mod l the homogeneous forms become N_P = V^2 b^4 and N_Q = W^2 b^4,
    which are automatically squares.  The correct necessary condition is
    therefore

        l | a * b * (b^2 - a^2)

    NOT l | b(b^2-a^2).  The earlier affine-only form would have WRONGLY
    REJECTED a genuine cuboid whose denominator is divisible by l.  See C69/C85.
    """
    if primes is None:
        primes = applicable_primes(m, n)
    for l in primes:
        if (a * b * (b*b - a*a)) % l:
            return False
    return True


def main():
    if sys.argv[1] == "--check":
        m, n, a, b = (int(x) for x in sys.argv[2:6])
        pr = applicable_primes(m, n)
        print(f"fiber ({m},{n}) applicable primes: {pr}")
        print(f"t={b}/{a} passes: {passes(m,n,a,b,pr)}")
    elif sys.argv[1] == "--density":
        m, n = int(sys.argv[2]), int(sys.argv[3])
        A = int(sys.argv[4]) if len(sys.argv) > 4 else 300
        pr = applicable_primes(m, n)
        tot = kept = 0
        for a in range(2, A+1):
            for b in range(1, a):
                if math.gcd(a, b) != 1 or (a-b) % 2 == 0:
                    continue
                tot += 1
                if passes(m, n, a, b, pr):
                    kept += 1
        print(f"fiber ({m},{n}) primes={pr}: kept {kept}/{tot} = "
              f"{100.0*kept/max(tot,1):.2f}%  (cut factor {tot/max(kept,1):.1f}x)")
    else:
        m, n = int(sys.argv[1]), int(sys.argv[2])
        print(f"fiber ({m},{n}) applicable primes: {applicable_primes(m,n)}")


if __name__ == "__main__":
    sys.exit(main())
