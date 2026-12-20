#!/usr/bin/env python3
"""Bounded CPU scaling controls, not 44 distinct new coverage families."""
import argparse
import datetime as dt
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import queue
import resource
import time

from body_search import run_task


def worker(cpu,exponent,seconds,out):
    os.sched_setaffinity(0,{cpu})
    os.setpriority(os.PRIO_PROCESS,0,max(10,os.getpriority(os.PRIO_PROCESS,0)))
    task={'id':f'benchmark_e{exponent}_cpu{cpu}',
          'factors':[[1009,exponent],[1013,exponent],[1021,exponent]],
          '_deadline_epoch':time.time()+seconds,'sample_limit':1}
    result=run_task(task)
    result['cpu']=cpu
    result['peak_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    out.put(result)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=44)
    ap.add_argument('--exponent',type=int,default=8)
    ap.add_argument('--seconds',type=float,default=90)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    assert 1<=args.workers<=44 and args.seconds<=120 and not args.output.exists()
    ctx=mp.get_context('spawn');out=ctx.Queue();children=[]
    start=time.monotonic();results=[]
    for cpu in range(args.workers):
        p=ctx.Process(target=worker,args=(cpu,args.exponent,args.seconds,out))
        p.start();children.append(p)
    try:
        for _ in children:
            results.append(out.get(timeout=args.seconds+30))
    finally:
        for p in children:
            p.join(timeout=3)
            if p.is_alive():p.terminate();p.join(timeout=3)
            if p.is_alive():p.kill();p.join(timeout=3)
    elapsed=time.monotonic()-start
    results.sort(key=lambda r:r['cpu'])
    signatures={json.dumps(r['counters'],sort_keys=True) for r in results}
    complete=all(r['status']=='COMPLETE' for r in results)
    if complete and len(signatures)!=1:
        raise RuntimeError('Identical arithmetic controls returned different counters')
    receipt={
        'status':'COMPLETE_IDENTICAL_CONTROLS' if complete else 'TIMED_PARTIAL_COST_CONTROL',
        'utc':dt.datetime.now(dt.timezone.utc).isoformat(),
        'source_sha256':hashlib.sha256(Path(__file__).with_name('body_search.py').read_bytes()).hexdigest(),
        'workers':args.workers,'exponent':args.exponent,'elapsed_seconds':elapsed,
        'sum_quadratics':sum(r['counters'].get('quadratics_evaluated',0) for r in results),
        'sum_quadratics_per_wall_second':sum(r['counters'].get('quadratics_evaluated',0) for r in results)/elapsed,
        'max_worker_rss_kib':max(r['peak_rss_kib'] for r in results),
        'unique_cofactor_controls':1,'new_coverage_credit_claimed':False,
        'identical_complete_counters':len(signatures)==1 if complete else None,
        'results':results,
    }
    args.output.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='results'},indent=2),flush=True)


if __name__=='__main__':main()
