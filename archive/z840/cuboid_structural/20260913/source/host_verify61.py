#!/usr/bin/env python3
"""Exact host-port controls and bounded 1/8/24-CPU scaling on identical jobs."""
from concurrent.futures import ThreadPoolExecutor
import argparse, hashlib, json, os, subprocess, time
from pathlib import Path
import balanced_search

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--native',type=Path,required=True);ap.add_argument('--plan',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();args.out.mkdir(exist_ok=False)
    def call(job,audit=False,cpu=4):
        cmd=['taskset','-c',str(cpu),str(args.native),'--factors',','.join(f'{p}:{e}' for p,e in job['factors']),
             '--lo',str(job['lo']),'--hi',str(job['hi']),'--canonical','--candidate-log',str(args.out/'VERIFIED_CANDIDATES.jsonl')]
        if audit:cmd.append('--audit')
        start=time.perf_counter();child=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
        if child.returncode==42 or 'VERIFIED_CANDIDATE' in child.stdout+child.stderr:
            (args.out/'CANDIDATE_CAPTURE.json').write_text(json.dumps(dict(command=cmd,stdout=child.stdout,stderr=child.stderr)))
            raise RuntimeError('verified-candidate indication; review before any launch')
        if child.returncode:raise RuntimeError(child.stdout+child.stderr)
        return json.loads(child.stdout),time.perf_counter()-start
    selection=json.loads(args.plan.read_text());jobs=selection['jobs']
    controls=[]
    for fs,lo,hi in [([(3,1),(7,1)],3,29), ([(3,1),(5,1),(7,1)],3,148),
                      ([(3,1),(7,1),(11,1)],3,326), ([(3,2),(5,1),(7,1)],40,445)]:
        controls.append(dict(factors=fs,lo=lo,hi=hi))
    controls+=[j for j in jobs if j['m'] in selection['recommended_exact_python_control_m']]
    for job in controls:
        expected=balanced_search.search(job['factors'],lo=job['lo'],hi=job['hi'],canonical=True,audit=True)
        native,_=call(job,True)
        for key in ('domain','counts','audit','hits'):
            assert native[key]==json.loads(json.dumps(expected[key])),key
    heavy=jobs
    assert len(heavy)==64
    cpu_list=[v for pair in zip(range(4,16),range(26,38)) for v in pair]
    runs=[];reference=None
    for workers in (1,24):
        t=time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results=list(pool.map(lambda pair:call(pair[1],False,cpu_list[pair[0]%workers]),enumerate(heavy)))
        elapsed=time.perf_counter()-t
        signatures=[dict(domain=r['domain'],counts=r['counts'],hits=r['hits']) for r,_ in results]
        if reference is None:reference=signatures
        assert signatures==reference
        row={'workers':workers,'jobs':len(heavy),'elapsed_seconds':elapsed,
             'endpoint_pair_slots':sum(j['A_pair_slots'] for j in heavy),
             'sum_native_seconds':sum(r['seconds'] for r,_ in results)}
        runs.append(row);print(json.dumps(row),flush=True)
    result={'status':'EXACT_HOST_PORT_AND_SCALING_PASS','control_count':len(controls),'runs':runs,
            'native_sha256':hashlib.sha256(args.native.read_bytes()).hexdigest(),
            'sample_m':[j['m'] for j in heavy],'scope':'identical 64 heavy structural jobs; not full sweep throughput'}
    (args.out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()

