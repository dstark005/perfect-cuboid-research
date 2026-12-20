#!/usr/bin/env python3
"""Bounded identical-work 24/44-physical-core comparison; no coverage credit.

One thread owns each physical CPU and runs exact native jobs serially there.
Checks all intermediate native counts and domains, not just zero-hit totals.
"""
import argparse,hashlib,json,queue,statistics,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();args.out.mkdir(exist_ok=False)
    native=args.base/'bin/balanced_native_t1'
    plan=args.base/'plans/Z840_61_CALIBRATION_PLAN.json'
    jobs=json.loads(plan.read_text())['jobs']*8
    reference=None;runs=[]
    for workers in (24,44,44,24):
        cpus=list(range(4,16))+list(range(26,38)) if workers==24 else list(range(44))
        pending=queue.Queue()
        for i,j in enumerate(jobs):pending.put((i,j))
        results=[None]*len(jobs)
        def worker(cpu):
            while True:
                try:i,j=pending.get_nowait()
                except queue.Empty:return
                command=['taskset','-c',str(cpu),str(native),'--factors',','.join(f'{p}:{e}' for p,e in j['factors']),
                         '--lo',str(j['lo']),'--hi',str(j['hi']),'--canonical',
                         '--max-divisors','10000','--max-work','20000000','--max-seconds','120',
                         '--candidate-log',str(args.out/'VERIFIED_CANDIDATES.jsonl')]
                child=subprocess.run(command,capture_output=True,text=True,timeout=150)
                if child.returncode or 'VERIFIED_CANDIDATE' in child.stdout+child.stderr:
                    record=dict(command=command,returncode=child.returncode,stdout=child.stdout,stderr=child.stderr)
                    (args.out/f'ALERT-{i}.json').write_text(json.dumps(record))
                    raise RuntimeError('Nonzero result or candidate indication; stop and inspect saved alert')
                result=json.loads(child.stdout)
                results[i]={key:result[key] for key in ('domain','counts','hits')}
        start=time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:list(pool.map(worker,cpus))
        elapsed=time.perf_counter()-start
        assert all(results)
        if reference is None:reference=results
        assert results==reference,'Exact intermediate result mismatch'
        row=dict(workers=workers,jobs=len(jobs),elapsed_seconds=elapsed,
                 endpoint_pair_slots=sum(j['A_pair_slots'] for j in jobs),
                 result_sha256=hashlib.sha256(json.dumps(results,sort_keys=True).encode()).hexdigest())
        runs.append(row);print(json.dumps(row),flush=True)
    med={n:statistics.median(r['elapsed_seconds'] for r in runs if r['workers']==n) for n in (24,44)}
    result=dict(status='EXACT_INTERMEDIATE_MATCH_PASS',runs=runs,median_seconds=med,
                speedup_44_over_24=med[24]/med[44],
                native_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
                plan_sha256=hashlib.sha256(plan.read_bytes()).hexdigest(),
                scope='Repeated same 64 divisor-rich families, 512 invocations per run; isolated physical cores; no coverage credit')
    (args.out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

if __name__=='__main__':main()
