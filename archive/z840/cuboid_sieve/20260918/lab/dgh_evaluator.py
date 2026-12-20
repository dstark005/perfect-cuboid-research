#!/usr/bin/env python3
"""OpenEvolve evaluator: how fast can this sieve decide parameters of de Grey-Gibbs-Helm's second family?

The evolved program returns only a list of moduli. This module does every piece of arithmetic that could affect
correctness, so no choice of moduli can discard a parameter that might be a perfect cuboid - a modulus can only ever
reject values for which D is provably not a square. That makes the score safe to optimise hard:

    score = parameters of the HK family fully decided per core-second

measured by running a real sweep for a fixed wall-clock budget, with every surviving parameter given the exact
big-integer square test. Nothing is modelled. A sieve that rejects more does less exact work and decides more
parameters; a sieve that costs more than it saves decides fewer, which is the honest penalty.
"""
import ast,json,math,os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sieve_core_dgh as sieve_core
from openevolve.evaluation_result import EvaluationResult

BUDGET=float(os.environ.get('SIEVE_BUDGET','12'))
BUILD_CAP=float(os.environ.get('SIEVE_BUILD_CAP','25'))
QFROM=int(os.environ.get('SIEVE_QFROM','2001'))
MAXMODS=48
# The hand-written 10-modulus set. It is re-measured inside every evaluation rather than stored as a number: the
# same program scores differently depending on how many evaluators and sweep shards are running, and a fixed constant
# is wrong on a loaded machine and wrong again on different hardware (an earlier laptop-measured constant made a
# 1.59x result read as 0.93x). Scoring the ratio makes every program comparable regardless of load or machine.
SCORING='ratio-to-concurrent-reference-v1'   # the meaning of combined_score; see the guard in run_sieve.py
REFERENCE_MODULI=[64,63,65,11,17,19,23,29,31,37]
REF_BUDGET=float(os.environ.get('SIEVE_REF_BUDGET','6'))
RUN=os.environ.get('SIEVE_RUN','')


def log(rec):
    """append-only record of every evaluation, for the dashboard"""
    if not RUN:return
    try:
        rec={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),**rec}
        with open(os.path.join(RUN,'evaluations.jsonl'),'a') as fh:fh.write(json.dumps(rec)+'\n')
    except Exception:pass

def _check(code):
    tree=ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):raise ValueError('no imports allowed')
        if isinstance(node,ast.Name) and node.id.startswith('_'):raise ValueError('no names starting with underscore')
        if isinstance(node,ast.Attribute) and node.attr.startswith('_'):raise ValueError('no attributes starting with underscore')
    if 'def moduli' not in code:raise ValueError('the program must define moduli()')
    return tree

def evaluate(program_path):
    code=open(program_path).read()
    try:
        _check(code)
        ns={}
        exec(compile(code,'<program>','exec'),ns)
        t0=time.time();mods=ns['moduli']();call=time.time()-t0
    except Exception as e:
        log({'ok':False,'error':str(e)[:200]})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},
                                artifacts={'failure':'program rejected: %s'%str(e)[:300],
                                           'contract':'define moduli() returning a list of ints in [2,4096], at most %d of them; use only arithmetic, no imports'%MAXMODS})
    try:
        mods=[int(m) for m in mods]
    except Exception:
        log({'ok':False,'error':'moduli() did not return integers'})
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},artifacts={'failure':'moduli() must return a list of integers'})
    bad=[m for m in mods if m<2 or m>4096]
    mods=[m for m in mods if 2<=m<=4096][:MAXMODS]
    if not mods:
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},
                                artifacts={'failure':'no usable moduli (each must be an integer in [2,4096])'})
    build_est=sum(m*m for m in set(mods))
    if build_est>3.0e7:
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0,'n_moduli':float(len(mods))},
                                artifacts={'failure':'the sieve tables would cost too much to build (sum of m^2 = %.2e, cap 3e7). Large moduli are expensive: the table for m costs m^2.'%build_est})
    try:
        r=sieve_core.sweep(mods,QFROM,10**9,seconds=BUDGET)
    except Exception as e:
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0},artifacts={'failure':'sweep failed: %s'%str(e)[:300]})
    if r['build_seconds']>BUILD_CAP:
        return EvaluationResult(metrics={'combined_score':0.0,'valid':0.0,'n_moduli':float(len(mods))},
                                artifacts={'failure':'building the tables took %.1fs, over the %.0fs cap'%(r['build_seconds'],BUILD_CAP)})
    rate=r['rate']
    try:
        rr=sieve_core.sweep(REFERENCE_MODULI,QFROM,10**9,seconds=REF_BUDGET)
        ref=rr['rate']
    except Exception:
        ref=0.0
    rel=rate/ref if ref>0 else 0.0
    art=('sweep of the dGH-2 both-odd branch, k from %d, %.0fs budget:\n'
         '  parameters decided   %d  ->  %.3e per core-second\n'
         '  the hand-written sieve, measured right now under the same load: %.3e per core-second\n'
         '  SCORE = the ratio: %.3f  (1.0 means you matched it; above 1.0 means you beat it)\n'
         '  kept by the sieve    %.4f%%  (everything kept pays an exact big-integer square test)\n'
         '  exact tests done     %d\n  k reached            %d\n'
         '  moduli used (%d)     %s\n  table build time     %.2fs (paid once; a real sweep runs for days)\n'
         %(QFROM,BUDGET,r['decided'],rate,ref,rel,100*r['keep_fraction'],r['exact_tests'],r['q_reached'],
           len(r['moduli']),r['moduli'],r['build_seconds']))
    if bad:art+='  ignored out-of-range moduli: %s\n'%bad[:8]
    if r['hits']:art+='  *** D WAS A PERFECT SQUARE AT %s - THIS WOULD BE A PERFECT CUBOID ***\n'%r['hits']
    art+=('what raises the score: reject more of the parameter space for less work. A modulus costs time on every row\n'
          'and its table costs m^2 to build; it pays only if it rejects enough to save more exact tests than it costs.\n'
          'Moduli sharing prime factors overlap and buy less than they appear to.')
    log({'ok':True,'score':rel,'rate':rate,'reference_rate':ref,'keep':r['keep_fraction'],'n_moduli':len(r['moduli']),'moduli':r['moduli'],
         'decided':r['decided'],'exact':r['exact_tests'],'k_reached':r['q_reached'],'build':round(r['build_seconds'],2),
         'hits':[list(h) for h in r['hits']]})
    m={'combined_score':rel,'valid':1.0,'rate':rate,'reference_rate':ref,'keep_fraction':r['keep_fraction'],
       'n_moduli':float(len(r['moduli'])),
       'exact_tests':float(r['exact_tests']),'k_reached':float(r['q_reached']),'build_seconds':r['build_seconds'],
       'speedup_vs_reference':rel}
    return EvaluationResult(metrics=m,artifacts={'sweep':art})
