"""Effective exponent cutoff for balanced allocations on fixed primes.

At a whole block p**e with a balanced row, cancel the full Gaussian gcd of
the extreme cofactor labels. The remaining conjugate labels force a
coordinate divisor p**(2*e), hence the same valuation in (u/conj(u))**4-1.
Yu's explicit p-adic logarithm bound and the largest exponent give
2*E < C*log(8*E). This program uses an integer upper bound for C and
integer bounds on the logarithm. See gaussian_block_coupling.md.
"""

import argparse
import json
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import gcd, isqrt, prod

from balanced_block_profiles import even_legs, gaussian_labels
from gaussian_power_search import multiply, witnesses


def local_height_constant(terms, largest, bounded_heights):
    return (19 * (1600 * (terms + 1)) ** (terms + 1) * largest
            * (5 + (2 * terms).bit_length()) * largest.bit_length() ** bounded_heights)


def cutoff(primes):
    terms = len(primes) - 1
    yu_constant = local_height_constant(terms, max(primes), terms)
    # log(8*E) < 3*sqrt(E) for E >= 1, using log(sqrt(E)) <= sqrt(E)-1.
    bound = (2 * yu_constant) ** 2
    while True:
        # log(8*E) < bit_length(8*bound) if E <= bound.
        refined = yu_constant * (8 * bound).bit_length() // 2
        if refined >= bound:
            return {"primes": primes, "constant_upper_bound": yu_constant, "exponent_bound": bound}
        bound = refined


def two_dominant_groups_cutoff(primes):
    count = len(primes)
    largest = max(primes)
    log_p = largest.bit_length()
    gap_constant = local_height_constant(count - 1, largest, count - 1)
    cofactor_height = count * gap_constant * log_p
    rotation_constant = local_height_constant(count, largest, count - 1)
    constant = 2 + 2 * cofactor_height + rotation_constant * (1 + cofactor_height + log_p) + gap_constant
    # log(8*E) < 4*E**(1/4). The mixed allocations satisfy E < C*log(8*E)**2.
    bound = (16 * constant) ** 2
    while True:
        refined = constant * (8 * bound).bit_length() ** 2
        if refined >= bound:
            return {"two_dominant_groups_constant": constant,
                    "two_dominant_groups_exponent_bound": bound}
        bound = refined


def maximum_allocation_gap(factorization, p):
    labels = gaussian_labels(factorization, balanced_or_extreme_only=True)
    squares = {multiply(z, z) for z in labels}
    valuation = 0
    for (a, b), (c, d) in combinations_with_replacement(squares, 2):
        for value in (gcd(a + c, b + d), gcd(a - c, b - d)):
            if value == 0:
                continue
            power = 0
            while value % p == 0:
                value //= p
                power += 1
            valuation = max(valuation, power)
    return valuation // 2


def local_imaginary_unit(p, precision):
    imag = next(i for i in range(1, p) if i * i % p == p - 1)
    place = p
    for _ in range(1, precision):
        digit = (-(imag * imag + 1) // place * pow(2 * imag, -1, p)) % p
        imag += place * digit
        place *= p
    return imag


def local_unit_log(residue, p, precision):
    modulus = p ** precision
    coeff = 0
    place = p
    for _ in range(precision - 1):
        step_modulus = p * place
        correction = residue * pow(pow(1 + p, coeff, step_modulus), -1, step_modulus) % step_modulus
        coeff += (correction - 1) // p
        place = step_modulus
    if pow(1 + p, coeff, modulus) != residue:
        raise ArithmeticError("invalid rotation log")
    return coeff


def rotation_logs(p, gap, other_primes):
    precision = 2 * gap
    modulus = p ** precision
    imag = local_imaginary_unit(p, precision)

    coeffs = []
    for q in other_primes:
        a, b = next((a, b) for a in range(1, isqrt(q) + 1, 2)
                    if (b := isqrt(q - a * a)) ** 2 == q - a * a)
        rotate = (a + b * imag) * pow(a - b * imag, -1, modulus) % modulus
        local_unit = pow(rotate, p - 1, modulus)
        coeffs.append(local_unit_log(local_unit, p, precision))
    return modulus // p, coeffs


def balanced_phase_sieve(primes, bounds):
    """For any two rows, balanced blocks allow differences 0, ±e, ±2e."""
    logs = {
        (i, gap): rotation_logs(p, gap, [q for j, q in enumerate(primes) if i != j])
        for i, p in enumerate(primes) for gap in range(1, bounds[i] + 1)
    }
    middle = (len(primes) - 1) // 2

    @lru_cache(maxsize=100_000)
    def residues(index, gap, exponents, is_right):
        modulus, coeffs = logs[index, gap]
        segment = coeffs[middle:] if is_right else coeffs[:middle]
        direction = -1 if is_right else 1
        choices = [(0, e, -e, 2 * e, -2 * e) if e else (0,) for e in exponents]
        return {
            direction * sum(c * b for c, b in zip(segment, vector)) % modulus
            for vector in product(*choices) if any(vector)
        }

    def possible(exponents):
        for i in sorted(range(len(primes)), key=lambda i: exponents[i], reverse=True):
            gap = exponents[i]
            if gap == 0:
                break
            other = exponents[:i] + exponents[i + 1:]
            left = residues(i, gap, other[:middle], False)
            right = residues(i, gap, other[middle:], True)
            if 0 not in left and 0 not in right and left.isdisjoint(right):
                return False
        return True

    return possible


def search_after_reduction(primes, bounds, exceptional=(), phase_sieve=False):
    hits = []
    count = 0
    maximum_body = 0
    max_gap_seen = dict.fromkeys(exceptional, 0)
    others = [(p, bound) for p, bound in zip(primes, bounds) if p not in exceptional]
    exceptional_powers = [
        [p ** e for e in range(bounds[primes.index(p)] + 1)] for p in exceptional
    ]
    sieve = balanced_phase_sieve(primes, bounds) if phase_sieve else None
    eliminated = 0
    for exponents in product(*(range(bound + 1) for _, bound in others)):
        if sieve is not None and not sieve(exponents):
            eliminated += 1
            continue
        factors = [(p, e) for (p, _), e in zip(others, exponents) if e]
        m = prod(p ** e for p, e in factors)
        gap_limits = {p: maximum_allocation_gap(factors, p) for p in exceptional}
        for p, gap in gap_limits.items():
            max_gap_seen[p] = max(max_gap_seen[p], gap)
        cutoff = 6 * m ** 4
        for exceptional_exponents in product(*(range(len(powers)) for powers in exceptional_powers)):
            composite_block = prod(powers[e] for powers, e in zip(exceptional_powers, exceptional_exponents))
            if composite_block > cutoff:
                continue
            body = m * composite_block
            factorization = [*factors, *((p, e) for p, e in zip(exceptional, exceptional_exponents) if e)]
            count += 1
            maximum_body = max(maximum_body, body)
            partners = even_legs(factorization, balanced_or_extreme_only=True, gap_limits=gap_limits)
            hits.extend(witnesses(body, partners))
    result = {"lattice_exponent_bounds": bounds, "bodies_checked": count,
              "maximum_body_checked": maximum_body, "witnesses": hits}
    if exceptional:
        result.update(exceptional_primes=exceptional, maximum_allocation_gaps_checked=max_gap_seen)
    if sieve is not None:
        result["eliminated_by_phase_sieve"] = eliminated
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prime", nargs="+", type=int)
    parser.add_argument("--lattice-bounds", nargs="+", type=int, metavar="E",
                        help="search from 0 to each independently established exponent bound")
    parser.add_argument("--exceptional", nargs="+", type=int, default=[],
                        help="primes in one synchronized group with unrestricted allocation")
    parser.add_argument("--phase-sieve", action="store_true", help="apply the balanced rotation congruences")
    parser.add_argument("--two-dominant-groups", action="store_true",
                        help="also bound mixed allocations with at most two dominant directions")
    args = parser.parse_args()
    primes = sorted(set(args.prime))
    if len(primes) != len(args.prime) or len(primes) < 2 or any(
        p < 5 or p % 4 != 1 or any(p % d == 0 for d in range(3, isqrt(p) + 1, 2))
        for p in primes
    ):
        parser.error("provide two or more distinct primes congruent to 1 modulo 4")
    result = cutoff(primes)
    if args.two_dominant_groups:
        result.update(two_dominant_groups_cutoff(primes))
    if args.lattice_bounds is not None:
        if len(args.lattice_bounds) != len(primes) or min(args.lattice_bounds) < 0:
            parser.error("provide one nonnegative exponent bound per prime")
        bounds = [bound for _, bound in sorted(zip(args.prime, args.lattice_bounds))]
        if len(set(args.exceptional)) != len(args.exceptional) or not set(args.exceptional) <= set(primes):
            parser.error("the exceptional primes must be distinct members of the list")
        if args.phase_sieve and args.exceptional:
            parser.error("the phase sieve requires all primes to be balanced")
        result.update(search_after_reduction(primes, bounds, args.exceptional, args.phase_sieve))
    print(json.dumps(result, indent=2))
