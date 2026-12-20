#!/usr/bin/env python3
"""Runs the OpenEvolve campaign: warm start, resume, live end time, heartbeat.

  fresh start  the population is seeded with the old loop's confirmed programs (judge v5 measurements are still valid,
               so they enter with their scores, proposal features and a findings summary; nothing is re-scored)
  resume       from the newest checkpoint in <out>/checkpoints (the supervisor relaunches this script after a crash)
  end time     RUN_UNTIL.json in the campaign run directory; at the end the population is checkpointed and the run stops
  heartbeat    <run>/OE_STATUS.json every 15 s for the dashboard; old checkpoints are pruned (newest 6 + every 100th kept)
"""
import argparse,asyncio,hashlib,json,os,shutil,statistics,sys,threading,time,uuid
from datetime import datetime,timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--config',required=True);ap.add_argument('--run',required=True);ap.add_argument('--lab',required=True)
    ap.add_argument('--binary',required=True);ap.add_argument('--rathbun-keys',required=True);ap.add_argument('--groups',required=True)
    ap.add_argument('--old-candidates',default='');ap.add_argument('--old-champion',default='');ap.add_argument('--until-file',required=True)
    ap.add_argument('--warm-programs',type=int,default=20)
    ap.add_argument('--secrets-file',default='',help='KEY=VALUE lines loaded into the environment (API keys; mode 600)')
    ap.add_argument('--warm-from-checkpoint',default='',help='judge v6: re-score the programs of an earlier checkpoint with the current evaluator and seed the population with the best')
    ap.add_argument('--warm-top',type=int,default=30)
    a=ap.parse_args()
    run=Path(a.run);run.mkdir(parents=True,exist_ok=True);out=run/'openevolve'
    if a.secrets_file and Path(a.secrets_file).exists():
        for line in Path(a.secrets_file).read_text().splitlines():
            if '=' in line and not line.strip().startswith('#'):
                k,v=line.split('=',1);os.environ[k.strip()]=v.strip()
    os.environ.update({'CUBOID_OE_RUN':str(run),'CUBOID_OE_LAB':a.lab,'CUBOID_OE_BINARY':a.binary,'CUBOID_OE_RATHBUN':a.rathbun_keys,
                       'CUBOID_OE_GROUPS':json.dumps([[int(c) for c in g.split(',')] for g in a.groups.split(';') if g])})
    sys.path.insert(0,str(HERE))
    import cuboid_oe_core as core
    from openevolve.config import load_config
    from openevolve.controller import OpenEvolve
    from openevolve.database import Program

    cfg=load_config(a.config)
    ckdir=out/'checkpoints'
    cks=sorted(ckdir.glob('checkpoint_*'),key=lambda p:(p/'metadata.json').stat().st_mtime if (p/'metadata.json').exists() else 0) if ckdir.exists() else []
    latest=str(cks[-1]) if cks else None
    initial=run/'initial_program.py'
    if not initial.exists():
        champ=json.load(open(a.old_champion));initial.write_text(core.wrap(champ['code']))
    if not (run/'best_confirmed.json').exists() and a.old_champion and os.environ.get('CUBOID_OE_JUDGE','5')!='6':   # v5-scale score; meaningless under v6
        champ=json.load(open(a.old_champion))
        (run/'best_confirmed.json').write_text(json.dumps({'score':champ['fitness'],'sha':core.code_sha(core.wrap(champ['code'])),'runs':champ.get('scores'),'utc':core.now(),'origin':'old loop champion'}))
    judge=os.environ.get('CUBOID_OE_JUDGE','5')
    evaluator=HERE/('cuboid_evaluator_v6.py' if judge=='6' else 'cuboid_evaluator.py')
    oe=OpenEvolve(str(initial),str(evaluator),cfg,output_dir=str(out))

    if not latest and a.warm_from_checkpoint:
        warm_from_checkpoint(oe,core,Program,a.warm_from_checkpoint,a.warm_top,run,str(evaluator))
    elif not latest and a.old_candidates:
        warm_start(oe,core,Program,a.old_candidates,a.warm_programs,run)

    stop={'flag':False,'pc':None,'since':None,'done':False}

    def finalize(reason):
        """Checkpoint, mark DONE, kill everything else in this unit's cgroup, exit. Used at the end in all cases:
        OpenEvolve's own shutdown can hang (its pool-feeder threads block on pipes to killed workers)."""
        import logging,signal
        logging.disable(logging.CRITICAL)          # a blocked handler lock must not block the final save
        try:oe._save_checkpoint(oe.database.last_iteration)
        except Exception as e:print('final checkpoint failed',repr(e)[:200],flush=True)
        try:
            st=json.load(open(run/'OE_STATUS.json'));st.update(state='DONE',updated=core.now(),stop_reason=reason)
            tmp=run/'OE_STATUS.json.tmp';tmp.write_text(json.dumps(st));tmp.replace(run/'OE_STATUS.json')
        except Exception:pass
        print('finalized:',reason,flush=True)
        try:
            cg=open('/proc/self/cgroup').read().strip().split('::',1)[1]
            for pid in open(f'/sys/fs/cgroup{cg}/cgroup.procs').read().split():
                if int(pid)!=os.getpid():
                    try:os.kill(int(pid),signal.SIGKILL)
                    except Exception:pass
        except Exception as e:print('cgroup cleanup failed',repr(e)[:120],flush=True)
        os._exit(0)

    def until():
        try:return datetime.fromisoformat(json.load(open(a.until_file))['until_utc'].replace('Z','+00:00')).timestamp()
        except Exception:return time.time()+3600

    def heartbeat():
        started=core.now()
        while True:
            try:
                db=oe.database;progs=list(db.programs.values())
                best=db.programs.get(db.best_program_id) if db.best_program_id else None
                st={'updated':core.now(),'started':started,'pid':os.getpid(),'state':'STOPPING' if stop['flag'] else 'RUNNING',
                    'last_iteration':db.last_iteration,'programs':len(progs),'islands':[len(i) for i in db.islands],
                    'archive':len(db.archive),'best_id':db.best_program_id,'best_metrics':dict(best.metrics) if best else None,
                    'until_utc':datetime.fromtimestamp(until(),timezone.utc).isoformat(),'resumed_from':latest,
                    'slots':core.slot_status(),'judge':int(judge)}
                tmp=run/'OE_STATUS.json.tmp';tmp.write_text(json.dumps(st));tmp.replace(run/'OE_STATUS.json')
                cks_=sorted(ckdir.glob('checkpoint_*'),key=lambda p:(p/'metadata.json').stat().st_mtime if (p/'metadata.json').exists() else 0) if ckdir.exists() else []
                for p in cks_[:-6]:
                    if int(p.name.split('_')[1])%100:shutil.rmtree(p,ignore_errors=True)
                if oe.parallel_controller:stop['pc']=oe.parallel_controller
                if time.time()>=until() and not stop['flag'] and oe.parallel_controller:
                    stop['flag']=True;oe.parallel_controller.request_shutdown()
                pc=stop['pc']
                if pc is not None and pc.shutdown_event.is_set():   # end time or SIGTERM from systemd
                    stop['flag']=True
                    if stop['since'] is None:stop['since']=time.time()
                    elif time.time()-stop['since']>120 and not stop['done']:finalize('forced: OpenEvolve shutdown did not finish within 120 s')
            except Exception as e:
                print('heartbeat error',repr(e)[:200],flush=True)
            time.sleep(15)
    threading.Thread(target=heartbeat,daemon=True).start()
    if time.time()>=until():print('campaign end time already passed; not starting',flush=True);return
    asyncio.run(oe.run(iterations=1_000_000,checkpoint_path=latest))
    stop['done']=True
    finalize('end time reached' if time.time()>=until() else 'OpenEvolve run returned')


def warm_from_checkpoint(oe,core,Program,ck,n,run,evaluator_path):
    """Judge change: take every program of the previous population plus the hand-written seeds, rank them by the new
    judge's model-only prediction (instant), and score the top n with the full new evaluator (exact runs at hunt scale,
    in parallel across the slots) before evolution starts. Old scores are not comparable and are discarded."""
    import glob,importlib.util,tempfile
    from concurrent.futures import ThreadPoolExecutor
    from evolve_proposer import SEEDS
    spec=importlib.util.spec_from_file_location('evaluator_v6',evaluator_path);ev=importlib.util.module_from_spec(spec);spec.loader.exec_module(ev)
    codes={}
    for f in glob.glob(ck+'/programs/*.json'):
        try:p=json.load(open(f));codes[core.code_sha(p['code'])]=(p['code'],(p.get('metadata') or {}).get('origin') or 'previous population')
        except Exception:pass
    for s in SEEDS:codes[core.code_sha(core.wrap(s))]=(core.wrap(s),'seed')
    ranked=[]
    for sha,(code,origin) in codes.items():
        try:ranked.append((core.predicted_yield(code,n=1500)['expected_compatible_per_core_hour'],sha,code,origin))
        except Exception:pass
    ranked.sort(reverse=True)
    print(f'warm start from {ck}: {len(codes)} programs, predicted top {[round(r[0],3) for r in ranked[:8]]}',flush=True)
    chosen=ranked[:n]+[r for r in ranked[n:] if r[3]=='seed']
    nisl=len(oe.database.islands)
    def score(item):
        pred,sha,code,origin=item
        with tempfile.NamedTemporaryFile('w',suffix='.py',delete=False) as fh:fh.write(code);path=fh.name
        try:res=ev.evaluate(path)
        finally:os.unlink(path)
        return item,res
    slots=max(1,len(json.loads(os.environ['CUBOID_OE_GROUPS']))+len(json.loads(os.environ.get('CUBOID_OE_REMOTE','[]'))))
    added=0
    with ThreadPoolExecutor(slots) as ex:
        for k,((pred,sha,code,origin),res) in enumerate(ex.map(score,chosen)):
            m=dict(res.metrics)
            if m.get('stage1_passed',0)<1.0:continue
            m['warm_start']=1.0
            p=Program(id=str(uuid.uuid4()),code=code,language='python',metrics=m,iteration_found=0,generation=0,metadata={'origin':origin,'old_sha':sha,'predicted_yield':pred})
            oe.database.add(p,iteration=0,target_island=k%nisl)
            if res.artifacts:oe.database.store_artifacts(p.id,res.artifacts)
            core.log_event({'sha':core.code_sha(code),'stage':'warm','score':m.get('combined_score'),'runs':int(m.get('n_runs',0)),'author':origin,'predicted':pred})
            added+=1
    print(f'warm start: {added} programs scored under the new judge',flush=True)
    try:   # the frozen control program's score is the dashboard's reference line
        ctrl=[p for p in oe.database.programs.values() if (p.metadata or {}).get('origin')=='seed' and 'smooth' in p.code.splitlines()[1]]
        if ctrl:(run/'reference.json').write_text(json.dumps({'control_score':ctrl[0].metrics.get('combined_score'),'label':'frozen control program (smooth seed) under this judge','utc':core.now()}))
    except Exception as e:print('reference write failed',e,flush=True)


def warm_start(oe,core,Program,cand_path,n,run):
    """Seed the islands with the old loop's best CONFIRMED programs (>= 3 judge-v5 runs), plus the hand-written seeds."""
    agg={}
    for line in open(cand_path):
        c=json.loads(line)
        if 'code' not in c or c.get('judge')!=5 or not c.get('scores'):continue
        h=hashlib.sha256(c['code'].encode()).hexdigest()[:16]
        g=agg.setdefault(h,{'code':c['code'],'author':c.get('author') or 'qwen','longest':[],'rescored':[],'info':c.get('info') or {}})
        if c.get('restart_rescore'):g['rescored']+=c['scores']
        elif len(c['scores'])>=len(g['longest']):g['longest']=c['scores']
        g['info']=c.get('info') or g['info']
    conf=sorted([(statistics.mean(v['longest']+v['rescored']),h,v) for h,v in agg.items() if len(v['longest']+v['rescored'])>=3],key=lambda t:-t[0])
    chosen=[t for t in conf if t[2]['author']!='seed'][:n]+[t for t in conf if t[2]['author']=='seed']
    nisl=len(oe.database.islands);added=0
    for k,(mean,h,v) in enumerate(chosen):
        code=core.wrap(v['code'])
        try:feats=core.proposal_features(code)
        except Exception as e:
            print('warm start skip',h,e,flush=True);continue
        runs=v['longest']+v['rescored'];c=v['info'].get('counts',{})
        metrics={'combined_score':mean,'n_runs':float(len(runs)),'score_run1':runs[0],'bricks':float(c.get('B',0)),'faces':float(c.get('F',0)),
                 'edge_cuboids':float(c.get('E',0)),'stage1_passed':1.0,'stage2_passed':1.0,'warm_start':1.0,**feats}
        p=Program(id=str(uuid.uuid4()),code=code,language='python',metrics=metrics,iteration_found=0,generation=0,
                  metadata={'origin':f"old loop ({v['author']})",'old_sha':h})
        oe.database.add(p,iteration=0,target_island=k%nisl)
        oe.database.store_artifacts(p.id,{'exact_search':core.summarize(v['info'],feats,runs)+f'\nconfirmed mean of {len(runs)} runs: {mean:.2f} (from the earlier evolution loop)'})
        core.log_event({'sha':core.code_sha(code),'stage':'warm','score':mean,'runs':runs,'author':v['author'],**feats});added+=1
    print(f'warm start: {added} programs from the old loop (best {chosen[0][0]:.2f})',flush=True)


if __name__=='__main__':main()
