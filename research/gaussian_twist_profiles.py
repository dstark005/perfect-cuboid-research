"""Check every distribution of an odd twist's primes among its three characters.

Each rejected distribution excludes cuboids of every height in that
distribution. A surviving distribution is only a necessary-condition
candidate. The PARI receipt supplies rank and torsion upper bounds.
"""

import argparse
import ast
from collections import Counter
from functools import lru_cache
from itertools import product
import json
from pathlib import Path


# At a good prime p, the genus-five cover has a point for p > 100 by Weil.
# At inert primes the unit coefficients are all squares in the residue field,
# so the branch point t = 0 already supplies a point.
GOOD_SPLIT_PRIMES = (5, 13, 17, 29, 37, 41, 53, 61, 73, 89, 97)


def odd_squarefree_primes(n):
    """Return the prime factors of odd squarefree n, or None if not squarefree."""
    primes = []
    p = 3
    while p * p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0:
                return None
            primes.append(p)
        p += 2
    if n > 1:
        primes.append(n)
    return primes


def works_at_split_primes(classes, groups, lower_even_parity):
    """Check the two unit square conditions at each ramified split prime."""
    first, second, third = classes
    first *= 2 ** lower_even_parity
    for p in groups[0]:
        if p % 4 == 1 and (pow(second, (p - 1) // 2, p) != 1
                           or pow(third, (p - 1) // 2, p) != 1):
            return False
    for p in groups[1]:
        if p % 4 == 1 and (pow(2 * first, (p - 1) // 2, p) != 1
                           or pow(2 * third, (p - 1) // 2, p) != 1):
            return False
    for p in groups[2]:
        if p % 4 == 1 and (pow(first, (p - 1) // 2, p) != 1
                           or pow(2 * second, (p - 1) // 2, p) != 1):
            return False
    return True


def allowed_parities(second, third):
    """At 2 the two face coefficients have the same square type over Q_2(i)."""
    second_small = second % 8 in (3, 5)
    third_small = third % 8 in (3, 5)
    if second_small != third_small:
        return ()
    # Type 5 over Q_2(i) forces the smaller even-edge valuation to be 2.
    return (0,) if second_small else (0, 1)


@lru_cache(maxsize=None)
def has_good_split_point(p, signs):
    residues = {n * n % p for n in range(p)}
    # The chart at infinity has f₁ = 2/t, f₂ = 1/t² - 1, f₃ = 1/t² + 1.
    if signs[1] == signs[2] == 1:
        return True
    return any(2 * signs[0] * t % p in residues
               and signs[1] * (1 - t * t) % p in residues
               and signs[2] * (1 + t * t) % p in residues for t in range(p))


def works_at_good_split_primes(classes, lower_even_parity):
    first, second, third = classes
    for p in GOOD_SPLIT_PRIMES:
        if first * second * third % p == 0:
            continue
        values = (2 ** lower_even_parity * first, second, third)
        signs = tuple(1 if pow(value, (p - 1) // 2, p) == 1 else -1 for value in values)
        if not has_good_split_point(p, signs):
            return False
    return True


def audit(bound, odd_exclusions, doubled_exclusions, kummer_blocks):
    counts = Counter()
    survivors = {}
    for twist in range(1, bound + 1, 2):
        primes = odd_squarefree_primes(twist)
        if primes is None:
            continue
        counts["squarefree_twists"] += 1
        open_profiles = []
        for allocation in product(range(3), repeat=len(primes)):
            counts["profiles"] += 1
            classes = [1, 1, 1]
            groups = [[], [], []]
            for p, group in zip(primes, allocation):
                classes[group] *= p
                groups[group].append(p)
            first, second, third = classes
            if len(set(classes)) < 3:
                counts["duplicate_characters"] += 1
                continue
            parities = allowed_parities(second, third)
            if not parities:
                counts["two_adic_obstruction"] += 1
                continue
            parities = [parity for parity in parities
                        if works_at_split_primes(classes, groups, parity)]
            if not parities:
                counts["split_prime_obstruction"] += 1
                continue
            parities = [parity for parity in parities if works_at_good_split_primes(classes, parity)]
            if not parities:
                counts["good_prime_obstruction"] += 1
                continue
            surviving_parities = []
            for parity in parities:
                first_second = odd_exclusions if parity else doubled_exclusions
                first_third = doubled_exclusions if parity else odd_exclusions
                if (second * third not in odd_exclusions
                        and first * third not in first_third and first * second not in first_second):
                    surviving_parities.append(parity)
            if not surviving_parities:
                counts["rank_zero_obstruction"] += 1
                continue
            surviving_parities = [parity for parity in surviving_parities
                                  if (*classes, parity) not in kummer_blocks]
            if not surviving_parities:
                counts["kummer_obstruction"] += 1
                continue
            open_profiles.append({"classes": classes, "lower_even_parities": surviving_parities})
            counts["surviving_profiles"] += 1
        if open_profiles:
            survivors[twist] = open_profiles
    counts["surviving_twists"] = len(survivors)
    counts["excluded_twists"] = counts["squarefree_twists"] - len(survivors)
    return {"bound": bound, "counts": dict(counts), "survivors": survivors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rank_receipt", type=Path)
    parser.add_argument("--bound", default=999, type=int)
    parser.add_argument("--kummer-receipt", type=Path)
    parser.add_argument("--kummer-queries", action="store_true")
    args = parser.parse_args()
    entries = dict(line.split(": ", 1) for line in
                   args.rank_receipt.read_text(encoding="utf-8").splitlines() if ": " in line)
    odd_exclusions = set(ast.literal_eval(entries["odd exclusions"]))
    doubled_exclusions = set(ast.literal_eval(entries["doubled exclusions (before multiplying by 2)"]))
    kummer_blocks = set()
    if args.kummer_receipt:
        for line in args.kummer_receipt.read_text(encoding="utf-8").splitlines():
            first, second, third, parity, verdict = map(int, line.split(","))
            if verdict < 0:
                kummer_blocks.add((first, second, third, parity))
    result = audit(args.bound, odd_exclusions, doubled_exclusions, kummer_blocks)
    if args.kummer_queries:
        queries = [[*profile["classes"], parity] for profiles in result["survivors"].values()
                   for profile in profiles for parity in profile["lower_even_parities"]]
        print(json.dumps(queries))
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
