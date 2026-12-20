"""Independent counts for the lcm search and exact small-range reconstruction."""
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path
from sys import argv


def small(limit):
    # Enumerate the first circle by testing integers. The set of all products
    # of two of its points fills the second circle, by Gaussian factorization.
    counts = [0]*7
    hits = []
    for l in range(5, limit+1, 4):
        r = l
        p = 3
        while p*p <= r:
            if r % p == 0 and p % 4 != 1:
                break
            while r % p == 0:
                r //= p
            p += 2
        else:
            if r % 4 != 1:
                continue
            n = l*l
            legs = [(l, 0), (0, l)]
            for x in range(1, l):
                f = isqrt(n-x*x)
                if x*x+f*f == n:
                    legs.append((x, f))
            cs = {abs(a*b + sign*f*g) for a, f in legs for b, g in legs
                  for sign in (-1, 1)} - {0, n}
            counts[0] += 1
            counts[1] += len(legs)-2
            counts[2] += len(cs)
            counts[3] += (len(legs)-2)*len(cs)
            for x, f in legs[2:]:
                for C in cs:
                    if C <= x*x:
                        continue
                    k = isqrt(C*C-x**4)
                    if k == x*f or k*k+x**4 != C*C:
                        continue
                    counts[4] += 1
                    c, v = Fraction(C, n), Fraction(x*x, C)
                    scale = Fraction(c.denominator*v.denominator, n)
                    if scale.denominator == 1:
                        counts[5] += 1
                        hits.append((l, x, C, k, int(scale)))
                        if isqrt(int(scale))**2 == scale:
                            counts[6] += 1
    return counts, sorted(hits)


def forecast(N):
    """Count split radii and Cartesian pairs WITHOUT building any circles.

    Sieve odd primes in residue classes 1 and 3 at floor quotients of N.
    Each prefix of the factorization with increasing prime bases is counted
    once. Sum its possible final exponent-one primes by a difference of counts.
    """
    r = isqrt(N)
    values = list(range(1, r+1)) + [N//i for i in range(N//(r+1), 0, -1)]
    one = {v: (v-1)//4 for v in values}
    three = {v: (v+1)//4 for v in values}
    primes = []
    for p in range(3, r+1, 2):
        if one[p]+three[p] == one[p-1]+three[p-1]:
            continue
        if p % 4 == 1:
            primes.append(p)
        a, b = one[p-1], three[p-1]
        for v in reversed(values):
            if v < p*p:
                break
            u, w = one[v//p]-a, three[v//p]-b
            if p % 4 == 3:
                u, w = w, u
            one[v] -= u
            three[v] -= w

    # Counts of l, product(2e+1), product(4e+1), product((2e+1)(4e+1)).
    total = [0]*4

    def collect(v, start, a, b):
        count = one[v]-start
        if count <= 0:
            return
        total[0] += count
        total[1] += 3*a*count
        total[2] += 5*b*count
        total[3] += 15*a*b*count
        for i in range(start, len(primes)):
            p = primes[i]
            if p*p > v:
                break
            w = v//p
            e = 1
            while w:
                u, z = a*(2*e+1), b*(4*e+1)
                if e > 1:
                    total[0] += 1
                    total[1] += u
                    total[2] += z
                    total[3] += u*z
                if w > p:
                    collect(w, i+1, u, z)
                w //= p
                e += 1
    collect(N, 0, 1, 1)
    k, a, b, t = total
    return [k, a-k, b-k, t-a-b+k]


def audit(files):
    counts = [0]*7
    records = []
    limit = 4
    for name in files:
        data = Path(name).read_text().splitlines()
        for line in data:
            words = line.split()
            if line.startswith("inclusive "):
                assert int(words[1]) == limit+1
                limit = int(words[2])
            if line.startswith("groups "):
                for j in range(3):
                    counts[j] += int(words[1+3*j])
            if line.startswith("cartesian "):
                for j in range(4):
                    counts[3+j] += int(words[[2, 8, 11, 14][j]])
            if line.startswith("integral "):
                l, x, C, k, ratio = map(int, words[6:])
                records.append((l, x, C, k, ratio))
                n = l*l
                f = isqrt(n-x*x)
                assert f*f + x*x == n and k != x*f
                assert C*C == k*k + x**4 and isqrt(n*n-C*C)**2 + C*C == n*n
                c, v = Fraction(C, n), Fraction(x*x, C)
                assert ratio*n == c.denominator*v.denominator
                print("l, X, c, v, ratio, cross gcds", l, x, c, v, ratio,
                      gcd(c.numerator, v.denominator), gcd(v.numerator, c.denominator))
        expected = forecast(limit)
        print("through", limit, "counts", counts, "predicted", expected, flush=True)
        assert counts[:4] == expected
    assert len(records) == counts[5]
    assert sum(isqrt(r)**2 == r for *_, r in records) == counts[6]
    if limit <= 15000:
        ref = small(limit)
        print("independent reconstruction", ref)
        assert (counts, sorted(records)) == ref


if __name__ == "__main__":
    audit(argv[1:])
