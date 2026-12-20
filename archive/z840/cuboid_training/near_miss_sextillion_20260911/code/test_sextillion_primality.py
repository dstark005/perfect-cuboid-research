#!/usr/bin/env python3
"""Exact wide-domain primality/factor controls; no service or campaign writes."""
import hashlib
import importlib.util
import json
from math import gcd, prod
from pathlib import Path
import random
import time
import unittest

import matson_math_fleet as m

BASE = Path(__file__).resolve().parents[1]
OLD = BASE.parent / 'near_miss_fleet_20260910/backend_v3/code/matson_math_fleet.py'
OLD_SHA = 'ed5a6bd13174c6e63dbb3caf568aeb625646f5eb0aedd38e127a3a45c20c0a98'
# Independent Proth certificates. If n=k*2^t+1, k odd <2^t and
# a^((n-1)/2) == -1 mod n, every prime divisor q of n has 2^t | q-1.
# Since 2^t > sqrt(n), n cannot be composite. No MR result is used here.
CERTIFICATES = (
    (3221225473, 3, 30, 5),
    (52613349377, 49, 30, 3),
    (78383153153, 73, 30, 3),
    (461168601842738790401, 25, 64, 3),
    (498062089990157893633, 27, 64, 5),
    (3006819284014656913409, 163, 64, 3),
    (6032085312103023378433, 327, 64, 5),
    (6216552752840118894593, 337, 64, 3),
    (5497558197154116272129, 5000000053, 40, 3),
)


def certified_prime(n, k, t, a):
    assert k % 2 and 0 < k < 1 << t
    assert n == k * (1 << t) + 1
    assert (1 << (2*t)) > n
    assert pow(a, (n-1)//2, n) == n-1
    assert gcd(a, n) == 1


def semantic(result):
    return {k:v for k,v in result.items() if k not in ('cpu_seconds','wall_seconds','factor_iteration_ticks')}


class TestPrimality(unittest.TestCase):
    def test_published_bound_and_domain_guard(self):
        self.assertEqual(m._MR_BASES_73, (2,3,5,7,11,13,17,19,23,29,31,37))
        self.assertLess(7*10**21, m.X_EXCLUSIVE_BOUND)
        self.assertLess(m.X_EXCLUSIVE_BOUND, m._MR12_EXCLUSIVE_BOUND)
        for n in (1<<73, (1<<73)+1, m._MR12_EXCLUSIVE_BOUND):
            with self.assertRaises(ValueError): m._prime(n, m._Budget(10))
        for n in (True, 3.0, '3'):
            with self.assertRaises(TypeError): m._prime(n, m._Budget(10))
        for n in (0,1,2,4,True,1<<73,(1<<73)+1):
            with self.assertRaises(ValueError): m._factor(n, m._Budget(10))
            with self.assertRaises(ValueError): m.analyze_x(n)

    def test_small_primality_against_sieve(self):
        size = 10001
        sieve = bytearray(b'\1') * size
        sieve[0:2] = b'\0\0'
        for p in range(2, 101):
            if sieve[p]: sieve[p*p:size:p] = b'\0' * len(range(p*p,size,p))
        budget=m._Budget(30)
        for n in range(size): self.assertEqual(m._prime(n,budget),bool(sieve[n]),n)

    def test_independent_prime_certificates(self):
        for certificate in CERTIFICATES:
            certified_prime(*certificate)
            self.assertTrue(m._prime(certificate[0],m._Budget(10)),certificate)

    def test_strong_pseudoprimes_are_not_primes(self):
        # Last fixture is a >64-bit composite from Sorenson-Webster's table.
        cases = (2047,1373653,25326001,3215031751,2152302898747,
                 3474749660383,341550071728321,3825123056546413051,
                 60807114061*121614228121)
        self.assertEqual(cases[-1],7395010240794120709381)
        for n in cases: self.assertFalse(m._prime(n,m._Budget(10)),n)

    def test_factorization_above_uint64(self):
        fixtures = (
            {6032085312103023378433:1},
            {3:1,461168601842738790401:1},
            {52613349377:2},
            {78383153153:2},
            {52613349377:1,78383153153:1},
            {3:46},
            {5:31},
            {60807114061:1,121614228121:1},
        )
        for expected in fixtures:
            x = prod(p**e for p,e in expected.items())
            self.assertGreater(x,1<<64)
            self.assertLess(x,1<<73)
            self.assertEqual(m._factor(x,m._Budget(30)),expected,x)

    def test_cpu_limits_remain_explicit_unknown(self):
        result=m.analyze_x(6032085312103023378433,time_budget_s=0)
        self.assertEqual(result['status'],'INCOMPLETE')
        self.assertFalse(result['complete'])
        self.assertIsNone(result['factors'])
        self.assertTrue(result['incomplete_reason'].startswith('cpu_time_budget:'))

    def test_old_domain_label_semantics(self):
        self.assertEqual(hashlib.sha256(OLD.read_bytes()).hexdigest(),OLD_SHA)
        spec=importlib.util.spec_from_file_location('old_fleet_exact_reference',OLD)
        old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
        rng=random.Random(2026091173)
        inputs=list(range(3,102,2))+[25025,3**35,5**23,7**20,11**16,10**17-1,(1<<57)-1]
        inputs += [2*rng.randrange(1,10**12)+1 for _ in range(24)]
        for x in inputs:
            options=dict(pair_cap=200000,partner_cap=2048,time_budget_s=60,top_k=3,msb_min_percent=60)
            new_result=m.analyze_x(x,**options)
            old_result=old.analyze_x(x,**options)
            self.assertEqual(semantic(new_result),semantic(old_result),x)


if __name__=='__main__':
    started=time.monotonic()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(TestPrimality)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    receipt=dict(status='PASS' if result.wasSuccessful() else 'FAIL',tests=result.testsRun,
                 kernel_sha256=hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest(),
                 old_kernel_sha256=OLD_SHA,domain_exclusive=str(1<<73),
                 independent_proth_certificates=len(CERTIFICATES),
                 exact_mr12_exclusive_bound=str(m._MR12_EXCLUSIVE_BOUND),
                 primary_source='https://arxiv.org/pdf/1509.00864',
                 elapsed_wall_seconds=time.monotonic()-started)
    (BASE/'audit/primality_controls.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))
    raise SystemExit(0 if result.wasSuccessful() else 1)
