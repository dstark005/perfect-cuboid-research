#!/usr/bin/env python3
"""Certified prime/odd-edge COUNT bounds, not a cuboid-search algorithm.

Integer-only Rosser--Schoenfeld (1962), Corollary1, inequalities(3.5--3.6).
Import prime_pi_bounds, prime_interval_bounds, or job_edge_bounds in runners.
Without --receipts, CLI totals describe planned domains, not completed work.
--out creates a NEW JSON file and refuses to overwrite an existing artifact.
"""
import argparse
import bisect
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import random
import time

METHOD = 'Rosser-Schoenfeld1962 Cor1 + exact rational bit-length log bounds v1'
SOURCE = 'https://denisevellachemla.eu/Rosser-Schoenfeld-1962.pdf'
SMALL_PRIMES = (2, 3, 5, 7, 11, 13)


def prime_pi_bounds(x):
    """Inclusive integer bounds L<=pi(x)<=U, for any nonnegative integer x."""
    if not isinstance(x, int) or isinstance(x, bool) or x < 0:
        raise ValueError('x must be a nonnegative integer')
    if x < 17:
        exact = bisect.bisect_right(SMALL_PRIMES, x)
        return exact, exact
    b = x.bit_length()
    lower = (1000*x)//(694*b) + 1
    upper = (125506*x-1)//(69300*(b-1))
    return lower, upper


def prime_interval_bounds(lo, hi):
    """Inclusive bounds for the number of primes in integer interval [lo,hi]."""
    if not isinstance(lo, int) or not isinstance(hi, int):
        raise ValueError('integer endpoints required')
    if hi < lo or hi < 2:
        return 0, 0
    lo = max(lo, 2)
    lh, uh = prime_pi_bounds(hi)
    ll, ul = prime_pi_bounds(lo-1)
    return max(0, lh-ul), max(0, uh-ll)


@lru_cache(maxsize=None)
def _proven_prime_trial(p):
    # Cofactor axes in these manifests are small. No probable-prime predicate.
    if p < 2:
        return False
    if p % 2 == 0:
        return p == 2
    return all(p % d for d in range(3, math.isqrt(p)+1, 2))


def job_edge_bounds(job):
    """Bounds for distinct odd edges mp in ONE manifest job.

    Verifies the factored odd cofactor and requires lo greater than every
    cofactor prime. Thus p is the largest prime of mp and is outside m.
    Summing across DISTINCT m is injective; plan_edge_bounds checks this.
    These bounds alone do not certify that any cuboid search was completed.
    """
    m, lo, hi = (int(job[k]) for k in ('m', 'lo', 'hi'))
    factors = [(int(p), int(e)) for p, e in job['factors']]
    if m < 1 or m % 2 != 1 or len({p for p, _ in factors}) != len(factors):
        raise ValueError('distinct factored odd cofactor required')
    if any(e <= 0 or p % 2 == 0 or not _proven_prime_trial(p) for p, e in factors):
        raise ValueError('cofactor prime factors/exponents are not proved valid')
    if math.prod(p**e for p, e in factors) != m:
        raise ValueError('factorization does not equal m')
    if lo <= hi and (lo < 3 or lo <= max((p for p, _ in factors), default=1)):
        raise ValueError('nonempty band must lie above every cofactor prime and2')
    lower, upper = prime_interval_bounds(lo, hi)
    return {'m': m, 'lo': lo, 'hi': hi,
            'distinct_odd_edges_lower': lower, 'distinct_odd_edges_upper': upper}


def plan_edge_bounds(plan, completed_m=None):
    """Sum disjoint job bounds; optional completed_m MUST come from receipts."""
    jobs = plan['jobs']
    identifiers = [int(j['m']) for j in jobs]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError('duplicate m: do not double-count overlapping bands')
    if completed_m is not None and not set(completed_m) <= set(identifiers):
        raise ValueError('unknown completed cofactor')
    lower = upper = included = positive = 0
    for job in jobs:
        if completed_m is not None and int(job['m']) not in completed_m:
            continue
        bound = job_edge_bounds(job)
        lower += bound['distinct_odd_edges_lower']
        upper += bound['distinct_odd_edges_upper']
        positive += bound['distinct_odd_edges_lower'] > 0
        included += 1
    return {'method': METHOD, 'included_families': included,
            'families_with_positive_lower_bound': positive,
            'distinct_odd_edges_lower': lower, 'distinct_odd_edges_upper': upper,
            'counted_objects': 'distinct odd integers x=m*p, prime lo<=p<=hi, not all integer p',
            'injectivity': 'p is larger than every prime factor of m; different m cannot produce the same x'}


def completed_zero_hit_jobs(plan, receipts_path):
    """Read existing native receipts; count only exact complete zero-hit domains.

    This is semantic validation of receipts, not a rerun of the math engine.
    Existing source/binary/correctness certificates remain dependencies.
    """
    jobs = {int(j['m']): j for j in plan['jobs']}
    completed = set()
    skipped = 0
    for line in Path(receipts_path).read_text().splitlines():
        receipt = json.loads(line)
        if receipt.get('returncode') != 0:
            skipped += 1
            continue
        result = json.loads(receipt['stdout'])
        if result.get('complete') is not True or result.get('hits') != []:
            skipped += 1
            continue
        m = int(receipt['m'])
        if m in completed or m not in jobs:
            raise ValueError('duplicate or unknown completed cofactor')
        job, domain = jobs[m], result['domain']
        if (int(domain['m']), int(domain['p_min']), int(domain['p_max_after_proved_bound'])) != (m, int(job['lo']), int(job['hi'])):
            raise ValueError('receipt does not cover the exact declared prime band')
        if domain['factors'] != job['factors'] or domain.get('odd_prime_outside_m') is not True:
            raise ValueError('receipt factor/domain mismatch')
        completed.add(m)
    return completed, {'complete_zero_hit_receipts': len(completed), 'other_receipts_not_counted': skipped}


def log2_rational_certificate():
    partial = 2*sum((Fraction(1, (2*j+1)*3**(2*j+1)) for j in range(3)), Fraction(0))
    tail = Fraction(2, 7*3**7) / (1-Fraction(1, 9))
    assert partial == Fraction(842, 1215) and tail == Fraction(1, 6804)
    assert Fraction(693, 1000) < partial < partial+tail < Fraction(694, 1000)
    return {'series_partial': str(partial), 'strict_positive_tail_upper_bound': str(tail),
            'certified_bounds': '693/1000 < log(2) < 694/1000',
            'arithmetic': 'exact Python Fraction; log identity uses convergent atanh series at1/3'}


def self_test(limit):
    began = time.monotonic()
    flags = bytearray(b'\1')*(limit+1)
    flags[:2] = b'\0\0'
    for p in range(2, math.isqrt(limit)+1):
        if flags[p]:
            flags[p*p::p] = b'\0'*((limit-p*p)//p+1)
    count = 0
    primes = []
    for x, yes in enumerate(flags):
        count += yes
        if yes:
            primes.append(x)
        lower, upper = prime_pi_bounds(x)
        assert lower <= count <= upper, (x, lower, count, upper)
    rng = random.Random(20260913)
    for _ in range(20000):
        lo, hi = sorted((rng.randrange(limit+1), rng.randrange(limit+1)))
        exact = bisect.bisect_right(primes, hi)-bisect.bisect_left(primes, lo)
        lower, upper = prime_interval_bounds(lo, hi)
        assert lower <= exact <= upper
    assert prime_interval_bounds(17, 16) == (0, 0)
    assert prime_interval_bounds(2, 2) == (1, 1)
    for b in range(5, 1025):
        for x in [(1 << b)-1, 1 << b, (1 << b)+1]:
            lower, upper = prime_pi_bounds(x)
            assert 0 <= lower <= upper
    fixture = {'m': 15, 'factors': [[3, 1], [5, 1]], 'lo': 7, 'hi': 13}
    assert job_edge_bounds(fixture)['distinct_odd_edges_lower'] == 3
    try:
        plan_edge_bounds({'jobs': [fixture, fixture]})
        raise AssertionError('duplicate m accepted')
    except ValueError:
        pass
    try:
        job_edge_bounds(dict(fixture, lo=5))
        raise AssertionError('p dividing m accepted')
    except ValueError:
        pass
    return {'status': 'PASS', 'every_pi_endpoint_tested_through': limit,
            'exact_pi_at_limit': count, 'random_interval_controls': 20000,
            'large_integer_consistency_bits_through': 1024,
            'log2_certificate': log2_rational_certificate(),
            'elapsed_seconds': time.monotonic()-began}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path)
    parser.add_argument('--receipts', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--self-test-limit', type=int, default=0)
    args = parser.parse_args()
    result = {'method': METHOD, 'source': SOURCE, 'source_page': 69,
              'script_sha256': sha(__file__), 'log2_certificate': log2_rational_certificate()}
    if args.plan:
        plan = json.loads(args.plan.read_text())
        completed = None
        if args.receipts:
            completed, check = completed_zero_hit_jobs(plan, args.receipts)
            result.update(receipt_check=check, receipts_sha256=sha(args.receipts))
        result.update(plan_edge_bounds(plan, completed))
        result['plan_path'], result['plan_sha256'] = str(args.plan), sha(args.plan)
        result['coverage_status'] = 'COMPLETED_ZERO_HIT_RECEIPT_DOMAINS' if args.receipts else 'PLANNED_DOMAIN_BOUNDS_NOT_COMPLETED_COVERAGE'
    elif args.receipts:
        parser.error('--receipts requires --plan')
    if args.self_test_limit:
        if args.self_test_limit < 17:
            parser.error('--self-test-limit must be at least17')
        result['self_test'] = self_test(args.self_test_limit)
    output = json.dumps(result, indent=2, sort_keys=True)+'\n'
    if args.out:
        with args.out.open('x') as stream:
            stream.write(output)
    else:
        print(output, end='')


if __name__ == '__main__':
    main()
