#!/usr/bin/env python3
"""Deployment gate between OpenEvolve and the live hunts.

Every minute: take the best program in the newest OpenEvolve checkpoint that is CONFIRMED (mean of >= 3 judge runs).
If it beats the deployed champion's small-scale score and has not been gated yet, run 3 paired exact-search runs at
edges 1e9-1e11 (twice the judge budget, same random numbers for challenger and champion). Deploy to CHAMPION.json
(the file the hunts' `evolved` arm reads) only if the challenger's mean is at least 90% of the champion's.
"""
import argparse,json,os,random,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent


def newest_checkpoint(out):
    d=out/'checkpoints'
    if not d.exists():return None
    cks=sorted(d.glob('checkpoint_*'),key=lambda p:(p/'metadata.json').stat().st_mtime if (p/'metadata.json').exists() else 0)
    for p in reversed(cks):
        if (p/'metadata.json').exists():return p
    return None


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--run',required=True);ap.add_argument('--lab',required=True);ap.add_argument('--binary',required=True)
    ap.add_argument('--rathbun-keys',required=True);ap.add_argument('--groups',required=True);ap.add_argument('--champion',required=True)
    ap.add_argument('--until-file',required=True)
    a=ap.parse_args();run=Path(a.run)
    os.environ.update({'CUBOID_OE_RUN':str(run),'CUBOID_OE_LAB':a.lab,'CUBOID_OE_BINARY':a.binary,'CUBOID_OE_RATHBUN':a.rathbun_keys,
                       'CUBOID_OE_GROUPS':json.dumps([[int(c) for c in g.split(',')] for g in a.groups.split(';') if g])})
    sys.path.insert(0,str(HERE))
    import cuboid_oe_core as core
    from datetime import datetime
    champ_path=Path(a.champion);log=run/'gate.jsonl'
    tested=set()
    if log.exists():
        for line in open(log):
            try:tested.add(json.loads(line)['challenger_sha'])
            except Exception:pass
    while True:
        try:
            if time.time()>datetime.fromisoformat(json.load(open(a.until_file))['until_utc'].replace('Z','+00:00')).timestamp():
                time.sleep(60);continue
            ck=newest_checkpoint(run/'openevolve')
            if ck is None:time.sleep(60);continue
            best=None
            for f in (ck/'programs').glob('*.json'):
                try:p=json.load(open(f))
                except Exception:continue
                m=p.get('metrics') or {}
                if m.get('n_runs',0)>=3 and not m.get('warm_start') and (best is None or m['combined_score']>best['metrics']['combined_score']):best=p
            cur=json.load(open(champ_path)) if champ_path.exists() else None
            if best:
                sha=core.code_sha(best['code']);score=best['metrics']['combined_score']
                if sha not in tested and (cur is None or (score>cur.get('fitness',0.0) and sha!=cur.get('sha'))):
                    tested.add(sha);runs_new=[];runs_cur=[]
                    core.log_event({'stage':'gate_start','sha':sha,'score':score,'champion':cur.get('sha') if cur else None})
                    v6=os.environ.get('CUBOID_OE_JUDGE','5')=='6'
                    for _ in range(3):
                        seed=random.randrange(1,10**9)
                        if v6:   # judge v6: both programs measured with the hunt's own policy in the hunt band (expected compatible objects per core-hour)
                            fn,_,_,_=core.deployment_run(best['code'],seed,core_seconds=2*240.0)
                        else:
                            fn,_,_,_=core.run_judge(best['code'],seed,band=core.GATE_BAND,core_seconds=2*core.CORE_SECONDS)
                        if fn is None:runs_new=None;break
                        runs_new.append(fn)
                        if cur:
                            fc=(core.deployment_run(cur['code'],seed,core_seconds=2*240.0) if v6 else core.run_judge(cur['code'],seed,band=core.GATE_BAND,core_seconds=2*core.CORE_SECONDS))[0]
                            runs_cur.append(fc or 0.0)
                    f_new=sum(runs_new)/len(runs_new) if runs_new else None
                    f_cur=sum(runs_cur)/len(runs_cur) if runs_cur else 0.0
                    passed=f_new is not None and (cur is None or f_new>=0.9*f_cur)
                    rec={'utc':core.now(),'judge':6 if v6 else 5,'challenger_sha':sha,'program_id':best['id'],'challenger_small_scale':score,'challenger_runs':runs_new,
                         'challenger_large_scale':f_new,'champion_sha':cur.get('sha') if cur else None,'champion_small_scale':cur.get('fitness') if cur else None,
                         'champion_runs':runs_cur,'champion_large_scale':f_cur,'passed':passed,'iteration':best.get('iteration_found'),'generation':best.get('generation')}
                    with open(log,'a') as fh:fh.write(json.dumps(rec)+'\n')
                    core.log_event({'stage':'gate','sha':sha,'passed':passed,'large':f_new,'champion_large':f_cur})
                    if passed:
                        dep={'code':best['code'],'sha':sha,'fitness':score,'n_evals':int(best['metrics']['n_runs']),
                             'scores':[best['metrics'].get(k) for k in ('score_run1','score_run2','score_run3')],'origin':'openevolve',
                             'program_id':best['id'],'generation':best.get('generation'),'large_scale':f_new,'utc':core.now(),'info':{}}
                        tmp=champ_path.with_suffix('.json.tmp');tmp.write_text(json.dumps(dep,indent=1));tmp.replace(champ_path)
        except Exception as e:
            print('gate error',repr(e)[:300],flush=True)
        time.sleep(60)


if __name__=='__main__':main()
