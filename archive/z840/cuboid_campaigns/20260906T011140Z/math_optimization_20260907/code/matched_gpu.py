#!/usr/bin/env python3
"""One-at-a-time matched GPU/CPU-hybrid experiments with durable exact controls."""
import argparse,json,statistics
from pathlib import Path
from gpu_review import Review,controls

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--tag',required=True)
    ap.add_argument('--binary',action='append',required=True)
    ap.add_argument('--count',type=int,default=50000000)
    ap.add_argument('--repeats',type=int,default=3)
    ap.add_argument('--starts',nargs='+',type=int,default=[33500000000001,38000000000001,49999900000001])
    ap.add_argument('--controls',action='store_true')
    ap.add_argument('--warmup',type=int,default=20000000)
    args=ap.parse_args();r=Review(args.tag)
    binaries=[str(Path(b).resolve()) for b in args.binary]
    if args.controls:controls(r,binaries)
    if args.warmup:r.run(binaries[0],args.starts[0],args.warmup,label='warmup')
    for start in args.starts:
        for rep in range(args.repeats):
            order=binaries if rep%2==0 else list(reversed(binaries))
            for binary in order:r.run(binary,start,args.count,label='matched repeat '+str(rep))
    groups={}
    for row in r.rows:
        if not row['label'].startswith('matched'):continue
        groups.setdefault(str(row['start']),{}).setdefault(row['name'],[]).append(row)
    summary={}
    for start,cohort in groups.items():
        entries={}
        for binary,rows in cohort.items():
            entries[binary]=dict(native_median=statistics.median(z['seconds'] for z in rows),
                native_range=[min(z['seconds'] for z in rows),max(z['seconds'] for z in rows)],
                process_median=statistics.median(z['process_seconds'] for z in rows),
                stages={k:statistics.median(z['stages'][k] for z in rows) for k in rows[0]['stages']},
                binary_sha256=rows[0]['binary_sha256'],runs=len(rows))
        base=entries[binaries[0]]['native_median']
        for entry in entries.values():entry['speedup_vs_first']=base/entry['native_median']
        summary[start]=entries
    result=dict(status='PASS',matched=summary,runs=len(r.rows),coverage_credited=0,
                domain='identical odd-edge windows; controls and timings distinct',
                coordination='caller must hold exclusive /tmp/cuboid-math-20260907-cpu.lock')
    (r.folder/'complete.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

if __name__=='__main__':main()
