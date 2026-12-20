"""Reproduce three points used to test the density argument.

Only the Python standard library is required. The final square and local
tests use exact integers. Decimal ratios are for display only.
"""

from fractions import Fraction as Q
from math import gcd, isqrt, lcm
from decimal import Decimal


def root(q):
    r = Q(isqrt(q.numerator), isqrt(q.denominator))
    assert r * r == q
    return r


def varying_edge(a, b, seed, index):
    """Return sqrt(X(index * P)) on Y² = X(X + a²)(X + b²)."""
    assert index > 0 and a > 0 and b > 0 and a != b and seed > 0
    u, v = a * a, b * b
    x0 = seed * seed
    y0 = seed * root(x0 + u) * root(x0 + v)
    x, y = x0, y0
    for bit in bin(index)[3:]:
        m = (3*x*x + 2*(u+v)*x + u*v)/(2*y)
        z = m*m - u - v - 2*x
        x, y = z, m*(x-z)-y
        if bit == "1":
            m = (y-y0)/(x-x0)
            x = m*m - u - v - x - x0
            y = m*(x0-x)-y0
    assert y*y == x*(x+u)*(x+v)
    return root(x)


def locally_square(n, p):
    """Test a positive integer in Q_p for prime p."""
    assert n > 0
    odd = False
    while n % p == 0:
        n //= p
        odd = not odd
    if odd:
        return False
    return n % 8 == 1 if p == 2 else pow(n, (p-1)//2, p) == 1


def check(index, first_bad):
    z = varying_edge(Q(44), Q(117), Q(240), 7)
    assert z.numerator % 32 == 16 and z.denominator % 2
    y = varying_edge(Q(44), z, Q(117), index)
    den = lcm(z.denominator, y.denominator)
    triple = [int(r * den) for r in (Q(44), y, z)]
    g = gcd(*triple)
    x, y, z = [s // g for s in triple]
    assert min(x, y, z) > 0 and gcd(x, y, z) == 1
    lengths = [x, y, z]
    for t in (x*x+y*y, x*x+z*z, y*y+z*z):
        assert isqrt(t)**2 == t
        lengths.append(isqrt(t))
    n = x*x + y*y + z*z
    assert isqrt(n)**2 < n
    if index in (2, 24):
        assert all(gcd(n, w) == 1 for w in lengths)
    primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
    assert next(p for p in primes if not locally_square(n, p)) == first_bad
    digits = [Decimal(a).adjusted()+1 for a in (x, y, z)]
    ratio = max(x, y, z)/min(x, y, z)
    print(f"7, {index}  digits {digits}  longest/shortest {ratio:.8f}  first failure {first_bad}")


if __name__ == "__main__":
    for pair in ((2, 17), (11, 7), (24, 31)):
        check(*pair)

