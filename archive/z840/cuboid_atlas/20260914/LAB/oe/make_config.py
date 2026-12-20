#!/usr/bin/env python3
"""Writes the OpenEvolve config for the cuboid campaign (all local: Qwen3.8-27B Q8 on two llama-server instances)."""
import argparse,json
import yaml

SYSTEM="""You are evolving the edge-proposal heuristic of an exact perfect-cuboid search.

The search takes an integer edge x, lists every partner y with x^2+y^2 a perfect square (from the divisors of x^2), and
tests pairs of partners exactly for Euler bricks (y^2+z^2 square), face cuboids (x^2+y^2+z^2 square) and edge cuboids.
A perfect cuboid is a pair that is both a brick and a face cuboid. Objects are rare; which edges get searched decides
everything. Your program chooses the prime structure of the next edge:

    def propose(rng):  # rng is a random.Random instance
        return pattern, rough
    pattern: list of 25 non-negative ints = exponents of the primes [2,3,5,7,...,97]
    rough:   int 0..3 = number of prime factors > 97 (the harness picks them at random so the edge lands at a random
             size in [1e7, 1e10]; every scored edge carries at least one prime > 97)

Score (higher is better) = objects found per core-minute of exact search, measured by really running the search with a
fixed compute budget: sqrt((bricks+1)*(face cuboids+1)) - 1 + 0.25*edge cuboids, each find weighted by its size, and a
find counts only if it passes every proven necessary condition for a perfect cuboid (exactly one odd edge, 16 divides an
even edge, 3 divides two edges, 9, 5, 7, 11, 19 each divide an edge, the odd-edge and even-edge factorization theorems,
not a Saunderson brick). Edges with too many small primes are expensive (huge partner lists); edges with too few have
almost no partners. Balance matters. Scores of about 4 are the current state of the art for this harness; single runs
are noisy (standard deviation about 0.6), so the best programs are confirmed by the mean of 3 runs.

Statistics of 315,176 real object edges (Rathbun's complete table):
{stats}

Rules: use only `rng` and arithmetic (no imports, no I/O, no names starting with an underscore). Keep the program under
60 lines, start it with a one-line comment stating the idea, and reply with the complete program in a single ```python
code block."""


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True);ap.add_argument('--stats',required=True);ap.add_argument('--llm',required=True)
    ap.add_argument('--workers',type=int,default=9);ap.add_argument('--islands',type=int,default=4)
    ap.add_argument('--key',default='local-qwen-evolve');ap.add_argument('--fast-weight',type=float,default=0.6);ap.add_argument('--think-weight',type=float,default=0.2);ap.add_argument('--opus-weight',type=float,default=0.2);ap.add_argument('--checkpoint-interval',type=int,default=10);ap.add_argument('--llm-slots',default='');ap.add_argument('--think-llm',default='');ap.add_argument('--relays',default='',help='relay models as name:weight, e.g. opus:0.2,spark:0.15');ap.add_argument('--api-models',default='',help='paid API models as name:weight:max_tokens');ap.add_argument('--api-base',default='https://api.deepseek.com/v1');ap.add_argument('--api-key-env',default='${DEEPSEEK_API_KEY}')
    a=ap.parse_args()
    urls=a.llm.split(',')
    slots=[float(s) for s in a.llm_slots.split(',')] if a.llm_slots else [1.0]*len(urls)
    fast_w=[a.fast_weight*s/sum(slots) for s in slots]              # fast requests in proportion to each server's slots
    think_urls=a.think_llm.split(',') if a.think_llm else urls        # thinking needs long context per slot
    relays=[{'name':n,'provider':'relay','weight':float(v)} for n,v in (p.split(':') for p in a.relays.split(',') if p)]
    paid=[]
    for spec in (a.api_models.split(',') if a.api_models else []):
        name,weight,mx=(spec.split(':')+[''])[:3]
        paid.append({'name':name,'provider':'gated','api_base':a.api_base,'api_key':a.api_key_env,'weight':float(weight),
                     'max_tokens':int(mx or 4000),'timeout':1800,'retries':2,'retry_delay':10})
    if a.opus_weight>0 and not any(r['name']=='opus' for r in relays):relays.append({'name':'opus','provider':'relay','weight':a.opus_weight})
    cfg={
        'max_iterations':1000000,'checkpoint_interval':a.checkpoint_interval,'log_level':'INFO','random_seed':None,
        'language':'python','diff_based_evolution':False,'max_code_length':8000,
        'llm':{'api_key':a.key,'temperature':0.8,'top_p':0.95,'max_tokens':2000,'timeout':900,'retries':2,'retry_delay':10,
               'models':[{'name':'qwen','api_base':u.rstrip('/')+'/v1','weight':fw} for u,fw in zip(urls,fast_w)]
                        +[{'name':'qwen-think','api_base':u.rstrip('/')+'/v1','weight':a.think_weight/len(think_urls),'max_tokens':10000,'timeout':2400} for u in think_urls if a.think_weight>0]
                        +relays+paid},
        'prompt':{'system_message':SYSTEM.replace('{stats}',open(a.stats).read()),'num_top_programs':3,'num_diverse_programs':2,
                  'use_template_stochasticity':True,'include_artifacts':True,'max_artifact_bytes':4096,
                  'suggest_simplification_after_chars':3000,'concise_implementation_max_lines':12,'comprehensive_implementation_min_lines':60},
        'database':{'population_size':400,'archive_size':60,'num_islands':a.islands,'elite_selection_ratio':0.1,
                    'exploration_ratio':0.25,'exploitation_ratio':0.6,'feature_dimensions':['smooth_bits','pattern_diversity'],
                    'feature_bins':8,'migration_interval':25,'migration_rate':0.1,'random_seed':None,'log_prompts':True,'max_snapshot_artifacts':150},
        'evaluator':{'timeout':2400,'max_retries':1,'cascade_evaluation':True,'cascade_thresholds':[0.3,0.0],
                     'parallel_evaluations':a.workers,'use_llm_feedback':False,'enable_artifacts':True},
    }
    with open(a.out,'w') as f:yaml.safe_dump(cfg,f,sort_keys=False,width=120)
    print('wrote',a.out)


if __name__=='__main__':main()
