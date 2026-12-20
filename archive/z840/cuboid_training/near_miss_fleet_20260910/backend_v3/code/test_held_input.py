#!/usr/bin/env python3
"""Exact held-input comparison, with durable real-candidate preservation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import time

import label_backend as new

BASE=Path(__file__).resolve().parents[1];FLEET=BASE.parent


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--gpu-only',action='store_true');p.add_argument('--x',type=int,default=19187081949931665)
    args=p.parse_args();args.output_dir.mkdir(parents=True,exist_ok=False)
    os.sched_setaffinity(0,{0,2,4,6,8,10,12,14})
    path=FLEET/'code/label_backend.py'
    if hashlib.sha256(path.read_bytes()).hexdigest()!='379b68aa628c68c651ec0e23856b4d4eec939683bc5b44707feabe280e922f58':raise ValueError('V2 adapter changed')
    spec=importlib.util.spec_from_file_location('preserved_v2_adapter',path);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    prepared=new.prepare(args.x);timings={};results={};native={}
    def candidate(x,result):
        value=dict(status='CANDIDATE_PENDING',x=str(x),result=result,origin='held_input_resource_recovery_control',coverage_credit=False)
        try:new.durable_json(FLEET/'CANDIDATE_HALT.json',value)
        finally:new.durable_json(args.output_dir/'CANDIDATE_FOUND.json',value)
        print('URGENT_QUADRILLION_CANDIDATE '+json.dumps(value),flush=True)
        raise new.CandidateFound(x,result)
    configs=[('v3_gpu',new,BASE/'bin/exact_nearmiss_sm86','gpu',1<<30)]
    if not args.gpu_only:configs.append(('v2_cpu8',old,FLEET/'bin/exact_nearmiss_sm86','native_cpu',2<<30))
    for name,module,binary,backend,cap in configs:
        start=time.monotonic()
        answer=module.run_native([prepared],binary,backend,cpu_threads=8,max_work_bytes=cap,candidate_callback=candidate,context_dir=args.output_dir/name)
        module.verify_zero(prepared,answer['inputs'][0],candidate)
        result=module.annotate(prepared,answer['inputs'][0],candidate)
        timings[name]=time.monotonic()-start;results[name]=result;native[name]=answer
        new.durable_json(args.output_dir/(name+'.result.json'),result)
    if len(results)==2 and new.semantic(results['v3_gpu'])!=new.semantic(results['v2_cpu8']):raise AssertionError('Held-input exact semantic mismatch')
    report=dict(status='PASS',x=str(args.x),partners=len(prepared['partners']),pairs=results['v3_gpu']['counts']['pairs_total'],
        compared_modes=list(results),exact_semantics_equal=len(results)==2,seconds=timings,
        old_work_bytes=old.capacity_summary(args.x,prepared['factors'])['native_work_bytes'],
        new_work_bytes=new.capacity_summary(args.x,prepared['factors'])['native_work_bytes'],
        gpu_device_memory_bytes=native['v3_gpu']['device_memory_bytes'],gpu_timings_ms=native['v3_gpu']['timings_ms'],
        kernel_sha256=new.KERNEL_SHA,old_adapter_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        new_adapter_sha256=hashlib.sha256(Path(new.__file__).read_bytes()).hexdigest(),
        scope='Resource recovery correctness comparison only; no automatic original-cohort completion credit.')
    new.durable_json(args.output_dir/'RESULT.json',report);print(json.dumps(report),flush=True)


if __name__=='__main__':main()
