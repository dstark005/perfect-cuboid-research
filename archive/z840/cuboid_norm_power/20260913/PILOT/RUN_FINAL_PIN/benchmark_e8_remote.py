#!/usr/bin/env python3
"""One pinned input: single CPU and 44 simultaneous copies; zero search credit."""
import concurrent.futures
import datetime
import hashlib
import json
import os
from pathlib import Path
import signal
import statistics
import subprocess
import threading
import time

HERE=Path(__file__).resolve().parent
NATIVE_PIN='dd9d7adcfbe8414b2166e14a2ce7cee55c020d9609d4028c6209d3114946725c'
INPUT_PIN='a7a092215366e783ebcf33c72a2923ba2bb92cadab71f3a51b7c435d95009f87'
ENGINE_PIN='05f53c92cd4afe43471e4a52493245779cfd562e4ba1c06a437b1b72ecd13954'
PAIRS=263638203

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,obj):
    with path.open('x') as out:
        json.dump(obj,out,indent=2,sort_keys=True);out.write('\n');out.flush();os.fsync(out.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def terminate(p):
    if p is not None and p.poll() is None:
        try:os.killpg(p.pid,signal.SIGTERM)
        except ProcessLookupError:return
        try:p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            p.wait(timeout=2)

def execute(folder,cpu,gate=None):
    folder.mkdir();p=None;previous=os.sched_getaffinity(0)
    if gate is not None:gate.wait()
    began=time.monotonic()
    try:
        os.sched_setaffinity(0,{cpu})
        command=[str(HERE/'family_fp_scan'),'--input',str(HERE/'PRODUCER.fingerprints.bin'),
                 '--threads','1','--capacity','100000','--max-pairs',str(PAIRS)]
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
        with (folder/'stdout.log').open('xb') as out,(folder/'stderr.log').open('xb') as err:
            p=subprocess.Popen(command,stdout=out,stderr=err,env=env,start_new_session=True)
            mask=sorted(os.sched_getaffinity(p.pid));assert mask==[cpu]
            write(folder/'PROCESS.json',{'pid':p.pid,'cpu':cpu,'affinity':mask,'command':command,'deadline_seconds':90})
            p.wait(timeout=90)
        result=json.loads((folder/'stdout.log').read_text())
        valid=(p.returncode==0 and result.get('complete') is True and result.get('counts_complete') is True
               and not result.get('overflow') and result.get('N')==22963
               and result.get('pairs_expected')==PAIRS and result.get('pairs_visited')==PAIRS
               and result.get('candidates_stored')==len(result.get('candidates',[]))
               and result.get('collisions_seen')==len(result.get('candidates',[]))
               and result.get('threads')==1)
        receipt={'status':'COMPLETE_BENCHMARK_COPY' if valid else 'INVALID_OR_INCOMPLETE',
                 'cpu':cpu,'returncode':p.returncode,'wall_seconds':time.monotonic()-began,
                 'native':result,'native_sha256':NATIVE_PIN,'input_sha256':INPUT_PIN,'distinct_search_credit':0}
        write(folder/'RECEIPT.json',receipt)
        if not valid:raise RuntimeError('Incomplete benchmark copy '+str(cpu))
        return receipt
    finally:
        terminate(p);os.sched_setaffinity(0,previous)

def main():
    assert sha(HERE/'family_fp_scan')==NATIVE_PIN
    assert sha(HERE/'PRODUCER.fingerprints.bin')==INPUT_PIN
    assert sha(HERE/'norm_power_engine.py')==ENGINE_PIN
    assert set(range(44))<=os.sched_getaffinity(0)
    began=time.monotonic();started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    write(HERE/'BENCHMARK_MANIFEST.json',{'started_utc':started,'native_sha256':NATIVE_PIN,
          'engine_sha256':ENGINE_PIN,'input_sha256':INPUT_PIN,'cpus':list(range(44)),
          'mode':'one_single_cpu_plus44_identical_concurrent_copies','distinct_search_credit':0})
    single=execute(HERE/'SINGLE_CPU0',0)
    print(json.dumps({'phase':'single_complete','seconds':single['wall_seconds'],
                     'collisions':single['native']['collisions_seen']}),flush=True)
    gate=threading.Event();parallel_start=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=44) as pool:
        futures=[pool.submit(execute,HERE/('PARALLEL_CPU%02d'%cpu),cpu,gate) for cpu in range(44)]
        gate.set();copies=[f.result() for f in futures]
    parallel_seconds=time.monotonic()-parallel_start
    baseline=single['native']['candidates']
    for item in copies:
        assert item['native']['candidates']==baseline
        assert item['native']['lookup_hit_pairs']==single['native']['lookup_hit_pairs']
    summary={'status':'PASS_SINGLE_AND44_SAME_INPUT','started_utc':started,
       'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'native_sha256':NATIVE_PIN,'engine_sha256':ENGINE_PIN,'input_sha256':INPUT_PIN,
       'N':22963,'pairs_per_copy':PAIRS,'same_input_copies':45,
       'single_cpu_wall_seconds':single['wall_seconds'],'single_native_seconds':single['native']['seconds'],
       'parallel44_wall_seconds':parallel_seconds,
       'parallel44_copy_seconds_min':min(r['wall_seconds'] for r in copies),
       'parallel44_copy_seconds_median':statistics.median(r['wall_seconds'] for r in copies),
       'parallel44_copy_seconds_max':max(r['wall_seconds'] for r in copies),
       'aggregate_pairs_per_second':44*PAIRS/parallel_seconds,
       'aggregate_scaling_vs_single':44*single['wall_seconds']/parallel_seconds,
       'lookup_hit_pairs_per_copy':single['native']['lookup_hit_pairs'],
       'collision_triples_per_copy':len(baseline),'candidate_arrays_identical':True,
       'total_wall_seconds':time.monotonic()-began,'distinct_search_credit':0,
       'scope':'Repeated exact native projection only; excludes Python generation/full collision verification costs.'}
    write(HERE/'BENCHMARK_FINAL.json',summary)
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
