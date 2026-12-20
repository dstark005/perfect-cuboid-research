"""adic2_obstruction.py — Track C (2-adic depth, OQ5d).

The mod-p scan (attempts 0014/0015, code/local_obstruction_scan.py) only sees
REDUCTION MOD p, i.e. F_p. At p=2 that is the ring (Z/2), where the all-odd
triple (1,1,1) has all four sums = 2 = 0 (a residue) — so the F_2 scan reports
"none forced" at p=2. That is too coarse: 2-adic depth (Z/2^k, k>=2) carries
more information, and it forces an obstruction the F_2 scan structurally misses.

This script enumerates (Z/2^k)^3 with all four sums (x^2+y^2, x^2+z^2, y^2+z^2,
x^2+y^2+z^2) squares mod 2^k, and reports:
  * maxOdd     = max number of simultaneously ODD (2-adic unit) coordinates
  * maxNonZero = max number of simultaneously NONZERO coordinates
  * the achievable sorted (v2 x, v2 y, v2 z) valuation patterns.

Result (attempt 0016): maxOdd = 1 for every k>=2 (stable to k=10 = mod 1024),
so at most one of X,Y,Z is a 2-adic unit, and the valuation patterns force the
SECOND-SMALLEST v2 to be >= 2, i.e. **at least two of X,Y,Z are divisible by 4**.
This is a genuine Q_2-obstruction (a necessary local condition on any perfect
cuboid) invisible to the F_2 scan.

Pure Python, exact, no floating point. Safe while the 6GB worker runs.
Usage: python3 code/adic2_obstruction.py [kmax]   (default 10)
"""
import sys

def squares_mod_2k(k):
    m = 1 << k
    return { (t * t) % m for t in range(m) }

def v2(v):
    if v == 0:
        return 99
    r = 0
    while v % 2 == 0:
        v //= 2
        r += 1
    return r

def scan(k):
    m = 1 << k
    SQ = squares_mod_2k(k)
    best_odd = best_nz = 0
    pats = set()
    for x in range(m):
        x2 = x * x % m
        for y in range(m):
            s12 = (x2 + y * y) % m
            if s12 not in SQ:
                continue
            y2 = y * y % m
            for z in range(m):
                if (x2 + z * z) % m not in SQ:
                    continue
                if (y2 + z * z) % m not in SQ:
                    continue
                if (s12 + z * z) % m not in SQ:
                    continue
                odd = (x & 1) + (y & 1) + (z & 1)
                nz = (x != 0) + (y != 0) + (z != 0)
                if odd > best_odd:
                    best_odd = odd
                if nz > best_nz:
                    best_nz = nz
                pats.add(tuple(sorted((v2(x), v2(y), v2(z)))))
                if best_odd == 3 and best_nz == 3:
                    break
            if best_odd == 3 and best_nz == 3:
                break
        if best_odd == 3 and best_nz == 3:
            break
    return best_odd, best_nz, pats

def main():
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("k   2^k   maxOdd  maxNonZero  second-smallest v2 over all patterns")
    for k in range(1, kmax + 1):
        bo, bn, pats = scan(k)
        if pats:
            # ignore the all-zero (99,99,99) trivial pattern for the min-2nd
            real = [p for p in pats if p != (99, 99, 99)]
            second_min = min(p[1] for p in real) if real else None
        else:
            second_min = None
        print(f"{k}   {1<<k:5d}   {bo}        {bn}          {second_min}")

if __name__ == "__main__":
    main()
