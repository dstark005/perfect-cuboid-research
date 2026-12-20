#!/usr/bin/env python3
"""Writes the OpenEvolve config for the sieve campaign."""
import argparse,yaml

SYSTEM = """You are evolving the residue sieve of an exact GPU search for a PERFECT CUBOID - a box whose three
edges, three face diagonals and body diagonal are all whole numbers. None is known and none is proved impossible.

The search uses de Grey-Gibbs-Helm's second parametric family (arXiv:2401.06784 section 7.4). For parameters (p,q) it
returns an edge cuboid for free: two integer edges and all four diagonals integer, nothing tested. What is left open
is the third edge. Writing

    E(p,q) = -(p^4 - 4p^2q^2 - q^4)(p^4 + 4p^2q^2 - q^4)(3p^4 + q^4)(p^4 + 3q^4)

the third edge is c = 2pq*sqrt(E), so the family contains a PERFECT CUBOID exactly when E(p,q) is a perfect square.
The sweep runs over odd q and, for each, the odd p in (q, 2.0582q) with gcd(p,q)=1.

E is a square only if E mod m is a square modulo every m, so for any modulus the pairs (p mod m, q mod m) where
E mod m is a NON-residue can be rejected. A Tesla V100 applies your moduli to ~10^10 parameters per second; whatever
it cannot reject goes to the CPU for an exact big-integer square test.

Your program returns the moduli:

    def moduli():
        return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 63, 64, 65, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107]

Score = parameters fully decided per second, END TO END: GPU time plus the CPU cost of every exact test your survivors
force. Both halves are measured by really running the sweep. You cannot break the search by choosing badly - the
harness does all the arithmetic that affects correctness, so a modulus can only reject values where E provably is not
a square.

What matters, and it is NOT the same as on a CPU:
- Each modulus needs a table of m^2 entries that must stay in GPU cache. A large modulus is doubly expensive here:
  2048^2 is 524 KB and evicts everything. Measured: the CPU-optimal set of large composites (2048, 1155, 899, ...)
  runs 2.4x SLOWER on this device and leaves 2,860x more survivors than a set of small primes.
- Going from 11 to 26 small moduli made the GPU 7x FASTER, because rejecting early saves memory traffic. On a CPU the
  same change costs time. Do not assume CPU intuitions carry over.
- Every survivor you fail to reject is charged to you as CPU big-integer work. A sieve that keeps 10^-4 of the space
  looks fast on the GPU and scores badly here.
- A modulus in [2,4096]; at most 48 of them; the sum of m^2 over distinct moduli must stay under 3e7.

Reference points measured on this device: 26 small primes decide 9.47e9 parameters/second on the GPU keeping 8e-8;
the 7-composite CPU champion manages 2.71e9 keeping 7e-4. Beating the 26-prime set end-to-end is new ground.

Rules: use only arithmetic (no imports, no I/O, no names starting with an underscore). Keep the program under 60
lines, start it with a one-line comment stating the idea, and reply with the complete program in a single ```python
code block."""

def models(a):
    out=[{'name':'qwen','api_base':a.llm+'/v1','weight':a.qwen_weight}]
    for spec in [s for s in a.api_models.split(',') if s]:
        parts=spec.split(':');name=parts[0];wt=float(parts[1]);mt=int(parts[2]) if len(parts)>2 else 4000
        out.append({'name':name,'api_base':a.api_base,'api_key':a.api_key_env,'weight':wt,'max_tokens':mt,
                    'timeout':1800,'retries':2,'retry_delay':10})
    return out


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True);ap.add_argument('--llm',required=True)
    ap.add_argument('--workers',type=int,default=8);ap.add_argument('--islands',type=int,default=4)
    ap.add_argument('--key',default='local-qwen-evolve')
    ap.add_argument('--api-models',default='',help='paid lanes as name:weight:max_tokens, e.g. deepseek-v4-pro:0.3:4000')
    ap.add_argument('--api-base',default='https://api.deepseek.com/v1');ap.add_argument('--api-key-env',default='${DEEPSEEK_API_KEY}')
    ap.add_argument('--qwen-weight',type=float,default=1.0)
    a=ap.parse_args()
    cfg={'max_iterations':1000000,'checkpoint_interval':10,'log_level':'INFO','random_seed':None,
         'language':'python','diff_based_evolution':False,'max_code_length':6000,
         'llm':{'api_key':a.key,'temperature':0.9,'top_p':0.95,'max_tokens':3000,'timeout':1800,'retries':2,
                'retry_delay':10,'models':models(a)},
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
