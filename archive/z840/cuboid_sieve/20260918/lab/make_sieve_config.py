#!/usr/bin/env python3
"""Writes the OpenEvolve config for the sieve campaign."""
import argparse,yaml

SYSTEM = """You are evolving the residue sieve of an exact search for a PERFECT CUBOID - a box whose three edges,
three face diagonals and body diagonal are all whole numbers. None is known and none is proved impossible.

The search uses Raines' HK parametric family. For parameters (h,k) it returns an Euler brick for free: all three
faces are perfect squares identically in h and k, nothing is tested. What is left open is the body diagonal, and
the brick at (h,k) is a PERFECT CUBOID exactly when this degree-16 polynomial is a perfect square:

    D(h,k) = (h^2 + 6hk + 25k^2)
           * (5h^2 + 6hk + 5k^2)
           * (h^6 + 18h^5k + 95h^4k^2 + 28h^3k^3 - 305h^2k^4 + 50hk^5 + 625k^6)
           * (5h^6 + 2h^5k - 61h^4k^2 + 28h^3k^3 + 475h^2k^4 + 450hk^5 + 125k^6)

The sweep runs over k = 2000, 2001, ... and for each k over h in (0.441519k, 2.236067k) with gcd(h,k)=1, h != k.
D grows enormous, so testing it directly is slow. Instead: if D is a perfect square then D mod m is a square modulo
every m, so for any modulus m the pairs (h mod m, k mod m) where D mod m is a NON-residue can be rejected outright.
The harness builds that table for each modulus you name, sweeps a whole row of h at fixed k as a bitmask, and gives
the exact big-integer square test only to what survives.

Your program returns the moduli:

    def moduli():
        return [64, 63, 65, 11, 17, 19, 23, 29]     # the current seed

Score = parameters of the family fully decided per core-second, measured by really running the sweep for a fixed
time budget. Nothing is modelled. Rejecting more means fewer exact tests and a higher score; a modulus that costs
more time than it saves lowers the score. You cannot break the search by choosing badly: the harness does all the
arithmetic that affects correctness, so a modulus can only ever reject values where D provably is not a square.

What matters:
- Each modulus is applied to every row, so each one costs time whether or not it rejects anything.
- Its table costs m^2 to build (built once, capped: the sum of m^2 over distinct moduli must stay under 3e7).
- Moduli that share prime factors overlap, and the second one buys much less than it appears to.
- Prime powers of 2 and 3 tend to be strong because squares are sparse modulo them; check what the feedback says.
- A modulus in [2,4096]; at most 48 of them.

Reference points measured on this harness: the 8-modulus seed decides 2.7e6 parameters per core-second and keeps
8.2% of the space; a hand-written 14-modulus set reaches 1.19e7 per core-second and keeps 0.56%. Beating 1.19e7 is
new ground.

Rules: use only arithmetic (no imports, no I/O, no names starting with an underscore). Keep the program under 60
lines, start it with a one-line comment stating the idea, and reply with the complete program in a single ```python
code block."""

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True);ap.add_argument('--llm',required=True)
    ap.add_argument('--workers',type=int,default=8);ap.add_argument('--islands',type=int,default=4)
    ap.add_argument('--key',default='local-qwen-evolve')
    a=ap.parse_args()
    cfg={'max_iterations':1000000,'checkpoint_interval':10,'log_level':'INFO','random_seed':None,
         'language':'python','diff_based_evolution':False,'max_code_length':6000,
         'llm':{'api_key':a.key,'temperature':0.9,'top_p':0.95,'max_tokens':3000,'timeout':900,'retries':2,
                'retry_delay':10,'models':[{'name':'qwen','api_base':a.llm+'/v1','weight':1.0}]},
         'prompt':{'system_message':SYSTEM,'num_top_programs':3,'num_diverse_programs':3,
                   'use_template_stochasticity':True,'include_artifacts':True,'max_artifact_bytes':4096,
                   'suggest_simplification_after_chars':2500,'concise_implementation_max_lines':8,
                   'comprehensive_implementation_min_lines':40},
         'database':{'population_size':300,'archive_size':50,'num_islands':a.islands,'elite_selection_ratio':0.1,
                     'exploration_ratio':0.4,'exploitation_ratio':0.45,
                     'feature_dimensions':['n_moduli','keep_fraction'],'feature_bins':8,
                     'migration_interval':20,'migration_rate':0.1,'random_seed':None,'log_prompts':True,
                     'max_snapshot_artifacts':100},
         'evaluator':{'timeout':300,'max_retries':1,'cascade_evaluation':False,
                      'parallel_evaluations':a.workers,'use_llm_feedback':False,'enable_artifacts':True}}
    yaml.safe_dump(cfg,open(a.out,'w'),sort_keys=False,width=120)
    print('wrote',a.out)
main()
