"""Independent integer oracle and checkpoint/candidate controls for GMP scorer."""
from bisect import bisect_left
from fractions import Fraction
import importlib.util
import json
from math import gcd, isqrt, prod
from pathlib import Path
import random
import unittest
from unittest.mock import patch

import extreme_math as m


def python_rows(x, factors):
    ds = [1]
    for p, e in factors:
        ds = [d*p**a for d in ds for a in range(2*e+1)]
    rows = sorted(((x*x//d-d)//2, d, (x*x//d+d)//2) for d in ds if d < x)
    return rows, [(y//4)**2 for y, _, _ in rows]


def oracle(x, factors, thresholds):
    rows, sq = python_rows(x, factors)
    records, primitive = [], []
    tails = {str(b): 0 for b in thresholds}
    ptails = tails.copy()
    ctails = tails.copy()
    pctails = tails.copy()
    full_abs, full_rel = [], []
    for i in range(len(sq)):
        for j in range(i+1, len(sq)):
            norm = sq[i]+sq[j]
            eligible = [k for k in range(len(sq)) if k not in (i, j)]
            below = [k for k in eligible if sq[k] < norm]
            above = [k for k in eligible if sq[k] >= norm]
            nearest = ([below[-1]] if below else [])+([above[0]] if above else [])
            prim = gcd(x, gcd(rows[i][0], rows[j][0])) == 1
            local = []
            for k in eligible:
                d, t = abs(norm-sq[k]), sq[k]
                w = max(norm.bit_length(), t.bit_length())
                matched = w-(norm ^ t).bit_length()
                r = dict(indices=[i,j,k], absolute=d, relative=Fraction(d,t), prefix=Fraction(matched,w))
                full_abs.append((d, Fraction(d,t), -Fraction(matched,w), [i,j,k]))
                full_rel.append((Fraction(d,t), d, -Fraction(matched,w), [i,j,k]))
                if k in nearest:
                    records.append(r); local.append(r)
                    if prim: primitive.append(r)
                    for b in thresholds:
                        if d*2**b <= t:
                            ctails[str(b)] += 1
                            if prim: pctails[str(b)] += 1
            for b in thresholds:
                if any(v['relative'] <= Fraction(1,2**b) for v in local):
                    tails[str(b)] += 1
                    if prim: ptails[str(b)] += 1
    keys = [lambda r:(r['absolute'],r['relative'],-r['prefix'],r['indices']),
            lambda r:(r['relative'],r['absolute'],-r['prefix'],r['indices']),
            lambda r:(-r['prefix'],r['relative'],r['absolute'],r['indices'])]
    return dict(rows=rows, sq=sq, records=records, tails=tails, ptails=ptails,
                ctails=ctails, pctails=pctails,
                best=[min(records,key=key)['indices'] if records else None for key in keys],
                primitive_best=min(primitive,key=keys[1])['indices'] if primitive else None,
                primitive_count=len(primitive), top=[r['indices'] for r in sorted(records,key=keys[2])[:3]],
                full_abs=min(full_abs)[-1] if full_abs else None,
                full_rel=min(full_rel)[-1] if full_rel else None)


class ExtremeMathTests(unittest.TestCase):
    def test_full_independent_oracle_and_tail_pair_semantics(self):
        for factors in ([(3,1)],[(3,2)],[(3,1),(5,1)],[(3,2),(5,1)],[(5,1),(7,1),(11,1)],[(3,1),(5,1),(7,1),(11,1)]):
            x = prod(p**e for p,e in factors)
            expected = oracle(x,factors,(0,1,2,3,5,10,30))
            got = m.score(x,factors,factors_proven=True,thresholds=(0,1,2,3,5,10,30))
            self.assertTrue(got['complete'])
            self.assertEqual(got['target_comparisons'],len(expected['records']))
            for key, wanted in [('pair_tail_counts','tails'),('comparison_tail_counts','ctails'),('pair_tail_counts_primitive','ptails'),('comparison_tail_counts_primitive','pctails')]:
                self.assertEqual(got[key],expected[wanted])
            self.assertEqual(got['primitive_target_comparisons'],expected['primitive_count'])
            for metric, indices in zip(m.METRICS, expected['best']):
                rec=got['best_by_metric'][metric]
                self.assertEqual(None if rec is None else rec['indices'],indices)
            prim=got['best_relative_primitive']
            self.assertEqual(None if prim is None else prim['indices'],expected['primitive_best'])
            self.assertEqual([r['indices'] for r in got['top_prefix']],expected['top'])
            self.assertEqual(expected['best'][0],expected['full_abs'])
            self.assertEqual(expected['best'][1],expected['full_rel'])

    def test_matson_small_matches_frozen_oracle(self):
        path=Path(__file__).resolve().parents[2]/'near_miss_ladder_20260911/code/matson_math_fleet.py'
        spec=importlib.util.spec_from_file_location('frozen_matson_oracle',path)
        old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
        expected=old.analyze_x(25025,pair_cap=1000000,partner_cap=10000,time_budget_s=60,top_k=3,msb_min_percent=60)
        got=m.score(25025,[(5,2),(7,1),(11,1),(13,1)],factors_proven=True)
        self.assertTrue(expected['complete']);self.assertEqual(got['pairs_processed'],2211)
        self.assertEqual(got['target_comparisons'],4356)
        for metric in m.METRICS:
            a,b=got['best_by_metric'][metric],expected['best_by_metric'][metric]
            self.assertEqual([int(a[k+'_hex'],16) for k in ('y','z','c')],[int(b[k]) for k in ('y','z','c')])
        self.assertEqual(int(got['best_by_metric']['relative_fracT']['absolute_residual_hex'],16),144)

    def test_matson_large_printed_comparison(self):
        x,y,z,c=117348114345,95932047590764,3644786675612448,3646048939396864
        rows=[]
        for v in (y,z,c):
            diagonal=isqrt(x*x+v*v)
            self.assertEqual(diagonal*diagonal,x*x+v*v)
            rows.append((m.integer(v),m.integer(diagonal-v),m.integer(diagonal)))
        sq=[(r[0]//4)**2 for r in rows]
        rec=m.format_record(m.integer(x),rows,m.comparison(sq,0,1,2))
        self.assertEqual(int(rec['absolute_residual_hex'],16),617621904)
        self.assertEqual((rec['matched_leading_bits'],rec['leading_bit_width']),(74,100))
        self.assertEqual(int(rec['relative_numerator_hex'],16)*c*c,617621904*int(rec['relative_denominator_hex'],16))
        self.assertFalse(m.verify_candidate(x,y,z)['verified'])

    def test_pause_resume_and_progress_detached(self):
        kwargs=dict(factors_proven=True,thresholds=(0,2,5,10,30),checkpoint_pairs=29)
        args=(25025,[(5,2),(7,1),(11,1),(13,1)])
        full=m.score(*args,**kwargs)
        events=[]
        def cb(e):
            events.append(e)
            return e['pairs_processed']<87
        part=m.score(*args,progress=cb,**kwargs)
        self.assertEqual(part['status'],'PAUSED');self.assertEqual(part['pairs_processed'],87)
        part=m.score(*args,checkpoint=part['checkpoint'],max_pairs_this_call=57,**kwargs)
        self.assertEqual(part['pairs_processed'],144)
        last=m.score(*args,checkpoint=json.loads(json.dumps(part['checkpoint'])),**kwargs)
        for key in ('pairs_processed','target_comparisons','pair_tail_counts','comparison_tail_counts','pair_tail_counts_primitive','comparison_tail_counts_primitive','best_by_metric','best_relative_primitive','top_prefix','checkpoint'):
            self.assertEqual(last[key],full[key])
        altered=dict(part['checkpoint']);altered['next_pair_index']+=1
        with self.assertRaises(ValueError):m.score(*args,checkpoint=altered,**kwargs)
        with self.assertRaises(ValueError):m.score(3,[(3,1)],checkpoint=part['checkpoint'],**kwargs)

    def test_target_census_every_prefix_and_random_integers(self):
        rng=random.Random(888)
        for n in range(1,14):
            sq=sorted(rng.sample(range(1,2000),n))
            seen=0;done=0
            self.assertEqual(m.target_census(sq,0),0)
            for i in range(n):
                for j in range(i+1,n):
                    seen+=len(m.nearest_indices(sq,sq[i]+sq[j],i,j));done+=1
                    self.assertEqual(m.target_census(sq,done),seen)

    def test_exact_fraction_and_prefix_ties(self):
        huge=m.integer(1)<<100000
        a=(huge+1,huge*3+1,4,10,0,1,2)
        b=(huge,huge*3,2,5,0,1,3)
        self.assertFalse(m.better(a,b,1))
        self.assertTrue(m.better(b,a,1))
        c=(huge*2,huge*6,4,10,0,1,4)
        self.assertTrue(m.better(b,c,1))  # Same ratio, smaller absolute delta.

    def test_fraction_bit_bound_filter_against_full_products(self):
        rng=random.Random(334455)
        for _ in range(1200):
            a,b,c,d=[m.integer(rng.getrandbits(rng.choice((1,2,31,32,33,64,1000,10001)))+1) for _ in range(4)]
            expected=(a*d>c*b)-(a*d<c*b)
            self.assertEqual(m._fraction_cmp((a,b),(c,d)),expected)
        for _ in range(600):
            bits=rng.choice((100,1000,10000));sign=rng.choice((-1,1))
            ad=m.integer(rng.getrandbits(bits))+(m.integer(1)<<bits)
            bd=m.integer(rng.getrandbits(bits))+(m.integer(1)<<bits)
            an=ad+sign*m.integer(rng.getrandbits(rng.randrange(1,bits-3)))
            bn=bd+sign*m.integer(rng.getrandbits(rng.randrange(1,bits-3)))
            expected=(an*bd>bn*ad)-(an*bd<bn*ad)
            self.assertEqual(m._fraction_cmp((an,ad),(bn,bd)),expected)

    def test_independent_primitive_pair_census(self):
        for factors in ([(3,1)],[(3,2)],[(3,3),(5,2)],[(3,1),(5,1),(7,1),(11,1)]):
            x=prod(p**e for p,e in factors);rows,sq=python_rows(x,factors)
            expected=sum(gcd(x,gcd(rows[i][0],rows[j][0]))==1 for i in range(len(rows)) for j in range(i+1,len(rows)))
            got=m.score(x,factors,factors_proven=True)
            self.assertEqual(got['primitive_pairs_processed'],expected)
            self.assertEqual(got['primitive_pairs_total'],expected)
        self.assertEqual(expected,504)

    def test_factor_attestation_product_and_capacity(self):
        for x,factors,kw in [(15,[(3,1),(5,1)],{}),(15,[(3,1)],{'factors_proven':True}),(9,[(3,1),(3,1)],{'factors_proven':True}),(6,[(3,1)],{'factors_proven':True}),(9,[(3,True)],{'factors_proven':True})]:
            with self.assertRaises(ValueError):m.score(x,factors,**kw)
        held=m.score(3*5*7*11,[(3,1),(5,1),(7,1),(11,1)],factors_proven=True,pair_cap=779)
        self.assertEqual(held['status'],'HOLD');self.assertFalse(held['complete']);self.assertEqual(held['pairs_processed'],0)

    def test_hex_serialization_beyond_decimal_digit_limit(self):
        value=m.integer(10)**10000+7
        self.assertEqual(m.integer(m.encode(value)),value)
        self.assertEqual(m.integer(m.encode(-value)),-value)
        self.assertEqual(m.integer('1'+'0'*10000),value-7)

    def test_geometry_fingerprints_remove_scaled_duplicates(self):
        x=m.integer(25025);_,factors,_=m.validate_factors(x,[(5,2),(7,1),(11,1),(13,1)],factors_proven=True)
        rows,sq=m.build_partners(x,factors)
        rec=m.comparison(sq,0,1,2)
        first=m.format_record(x,rows,rec)
        rows2=[tuple(3*v for v in r) for r in rows]
        second=m.format_record(3*x,rows2,m.comparison([9*v for v in sq],0,1,2))
        for key in ('geometry_fingerprint','physical_fingerprint','divisor_family_fingerprint','primitive_comparison_residual_hex'):
            self.assertEqual(first[key],second[key])

    def test_zero_callback_runs_before_formatting_and_failed_verification_retained(self):
        # Synthetic square triple has zero residual, but x=1 does not make its
        # other face/body diagonals squares. This is a notification control only.
        rows=[(m.integer(v),m.integer(1),m.integer(1)) for v in (12,16,20)]
        sq=[m.integer(v) for v in (9,16,25)]
        events=[]
        def cb(event):
            self.assertIsInstance(event['x'],m.gmpy2.mpz)
            events.append(event['phase'])
        with patch.object(m,'encode',side_effect=RuntimeError('format attempted')):
            with self.assertRaisesRegex(RuntimeError,'format attempted'):
                m._candidate(m.integer(1),rows,m.comparison(sq,0,1,2),cb)
        self.assertEqual(events,['EXACT_ZERO_PENDING','EXACT_ZERO_VERIFICATION_FAILED'])
        events=[]
        def fail(event):events.append(event['phase']);raise OSError('durable write failed')
        with self.assertRaises(OSError):m._candidate(m.integer(1),rows,m.comparison(sq,0,1,2),fail)
        self.assertEqual(events,['EXACT_ZERO_PENDING'])


if __name__=='__main__':unittest.main(verbosity=2)
