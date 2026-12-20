"""local_obstruction_scan.py — Track C: which primes force an edge ≡ 0 mod p.

For a prime p, a perfect cuboid (X,Y,Z) with X²+Y², X²+Z², Y²+Z², X²+Y²+Z² all
squares reduces mod p to a triple (x,y,z) ∈ (F_p)³ with all four sums
quadratic residues (0 allowed). If NO such triple has all three coordinates
nonzero, then at least one edge of every perfect cuboid is ≡ 0 mod p.

Method: exact set-based. R = nonzero squares mod p, R0 = R ∪ {0}.
  z² ∈ R, and x²+z², y²+z², x²+y²+z² ∈ R0
  ⟺  z² ∈  R ∩ (R0−x²) ∩ (R0−y²) ∩ (R0−(x²+y²))   (all mod p)
Intersect these four sets for each (x,y)≠(0,0); nonempty ⇒ an all-nonzero
triple exists ⇒ p is ALLOWED. p is FORCED if no (x,y) works.

This is the corrected scan (attempt 0015); attempt 0014's last check had a
sign bug in the set intersection ((x2−r) instead of (r−x2)) that under-reported
the forced set. This version is verified to reproduce {3,5,7,11,19} on the
known range and to be fast (early exit; ~1s to p=10000).

Usage:  python3 code/local_obstruction_scan.py [pmax]     (default 10000)
Pure Python, exact, no floating point. Safe while the big PARI worker runs.
"""
import sys

def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\0\0'
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i*i::i] = b'\0' * len(range(i*i, n+1, i))
    return [i for i in range(2, n+1) if s[i]]

def all_nonzero_exists(p):
    R = { (a * a) % p for a in range(1, p) }
    R0 = R | {0}
    for x in range(1, p):
        x2 = x * x % p
        for y in range(1, p):
            s12 = (x2 + y * y) % p
            if s12 not in R0:
                continue
            y2 = y * y % p
            cand = set(R)
            cand &= { (r - x2) % p for r in R0 }
            cand &= { (r - y2) % p for r in R0 }
            cand &= { (r - s12) % p for r in R0 }
            if cand:
                return True
    return False

def main():
    pmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    forced = [p for p in primes_upto(pmax) if not all_nonzero_exists(p)]
    print(f"primes p<={pmax}: {len(primes_upto(pmax))} total")
    print(f"forced (>=1 edge ≡ 0 mod p): {forced}")
    print(f"== {{3,5,7,11,19}}? {set(forced) == {3,5,7,11,19}}")
    # max-nonzero count for the forced ones (1 => two edges forced, 2 => one)
    for p in forced:
        R = { (a*a) % p for a in range(p) }
        best = 0
        for x in range(p):
            for y in range(p):
                for z in range(p):
                    s12 = (x*x + y*y) % p
                    s13 = (x*x + z*z) % p
                    s23 = (y*y + z*z) % p
                    s123 = (x*x + y*y + z*z) % p
                    if s12 in R and s13 in R and s23 in R and s123 in R:
                        best = max(best, (x != 0) + (y != 0) + (z != 0))
        print(f"  p={p}: max simultaneously nonzero edges = {best} "
              f"  ({3-best} edge(s) forced ≡ 0)")

if __name__ == "__main__":
    main()
