#!/usr/bin/env python3
"""Lazy finite structural-job tiers; no search, launch, or persistent state.

Keep one iter_jobs iterator and consume it using itertools.islice(...,4096).
On restart, recreate that iterator and skip the committed cursor ONCE, not
once per batch. A caller must pin this source hash and every parameter.

Supported finite domain: cofactor prime bases<=127, exponents0..2,
tau(m^2)<=2187, 3million<m<=2^63-1, and canonical ratio-two prime bands.
The caller, not this module, owns deadline, candidate-stop and receipt rules.
"""
from itertools import islice
from math import comb, isqrt

MAX_M_CAP = (1 << 63)-1
MAX_PRIME_CAP = 127
MIN_M_EXCLUSIVE = 3000000


def _integer(name, value, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValueError(f'{name} must be an integer in[{minimum},{maximum}]')


def odd_primes_through(limit):
    _integer('max_prime', limit, 3, MAX_PRIME_CAP)
    return tuple(n for n in range(3, limit+1, 2)
                 if all(n % d for d in range(3, isqrt(n)+1, 2)))


def iter_jobs(max_prime, min_new_prime, floor, mcap=MAX_M_CAP, Dcap=2187):
    """Yield deterministic DFS-order exact job dicts for one disjoint tier.

    At least one cofactor prime must be >min_new_prime. For consecutive
    tiers(97,61),(127,97), this excludes all previous cofactor domains.
    Omitting powerful odd edges and all other exponents/bands is explicit.
    Every yielded candidate-prime endpoint fits uint64. Divisor-square
    labels need at most252bits; exact native GMP intermediates remain wider.
    """
    _integer('max_prime', max_prime, 3, MAX_PRIME_CAP)
    _integer('min_new_prime', min_new_prime, 2, max_prime-1)
    _integer('floor', floor, 0, MAX_M_CAP*((1 << 64)-1))
    _integer('mcap', mcap, 1, MAX_M_CAP)
    _integer('Dcap', Dcap, 1, 2187)
    primes = odd_primes_through(max_prime)
    if not any(p > min_new_prime for p in primes) or mcap <= MIN_M_EXCLUSIVE:
        return
    last_new_index = max(i for i,p in enumerate(primes) if p > min_new_prime)

    def dfs(index, m, D, factors, has_new, largest_e1, compatible_product,
            axes, divisor_sum, ratio_product):
        if m > mcap:
            return
        if not has_new and index > last_new_index:
            return
        if index == len(primes):
            if m <= MIN_M_EXCLUSIVE or not has_new:
                return
            lo = max(3, (m+1)//2, floor//m+1, largest_e1+1)
            hi = isqrt(2*m*m-1)
            if lo + int(not(lo & 1)) > hi:
                return
            assert hi < 1 << 64 and m*lo > floor
            compatible = (compatible_product-(1 << axes))//2
            work = D*(D-1)//2 + 10*compatible + D + divisor_sum + 104*(ratio_product-1)//2 + 25
            assert work <= 17220107 < 20000000
            # A fresh factor list prevents caller mutation of traversal state.
            yield dict(m=m, factors=[[p,e] for p,e in factors], D=D,
                       lo=lo, hi=hi, canonical=True,
                       A_pair_slots=D*(D-1)//2, A_compatible_pairs=compatible,
                       native_work_counter_upper_bound=work,
                       odd_edge_lower=m*lo, odd_edge_upper=m*hi)
            return
        p = primes[index]
        yield from dfs(index+1, m, D, factors, has_new, largest_e1,
                       compatible_product, axes, divisor_sum, ratio_product)
        if D*3 <= Dcap and m <= mcap//p:
            yield from dfs(index+1, m*p, D*3, factors+((p,1),),
                           has_new or p>min_new_prime, max(largest_e1,p),
                           compatible_product*8, axes+1, divisor_sum*6,
                           ratio_product*5)
        if D*5 <= Dcap and m <= mcap//(p*p):
            yield from dfs(index+1, m*p*p, D*5, factors+((p,2),),
                           has_new or p>min_new_prime, largest_e1,
                           compatible_product*16, axes+1, divisor_sum*15,
                           ratio_product*9)

    yield from dfs(0, 1, 1, (), False, 1, 1, 0, 1, 1)


def job_batches(max_prime, min_new_prime, floor, mcap=MAX_M_CAP, Dcap=2187,
                batch_size=4096, resume_cursor=0):
    """Convenience batch iterator; skip a persisted cursor once on resume.

    The cursor counts generator jobs, not successful receipts. The caller
    must persist/replay unfinished batches; advancing a cursor alone never
    certifies a job. This wrapper performs no I/O and grants no coverage.
    """
    _integer('batch_size', batch_size, 1, 4096)
    _integer('resume_cursor', resume_cursor, 0, 1 << 63)
    iterator = iter_jobs(max_prime, min_new_prime, floor, mcap, Dcap)
    for _ in islice(iterator, resume_cursor):
        pass
    while True:
        batch = list(islice(iterator, batch_size))
        if not batch:
            return
        yield batch


def pattern_bounds(max_prime, min_new_prime, Dcap=2187):
    """Count exponent-pattern UPPER bounds without enumerating cofactors.

    Ignores m minimum/cap, edge floor and possibly empty prime bands. These
    are NOT lower bounds on jobs, primes, work completed or available time.
    Exact native pair-slot weights are summed over the overcounted patterns.
    """
    _integer('max_prime', max_prime, 3, MAX_PRIME_CAP)
    _integer('min_new_prime', min_new_prime, 2, max_prime-1)
    _integer('Dcap', Dcap, 1, 2187)
    primes = odd_primes_through(max_prime)
    n, old = len(primes), sum(p <= min_new_prime for p in primes)
    records = []
    for a in range(n+1):
        if 3**a > Dcap:
            break
        for b in range(n-a+1):
            D = 3**a*5**b
            if D > Dcap:
                break
            count = comb(n,a)*comb(n-a,b)
            if a+b <= old:
                count -= comb(old,a)*comb(old-a,b)
            if count:
                records.append(dict(exponent_one_primes=a, exponent_two_primes=b,
                                    D=D, patterns=count,
                                    A_pair_slots=count*D*(D-1)//2))
    return dict(max_prime=max_prime, min_new_prime=min_new_prime,
                prime_axes=n, old_prime_axes=old,
                exponent_pattern_upper_bound=sum(r['patterns'] for r in records),
                A_pair_slot_upper_bound=sum(r['A_pair_slots'] for r in records),
                scope='UPPER_BOUNDS_ONLY_before_mcap_floor_and_band_constraints',
                records=records)
