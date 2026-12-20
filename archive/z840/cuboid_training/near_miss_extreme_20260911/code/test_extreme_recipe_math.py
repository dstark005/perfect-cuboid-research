import copy
import json
from pathlib import Path
import unittest

import extreme_math as core
import extreme_recipe_math as recipe


class RecipeTests(unittest.TestCase):
    def test_matson_exact_reconstruction_and_counts(self):
        factors=[(5,2),(7,1),(11,1),(13,1)]
        original=core.score(25025,factors,factors_proven=True)
        compact=recipe.score_recipe(25025,factors,factors_proven=True)
        for key in ('pairs_processed','target_comparisons','pair_tail_counts','comparison_tail_counts','pair_tail_counts_primitive','primitive_pairs_processed','input_tail_flags','input_tail_flags_primitive'):
            self.assertEqual(compact[key],original[key])
        self.assertTrue(compact['full_partner_set'])
        for metric, record in compact['best_by_metric'].items():
            observed=recipe.reconstruct_witness(compact['recipe'],record['indices'])
            old=original['best_by_metric'][metric]
            for key in ('x','y','z','c','absolute_residual','relative_numerator','relative_denominator'):
                self.assertEqual(observed[key],core.integer(old[key+'_hex']))
            self.assertEqual(record['geometry_fingerprint'],old['geometry_fingerprint'])
        self.assertEqual(compact['best_by_metric']['relative_fracT']['relative_numerator_hex'],original['best_by_metric']['relative_fracT']['relative_numerator_hex'])
        self.assertNotIn('absolute_residual_hex',compact['best_by_metric']['absolute_residual'])
        self.assertLess(len(json.dumps(compact)),len(json.dumps(original)))

    def test_symbolic_prime_terms_and_mismatch_rejected(self):
        factors=[(7,1),(31,1),(127,1),(8191,1)]
        x=7*31*127*8191
        terms=[{'kind':'k_times_power_of_two_minus_one','k_hex':'0x1','power':n,'exponent':1} for n in (3,5,7,13)]
        r=recipe.make_recipe(x,factors,terms)
        self.assertEqual(recipe.decode_recipe(r)[0],x)
        bad=copy.deepcopy(terms);bad[0]['power']=4
        with self.assertRaises(ValueError):recipe.make_recipe(x,factors,bad)
        r['x_hex_sha256']='0'*64
        with self.assertRaises(ValueError):recipe.decode_recipe(r)

    def test_no_prime_attestation_is_invented(self):
        with self.assertRaises(ValueError):recipe.score_recipe(15,[(3,1),(5,1)])

    def test_checkpoint_remains_original_and_resumable(self):
        factors=[(5,2),(7,1),(11,1),(13,1)]
        partial=recipe.score_recipe(25025,factors,factors_proven=True,max_pairs_this_call=15)
        self.assertEqual(partial['status'],'PAUSED')
        done=recipe.score_recipe(25025,factors,factors_proven=True,checkpoint=partial['checkpoint'])
        self.assertTrue(done['complete']);self.assertEqual(done['pairs_processed'],2211)


if __name__=='__main__':unittest.main(verbosity=2)
