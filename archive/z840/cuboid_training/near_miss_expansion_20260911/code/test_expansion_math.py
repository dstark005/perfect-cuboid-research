from fractions import Fraction
import importlib.util
from math import prod
from pathlib import Path
import random
import unittest
from unittest.mock import patch

import expansion_math as m


def brute(squares):
    records=[]
    for i in range(len(squares)):
        for j in range(i+1,len(squares)):
            for k in range(len(squares)):
                if k in(i,j):continue
                n,t=squares[i]+squares[j],squares[k];d=abs(n-t);w=max(n.bit_length(),t.bit_length());matched=w-(n^t).bit_length()
                records.append((d,t,matched,w,i,j,k))
    keys=(lambda r:(r[0],Fraction(r[0],r[1]),-Fraction(r[2],r[3]),r[4:]),
          lambda r:(Fraction(r[0],r[1]),r[0],-Fraction(r[2],r[3]),r[4:]),
          lambda r:(-Fraction(r[2],r[3]),Fraction(r[0],r[1]),r[0],r[4:]))
    return [min(records,key=key) if records else None for key in keys]


class ExpansionTests(unittest.TestCase):
    def test_target_walk_all_three_global_minima_against_all_triples(self):
        rng=random.Random(94833)
        arrays=[[1,2,3,4,5,6,8,10],[1,3,7,8,15,16,31,32,63,64],[1,2,4],[1,2,100]]
        arrays += [sorted(rng.sample(range(1,400),rng.randrange(3,12))) for _ in range(200)]
        for raw in arrays:
            sq=list(map(m.integer,raw));best=[None]*3;steps=0
            for k in range(len(sq)):
                records,work=m._target_minima(sq,k);steps+=work
                for r in records:
                    for which in range(3):
                        if m.better(r,best[which],which):best[which]=r
            self.assertEqual(best,brute(raw));self.assertEqual(steps,m._expected_steps(sq,len(sq)))

    def test_large_exact_fraction_and_prefix_boundaries(self):
        q=1<<12000
        for raw in ([1,q-1,q,q+1,2*q-1,2*q+1],[q+1,2*q+7,3*q+19,4*q+31,5*q+42]):
            sq=list(map(m.integer,raw));best=[None]*3
            for k in range(len(sq)):
                for r in m._target_minima(sq,k)[0]:
                    for which in range(3):
                        if m.better(r,best[which],which):best[which]=r
            self.assertEqual(best,brute(raw))

    def test_matson_matches_frozen_three_metric_scorer(self):
        path=Path(__file__).resolve().parents[2]/'near_miss_extreme_20260911/code/extreme_math.py'
        spec=importlib.util.spec_from_file_location('frozen_prime_scorer',path);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
        factors=[(5,2),(7,1),(11,1),(13,1)]
        expected=old.score(25025,factors,factors_proven=True)
        result=m.score_components(25025,factors)
        self.assertTrue(result['complete']);self.assertIsNone(result['pair_tail_counts']);self.assertIsNone(result['primitive_only_minima'])
        for metric in m.METRICS:
            self.assertEqual(result['best_by_metric'][metric]['indices'],expected['best_by_metric'][metric]['indices'])
            record=m.reconstruct_witness(result['recipe'],result['best_by_metric'][metric]['indices'])
            for name in('relative_numerator_hex','relative_denominator_hex','absolute_residual_hex','y_hex','z_hex','c_hex'):
                self.assertEqual(record[name],expected['best_by_metric'][metric][name])
        self.assertEqual(result['input_tail_flags'],expected['input_tail_flags'])

    def test_composite_components_exponents_and_nested_partners(self):
        x=9*25*49*121
        coarse=[(9,1),(25,1),(49,1),(121,1)];fine=[(3,2),(5,2),(7,2),(11,2)]
        a=m.score_components(x,coarse);b=m.score_components(x,fine)
        self.assertEqual(a['selected_partners'],40);self.assertEqual(b['selected_partners'],312)
        ra,sa=m.build_partners(m.integer(x),[(m.integer(p),e) for p,e in coarse]);rb,sb=m.build_partners(m.integer(x),[(m.integer(p),e) for p,e in fine])
        self.assertLess({r[0] for r in ra},{r[0] for r in rb})
        self.assertFalse(a['full_partner_set']);self.assertFalse(b['full_partner_set'])
        self.assertLessEqual(m._fraction_cmp(tuple(m.integer(b['best_by_metric']['relative_fracT'][v]) for v in('relative_numerator_hex','relative_denominator_hex')),tuple(m.integer(a['best_by_metric']['relative_fracT'][v]) for v in('relative_numerator_hex','relative_denominator_hex'))),0)

    def test_checkpoint_capacity_timeout_and_input_identity(self):
        components=[(3,1),(5,1),(7,1),(11,1)];x=prod(p for p,e in components)
        full=m.score_components(x,components);partial=m.score_components(x,components,max_targets_this_call=7)
        self.assertEqual(partial['status'],'PAUSED');self.assertEqual(partial['targets_processed'],7)
        resumed=m.score_components(x,components,checkpoint=partial['checkpoint'])
        for key in('best_by_metric','input_tail_flags','target_walk_steps'):self.assertEqual(full[key],resumed[key])
        bad=dict(partial['checkpoint']);bad['targets_processed']=8
        with self.assertRaises(ValueError):m.score_components(x,components,checkpoint=bad)
        self.assertEqual(m.score_components(x,components,partner_cap=39)['status'],'HOLD')
        self.assertEqual(m.score_components(x,components,max_work_bytes=1)['status'],'HOLD')
        self.assertEqual(m.score_components(x,components,max_seconds=1e-12)['status'],'PAUSED')
        for wrong in ([(3,1),(15,1)],[(2,1)],[(3,0)]):
            with self.assertRaises(ValueError):m.score_components(45,wrong)

    def test_zero_callback_immediate_before_format(self):
        rows=[(m.integer(v),m.integer(1),m.integer(1)) for v in(12,16,20)];squares=[m.integer(v) for v in(9,16,25)];events=[]
        with patch.object(m,'encode',side_effect=RuntimeError('format')):
            with self.assertRaisesRegex(RuntimeError,'format'):
                m._target_minima(squares,2,lambda rec:m._candidate(m.integer(1),rows,rec,lambda v:events.append(v['phase'])))
        self.assertEqual(events,['EXACT_ZERO_PENDING','EXACT_ZERO_VERIFICATION_FAILED'])

    def test_checkpoint_rechecks_winner_and_preserves_discovered_zero(self):
        def rehash(cp):
            cp=dict(cp);cp.pop('sha256',None);cp['sha256']=m._hash(cp);return cp
        components=[(3,1),(5,1),(7,1),(11,1)];x=1155
        partial=m.score_components(x,components,max_targets_this_call=7)
        cp=dict(partial['checkpoint']);cp['best_indices']=[list(v) for v in cp['best_indices']];cp['best_indices'][1]=[3,4,0]
        with self.assertRaises(ValueError):m.score_components(x,components,checkpoint=rehash(cp))
        cp=m.score_components(27,[(3,3)],max_targets_this_call=1)['checkpoint'];cp['target_walk_steps']=True
        with self.assertRaises(ValueError):m.score_components(27,[(3,3)],checkpoint=rehash(cp))
        # Synthetic notification control: a zero selected-sum fixture is not a
        # cuboid for x=27. A restored zero must still be persisted and halted.
        rows=[(m.integer(v),m.integer(1),m.integer(1)) for v in(12,16,20)];sq=[m.integer(v) for v in(9,16,25)];events=[]
        with patch.object(m,'build_partners',return_value=(rows,sq)):
            cp=m.score_components(27,[(3,3)],max_targets_this_call=0)['checkpoint']
            cp.update(targets_processed=3,target_walk_steps=3,best_indices=[[0,1,2]]*3)
            result=m.score_components(27,[(3,3)],checkpoint=rehash(cp),candidate_callback=lambda v:events.append(v['phase']))
        self.assertEqual(result['status'],'CANDIDATE_FOUND');self.assertFalse(result['complete'])
        self.assertFalse(result['candidate']['verified']);self.assertEqual(events,['EXACT_ZERO_PENDING','EXACT_ZERO_VERIFICATION_FAILED'])


if __name__=='__main__':unittest.main(verbosity=2)
