"""Exact construction controls; no GPU, prime assumptions or fleet changes."""
import hashlib
import json
import math
from pathlib import Path
import time
import unittest

import extreme_blocks as b


class BlockControls(unittest.TestCase):
    def test_repeatable_values_and_digest(self):
        first=b.generate_blocks(40,17,"block-controls")
        second=b.generate_blocks(40,17,"block-controls")
        for key in ("x","blocks","recipe","digest"):
            self.assertEqual(first[key],second[key])

    def test_thousand_distinct_cases_without_factor_bank(self):
        xs=set();block_tuples=set()
        for index in range(1000):
            row=b.generate_blocks(40,index,"block-controls")
            xs.add(int(row["x"]));block_tuples.add(tuple(map(int,row["blocks"])))
            self.assertEqual(math.prod(row["blocks"]),row["x"])
            self.assertTrue(10**39<=row["x"]<10**40)
            self.assertTrue(all(8*10**9<=p<95*10**8 and p%2 for p in row["blocks"]))
        self.assertEqual(len(xs),1000);self.assertEqual(len(block_tuples),1000)

    def test_composite_blocks_selected_divisors_are_exact(self):
        blocks=[9,25,49,121];x=math.prod(blocks)
        rows=b.selected_partners(x,blocks)
        self.assertEqual(len(rows),40)
        self.assertEqual(len({int(y) for y,d,z in rows}),40)
        for y,d,z in rows:
            y,d,z=map(int,(y,d,z))
            self.assertEqual(x*x%d,0)
            self.assertEqual(x*x+y*y,z*z)
            self.assertEqual(y%4,0)
        full_divisors=[1]
        for p in [3,5,7,11]:
            full_divisors=[v*p**e for v in full_divisors for e in range(5)]
        full_partners={(x*x//d-d)//2 for d in full_divisors if d<x}
        self.assertEqual(len(full_partners),312)
        self.assertTrue({int(y) for y,d,z in rows}<full_partners)

    def test_selected_primitive_pair_census(self):
        for blocks in ([3,5,7,11],[9,25,49,121],[15,49,121,169]):
            x=math.prod(blocks);rows=b.selected_partners(x,blocks)
            count=sum(math.gcd(x,int(a[0]),int(c[0]))==1 for i,a in enumerate(rows) for c in rows[i+1:])
            self.assertEqual(count,504)

    def test_shared_factor_rejected(self):
        blocks=[9,15,49,121]
        with self.assertRaises(ValueError):b.verify_blocks(math.prod(blocks),blocks)

    def test_bad_product_even_and_unit_rejected(self):
        for blocks,x in [([3,5,7,11],1157),([2,5,7,11],770),([1,5,7,11],385)]:
            with self.assertRaises(ValueError):b.verify_blocks(x,blocks)

    def test_scope_never_claims_primality_or_exhaustiveness(self):
        meta=b.generate_blocks(40,0,"block-controls")["proof_metadata"]
        for key in ("primality_claim","complete_prime_factorization_known","all_partners_enumerated"):
            self.assertIs(meta[key],False)
        self.assertEqual(meta["selected_partners"],40);self.assertEqual(meta["selected_pairs"],780)

    def test_digest_changes_with_values_or_recipe(self):
        case=b.generate_blocks(40,1,"block-controls")
        self.assertNotEqual(case["digest"],b.case_digest(case["x"]+2,case["blocks"],case["recipe"]))
        recipe=dict(case["recipe"],index=2)
        self.assertNotEqual(case["digest"],b.case_digest(case["x"],case["blocks"],recipe))

    def test_hex_serialization_above_decimal_limit(self):
        case=b.generate_blocks(10000,0,"block-controls")
        saved=b.serializable(case,include_values=True)
        self.assertEqual(int(saved["x_hex"],16),case["x"])
        self.assertEqual([int(p,16) for p in saved["blocks_hex"]],case["blocks"])
        json.dumps(saved)

    def test_deadline_rejects_without_substitute(self):
        with self.assertRaises(TimeoutError):
            b.generate_blocks(40,0,"block-controls",deadline_monotonic=time.monotonic()-1)

    def test_invalid_recipe_rejected(self):
        for height,index,seed in [(15,0,"s"),(41,0,"s"),(40,-1,"s"),(40,1000,"s"),(40,True,"s"),(40,0,"")]:
            with self.subTest(values=(height,index,seed)),self.assertRaises(ValueError):b.generate_blocks(height,index,seed)


if __name__=="__main__":
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(BlockControls)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    base=Path(__file__).resolve().parents[1]
    receipt=dict(status="PASS" if result.wasSuccessful() else "FAIL",tests=result.testsRun,
        generator_sha256=hashlib.sha256((base/"code/extreme_blocks.py").read_bytes()).hexdigest(),
        test_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (base/"audit").mkdir(exist_ok=True)
    (base/"audit/block_generator_controls.json").write_bytes(b.canonical(receipt))
    raise SystemExit(0 if result.wasSuccessful() else 1)
