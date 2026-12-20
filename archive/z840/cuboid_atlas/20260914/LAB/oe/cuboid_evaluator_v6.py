#!/usr/bin/env python3
"""OpenEvolve evaluator, judge v6: score what the hunt measures.

v5 scored objects found per core-minute at edges 1e7-1e10. Programs that won there lost in the real search (2e11-1e13):
they proposed edges with 7x more partners whose pairs carried far fewer objects. v6 scores a program by its expected
rule-compatible new objects per core-hour AT HUNT SCALE, counting only pair tests in live territory (where a perfect
cuboid would be beyond every published bound; the kernel reports that count per edge):
  stage 1  sandbox check, proposal features (MAP-Elites), and a model-only prediction (no search) from the yield model
           fitted to the hunts' own records; predictions below 20% of the best confirmed stop here.
  stage 2  exact run in the hunt band: hunt256 with the hunt's own policy on the program's realized edges for 240
           core-seconds; score = sum(pairs examined x model density) / measured core-seconds. The cost side is exact and
           measured; the object side is the fitted density, because objects at this scale are too rare to count in one run.
           Real finds are logged as new objects and reported.
  stage 3  two more runs when within 80% of the best confirmed; combined_score = mean of 3.
Units: expected rule-compatible objects per core-hour (Z840 thread) in live territory. The frozen control program ('smooth')
measured 0.36 compatible objects per core-hour in the live hunt over all pairs; the deployed v5 champions 0.04-0.17. Its score
under this judge is written to <run>/reference.json by the warm start and is the dashboard's reference line.
"""
import math,random,sys,time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cuboid_oe_core as core                                  # noqa: E402
from openevolve.evaluation_result import EvaluationResult      # noqa: E402

JUDGE=6
_STAGE={}


def _code(path):return open(path).read()


def _reference_note():
    try:
        import json
        r=json.loads((core.RUN/'reference.json').read_text())
        return f" The frozen control program scores {r['control_score']:.3f} under this judge."
    except Exception:return ''


def evaluate_stage1(program_path):
    code=_code(program_path);sha=core.code_sha(code)
    try:
        core.check_program(code)
        feats=core.proposal_features(code)
    except Exception as e:
        core.log_event({'sha':sha,'stage':1,'judge':JUDGE,'ok':False,'error':str(e)[:300]})
        return EvaluationResult(metrics={'combined_score':0.0,'stage1_passed':0.0,'smooth_bits':0.0,'pattern_diversity':0.0},
                                artifacts={'failure':f'program rejected before search: {e}',
                                           'contract':'define propose(rng) returning (pattern: list of 25 ints >= 0, rough: int 0..3); use only rng and arithmetic; no imports'})
    if feats['valid_fraction']==0:
        core.log_event({'sha':sha,'stage':1,'judge':JUDGE,'ok':False,'error':'no proposals realizable in band',**feats})
        return EvaluationResult(metrics={'combined_score':0.0,'stage1_passed':0.0,**feats},
                                artifacts={'failure':'none of the proposals can be realized as an edge carrying a prime > 97: the smooth part is too large'})
    try:pred=core.predicted_yield(code)
    except Exception as e:
        core.log_event({'sha':sha,'stage':1,'judge':JUDGE,'ok':False,'error':'prediction failed: '+str(e)[:200]})
        return EvaluationResult(metrics={'combined_score':0.0,'stage1_passed':0.0,**feats},artifacts={'failure':'yield prediction failed: '+str(e)[:300]})
    exp=pred['expected_compatible_per_core_hour'];best=core.best_predicted()
    core.log_event({'sha':sha,'stage':1,'judge':JUDGE,'ok':True,'score':exp,'predicted':True,**feats,**{k:pred[k] for k in ('expected_pairs_per_second','skipped_fraction')}})
    _STAGE[sha]={'feats':feats,'pred':pred}
    art=(f"model-only prediction at hunt scale (edges {core.HUNT_BAND[0]:.0e}-{core.HUNT_BAND[1]:.0e}): {exp:.3f} expected rule-compatible objects per core-hour in live territory (beyond every published bound); "
         f"{pred['expected_pairs_per_second']:.2e} pair tests per second; {100*pred['valid_fraction']:.0f}% of proposals realizable; "
         f"{100*pred['skipped_fraction']:.1f}% would be skipped for having more than 4,000,000 partners.{_reference_note()}")
    passed=exp>=0.2*best
    core.offer_predicted(sha,exp)
    return EvaluationResult(metrics={'combined_score':exp if passed else 0.0,'predicted_yield':exp,'stage1_passed':1.0 if passed else 0.0,**feats},
                            artifacts={'prediction':art+('' if passed else f'\nSTOPPED: below 20% of the best prediction so far ({best:.2f}).')})


def _run(code,seed):
    fit,info,slot,sec=core.deployment_run(code,seed)
    return fit,info,slot,sec


def evaluate_stage2(program_path):
    code=_code(program_path);sha=core.code_sha(code)
    fit,info,slot,sec=_run(code,12345)
    if fit is None:
        core.log_event({'sha':sha,'stage':2,'judge':JUDGE,'ok':False,'error':str(info)[:300]})
        return EvaluationResult(metrics={'combined_score':0.0,'stage2_passed':0.0},artifacts={'failure':str(info)[:500]})
    _STAGE.setdefault(sha,{}).update(run1=fit,info=info)
    core.log_event({'sha':sha,'stage':2,'judge':JUDGE,'ok':True,'score':fit,'slot':slot,'seconds':round(sec,1),
                    **{k:info[k] for k in ('pairs_per_second','edges','skipped','incomplete','actual_new','actual_compatible')}})
    return EvaluationResult(metrics={'combined_score':fit,'score_run1':fit,'n_runs':1.0,'stage2_passed':1.0,'pairs_per_second':info['pairs_per_second'],'live_share':info['novel_share'],
                                     'edges_searched':float(info['edges']),'actual_new':float(info['actual_new']),'actual_compatible':float(info['actual_compatible']),
                                     'bricks':0.0,'faces':0.0,'edge_cuboids':0.0},
                            artifacts={'exact_search':core.summarize_v6(info,_STAGE[sha].get('feats'),[fit])})


def evaluate_stage3(program_path):
    code=_code(program_path);sha=core.code_sha(code);st=_STAGE.get(sha,{})
    run1=st.get('run1')
    if run1 is None:return EvaluationResult(metrics={})
    best=core.best_confirmed().get('score',0.0)
    if run1<0.8*best:
        core.log_event({'sha':sha,'stage':3,'judge':JUDGE,'confirm':False,'run1':run1,'best':best})
        return EvaluationResult(metrics={})
    runs=[run1];info=st.get('info')
    for _ in range(2):
        fit,info2,slot,sec=_run(code,random.randrange(1,10**9))
        if fit is None:break
        runs.append(fit);info=info2
    mean=sum(runs)/len(runs)
    new_best=len(runs)==3 and core.offer_confirmed(sha,mean,runs)
    core.log_event({'sha':sha,'stage':3,'judge':JUDGE,'confirm':True,'runs':runs,'mean':mean,'new_best':new_best,'best_before':best})
    m={'combined_score':mean,'n_runs':float(len(runs)),'score_run2':runs[1] if len(runs)>1 else 0.0,'score_run3':runs[2] if len(runs)>2 else 0.0,
       'score_sd':(math.sqrt(sum((v-mean)**2 for v in runs)/(len(runs)-1)) if len(runs)>1 else 0.0)}
    return EvaluationResult(metrics=m,artifacts={'confirmation':core.summarize_v6(info,st.get('feats'),runs)+f"\nconfirmed mean of {len(runs)} runs: {mean:.3f} (best confirmed before: {best:.3f})"})


def evaluate(program_path):
    r1=evaluate_stage1(program_path)
    if r1.metrics.get('stage1_passed',0.0)<1.0:return r1
    r2=evaluate_stage2(program_path);r3=evaluate_stage3(program_path)
    return EvaluationResult(metrics={**r1.metrics,**r2.metrics,**r3.metrics},artifacts={**r1.artifacts,**r2.artifacts,**r3.artifacts})
