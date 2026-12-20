"""Exact size certificates for balanced Gaussian allocation profiles.

Each selected prime power has one fully balanced label and two extreme
labels. A profile records how many prime powers have each balanced label
and each relative direction of the two extremes. The other prime factors
of the body constitute the cofactor T. The inequality for block i is
P_i**4 <= 4*T**2*product(P_j**weight(i,j)).

If j balances a different label it contributes weight 1. If it balances
the same label it contributes weight 0 for the same relative direction
and weight 2 for the opposite relative direction. This accounts for the
Gaussian gcd of the two labels being compared at i.
"""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from math import isqrt, prod

from gaussian_power_search import multiply, prime_rotation, witnesses


def solve_system(matrix):
    matrix = [[Fraction(a) for a in row] + [Fraction(1)] for row in matrix]
    size = len(matrix)
    for column in range(size):
        pivot = next((i for i in range(column, size) if matrix[i][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        row = matrix[column]
        scale = row[column]
        matrix[column] = row = [a / scale for a in row]
        for i, other in enumerate(matrix):
            if i != column and other[column]:
                scale = other[column]
                matrix[i] = [a - scale * b for a, b in zip(other, row)]
    return [row[-1] for row in matrix]


def weight(left, right):
    label, direction = left
    other_label, other_direction = right
    if label != other_label:
        return 1
    return 2 * (direction != other_direction)


def cutoff_exponents(profile):
    counts = {
        (label, direction): count
        for label, pair in enumerate(profile)
        for direction, count in enumerate(pair)
        if count
    }
    slots = list(counts)
    matrix = [
        [4 * (i == j) - counts[j] * weight(i, j) for j in slots]
        for i in slots
    ]
    coefficients = solve_system(matrix)
    if coefficients is None or any(c <= 0 for c in coefficients):
        return None
    # The transpose calculation checks the exponent of each actual prime power.
    for j, c in zip(slots, coefficients):
        assert 4 * c - sum(
            counts[i] * weight(i, j) * u for i, u in zip(slots, coefficients)
        ) == 1
    by_label = [sum(counts[i] * c for i, c in zip(slots, coefficients) if i[0] == label) for label in range(3)]
    return sum(by_label), max(by_label)


def split_prime_products(limit):
    primes = []
    products = [1]
    candidate = 5
    while len(products) <= limit:
        if all(candidate % d != 0 for d in range(3, isqrt(candidate) + 1, 2)):
            primes.append(candidate)
            products.append(prod(primes))
        candidate += 4
    return products


def excluded_by_directions(profile):
    active_labels = [pair for pair in profile if any(pair)]
    # One active label makes that row equal to its real body diagonal.
    if len(active_labels) == 1:
        return True
    # With one direction per label, the three pair relations are either
    # coherent or become coherent with one pair reversed. The latter case
    # gives a multiplicative relation between the three Gaussian labels.
    return all(0 in pair for pair in active_labels)


def integer_root(value, degree):
    low, high = 0, 1 << ((value.bit_length() + degree - 1) // degree)
    while low + 1 < high:
        mid = (low + high) // 2
        if mid ** degree <= value:
            low = mid
        else:
            high = mid
    return low


def split_factorizations(bound, blocks):
    prime_limit = bound // split_prime_products(blocks - 1)[-1]
    primes = [
        p for p in range(5, prime_limit + 1, 4)
        if all(p % d for d in range(3, isqrt(p) + 1, 2))
    ]

    def factor_tail(limit, remaining, start):
        if remaining == 0:
            yield ()
            return
        for i in range(start, len(primes) - remaining + 1):
            p = primes[i]
            next_product = prod(primes[i + 1:i + remaining])
            if p * next_product > limit:
                break
            power, exponent = p, 1
            while power * next_product <= limit:
                for tail in factor_tail(limit // power, remaining - 1, i + 1):
                    yield ((p, exponent), *tail)
                power *= p
                exponent += 1

    yield from factor_tail(bound, blocks, 0)


def gaussian_labels(factorization, balanced_or_extreme_only=False, gap_limits=None):
    labels = {(1, 0)}
    for p, exponent in factorization:
        step = prime_rotation(p)
        rotation = (1, 0)
        blocks = set()
        for k in range(exponent + 1):
            if gap_limits is not None and p in gap_limits:
                allowed = exponent - k <= gap_limits[p]
            else:
                allowed = not balanced_or_extreme_only or k in (0, exponent)
            if allowed:
                a, b = rotation
                scale = p ** (exponent - k)
                blocks.update({(scale * a, scale * b), (scale * a, -scale * b)})
            rotation = multiply(rotation, step)
        labels = {multiply(x, y) for x in labels for y in blocks}
    return labels


def even_legs(factorization, balanced_or_extreme_only=False, gap_limits=None):
    labels = gaussian_labels(factorization, balanced_or_extreme_only, gap_limits)
    return {abs(b) for _, b in labels if b}


def search_bound(bound, blocks):
    checked = 0
    hits = []
    for factorization in split_factorizations(bound, blocks):
        body = prod(p ** e for p, e in factorization)
        checked += 1
        hits.extend(witnesses(body, even_legs(factorization)))
    return {"bound": bound, "bodies_checked": checked, "witnesses": hits}


def classify(max_blocks):
    profiles = [(a, b) for b in range(max_blocks + 1) for a in range(min(b, max_blocks - b) + 1)]
    lower = split_prime_products(max_blocks)
    totals = {n: Counter() for n in range(1, max_blocks + 1)}
    examples = {}
    remaining_cutoffs = {}
    remaining_unbounded = {}
    improved_lower_exclusions = {}
    for profile in combinations_with_replacement(profiles, 3):
        blocks = sum(a + b for a, b in profile)
        if blocks == 0 or blocks > max_blocks:
            continue
        exponents = cutoff_exponents(profile)
        exponent = None if exponents is None else exponents[0]
        totals[blocks]["profiles"] += 1
        if exponent is None:
            totals[blocks]["size_cutoff_absent"] += 1
            examples.setdefault(blocks, profile)
        else:
            totals[blocks]["size_cutoff_found"] += 1
        if exponent is not None and lower[blocks] ** exponent.denominator > 4 ** exponent.numerator:
            totals[blocks]["excluded_by_size_when_T_is_1"] += 1
        elif excluded_by_directions(profile):
            totals[blocks]["additionally_excluded_by_directions_when_T_is_1"] += 1
        elif exponent is None:
            remaining_unbounded.setdefault(blocks, []).append(profile)
        else:
            bound = integer_root(4 ** exponent.numerator, exponent.denominator)
            remaining_cutoffs.setdefault(blocks, []).append({"bound": bound, "profile": profile})
        if exponents is not None:
            improved = exponents[1]
            improved_bound = integer_root(2 ** improved.numerator, improved.denominator)
            if improved_bound < lower[blocks]:
                totals[blocks]["excluded_using_coordinate_sizes_when_T_is_1"] += 1
            if exponent is not None and lower[blocks] ** exponent.denominator <= 4 ** exponent.numerator:
                improved_lower_exclusions.setdefault(blocks, []).append({"bound": improved_bound, "profile": profile})
    return {
        "counts": totals,
        "first_profile_without_cutoff": examples,
        "remaining_size_cutoffs_when_T_is_1": remaining_cutoffs,
        "coordinate_cutoffs_for_profiles_above_basic_prime_product": improved_lower_exclusions,
        "remaining_unbounded_profile_counts_when_T_is_1": {
            blocks: len(entries) for blocks, entries in remaining_unbounded.items()
        },
        "four_and_five_block_profiles_without_size_cutoff_when_T_is_1": {
            blocks: entries for blocks, entries in remaining_unbounded.items() if blocks in (4, 5)
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-blocks", type=int, default=10)
    parser.add_argument("--check-cutoffs-through", type=int, default=0, metavar="BLOCKS")
    args = parser.parse_args()
    if args.max_blocks < 1:
        parser.error("--max-blocks must be positive")
    result = classify(args.max_blocks)
    if args.check_cutoffs_through:
        result["bounded_searches"] = {}
        for blocks, entries in result["remaining_size_cutoffs_when_T_is_1"].items():
            if blocks <= args.check_cutoffs_through:
                bounds = sorted({entry["bound"] for entry in entries})
                result["bounded_searches"][blocks] = [search_bound(bound, blocks) for bound in bounds]
    print(json.dumps(result, indent=2))
