"""Modular sieve for the four balanced blocks split between two labels.

The balanced labels have negative and positive sign, respectively. Each has
two blocks with opposite relative directions. The quotient-one equations are
necessary conditions in this profile. The sieve also imposes the original
signed leg-square relation.
"""

import argparse
import json
from itertools import product
from math import gcd, isqrt


def multiply(x, y, modulus):
    a, b = x
    c, d = y
    return (a * c - b * d) % modulus, (a * d + b * c) % modulus


def norm(x, modulus):
    a, b = x
    return (a * a + b * b) % modulus


def candidates(modulus):
    even_modulus = modulus % 2 == 0
    pairs = [
        (a, b)
        for a, b in product(range(modulus), repeat=2)
        if gcd(gcd(a, b), modulus) == 1
        and (not even_modulus or (a % 2 == 1 and b % 2 == 0))
        and (a, b) <= ((-a) % modulus, (-b) % modulus)
    ]
    # Common scalar multiplication preserves all the homogeneous equations.
    first_pairs = [(1, b) for b in range(0, modulus, 2 if even_modulus else 1)]
    if not even_modulus:
        first_pairs.append((0, 1))
    return first_pairs, pairs


def audit(modulus):
    first_pairs, pairs = candidates(modulus)
    square = {x: multiply(x, x, modulus) for x in set(first_pairs + pairs)}
    norms = {x: norm(x, modulus) for x in square}
    norm2 = {x: n * n % modulus for x, n in norms.items()}
    signs = {x: {norm2[x], (-norm2[x]) % modulus} for x in square}

    def sum_coordinate(z, label):
        a, b = z
        return (a + b) % modulus in signs[label] or (a - b) % modulus in signs[label]

    def real_coordinate(z, label):
        return z[0] in signs[label]

    right_pairs = [(y, z, multiply(y, z, modulus)) for y, z in product(pairs, repeat=2)]
    quotient_survivors = 0
    leg_survivors = 0
    body_prime_survivors = 0
    nonzero_leg_example = None
    for a, b in product(first_pairs, pairs):
        ab = multiply(a, b, modulus)
        for c, d, cd in right_pairs:
            if not sum_coordinate(multiply(square[b], cd, modulus), a):
                continue
            if not sum_coordinate(multiply(square[a], cd, modulus), b):
                continue
            if not real_coordinate(multiply(square[d], ab, modulus), c):
                continue
            if not real_coordinate(multiply(square[c], ab, modulus), d):
                continue
            # Pairwise coprime body blocks permit at most one vanishing norm
            # at each rational prime dividing the modulus.
            zero_norms = sum(norms[x] == 0 for x in (a, b, c, d))
            if modulus % 2 and zero_norms > 1:
                continue
            quotient_survivors += 1
            row1 = multiply(square[c], (square[d][0], -square[d][1]), modulus)
            row2 = multiply(square[a], (square[b][0], -square[b][1]), modulus)
            abcd = multiply(ab, cd, modulus)
            leg1 = norms[a] * norms[b] * row1[1] % modulus
            leg2 = norms[c] * norms[d] * row2[1] % modulus
            leg3 = multiply(abcd, abcd, modulus)[1]
            if (leg1 * leg1 - leg2 * leg2 - leg3 * leg3) % modulus:
                continue
            leg_survivors += 1
            body_prime_survivors += zero_norms == 1
            if leg1 and leg2 and leg3 and nonzero_leg_example is None:
                nonzero_leg_example = [a, b, c, d]
    return {
        "modulus": modulus,
        "quotient_equations": quotient_survivors,
        "signed_leg_relation": leg_survivors,
        "signed_leg_relation_with_prime_dividing_body": body_prime_survivors,
        "example_with_all_imaginary_parts_nonzero": nonzero_leg_example,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("moduli", nargs="+", type=int)
    args = parser.parse_args()
    for modulus in args.moduli:
        if modulus < 2 or modulus % 2 == 0 and modulus & (modulus - 1) or (
            modulus % 2 and any(modulus % d == 0 for d in range(3, isqrt(modulus) + 1, 2))
        ):
            parser.error("use odd primes or positive powers of two")
    print(json.dumps([audit(modulus) for modulus in args.moduli], indent=2))
