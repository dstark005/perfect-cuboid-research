#!/usr/bin/env python3
"""Matched exact-label benchmark on frozen controls outside the training plan."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import time

import label_backend as b

BASE=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend',choices=['python','native_cpu','gpu'],required=True)
    p.add_argument('--binary',type=Path,default=BASE/'bin/exact_nearmiss_sm86')
    p.add_argument('--manifest',type=Path,default=BASE/'audit/benchmark_manifest.json')
    p.add_argument('--reference',type=Path)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--workers',type=int,default=8);p.add_argument('--cores')
    p.add_argument('--device',type=int,default=0)
    args=p.parse_args();args.output_dir.mkdir(parents=True,exist_ok=False)
    manifest=json.loads(args.manifest.read_text());xs=[int(v) for v in manifest['inputs']]
    if manifest['kernel_sha256']!=b.KERNEL_SHA:raise ValueError('Benchmark kernel pin mismatch')
    if len(xs)!=256 or len(set(xs))!=len(xs):raise ValueError('Expected256unique frozen benchmark controls')
    reference=None
    if args.reference:
        reference=json.loads(args.reference.read_text())
        if reference['status']!='PASS' or reference['benchmark_manifest_sha256']!=digest(args.manifest):
            raise ValueError('Reference identity/status mismatch')
    elif args.backend!='python':raise ValueError('A pinned Python reference is required for native benchmark validation')
    def candidate(x,result):
        value=dict(status='CANDIDATE_PENDING',origin='fleet_benchmark',sampled_x=str(x),result=result,
            benchmark_manifest_sha256=digest(args.manifest),coverage_credit=False)
        try:b.durable_json(BASE/'CANDIDATE_HALT.json',value)
        finally:
            b.durable_json(args.output_dir/'BENCHMARK.CANDIDATE_FOUND.json',value)
        raise b.CandidateFound(x,result)
    cores=[int(v) for v in args.cores.split(',')] if args.cores else None
    if cores:os.sched_setaffinity(0,set(cores))
    diagnostics={};start=time.monotonic()
    results=b.evaluate_batch(xs,args.backend,binary=args.binary,workers=args.workers,cores=cores,device=args.device,
        candidate_callback=candidate,diagnostics=diagnostics,context_dir=args.output_dir/'native_contexts')
    wall=time.monotonic()-start
    semantics=[b.semantic_sha(result) for result in results]
    if any(not v.get('complete') or v.get('verified_candidates') for v in results):raise ValueError('Incomplete/candidate benchmark cannot pass')
    pairs=sum(v['counts']['pairs_total'] for v in results)
    status='PASS' if reference is None or semantics==reference['semantic_sha256'] else 'MISMATCH'
    with gzip.open(args.output_dir/'control_results.jsonl.gz','wt') as f:
        for result in results:f.write(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
    report=dict(status=status,at=time.time(),backend=args.backend,inputs=len(results),physical_pairs=pairs,
        wall_seconds=wall,diagnostics=diagnostics,workers=args.workers,cores=cores,device=args.device,
        benchmark_manifest_sha256=digest(args.manifest),kernel_sha256=b.KERNEL_SHA,
        adapter_sha256=digest(b.__file__),harness_sha256=digest(__file__),
        binary_sha256=digest(args.binary) if args.backend!='python' else None,
        semantic_sha256=semantics,reference_sha256=digest(args.reference) if args.reference else None,
        reference_comparisons=len(semantics) if reference else 0,
        scope='Frozen non-training controls, including host preparation/startup/transfers/annotation; excludes production persistence and NN work.')
    b.durable_json(args.output_dir/'RESULT.json',report)
    print(json.dumps({k:v for k,v in report.items() if k not in ('semantic_sha256',)}),flush=True)
    if status!='PASS':raise SystemExit(2)


if __name__=='__main__':main()
