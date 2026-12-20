#!/usr/bin/env python3
"""V3 strided pair coverage against preserved V2; synthetic arrays only."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import time

BASE=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--gpu',action='store_true')
    p.add_argument('--binary',type=Path,default=BASE/'bin/exact_nearmiss_sm86')
    p.add_argument('--old-binary',type=Path,default=BASE.parent/'bin/exact_nearmiss_sm86')
    p.add_argument('--output-dir',type=Path,required=True);args=p.parse_args();args.output_dir.mkdir(parents=True,exist_ok=False)
    rng=random.Random(0x4096128)
    cases=[[i*i for i in range(1,1026)],sorted({rng.randrange(1,1<<222) for _ in range(1100)}),
           [((1<<200)+i)*((1<<20)+3) for i in range(2300)]]
    assert all(len(v)*(len(v)-1)//2>4096*128 for v in cases)
    paths={}
    for version in (2,3):
        path=args.output_dir/f'SYNTHETIC_V{version}.bin'
        with path.open('wb') as f:
            f.write(f'NM224V{version}\0'.encode());f.write(struct.pack('<I',len(cases)))
            for values in cases:
                f.write(struct.pack('<I',len(values)))
                for value in values:f.write(value.to_bytes(28,'little'))
        paths[version]=path
    answers={};commands=[]
    configs=[('v2_cpu',args.old_binary,2,False),('v3_cpu',args.binary,3,False)]
    if args.gpu:configs.append(('v3_gpu',args.binary,3,True))
    for name,binary,version,gpu in configs:
        out=args.output_dir/(name+'.json');cmd=[str(binary.resolve()),'--input',str(paths[version]),'--output',str(out)]
        if not gpu:cmd+=['--cpu-reference','--cpu-threads','8']
        start=time.monotonic();r=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
        (args.output_dir/(name+'.stderr.log')).write_text(r.stderr)
        if r.returncode:raise RuntimeError(r.stderr[-3000:])
        answers[name]=json.loads(out.read_text());commands.append(dict(name=name,seconds=time.monotonic()-start,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest()))
    reference=answers['v2_cpu']['inputs']
    assert all(v['inputs']==reference for v in answers.values())
    assert [v['pairs_processed'] for v in reference]==[len(v)*(len(v)-1)//2 for v in cases]
    report=dict(status='PASS',scope='Arbitrary scaled integer arrays, not cuboid inputs or candidate claims.',
        cases=len(cases),partners=list(map(len,cases)),pairs=[v['pairs_processed'] for v in reference],
        target_comparisons=[v['target_comparisons'] for v in reference],all_pair_counts_exact=True,
        minimum_top3_ties_and_zero_channels_equal=True,stride=4096*128,modes=list(answers),commands=commands,
        device_memory_bytes=answers.get('v3_gpu',{}).get('device_memory_bytes'))
    (args.output_dir/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)


if __name__=='__main__':main()
