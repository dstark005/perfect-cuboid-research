"""Independent exact refinement/nesting controls; no scoring or service writes."""
import copy
import hashlib
import json
import math
from pathlib import Path
import time
import unittest
from unittest.mock import patch

import refine_components as r


def partner_set(x,components):
    divisors=[1]
    for base,exponent in components:
        assert exponent==1
        divisors=[d*int(base)**e for d in divisors for e in range(3)]
    assert len(set(divisors))==3**len(components)
    out=set()
    for d in divisors:
        if d<x:
            assert x*x%d==0
            y=(x*x//d-d)//2;z=(x*x//d+d)//2
            assert y>0 and y%4==0 and x*x+y*y==z*z
            out.add(y)
    return out


class RefinementControls(unittest.TestCase):
    def test_sieve_matches_independent_trial_division(self):
        got=r.prime_table(1000)["primes"]
        expected=tuple(p for p in range(3,1001,2) if all(p%d for d in range(2,math.isqrt(p)+1)))
        self.assertEqual(got,expected)
        self.assertEqual(math.prod(got),r.prime_table(1000)["primorial"])

    def test_product_tree_support_includes_distinct_primes_once(self):
        table=r.prime_table(10000);value=3**7*5**3*101*9973*10007
        support,gcd=r.small_prime_support(value,table)
        self.assertEqual(support,[3,5,101,9973])
        self.assertEqual(gcd,3*5*101*9973)

    def test_nested_exact_partner_sets_through_r8(self):
        blocks=[3**4*5**2*7*11*13,17*19,23*29,31*37]
        got=r.refine(blocks,max_components=8)
        self.assertEqual(got["achieved_components"],8)
        previous=set();x=math.prod(blocks)
        expected=[(40,780),(121,7260),(364,66066),(1093,596778),(3280,5377560)]
        for stage,(n,pairs) in zip(got["stages"],expected):
            components=stage["components"]
            self.assertEqual(math.prod(v**e for v,e in components),x)
            self.assertTrue(all(math.gcd(int(a[0]),int(b[0]))==1 for i,a in enumerate(components) for b in components[i+1:]))
            current=partner_set(x,components)
            self.assertEqual(len(current),n);self.assertEqual(stage["pairs"],pairs)
            self.assertTrue(previous<current or not previous)
            previous=current
        self.assertEqual(int(got["stages"][1]["components"][0][0]),3**4)
        self.assertEqual(got["stages"][1]["components"][0][1],1)

    def test_whole_prime_powers_cannot_split_into_non_coprime_bases(self):
        got=r.refine([3**8,5**4,7**2,11**3],max_components=8)
        self.assertEqual(got["achieved_components"],4)
        self.assertEqual(got["status"],"NO_FURTHER_PROPER_SMALL_PRIME_SPLIT")
        self.assertEqual(len(got["statistics"]["prime_power_remainders_not_split"]),4)

    def test_absent_small_factors_is_not_failure_or_full_factorization(self):
        got=r.refine([101*103,107*109,113*127,131*137],prime_bound=7)
        self.assertEqual(got["achieved_components"],4)
        self.assertEqual(got["status"],"NO_FURTHER_PROPER_SMALL_PRIME_SPLIT")
        self.assertIs(got["proof_metadata"]["full_factorization_claim"],False)

    def test_split_certificates_replay_exactly(self):
        blocks=[3**4*5**2*7*11*13,17*19,23*29,31*37];got=r.refine(blocks,max_components=8)
        current=blocks[:]
        for cert,stage in zip(got["split_certificates"],got["stages"][1:]):
            i,p,v=cert["component_index_before"],cert["prime"],cert["valuation"]
            parent=current[i];power=p**v;cofactor=parent//power
            self.assertEqual(parent,power*cofactor);self.assertEqual(math.gcd(power,cofactor),1)
            self.assertEqual(r.integer_digest(parent),cert["parent_sha256"])
            self.assertEqual(r.integer_digest(power),cert["prime_power_sha256"])
            self.assertEqual(r.integer_digest(cofactor),cert["cofactor_sha256"])
            current[i:i+1]=[power,cofactor]
            self.assertEqual(current,[int(v) for v,e in stage["components"]])

    def test_order_is_original_block_then_ascending_prime(self):
        got=r.refine([101*103,3*5*7,11*13,17*19],max_components=7)
        self.assertEqual([(c["original_block_index"],c["prime"]) for c in got["split_certificates"]],[(0,101),(1,3),(1,5)])

    def test_fixed_baseline_digest_and_no_redraw(self):
        first=r.generate_refined(1000,0,max_components=8);second=r.generate_refined(1000,0,max_components=8)
        self.assertEqual(first["baseline"],{**second["baseline"],"generation_wall_seconds":first["baseline"]["generation_wall_seconds"]})
        self.assertEqual(first["achieved_components"],6)
        self.assertEqual([c["prime"] for c in first["split_certificates"]],[5,191])
        self.assertEqual([s["component_digest"] for s in first["stages"]],[s["component_digest"] for s in second["stages"]])

    def test_corrupt_generator_pin_rejected(self):
        with patch.object(r,"BASELINE_SHA256","0"*64):
            with self.assertRaises(ValueError):r.pinned_generator()

    def test_bad_inputs_and_deadline_rejected(self):
        for blocks in ([3,5,7],[3,6,7,11],[3,9,11,13],[1,5,7,11]):
            with self.subTest(blocks=blocks),self.assertRaises(ValueError):r.refine(blocks)
        for value in [3,9,True]:
            with self.assertRaises(ValueError):r.refine([3,5,7,11],max_components=value)
        with self.assertRaises(TimeoutError):r.refine([3,5,7,11],deadline_monotonic=time.monotonic()-1)

    def test_large_prime_power_is_atomic(self):
        blocks=[3**10000*5,7,11,13]
        got=r.refine(blocks,max_components=5)
        self.assertEqual(got["split_certificates"][0]["valuation"],10000)
        self.assertEqual(got["stages"][1]["components"][0][1],1)
        json.dumps(r.serializable(got,include_components=True))


if __name__=="__main__":
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(RefinementControls))
    base=Path(__file__).resolve().parents[1];(base/"audit").mkdir(exist_ok=True)
    receipt=dict(status="PASS" if result.wasSuccessful() else "FAIL",tests=result.testsRun,
        source_sha256=hashlib.sha256((base/"code/refine_components.py").read_bytes()).hexdigest(),
        baseline_generator_sha256=r.BASELINE_SHA256,test_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (base/"audit/refinement_controls.json").write_bytes(r.canonical(receipt))
    raise SystemExit(0 if result.wasSuccessful() else 1)
