"""Selected-subset scope, exact oracle, and reconstruction controls."""
import copy
from math import gcd, prod
import unittest
from unittest.mock import patch

import extreme_math as prime_core
import extreme_block_math as m
from test_extreme_math import oracle


class BlockMathTests(unittest.TestCase):
    def test_composite_blocks_match_independent_selected_oracle(self):
        for blocks in ([9,25,49,121],[15,77,221,437],[27,125,343,1331]):
            x=prod(blocks);thresholds=(0,1,2,3,5,10,30)
            expected=oracle(x,[(b,1) for b in blocks],thresholds)
            result=m.score_blocks(x,blocks,thresholds=thresholds)
            self.assertTrue(result['complete_selected_pairs']);self.assertFalse(result['full_partner_set'])
            self.assertEqual(result['complete_scope'],'SELECTED_PARTNER_SET')
            self.assertFalse(result['primality_claim']);self.assertFalse(result['factorization_known'])
            self.assertEqual(result['selected_partners'],40);self.assertEqual(result['pairs_processed'],780)
            for key,source in [('pair_tail_counts','tails'),('comparison_tail_counts','ctails'),('pair_tail_counts_primitive','ptails'),('comparison_tail_counts_primitive','pctails')]:
                self.assertEqual(result[key],expected[source])
            for metric,indices in zip(m.METRICS,expected['best']):self.assertEqual(result['best_by_metric'][metric]['indices'],indices)
            self.assertEqual(result['best_relative_primitive']['indices'],expected['primitive_best'])
            self.assertEqual([v['indices'] for v in result['top_prefix']],expected['top'])
            self.assertEqual(result['primitive_pairs_processed'],sum(gcd(x,gcd(expected['rows'][i][0],expected['rows'][j][0]))==1 for i in range(40) for j in range(i+1,40)))
            self.assertEqual(result['primitive_pairs_processed'],504)

    def test_selected_membership_is_strict_subset_for_composites(self):
        blocks=[9,25,49,121];x=m.integer(prod(blocks))
        rows,sq=m.build_partners(x,[(m.integer(b),1) for b in blocks])
        full_rows,_=prime_core.build_partners(x,[(m.integer(p),2) for p in (3,5,7,11)])
        self.assertEqual(len(rows),40);self.assertEqual(len(full_rows),312)
        self.assertLess({int(r[0]) for r in rows},{int(r[0]) for r in full_rows})
        for y,d,h in rows:self.assertEqual(x*x+y*y,h*h);self.assertEqual(x*x%d,0)

    def test_compact_recipe_reconstructs_every_winner(self):
        blocks=[9,25,49,121];x=prod(blocks)
        result=m.score_blocks(x,blocks);raw=m._score_selected(x,blocks)
        for metric,record in result['best_by_metric'].items():
            restored=m.reconstruct_witness(result['recipe'],record['indices']);expected=raw['best_by_metric'][metric]
            for key in ('x','y','z','c','absolute_residual','relative_numerator','relative_denominator'):
                self.assertEqual(restored[key],m.integer(expected[key+'_hex']))
            self.assertFalse(restored['full_partner_set'])
        altered=copy.deepcopy(result['recipe']);altered['blocks_hex'][0]='0x3'
        with self.assertRaises(ValueError):m.reconstruct_witness(altered,[0,1,2])

    def test_structural_rejection_and_no_prime_flag(self):
        for blocks in ([9,15,49,121],[9,25,49,49],[8,25,49,121],[9,25,49]):
            with self.assertRaises(ValueError):m.score_blocks(prod(blocks),blocks)
        with self.assertRaises(ValueError):m.score_blocks(3,[9,25,49,121])
        with self.assertRaises(TypeError):m.score_blocks(3*5*7*11,[3,5,7,11],factors_proven=True)

    def test_selected_checkpoint_and_prime_checkpoint_scope(self):
        blocks=[3,5,7,11];x=prod(blocks)
        partial=m.score_blocks(x,blocks,max_pairs_this_call=121)
        self.assertFalse(partial['complete_selected_pairs']);self.assertEqual(partial['status'],'PAUSED')
        resumed=m.score_blocks(x,blocks,checkpoint=partial['checkpoint'])
        complete=m.score_blocks(x,blocks)
        for key in ('pair_tail_counts','best_by_metric','best_relative_primitive','primitive_pairs_processed','target_comparisons'):
            self.assertEqual(resumed[key],complete[key])
        prime_partial=prime_core.score(x,[(p,1) for p in blocks],factors_proven=True,max_pairs_this_call=121)
        with self.assertRaises(ValueError):m.score_blocks(x,blocks,checkpoint=prime_partial['checkpoint'])

    def test_zero_callback_not_dependent_on_prime_claim(self):
        rows=[(m.integer(v),m.integer(1),m.integer(1)) for v in (12,16,20)]
        sq=[m.integer(v) for v in (9,16,25)];events=[]
        with patch.object(m,'encode',side_effect=RuntimeError('format')):
            with self.assertRaisesRegex(RuntimeError,'format'):
                m._candidate(m.integer(1),rows,m.comparison(sq,0,1,2),lambda event:events.append(event['phase']))
        self.assertEqual(events,['EXACT_ZERO_PENDING','EXACT_ZERO_VERIFICATION_FAILED'])


if __name__=='__main__':unittest.main(verbosity=2)
