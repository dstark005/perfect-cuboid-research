"""Two conflicting, entirely extreme prime powers at a fixed cofactor.

The leading cofactor in the trace is L*B**4 + C*conj(B)**4 at the
first prime, and L*A**4 + conj(C)*conj(A)**4 at the second prime.
Yu's estimate starts an effective exponent bound. Exact local logarithms
reduce the bound by solving one affine congruence at a time. Finally an
exact integer scan checks a superset of the remaining directions.
"""

import argparse
import json
from functools import lru_cache
from itertools import combinations, product
from math import gcd, isqrt

from fixed_support_cutoff import local_imaginary_unit, local_unit_log
from gaussian_power_search import circle_labels, multiply, prime_rotation, witnesses


def cofactor_pairs(radius):
    squares = {multiply(z, z) for z in circle_labels(radius)}
    coeffs = set()
    for (x, y), (u, v), (a, b) in product(squares, repeat=3):
        if (x, y) == (u, v):
            continue
        coeffs.add(((x + u, y + v), (-a, -b)))
        coeffs.add(((x - u, y - v), (a, b)))
    for (a, b), _ in coeffs:
        if not 0 < a * a + b * b < 4 * radius ** 4 or a * a + b * b == radius ** 4:
            raise ArithmeticError("unexpected trace coefficient norm")
    return coeffs


def initial_bound(radius, p, q):
    largest = max(p, q)
    height = max(largest.bit_length(), (2 * radius ** 2).bit_length())
    constant = 19 * 4800 ** 3 * largest * 8 * height ** 2
    bound = (2 * constant) ** 2
    while True:
        refined = constant * (8 * bound).bit_length() // 2
        if refined >= bound:
            return bound
        bound = refined


@lru_cache(maxsize=4096)
def local_rotation(p, q, precision):
    modulus = p ** precision
    imag = local_imaginary_unit(p, precision)
    a, b = prime_rotation(q)
    # prime_rotation returns pi**2 up to sign, so its conjugate ratio is
    # (pi/conj(pi))**2. The congruence uses this ratio to exponent 2*f.
    rotate = (a + b * imag) * pow(a - b * imag, -1, modulus) % modulus
    log = local_unit_log(pow(rotate, p - 1, modulus), p, precision)
    return modulus, imag, 2 * log


def possible_polynomial_congruence(p, q, precision, leading, tail, exponent_bound):
    modulus, root, slope = local_rotation(p, q, precision)
    order = modulus // p
    divisor = gcd(order, slope)
    reduced = order // divisor
    for imag in (root, -root):
        a = leading[0] + leading[1] * imag
        if a % p == 0:
            continue
        b = -(tail[0] + tail[1] * imag) * pow(a, -1, modulus) % modulus
        target = local_unit_log(pow(b, p - 1, modulus), p, precision)
        if target % divisor != 0:
            continue
        if reduced == 1:
            return True
        residue = target // divisor * pow(slope // divisor, -1, reduced) % reduced
        least_nonzero = min(residue, reduced - residue) if residue else reduced
        if least_nonzero <= exponent_bound:
            return True
    return False


def local_bound(p, q, leading, tail, exponent_bound):
    precision = 2
    while possible_polynomial_congruence(p, q, precision, leading, tail, exponent_bound):
        precision += 1
    return (precision - 1) // 2


def reduced_bounds(radius, p, q, leading, tail):
    a = b = initial_bound(radius, p, q)
    while a and b:
        new_a = min(a, local_bound(p, q, leading, tail, b))
        if new_a == 0:
            return 0, b
        new_b = min(b, local_bound(q, p, leading, (tail[0], -tail[1]), new_a))
        if (new_a, new_b) == (a, b):
            break
        a, b = new_a, new_b
    return a, b


def extreme_rotations(p, max_exponent):
    power = (1, 0)
    step = prime_rotation(p)
    for _ in range(max_exponent):
        power = multiply(power, step)
        yield (power, (power[0], -power[1]))


def audit(radius, primes):
    coeffs = cofactor_pairs(radius)
    results = []
    for p, q in combinations(primes, 2):
        remaining = {bound for leading, tail in coeffs
                     if all(bound := reduced_bounds(radius, p, q, leading, tail))}
        pairs = {pair for a, b in remaining for pair in product(range(1, a + 1), range(1, b + 1))}
        hits = []
        if pairs:
            left = list(extreme_rotations(p, max(e for e, _ in pairs)))
            right = list(extreme_rotations(q, max(e for _, e in pairs)))
            labels = circle_labels(radius)
            for a, b in sorted(pairs):
                partners = {abs(multiply(multiply(x, y), z)[1])
                            for x, y, z in product(left[a - 1], right[b - 1], labels)} - {0}
                hits.extend(witnesses(radius * p ** a * q ** b, partners))
        results.append({"primes": [p, q], "coefficient_cases": len(coeffs),
                        "exponent_pairs_checked": len(pairs), "witnesses": hits})
    return {"fixed_cofactor": radius, "pair_checks": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cofactor", type=int)
    parser.add_argument("prime", type=int, nargs="+")
    args = parser.parse_args()
    primes = sorted(set(args.prime))
    if args.cofactor < 1 or args.cofactor % 2 == 0 or len(primes) < 2 or any(
        p < 5 or p % 4 != 1 or args.cofactor % p == 0
        or any(p % d == 0 for d in range(3, isqrt(p) + 1, 2)) for p in primes
    ):
        parser.error("use a positive odd cofactor and distinct split primes coprime to it")
    print(json.dumps(audit(args.cofactor, primes), indent=2))
