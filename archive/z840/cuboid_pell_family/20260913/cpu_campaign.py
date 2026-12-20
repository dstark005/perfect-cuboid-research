#!/usr/bin/env python3
"""Bounded CPU-only exact FAMILY-IDENTITY campaign. No existing jobs modified."""
import argparse,concurrent.futures,datetime,hashlib,json,os,queue,signal,subprocess,threading,time
from pathlib import Path

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def atomic(path,data):
    temp=path.with_name(path.name+'.tmp')
    with temp.open('w') as out:
        json.dump(data,out,indent=2);out.write('\n');out.flush();os.fsync(out.fileno())
    os.replace(temp,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,required=True);args=ap.parse_args()
    config=json.loads(args.config.read_text());base=args.config.resolve().parent
    program=base/config.get('program','pell_laurent_join.py')
    assert sha(program)==config['engine_sha256']
    cpus=config['cpus'];jobs=config['jobs'];assert len(cpus)==len(set(cpus)) and 1<=len(cpus)<=44
    assert len({job['id'] for job in jobs})==len(jobs)
    assert set(cpus)<=os.sched_getaffinity(0)
    assert 1<=len(jobs)<=400 and 1<=config['wall_seconds']<=3600
    assert 1<=config['job_seconds']<=900
    out=base/config['output'];out.mkdir(exist_ok=False)
    start=time.monotonic();stop=threading.Event();lock=threading.Lock();free=queue.Queue()
    for cpu in cpus:free.put(cpu)
    groups=config.get('core_groups',[[cpu] for cpu in cpus])
    assert sorted(cpu for group in groups for cpu in group)==sorted(cpus)
    free=queue.Queue()
    for group in groups:free.put(group)
    for name,pin in config.get('dependency_pins',{}).items():assert sha(base/name)==pin
    running={};results={};shutdown_reason=[]
    def terminate(signum,frame):
        shutdown_reason.append('signal '+str(signum));stop.set()
    signal.signal(signal.SIGTERM,terminate);signal.signal(signal.SIGINT,terminate)
    static=dict(schema='pell-constant-defect-family-v1',started_at=utc(),cpus=cpus,
                workers=len(groups),physical_cores=len(cpus),planned_jobs=len(jobs),engine_sha256=sha(program),
                config_sha256=sha(args.config),controller_sha256=sha(Path(__file__)),
                objective='Find exact constant-defect identities preserving all three through-edge square roots',
                coverage='Listed quadratic fields, root-index sets, even allocations and rational multiplier pool only',
                no_global_nonexistence_or_odd_edge_frontier_claim=True,
                prior_gpu_campaign_untouched=config.get('prior_gpu_campaign_untouched',True))
    atomic(out/'MANIFEST.json',dict(config=config,execution=static))
    def state(final=False):
        with lock:
            returned=list(results.values());active=list(running.values())
        complete=[r for r in returned if r['status']=='COMPLETE_BOUNDED_FAMILY_SEARCH']
        bad=[r for r in returned if r['status'] not in ('COMPLETE_BOUNDED_FAMILY_SEARCH','CANDIDATE')]
        candidates=[r['id'] for r in returned if r['status']=='CANDIDATE']
        label='CANDIDATE' if candidates else 'RUNNING'
        if final and not candidates:
            label='COMPLETE_SPECIFIED_DOMAIN' if len(complete)==len(jobs) else 'INCOMPLETE'
        return dict(**static,status=label,updated_at=utc(),elapsed_seconds=time.monotonic()-start,
                    remaining_wall_seconds=max(0,config['wall_seconds']-(time.monotonic()-start)),
                    complete_jobs=len(complete),returned_jobs=len(returned),running=active,
                    pending_jobs=len(jobs)-len(returned)-len(active),errors=bad,
                    completed_pair_slots=sum(r['stats'].get('pairs_joined',0) for r in complete),
                    constant_identities=sum(r['stats'].get('constant_identities',0) for r in returned),
                    candidate_jobs=candidates,shutdown_reason=list(shutdown_reason),
                    matches=[dict(id=r['id'],count=r['stats'].get('constant_identities',0),result=r['result'])
                             for r in returned if r['stats'].get('constant_identities',0)],
                    receipts=returned if final else None)
    def execute(item):
        if stop.is_set():return
        group=free.get()
        try:
            if stop.is_set():return
            ident=item['id'];folder=out/ident;folder.mkdir()
            result=folder/'RESULT.json';candidate=folder/'CANDIDATE.json'
            cmd=['taskset','-c',','.join(map(str,group)),'/usr/bin/python3','-B',str(program),
                 '--D',str(item['D']),'--E',str(len(item['indices'])),
                 '--unit',','.join(map(str,item['unit'])),'--indices',','.join(map(str,item['indices'])),
                 '--lambda-pool',config['lambda_pool'],'--max-seconds',str(config['job_seconds']),
                 '--max-pairs',str(config['max_pairs']),'--out',str(result)]
            if config.get('program')=='fingerprint_family.py':cmd+=['--threads',str(len(group))]
            began=time.monotonic();timed_out=False
            with (folder/'stdout.log').open('xb') as stdout,(folder/'stderr.log').open('xb') as stderr:
                p=subprocess.Popen(cmd,stdout=stdout,stderr=stderr,start_new_session=True)
                identity=dict(id=ident,cpu=','.join(map(str,group)),pid=p.pid,D=item['D'],indices=item['indices'],started_at=utc())
                atomic(folder/'PROCESS.json',dict(**identity,command=cmd))
                with lock:running[ident]=identity
                while p.poll() is None:
                    if stop.is_set() or time.monotonic()-began>config['job_seconds']+20:
                        timed_out=True
                        os.killpg(p.pid,signal.SIGTERM)
                        try:p.wait(timeout=5)
                        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
                        break
                    time.sleep(.25)
            saved=json.loads(result.read_text()) if result.exists() else None
            hit=(p.returncode==42 or (saved and saved['status']=='CANDIDATE') or
                 any(folder.glob('*CANDIDATE*')) or 'VERIFIED_CUBOID' in (folder/'stdout.log').read_text(errors='replace'))
            if hit:
                status='CANDIDATE';shutdown_reason.append('candidate in '+ident);stop.set()
            elif p.returncode==0 and saved and saved['status']=='COMPLETE_BOUNDED_FAMILY_SEARCH':
                assert saved['source_sha256']==config['engine_sha256']
                assert saved['parameters']['D']==item['D'] and saved['parameters']['indices']==item['indices']
                status=saved['status']
            else:status='INCOMPLETE'
            receipt=dict(id=ident,status=status,returncode=p.returncode,timed_out=timed_out,
                         wall_seconds=time.monotonic()-began,cpu=group,
                         stats=saved['stats'] if saved else {},
                         result=str(result.relative_to(base)),result_sha256=sha(result) if result.exists() else None)
            atomic(folder/'RECEIPT.json',receipt)
            with lock:results[ident]=receipt;running.pop(ident,None)
        except BaseException as exc:
            with lock:
                results[item['id']]=dict(id=item['id'],status='ERROR',stats={},result=None,error=repr(exc))
                running.pop(item['id'],None)
            stop.set();raise
        finally:free.put(group)
    atomic(out/'status.json',state())
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(groups)) as pool:
        futures=[pool.submit(execute,j) for j in jobs]
        while not all(f.done() for f in futures):
            if time.monotonic()-start>=config['wall_seconds']:
                if not stop.is_set():shutdown_reason.append('campaign wall limit')
                stop.set()
            atomic(out/'status.json',state())
            time.sleep(2)
        for f in futures:
            try:f.result()
            except BaseException:pass
    final=state(True);atomic(out/'status.json',final);atomic(out/'FINAL.json',final)
    print(json.dumps({k:final[k] for k in ('status','complete_jobs','planned_jobs','constant_identities','elapsed_seconds')}),flush=True)
    return 42 if final['candidate_jobs'] else 0 if final['status']=='COMPLETE_SPECIFIED_DOMAIN' else 3

if __name__=='__main__':raise SystemExit(main())
