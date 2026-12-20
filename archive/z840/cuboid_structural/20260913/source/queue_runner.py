#!/usr/bin/env python3
"""Durable CPU-only structural search queue; restartable, bounded and observable.

Only native children launched by this process can be terminated by it. Every
completed receipt is committed before progress is published. GPU APIs are unused.
"""
import argparse, hashlib, json, os, signal, socket, sqlite3, subprocess, time
from datetime import datetime,timezone
from pathlib import Path
from certified_edge_counts import job_edge_bounds

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def atomic_json(path,value):
    temporary=path.with_suffix(path.suffix+'.tmp')
    with temporary.open('w') as stream:
        json.dump(value,stream,sort_keys=True);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    os.replace(temporary,path)

def cpus(text):
    out=[]
    for part in text.split(','):
        if '-' in part:
            first,last=map(int,part.split('-'));out.extend(range(first,last+1))
        else:out.append(int(part))
    if not out or len(set(out))!=len(out):raise ValueError('distinct CPU ids required')
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--manifest',type=Path,required=True)
    ap.add_argument('--native',type=Path,required=True)
    ap.add_argument('--work',type=Path,required=True)
    ap.add_argument('--cpus',type=cpus,required=True)
    ap.add_argument('--seconds-per-family',type=int,default=120)
    args=ap.parse_args()
    if not set(args.cpus)<=os.sched_getaffinity(0):raise ValueError('requested CPU not available')
    args.work.mkdir(parents=True,exist_ok=True)
    # A nonblocking advisory lock prevents two controllers claiming the same DB.
    import fcntl
    lock=(args.work/'controller.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    manifest=json.loads(args.manifest.read_text());manifest_hash=sha(args.manifest);binary_hash=sha(args.native)
    number_bounds={str(j['m']):job_edge_bounds(j) for j in manifest['jobs']}
    if len(number_bounds)!=len(manifest['jobs']):raise ValueError('duplicate cofactor; would double-count odd edges')
    number_total_lower=sum(b['distinct_odd_edges_lower'] for b in number_bounds.values())
    number_total_upper=sum(b['distinct_odd_edges_upper'] for b in number_bounds.values())
    source_hash=sha(Path(__file__));database=args.work/'queue.sqlite3'
    con=sqlite3.connect(database);con.row_factory=sqlite3.Row
    con.execute('PRAGMA journal_mode=WAL');con.execute('PRAGMA synchronous=FULL')
    con.executescript('''CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY,m TEXT UNIQUE NOT NULL,payload TEXT NOT NULL,
      work INTEGER NOT NULL,state TEXT NOT NULL,attempts INTEGER NOT NULL DEFAULT0,started TEXT,finished TEXT,
      seconds REAL,receipt TEXT,error TEXT);
      CREATE INDEX IF NOT EXISTS pending_work ON jobs(state,work DESC,id);'''.replace('DEFAULT0','DEFAULT 0'))
    metadata={row['key']:json.loads(row['value']) for row in con.execute('SELECT * FROM meta')}
    if not metadata:
        metadata=dict(manifest_sha256=manifest_hash,native_sha256=binary_hash,source_sha256=source_hash,
                      started_at=stamp(),manifest_name=args.manifest.name,job_id=manifest.get('job_id',args.manifest.stem))
        con.executemany('INSERT INTO meta VALUES (?,?)',[(k,json.dumps(v)) for k,v in metadata.items()])
        for i,job in enumerate(manifest['jobs']):
            con.execute('INSERT INTO jobs(id,m,payload,work,state) VALUES (?,?,?,?,?)',
                        (i,str(job['m']),json.dumps(job,sort_keys=True),job['A_pair_slots'],'PENDING'))
        con.commit()
    elif (metadata['manifest_sha256'],metadata['native_sha256'],metadata['source_sha256'])!=(manifest_hash,binary_hash,source_hash):
        raise RuntimeError('manifest/binary/controller hash mismatch; refusing incompatible resume')
    con.execute("UPDATE jobs SET state='PENDING',error='controller restarted; prior uncommitted attempt not credited' WHERE state='RUNNING'")
    con.commit()
    total=con.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]
    if total!=len(manifest['jobs']):raise RuntimeError('job manifest/DB count mismatch')
    total_work=con.execute('SELECT COALESCE(SUM(work),0) FROM jobs').fetchone()[0]
    done=con.execute("SELECT COUNT(*) FROM jobs WHERE state='COMPLETE'").fetchone()[0]
    done_work=con.execute("SELECT COALESCE(SUM(work),0) FROM jobs WHERE state='COMPLETE'").fetchone()[0]
    prior_done_work=done_work;active={};errors=[];hits=[];stop=[False];start=time.monotonic();last_report=0
    number_done_lower=number_done_upper=0
    for row in con.execute("SELECT m FROM jobs WHERE state='COMPLETE'"):
        number_done_lower+=number_bounds[row['m']]['distinct_odd_edges_lower']
        number_done_upper+=number_bounds[row['m']]['distinct_odd_edges_upper']
    failed=con.execute("SELECT COUNT(*) FROM jobs WHERE state='FAILED'").fetchone()[0]
    if failed:errors.append('Existing failed families require review before restart; no coverage credited to them.')
    def halt(signum,frame):stop[0]=True
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
    def snapshot(state):
        elapsed=time.monotonic()-start;completed_this=done_work-prior_done_work
        rate=completed_this/elapsed if elapsed>1 and completed_this else None
        eta=(total_work-done_work)/rate if rate else None
        counts={'total':total,'completed':done,'running':len(active),'queued':total-done-failed-len(active),'failed':failed,
                'skipped_known':manifest.get('prior_completed',{}).get('job_count',0),
                'skipped_campaign_floor':manifest.get('skipped_campaign_floor',0)}
        value={'schema_version':1,'job_id':metadata['job_id'],'status':state,'host':socket.gethostname(),
               'started_at':metadata['started_at'],'updated_at':stamp(),'heartbeat_at':stamp(),
               'manifest':{'path':str(args.manifest),'sha256':manifest_hash},'native_sha256':binary_hash,
               'families':counts,'work':{'completed':str(done_work),'total_estimate':str(total_work),
                 'unit':'endpoint_pair_slots','in_flight_estimate':str(sum(a['job']['A_pair_slots'] for a in active.values()))},
               'workers':[{'id':f'cpu-{cpu}','pid':item['process'].pid,'status':'RUNNING','current_family':str(item['job']['m']),
                           'heartbeat_at':stamp(),'seconds_in_family':time.monotonic()-item['start']}
                          for cpu,item in active.items()],
               'worker_capacity':len(args.cpus),'cpus':args.cpus,'elapsed_this_session_seconds':elapsed,
               'numbers':{'completed_lower_bound':str(number_done_lower),'completed_upper_bound':str(number_done_upper),
                          'total_lower_bound':str(number_total_lower),'total_upper_bound':str(number_total_upper),
                          'exact':False,'count_type':'rigorous_prime_count_bounds',
                          'definition':'Distinct odd edges x=m*p in disjoint declared families; credited only after complete zero-hit receipt commits'},
               'eta_seconds':eta,'eta_basis':'measured committed endpoint-pair work; factor shape and load can change the estimate',
               'hits':hits,'errors':errors[-10:],
               'coverage':{'type':'structural_families','odd_edge_floor':str(manifest.get('odd_edge_floor',0)),
                 'largest_family_endpoint':str(manifest['largest_declared_odd_edge_endpoint']),
                 'description':manifest.get('definition',{}),'omitted':manifest.get('omitted',[]),'contiguous_frontier':None},
               'database':str(database),'controller_pid':os.getpid()}
        atomic_json(args.work/'status.json',value)
    snapshot('VALIDATING')
    try:
        while True:
            paused=(args.work/'PAUSE').exists()
            if not stop[0] and not paused and not failed and not hits:
                for cpu in args.cpus:
                    if cpu in active:continue
                    row=con.execute("SELECT id,payload FROM jobs WHERE state='PENDING' ORDER BY work DESC,id LIMIT1".replace('LIMIT1','LIMIT 1')).fetchone()
                    if row is None:break
                    job=json.loads(row['payload'])
                    command=['taskset','-c',str(cpu),str(args.native.resolve()),'--factors',','.join(f'{p}:{e}' for p,e in job['factors']),
                             '--lo',str(job['lo']),'--hi',str(job['hi']),'--canonical','--max-divisors','10000',
                             '--max-work','20000000','--max-seconds',str(args.seconds_per_family),
                             '--candidate-log',str((args.work/'VERIFIED_CANDIDATES.jsonl').resolve())]
                    con.execute("UPDATE jobs SET state='RUNNING',started=?,attempts=attempts+1 WHERE id=?",(stamp(),row['id']));con.commit()
                    child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
                    active[cpu]={'id':row['id'],'job':job,'process':child,'start':time.monotonic(),'command':command}
            finished=[]
            for cpu,item in active.items():
                child=item['process'];timed=time.monotonic()-item['start']>args.seconds_per_family+10
                if timed and child.poll() is None:os.killpg(child.pid,signal.SIGTERM)
                if child.poll() is None:continue
                stdout,stderr=child.communicate(timeout=5);job=item['job'];seconds=time.monotonic()-item['start']
                record={'job_id':item['id'],'m':str(job['m']),'command':item['command'],'returncode':child.returncode,
                        'stdout':stdout,'stderr':stderr,'seconds':seconds,'native_sha256':binary_hash,'finished_at':stamp()}
                if stop[0] and child.returncode!=0 and not timed and 'VERIFIED_CANDIDATE' not in stdout+stderr and child.returncode!=42:
                    con.execute("UPDATE jobs SET state='PENDING',receipt=?,error='controller stopped; interrupted attempt not credited' WHERE id=?",
                                (json.dumps(record,sort_keys=True),item['id']));con.commit()
                    finished.append(cpu);continue
                error=None
                if 'VERIFIED_CANDIDATE' in stdout or 'VERIFIED_CANDIDATE' in stderr or child.returncode==42:
                    hits.append(record);error='Verified-candidate indication; all further scheduling stopped';stop[0]=True
                    atomic_json(args.work/'CANDIDATE_PROCESS_RECORD.json',record)
                elif child.returncode!=0:error='native incomplete or timeout'
                else:
                    try:
                        result=json.loads(stdout);domain=result['domain']
                        if not (result['complete'] is True and result['hits']==[] and domain['m']==job['m']
                                and domain['factors']==job['factors'] and domain['p_min']==job['lo']
                                and domain['p_max_after_proved_bound']==job['hi'] and domain['canonical_largest_exponent_one_prime'] is True
                                and result['divisors']==job['D'] and result['counts']['A_pair_slots']==job['A_pair_slots']):
                            raise ValueError('native domain/count/witness mismatch')
                    except Exception as exc:error=str(exc)
                state='FAILED' if error else 'COMPLETE'
                con.execute('UPDATE jobs SET state=?,finished=?,seconds=?,receipt=?,error=? WHERE id=?',
                            (state,stamp(),seconds,json.dumps(record,sort_keys=True),error,item['id']));con.commit()
                if error:failed+=1;errors.append(f"m={job['m']}: {error}")
                else:
                    done+=1;done_work+=job['A_pair_slots']
                    number_done_lower+=number_bounds[str(job['m'])]['distinct_odd_edges_lower']
                    number_done_upper+=number_bounds[str(job['m'])]['distinct_odd_edges_upper']
                finished.append(cpu)
            for cpu in finished:del active[cpu]
            if time.monotonic()-last_report>=1:
                state='CANDIDATE' if hits else 'FAILED' if failed else 'STOPPING' if stop[0] else 'PAUSED' if paused else 'RUNNING'
                snapshot(state);last_report=time.monotonic()
            if not active and (done+failed==total or failed or hits or stop[0]):break
            if stop[0]:
                # These children belong only to this controller and run in their own groups.
                for item in active.values():
                    if item['process'].poll() is None:os.killpg(item['process'].pid,signal.SIGTERM)
            time.sleep(0.02 if active else 0.5)
        final='CANDIDATE' if hits else 'FAILED' if failed else 'COMPLETED' if done==total else 'PAUSED'
        snapshot(final);con.execute('PRAGMA wal_checkpoint(FULL)')
        atomic_json(args.work/'SUMMARY.json',dict(status=final,completed_families=done,total_families=total,failed_families=failed,
                    manifest_sha256=manifest_hash,native_sha256=binary_hash,source_sha256=source_hash,
                    elapsed_this_session_seconds=time.monotonic()-start,endpoint_pair_slots=str(done_work),candidate_count=len(hits),
                    distinct_odd_edges_lower_bound=str(number_done_lower),distinct_odd_edges_upper_bound=str(number_done_upper),
                    coverage_type='structural_domain',largest_endpoint_is_not_a_contiguous_bound=True))
        if final in ('FAILED','CANDIDATE'):raise SystemExit(42 if hits else 2)
    finally:
        for item in active.values():
            if item['process'].poll() is None:os.killpg(item['process'].pid,signal.SIGTERM)
        con.close()

if __name__=='__main__':main()
