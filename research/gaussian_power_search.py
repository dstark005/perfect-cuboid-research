"""Exact bounded-cofactor search for primitive perfect cuboids.

For D = m*p**e with p not dividing m, the Gaussian cutoff gives
p**e <= 6*m**4. At least two of the three Gaussian allocations at p
are extreme, so p**2 divides the integer norm of a nonzero sum or
difference L of two or three squared cofactor labels. This reduces
the prime list before any bodies are generated.
"""

import argparse
import json
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import gcd, isqrt


def multiply(a, b):
    x, y = a
    u, v = b
    return x * u - y * v, x * v + y * u


def circle_labels(radius):
    """Return signed cofactor labels of odd real and even imaginary part."""
    norm = radius * radius
    labels = []
    for x in range(1, radius + 1, 2):
        y = isqrt(norm - x * x)
        if y % 2 == 0 and x * x + y * y == norm:
            labels.append((x, y))
            if y:
                labels.append((x, -y))
    return labels


def prime_factors(n):
    factor = 2
    while factor * factor <= n:
        if n % factor == 0:
            multiplicity = 0
            while n % factor == 0:
                n //= factor
                multiplicity += 1
            yield factor, multiplicity
        factor = 3 if factor == 2 else factor + 2
    if n > 1:
        yield n, 1


def possible_primes(m, labels):
    squares = [multiply(z, z) for z in labels]
    leading = {(x - u, y - v) for x, y in squares for u, v in squares}
    for (x, y), (u, v) in combinations_with_replacement(squares, 2):
        leading.add((x + u, y + v))
        leading.update((x + u - r, y + v - s) for r, s in squares)
    norms = {x * x + y * y for x, y in leading if x or y}
    return sorted({
        p for norm in norms for p, e in prime_factors(norm)
        if e >= 2 and p % 4 == 1 and m % p
    })


@lru_cache(maxsize=4096)
def prime_rotation(p):
    """Use Cornacchia's algorithm for a prime p congruent to 1 modulo 4."""
    nonresidue = 2
    while pow(nonresidue, (p - 1) // 2, p) != p - 1:
        nonresidue += 1
    larger, x = p, pow(nonresidue, (p - 1) // 4, p)
    while x * x > p:
        larger, x = x, larger % x
    y = isqrt(p - x * x)
    if x * x + y * y != p or x == 0 or y == 0:
        raise ArithmeticError(f"failed to split the prime {p}")
    return abs(x * x - y * y), 2 * x * y


def even_partners(p, exponent, labels):
    rotation_step = prime_rotation(p)
    rotation = (1, 0)
    scale = p ** exponent
    partners = set()
    for _ in range(exponent + 1):
        for label in labels:
            _, imag = multiply(label, rotation)
            if imag:
                partners.add(scale * abs(imag))
        rotation = multiply(rotation, rotation_step)
        scale //= p
    return partners


def witnesses(body, partners):
    square_legs = {leg * leg: leg for leg in partners}
    for y_squared, z_squared in combinations(sorted(square_legs), 2):
        c_squared = y_squared + z_squared
        c = square_legs.get(c_squared)
        if c is None:
            continue
        y, z = square_legs[y_squared], square_legs[z_squared]
        x_squared = body * body - c_squared
        x = isqrt(x_squared)
        if gcd(x, gcd(y, z)) != 1:
            continue
        a_squared, b_squared = x * x + y * y, x * x + z * z
        a, b = isqrt(a_squared), isqrt(b_squared)
        if not (x > 0 and x * x == x_squared and a * a == a_squared and b * b == b_squared):
            raise ArithmeticError("Gaussian partner failed the direct integer check")
        yield [x, y, z, a, b, c, body]


def search(min_cofactor, max_cofactor, cross_check_below):
    bodies = set()
    repeated_prime_power_bodies = set()
    hits = set()
    checked_cofactors = 0
    checked_allocations = 0
    direct_cross_checks = 0
    for m in range(min_cofactor | 1, max_cofactor + 1, 2):
        if any(p % 4 != 1 for p, _ in prime_factors(m)):
            continue
        checked_cofactors += 1
        labels = circle_labels(m)
        for p in possible_primes(m, labels):
            power = p
            exponent = 1
            while power <= 6 * m ** 4:
                body = m * power
                partners = even_partners(p, exponent, labels)
                if body <= cross_check_below:
                    direct = set()
                    for y in range(2, body, 2):
                        other_squared = body * body - y * y
                        if isqrt(other_squared) ** 2 == other_squared:
                            direct.add(y)
                    if partners != direct:
                        raise ArithmeticError(f"incomplete partner list for body {body}")
                    direct_cross_checks += 1
                checked_allocations += 1
                bodies.add(body)
                if exponent >= 2:
                    repeated_prime_power_bodies.add(body)
                hits.update(tuple(w) for w in witnesses(body, partners))
                power *= p
                exponent += 1
    return {
        "minimum_cofactor": min_cofactor,
        "maximum_cofactor": max_cofactor,
        "cofactors_checked": checked_cofactors,
        "body_factorizations_checked": checked_allocations,
        "distinct_body_diagonals_checked": len(bodies),
        "distinct_bodies_checked_with_external_exponent_at_least_two":
            len(repeated_prime_power_bodies),
        "maximum_body_checked": max(bodies, default=0),
        "distinct_bodies_above_2_to_53": sum(body > 2 ** 53 for body in bodies),
        "direct_partner_list_cross_checks": direct_cross_checks,
        "witnesses": sorted(hits),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-cofactor", type=int, default=1)
    parser.add_argument("--max-cofactor", type=int, required=True)
    parser.add_argument("--cross-check-below", type=int, default=5000)
    options = parser.parse_args()
    if not 1 <= options.min_cofactor <= options.max_cofactor:
        parser.error("require 1 <= min-cofactor <= max-cofactor")
    print(json.dumps(
        search(options.min_cofactor, options.max_cofactor, options.cross_check_below), indent=2
    ))
