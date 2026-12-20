#!/usr/bin/env python3
"""Matched one-core auxiliary comparison. Caller holds exclusive CPU lock."""
import argparse,hashlib,json,math,pathlib,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=pathlib.Path,required=True)
    ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--target-seconds',type=float,default=.3)
    ap.add_argument('--rounds',type=int,default=3);ap.add_argument('--inputs',nargs='*',default=['rathbun_body_failure','rathbun_face_failure','rathbun_edge_failure','peschmann_large'])
    a=ap.parse_args();assert .05<=a.target_seconds<=2 and 1<=a.rounds<=9
    if a.output.exists():raise ValueError('fresh benchmark output path required')
    m=json.loads(a.manifest.read_text());assert m['status']=='COMPILED' and not m['sanitized']
    item=next(v for v in m['builds'] if pathlib.Path(v['binary']).name=='auxiliary_check');exe=pathlib.Path(item['binary'])
    assert sha(exe)==item['binary_sha256'];im=json.loads((HERE/'inputs/manifest.json').read_text())['inputs']
    raw=a.output.with_suffix('.raw.jsonl');raw.parent.mkdir(parents=True,exist_ok=True)
    result={'status':'INCOMPLETE','binary':str(exe),'binary_sha256':sha(exe),'bundle':m['bundle_sha256'],
            'mode_semantics':'Every check repeats six-length validation and norm preparation. Input parse/table setup charged once in cold totals; steady per-record figures include validation. No production coverage.',
            'target_seconds':a.target_seconds,'rows':[]}
    def run(name,mode,repeats,label):
        dataset=im[name];assert sha(pathlib.Path(dataset['input']))==dataset['sha256']
        cmd=[str(exe),'--input',dataset['input'],'--mode',mode,'--prime-bound','131','--repeat',str(repeats),'--candidate-log',str(a.output.with_suffix('.VERIFIED_CANDIDATES.jsonl'))]
        start=time.monotonic();p=subprocess.run(cmd,capture_output=True,text=True,timeout=60);wall=time.monotonic()-start
        with raw.open('a') as f:f.write(json.dumps(dict(command=cmd,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,process_seconds=wall))+'\n')
        if p.returncode==42:raise RuntimeError('VERIFIED CANDIDATE preserved; stop benchmarks and independently verify')
        if p.returncode:raise RuntimeError('incomplete native check; raw output preserved')
        lines=p.stdout.splitlines();assert len(lines)==1;row=json.loads(lines[0]);assert row['status']=='complete'
        assert row['input_records']==dataset['records'] and row['checked']==dataset['records']*repeats and row['rejected']==row['checked'] and row['coverage_credited']==0
        row.update(dataset=name,label=label,process_seconds=wall,input_sha256=dataset['sha256'])
        row['nanoseconds_per_check']=row['search_thread_cpu_seconds']*1e9/row['checked'];return row
    for name in a.inputs:
        pilot=run(name,'direct',1,'repetition pilot');result['rows'].append(pilot)
        repeats=max(1,min(10000,math.ceil(a.target_seconds/max(pilot['search_thread_cpu_seconds'],1e-5))))
        for repetition in range(a.rounds):
            modes=['direct','gcd','p2','combined'];modes=modes if repetition%2==0 else modes[::-1]
            checksum=None
            for mode in modes:
                row=run(name,mode,repeats,'matched round'+str(repetition));result['rows'].append(row)
                if checksum is None:checksum=row['checksum_fnv64']
                assert row['checksum_fnv64']==checksum,'different evaluated record domain'
    result['status']='PASS';result['script_sha256']=sha(pathlib.Path(__file__))
    assert sha(exe)==item['binary_sha256'];a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',output=str(a.output),runs=len(result['rows']))))
if __name__=='__main__':main()
