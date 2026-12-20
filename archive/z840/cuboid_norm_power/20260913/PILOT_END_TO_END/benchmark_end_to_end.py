#!/usr/bin/env python3
"""44 copies of one D8..16 pool: exact pipeline benchmark, zero new coverage."""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
from pathlib import Path
import signal
import statistics
import subprocess
import sys
import threading
import time

HERE=Path(__file__).resolve().parent
ENGINE_PIN='7be4b1358a809d9edc35e6a84f66090cb8fc05283df0055f99c6ba6723f6e815'
NATIVE_PIN='dd9d7adcfbe8414b2166e14a2ce7cee55c020d9609d4028c6209d3114946725c'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,value):
    with path.open('x') as out:
        json.dump(value,out,indent=2,sort_keys=True);out.write('\n');out.flush();os.fsync(out.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def kill_owned(p):
    if p is None or p.poll() is not None:return
    try:os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError:return
    try:p.wait(timeout=2)
    except subprocess.TimeoutExpired:
        try:os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        p.wait(timeout=2)

def worker(cpu,folder):
    import norm_power_engine as engine
    assert sha(HERE/'norm_power_engine.py')==ENGINE_PIN and sha(HERE/'family_fp_scan')==NATIVE_PIN
    assert os.sched_getaffinity(0)=={cpu};folder.mkdir()
    started=time.monotonic();deadline=started+120;records=[]
    try:
        for degree in range(8,17):
            if time.monotonic()>=deadline:raise TimeoutError('120-second worker budget')
            job={'shifts':list(range(8)),'D':degree,'target':{'kind':'quadratic','coefficients':[-2,0,1]}}
            out=folder/('D%02d'%degree);out.mkdir();genstart=time.monotonic()
            gen=engine.generate_fp(job,out/'INPUT.bin',max_seconds=min(60,max(.01,deadline-time.monotonic())))
            generation=time.monotonic()-genstart;storestart=time.monotonic()
            write(out/'GENERATION.json',gen);storage=time.monotonic()-storestart
            p=None;nativestart=time.monotonic()
            try:
                with (out/'NATIVE.json').open('x') as stdout,(out/'stderr.log').open('x') as stderr:
                    command=[str(HERE/'family_fp_scan'),'--input',str(out/'INPUT.bin'),'--threads','1',
                             '--capacity','100000','--max-pairs',str(gen['pairs_expected'])]
                    # Native remains in this worker's process group so a supervisor
                    # cancellation kills the entire owned worker tree.
                    p=subprocess.Popen(command,stdout=stdout,stderr=stderr)
                    try:p.wait(timeout=min(90,max(.01,deadline-time.monotonic())))
                    except subprocess.TimeoutExpired:
                        p.terminate()
                        try:p.wait(timeout=2)
                        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=2)
                        raise
                    stdout.flush();os.fsync(stdout.fileno())
            finally:
                if p is not None and p.poll() is None:p.kill();p.wait(timeout=2)
            native_s=time.monotonic()-nativestart;raw=json.loads((out/'NATIVE.json').read_text())
            assert p.returncode==0 and raw['complete'] and raw['counts_complete'] and not raw['overflow']
            assert raw['N']==gen['N'] and raw['pairs_expected']==raw['pairs_visited']==gen['pairs_expected']
            assert raw['collisions_seen']==raw['candidates_stored']==len(raw['candidates'])
            verify_start=time.monotonic();verified=[];hits=[]
            for ids in raw['candidates']:
                if time.monotonic()>=deadline:raise TimeoutError('120-second verification budget')
                value=engine.verify_collision(job,ids,candidate_path=out/'CANDIDATE.json')
                verified.append({'ids':ids,'status':value['status'],'reason':value['reason']})
                if value['status']!='REJECTED':
                    name='FINDING_%05d.json'%len(verified);write(out/name,value);hits.append(name)
            verify_s=time.monotonic()-verify_start;storestart=time.monotonic()
            write(out/'VERIFICATIONS.json',verified)
            receipt={'status':'FINDING' if hits else 'COMPLETE_PIPELINE_COPY','D':degree,'cpu':cpu,
              'generation_seconds':generation,'native_seconds':native_s,'native_internal_seconds':raw['seconds'],
              'verification_seconds':verify_s,'storage_seconds_before_receipt':storage+time.monotonic()-storestart,
              'N':gen['N'],'pairs':raw['pairs_visited'],'collisions':len(raw['candidates']),
              'input_sha256':gen['fingerprint_sha256'],'native_sha256':NATIVE_PIN,'engine_sha256':ENGINE_PIN,
              'native_candidate_ids':raw['candidates'],'findings':hits,'distinct_search_credit':0}
            write(out/'RECEIPT.json',receipt);records.append(receipt)
            if hits:break
        status='FINDING' if any(r['findings'] for r in records) else 'COMPLETE_NINE_DEGREE_PIPELINE'
        assert status=='FINDING' or len(records)==9
        final={'status':status,'cpu':cpu,'wall_seconds':time.monotonic()-started,'degree_receipts':records,
               'generation_seconds':sum(r['generation_seconds'] for r in records),
               'native_seconds':sum(r['native_seconds'] for r in records),
               'verification_seconds':sum(r['verification_seconds'] for r in records),
               'record_storage_seconds':sum(r['storage_seconds_before_receipt'] for r in records),
               'pairs':sum(r['pairs'] for r in records),'collisions':sum(r['collisions'] for r in records),
               'distinct_search_credit':0}
        write(folder/'FINAL.json',final);print(json.dumps(final),flush=True)
        return 42 if status=='FINDING' else 0
    except BaseException as exc:
        write(folder/'ERROR.json',{'status':'INCOMPLETE','error':repr(exc),'completed_degrees':len(records),
              'wall_seconds':time.monotonic()-started,'distinct_search_credit':0})
        raise

def controller():
    assert sha(HERE/'norm_power_engine.py')==ENGINE_PIN and sha(HERE/'family_fp_scan')==NATIVE_PIN
    output=HERE/'WORK';output.mkdir();stop=threading.Event();gate=threading.Event()
    write(HERE/'MANIFEST.json',{'engine_sha256':ENGINE_PIN,'native_sha256':NATIVE_PIN,
       'source_sha256':sha(Path(__file__)),'cpus':list(range(44)),'degrees':list(range(8,17)),
       'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'per_copy_deadline_seconds':120,'scope':'44 repeated copies of ONE degree-pooled mathematical input',
       'distinct_search_credit':0})
    def execute(cpu):
        previous=os.sched_getaffinity(0);p=None;gate.wait();began=time.monotonic()
        try:
            os.sched_setaffinity(0,{cpu})
            with (output/('CPU%02d.stdout'%cpu)).open('x') as out,(output/('CPU%02d.stderr'%cpu)).open('x') as err:
                env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
                p=subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'--worker',str(cpu),
                    '--output',str(output/('CPU%02d'%cpu))],stdout=out,stderr=err,env=env,start_new_session=True)
                assert os.sched_getaffinity(p.pid)=={cpu}
                while p.poll() is None:
                    if stop.is_set() or time.monotonic()-began>125:
                        kill_owned(p);raise TimeoutError('supervisor cancellation/deadline')
                    time.sleep(.05)
            if p.returncode!=0:stop.set();raise RuntimeError('worker result '+str(p.returncode))
            value=json.loads((output/('CPU%02d'%cpu)/'FINAL.json').read_text())
            assert value['status']=='COMPLETE_NINE_DEGREE_PIPELINE';return value
        finally:kill_owned(p);os.sched_setaffinity(0,previous)
    start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=44) as pool:
        futures=[pool.submit(execute,cpu) for cpu in range(44)];gate.set();results=[f.result() for f in futures]
    elapsed=time.monotonic()-start;baseline=results[0]['degree_receipts']
    for row in results:
        for a,b in zip(baseline,row['degree_receipts']):
            assert all(a[k]==b[k] for k in ['D','N','pairs','collisions','input_sha256','native_candidate_ids'])
    pair_total=sum(r['pairs'] for r in results)
    final={'status':'PASS_44_COMPLETE_END_TO_END_COPIES','wall_seconds':elapsed,
       'engine_sha256':ENGINE_PIN,'native_sha256':NATIVE_PIN,'copies':44,'degrees_per_copy':9,
       'pairs_per_copy':results[0]['pairs'],'aggregate_pairs':pair_total,'pairs_per_second':pair_total/elapsed,
       'degree_pools_per_hour':44*3600/elapsed,'all_degree_candidate_arrays_and_input_hashes_identical':True,
       'collisions_per_copy':results[0]['collisions'],'distinct_search_credit':0,
       'phase_seconds_median':{k:statistics.median(r[k] for r in results) for k in
         ['wall_seconds','generation_seconds','native_seconds','verification_seconds','record_storage_seconds']},
       'worker_wall_min':min(r['wall_seconds'] for r in results),'worker_wall_max':max(r['wall_seconds'] for r in results),
       'scope':'Measured generation+native+full verification+durable evidence; repeated benchmark, not new family coverage'}
    write(HERE/'FINAL.json',final);print(json.dumps(final,indent=2),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worker',type=int);ap.add_argument('--output',type=Path);a=ap.parse_args()
    if a.worker is not None:raise SystemExit(worker(a.worker,a.output))
    controller()
