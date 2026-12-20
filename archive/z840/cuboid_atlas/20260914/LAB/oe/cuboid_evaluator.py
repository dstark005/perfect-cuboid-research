#!/usr/bin/env python3
"""OpenEvolve evaluator for the perfect-cuboid edge-proposal heuristic.

The candidate program defines   propose(rng) -> (pattern, rough)   (25 small-prime exponents, number of primes > 97).
Scores are judge v5 exactly as in the old evolution loop, so numbers are directly comparable (old loop best: 4.19).

Cascade:
  stage 1  sandbox check, proposal features (MAP-Elites coordinates), and a 60-core-second quick exact run.
           Programs below cascade_thresholds[0] (0.3: essentially no rule-compatible finds) stop here.
  stage 2  the standard judge run: 480 core-seconds, seed 12345 (common random numbers across programs).
  stage 3  confirmation: if the stage-2 score is within 80% of the best confirmed score, two more runs with fresh
           seeds; combined_score becomes the mean of 3 (the old loop's champion rule). Otherwise nothing changes.
"""
import math,random,sys,time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cuboid_oe_core as core                                  # noqa: E402
from openevolve.evaluation_result import EvaluationResult      # noqa: E402

_STAGE={}


def _code(path):return open(path).read()


def evaluate_stage1(program_path):
    code=_code(program_path);sha=core.code_sha(code);t0=time.time()
    try:
        core.check_program(code)
        feats=core.proposal_features(code)
    except Exception as e:
        core.log_event({'sha':sha,'stage':1,'ok':False,'error':str(e)[:300]})
        return EvaluationResult(metrics={'combined_score':0.0,'stage1_passed':0.0,'smooth_bits':0.0,'pattern_diversity':0.0},
                                artifacts={'failure':f'program rejected before search: {e}',
                                           'contract':'define propose(rng) returning (pattern: list of 25 ints >= 0, rough: int 0..3); use only rng and arithmetic; no imports'})
    if feats['valid_fraction']==0:
        core.log_event({'sha':sha,'stage':1,'ok':False,'error':'no proposals realizable in band',**feats})
        return EvaluationResult(metrics={'combined_score':0.0,'stage1_passed':0.0,**feats},
                                artifacts={'failure':'none of the proposals can be realized as an edge in [1e7, 1e10] carrying a prime > 97: '
                                                     'the smooth part is too large (keep the product of the small primes well below 1e8)'})
    fit,info,slot,sec=core.run_judge(code,seed=777,core_seconds=core.QUICK_SECONDS)
    fit=fit or 0.0
    core.log_event({'sha':sha,'stage':1,'ok':True,'score':fit,'slot':slot,'seconds':round(sec,1),**feats})
    _STAGE[sha]={'feats':feats}
    return EvaluationResult(metrics={'combined_score':fit,'quick_score':fit,'stage1_passed':1.0,**feats},
                            artifacts={'quick_search':core.summarize(info,feats,[fit])})


def evaluate_stage2(program_path):
    code=_code(program_path);sha=core.code_sha(code)
    fit,info,slot,sec=core.run_judge(code,seed=12345)
    if fit is None:
        core.log_event({'sha':sha,'stage':2,'ok':False,'error':str(info)[:300]})
        return EvaluationResult(metrics={'combined_score':0.0,'stage2_passed':0.0},artifacts={'failure':str(info)[:500]})
    c=info.get('counts',{})
    _STAGE.setdefault(sha,{}).update(run1=fit,info=info)
    core.log_event({'sha':sha,'stage':2,'ok':True,'score':fit,'slot':slot,'seconds':round(sec,1),'counts':c,'excluded':info.get('excluded')})
    return EvaluationResult(metrics={'combined_score':fit,'score_run1':fit,'n_runs':1.0,'stage2_passed':1.0,
                                     'bricks':float(c.get('B',0)),'faces':float(c.get('F',0)),'edge_cuboids':float(c.get('E',0)),'edges_searched':float(info.get('edges',0))},
                            artifacts={'exact_search':core.summarize(info,_STAGE[sha].get('feats'),[fit])})


def evaluate_stage3(program_path):
    code=_code(program_path);sha=core.code_sha(code);st=_STAGE.get(sha,{})
    run1=st.get('run1')
    if run1 is None:return EvaluationResult(metrics={})
    best=core.best_confirmed().get('score',0.0)
    if run1<0.8*best:
        core.log_event({'sha':sha,'stage':3,'confirm':False,'run1':run1,'best':best})
        return EvaluationResult(metrics={})
    runs=[run1];info=st.get('info')
    for _ in range(2):
        fit,info2,slot,sec=core.run_judge(code,seed=random.randrange(1,10**9))
        if fit is None:break
        runs.append(fit);info=info2
    mean=sum(runs)/len(runs)
    new_best=len(runs)==3 and core.offer_confirmed(sha,mean,runs)
    core.log_event({'sha':sha,'stage':3,'confirm':True,'runs':runs,'mean':mean,'new_best':new_best,'best_before':best})
    m={'combined_score':mean,'n_runs':float(len(runs)),'score_run2':runs[1] if len(runs)>1 else 0.0,'score_run3':runs[2] if len(runs)>2 else 0.0,
       'score_sd':(math.sqrt(sum((v-mean)**2 for v in runs)/(len(runs)-1)) if len(runs)>1 else 0.0)}
    return EvaluationResult(metrics=m,artifacts={'confirmation':core.summarize(info,st.get('feats'),runs)+
                                                  f"\nconfirmed mean of {len(runs)} runs: {mean:.2f} (best confirmed before: {best:.2f})"})


def evaluate(program_path):
    """Non-cascade entry point (OpenEvolve requires it): all three stages in order."""
    r1=evaluate_stage1(program_path)
    if r1.metrics.get('combined_score',0.0)<0.3:return r1
    r2=evaluate_stage2(program_path);r3=evaluate_stage3(program_path)
    m={**r1.metrics,**r2.metrics,**r3.metrics};a={**r1.artifacts,**r2.artifacts,**r3.artifacts}
    return EvaluationResult(metrics=m,artifacts=a)
