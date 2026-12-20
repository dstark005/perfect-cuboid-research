#!/usr/bin/env python3
"""Twelve-hour exact search: frozen61 tier, then lazy disjoint97/127 batches.

The absolute deadline survives restarts. At the deadline only committed
complete family receipts count; interrupted work remains resumable, not proved.
"""
import argparse,gc,json,math,os,signal,subprocess,sys,time
from datetime import datetime,timezone
from itertools import islice
from pathlib import Path
from queue_runner import sha,cpus
from certified_edge_counts import plan_edge_bounds
from stream_jobs import iter_jobs

def iso(ns):return datetime.fromtimestamp(ns/1e9,timezone.utc).isoformat()
def save(path,value):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as stream:json.dump(value,stream,sort_keys=True);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def independent_candidate(status,out):
    """Separate Python integer check of native-record positive primitive edges."""
    for event in status.get('hits',[]):
        for line in (event.get('stdout','')+'\n'+event.get('stderr','')).splitlines():
            try:
                record=json.loads(line)
                if not isinstance(record,dict) or record.get('type')!='VERIFIED_CANDIDATE':continue
                edges=list(map(int,record.get('edges',[])))
            except (ValueError,TypeError,OverflowError):continue
            if len(edges)!=3 or min(edges)<=0:continue
            x,y,z=edges
            if math.gcd(math.gcd(x,y),z)!=1:continue
            sums=[x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z]
            roots=[math.isqrt(v) for v in sums]
            if all(r*r==v for r,v in zip(roots,sums)):
                result=dict(verified=True,edges=list(map(str,edges)),diagonals=list(map(str,roots)),
                            square_values=list(map(str,sums)),method='independent Python isqrt on all four original equations')
                save(out/'INDEPENDENT_VERIFIED_CUBOID.json',result);return result
    return None

def main():
    begun=time.time_ns()
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True);ap.add_argument('--cpus',type=cpus,required=True)
    ap.add_argument('--duration-seconds',type=int,default=43200)
    ap.add_argument('--first-plan',type=Path)
    ap.add_argument('--tiers',default='97:61,127:97')
    ap.add_argument('--batch-size',type=int,default=4096)
    ap.add_argument('--public-snapshot',type=Path)
    args=ap.parse_args();base=args.base;folder=base/'window12h';folder.mkdir(exist_ok=True)
    (folder/'plans').mkdir(exist_ok=True);(folder/'batches').mkdir(exist_ok=True)
    public=args.public_snapshot or base/'work/status.json';public.parent.mkdir(exist_ok=True)
    first=args.first_plan or base/'plans/Z840_61_PLAN.json'
    tiers=[tuple(map(int,t.split(':'))) for t in args.tiers.split(',') if t]
    if not 1<=args.duration_seconds<=43200 or not 1<=args.batch_size<=4096:raise ValueError('window/batch capability')
    if any(not(61<=old<new<=127) for new,old in tiers):raise ValueError('unsupported finite tier')
    if tiers and (tiers[0][1]!=61 or any(tiers[i][1]!=tiers[i-1][0] for i in range(1,len(tiers)))):
        raise ValueError('tiers must be consecutive and disjoint after61')
    import fcntl
    lock=(folder/'window.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    state_path=folder/'WINDOW_STATE.json'
    hashes={p.name:sha(p) for p in (base/'source/queue_runner.py',base/'source/certified_edge_counts.py',
                                  base/'source/stream_jobs.py',base/'bin/balanced_native_t1')}
    config=dict(first_plan_sha256=sha(first),tiers=tiers,batch_size=args.batch_size,cpus=args.cpus,
                floor=65309939486392,mcap=(1<<63)-1,Dcap=2187,source_hashes=hashes,window_source_sha256=sha(Path(__file__)))
    config=json.loads(json.dumps(config))
    if state_path.exists():
        state=json.loads(state_path.read_text())
        if state['config']!=config:raise ValueError('incompatible resume configuration or source hashes')
    else:
        state=dict(config=config,started_epoch_ns=str(begun),deadline_epoch_ns=str(begun+args.duration_seconds*10**9),
                   stage_index=0,cursor=0,batch_serial=0,active=None,completed=[],status='VALIDATING')
        save(state_path,state)
    deadline=int(state['deadline_epoch_ns']);stop=[False];child=[None];iterator=None;iterator_stage=None
    def halt(signum,frame):
        stop[0]=True
        if child[0] is not None and child[0].poll() is None:child[0].send_signal(signal.SIGTERM)
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)

    def emit(active_status=None,terminal=None):
        current=active_status or {};now=time.time_ns();elapsed_ms=max(1,(now-int(state['started_epoch_ns'])+999999)//1000000)
        past=state['completed'];active=state.get('active') or {}
        done=sum(x['families'] for x in past)+current.get('families',{}).get('completed',0)
        family_total=sum(x['families'] for x in past)+active.get('families',0)
        lo=sum(int(x['lower']) for x in past)+int(current.get('numbers',{}).get('completed_lower_bound',0))
        hi=sum(int(x['upper']) for x in past)+int(current.get('numbers',{}).get('completed_upper_bound',0))
        total_lo=sum(int(x['lower']) for x in past)+int(active.get('lower',0))
        total_work=sum(int(x['work']) for x in past)+int(active.get('work',0))
        done_work=sum(int(x['work']) for x in past)+int(current.get('work',{}).get('completed',0))
        family=dict(current.get('families',{}));family.update(total=family_total,completed=done,
                           queued=family_total-done-family.get('running',0)-family.get('failed',0),skipped_known=82557,skipped_campaign_floor=677)
        status=terminal or ('RUNNING' if current.get('status')=='COMPLETED' else current.get('status','VALIDATING'))
        value=dict(current)
        value.update(schema_version=1,job_id='z840-exact-12-hour-window',host=f'Z840 · {len(args.cpus)} CPU workers',
                     status=status,started_at=iso(int(state['started_epoch_ns'])),updated_at=iso(now),
                     heartbeat_at=current.get('heartbeat_at',iso(now)),families=family,worker_capacity=len(args.cpus),
                     eta_seconds=None,eta_basis='Fixed12-hour window; loaded batch counts are not the entire finite97/127 domains',
                     numbers=dict(completed_lower_bound=str(lo),completed_upper_bound=str(hi),total_lower_bound=str(total_lo),
                       per_second_lower_bound=str(lo*1000//elapsed_ms),exact=False,count_type='rigorous_prime_count_bounds',
                       definition='Distinct odd edges eliminated by committed certificates in this12-hour window; earlier runs and coordinate gaps excluded'),
                     work=dict(completed=str(done_work),total_estimate=str(total_work),unit='endpoint_pair_slots'),
                     run_window=dict(started_at=iso(int(state['started_epoch_ns'])),deadline_at=iso(deadline),
                                     remaining_seconds=max(0,(deadline-now)//10**9),duration_seconds=(deadline-int(state['started_epoch_ns']))//10**9,
                                     status='DEADLINE_REACHED' if now>=deadline else 'RUNNING'),
                     coverage=dict(type='structural_families',odd_edge_floor=str(config['floor']),
                       largest_family_endpoint=str(max([int(x['endpoint']) for x in past]+[int(active.get('endpoint',0))])),
                       description='New61-smooth cofactors, then lazy97/127 tiers; exponents0..2, tau(m²)<=2187, m<=2^63−1, p>=m/2; loaded batches only',
                       omitted=['all unprocessed batches','other factor patterns','p<m/2','powerful odd edges','coordinate gaps'],contiguous_frontier=None),
                     queued_campaigns=[dict(job_id=f'tier-{new}',status='STREAMED_PENDING',total_families=None)
                                       for new,old in tiers[max(0,state['stage_index']-1):]])
        if terminal:value.update(heartbeat_at=iso(now),workers=[],reason='12-hour deadline reached; only completed certificates credited' if now>=deadline else terminal)
        save(public,value);save(folder/'status.json',value)

    last={}
    if state.get('active'):
        try:last=json.loads((Path(state['active']['folder'])/'status.json').read_text())
        except (FileNotFoundError,json.JSONDecodeError):pass
        candidate_file=Path(state['active']['folder'])/'CANDIDATE_PROCESS_RECORD.json'
        if candidate_file.exists():
            try:record=json.loads(candidate_file.read_text())
            except (OSError,ValueError):record={'message':'Saved candidate indication requires manual inspection'}
            last=dict(last,status='CANDIDATE',hits=last.get('hits') or [record])
    # A deadline or restart can never downgrade a saved candidate/failure.
    if state.get('status')=='CANDIDATE' or last.get('status')=='CANDIDATE':
        state['status']='CANDIDATE';save(state_path,state);emit(last,'CANDIDATE');raise SystemExit(42)
    if state.get('status')=='FAILED' or last.get('status')=='FAILED':
        state['status']='FAILED';save(state_path,state);emit(last,'FAILED');raise SystemExit(2)
    emit(last)
    try:
        while not stop[0] and time.time_ns()<deadline:
            if state['active'] is None:
                idx=state['stage_index']
                if idx==0:
                    path=first;plan=json.loads(path.read_text())
                else:
                    if idx>len(tiers):state['status']='ALL_DECLARED_TIERS_COMPLETED';break
                    new,old=tiers[idx-1]
                    if iterator_stage!=idx:
                        iterator=iter_jobs(new,old,config['floor'],config['mcap'],config['Dcap'])
                        for _ in islice(iterator,state['cursor']):pass
                        iterator_stage=idx
                    jobs=list(islice(iterator,args.batch_size))
                    if not jobs:
                        state.update(stage_index=idx+1,cursor=0);save(state_path,state);continue
                    serial=state['batch_serial']+1
                    path=folder/'plans'/f'tier{new}-batch{serial:06d}.json'
                    plan=dict(job_id=f'12h-{new}-{serial:06d}',jobs=jobs,job_count=len(jobs),
                              odd_edge_floor=config['floor'],aggregate_A_pair_slots=sum(j['A_pair_slots'] for j in jobs),
                              largest_declared_odd_edge_endpoint=max(j['odd_edge_upper'] for j in jobs),
                              definition=dict(max_cofactor_prime=new,min_new_prime_exclusive=old,exponents=[0,1,2],mcap=config['mcap'],Dcap=config['Dcap']),
                              omitted=['all other batches','all other parameter domains'])
                    if path.exists():
                        if json.loads(path.read_text())!=plan:raise ValueError('existing batch differs from deterministic cursor')
                    else:save(path,plan)
                    state['cursor']+=len(jobs);state['batch_serial']=serial
                bounds=plan_edge_bounds(plan)
                name='tier61' if idx==0 else path.stem
                state['active']=dict(plan=str(path),plan_sha256=sha(path),folder=str(folder/'batches'/name),
                      families=plan['job_count'],work=str(plan['aggregate_A_pair_slots']),
                      lower=str(bounds['distinct_odd_edges_lower']),upper=str(bounds['distinct_odd_edges_upper']),
                      endpoint=str(plan['largest_declared_odd_edge_endpoint']),name=name)
                save(state_path,state);del plan;gc.collect();emit()
            if time.time_ns()>=deadline:break
            active=state['active'];batch=Path(active['folder']);batch.mkdir(exist_ok=True)
            if sha(Path(active['plan']))!=active['plan_sha256']:raise ValueError('active manifest hash mismatch')
            command=[sys.executable,str(base/'source/queue_runner.py'),'--manifest',active['plan'],
                     '--native',str(base/'bin/balanced_native_t1'),'--work',str(batch),'--cpus',','.join(map(str,args.cpus))]
            with (folder/f"{active['name']}.log").open('a') as log:
                child[0]=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
                while child[0].poll() is None:
                    try:last=json.loads((batch/'status.json').read_text())
                    except (FileNotFoundError,json.JSONDecodeError):last=dict(status='VALIDATING')
                    emit(last)
                    if stop[0] or time.time_ns()>=deadline:
                        child[0].send_signal(signal.SIGTERM)
                        try:child[0].wait(timeout=30)
                        except subprocess.TimeoutExpired:child[0].kill();child[0].wait()
                        break
                    time.sleep(1)
            try:last=json.loads((batch/'status.json').read_text())
            except (FileNotFoundError,json.JSONDecodeError):pass
            if child[0].returncode==42 or last.get('status')=='CANDIDATE':
                state['status']='CANDIDATE';save(state_path,state);emit(last,'CANDIDATE')
                try:verified=independent_candidate(last,folder)
                except Exception as exc:
                    verified=None;last.setdefault('errors',[]).append('Independent verifier requires review: '+str(exc))
                if verified:last['hits']=[verified]
                emit(last,'CANDIDATE');raise SystemExit(42)
            if stop[0] or time.time_ns()>=deadline:break
            if child[0].returncode or last.get('status')!='COMPLETED':
                state['status']='FAILED';save(state_path,state);emit(last,'FAILED');raise SystemExit(2)
            final=json.loads((batch/'SUMMARY.json').read_text())
            if final['status']!='COMPLETED' or final['completed_families']!=active['families'] or final['candidate_count']:
                raise ValueError('completed batch certificate mismatch')
            state['completed'].append(dict(active));state['active']=None
            if state['stage_index']==0:state.update(stage_index=1,cursor=0)
            state['status']='RUNNING';save(state_path,state);last={};emit()
        state['status']='DEADLINE_REACHED' if time.time_ns()>=deadline else 'PAUSED' if stop[0] else state['status']
        save(state_path,state);emit(last,'COMPLETED' if state['status']=='ALL_DECLARED_TIERS_COMPLETED' else 'PAUSED')
    except BaseException as exc:
        if child[0] is not None and child[0].poll() is None:child[0].send_signal(signal.SIGTERM)
        if state.get('status')!='CANDIDATE' and not (isinstance(exc,SystemExit) and exc.code==42):
            state['status']='FAILED'
            last=dict(last,errors=list(last.get('errors',[]))+['Window controller stopped: '+str(exc)])
            try:save(state_path,state);emit(last,'FAILED')
            except Exception:pass  # Original failure still exits nonzero; prior receipts remain intact.
        raise

if __name__=='__main__':main()
