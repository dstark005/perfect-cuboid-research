#!/usr/bin/env python3
"""Root GPU-only comparisons after paused/drained workers; no ledger credit."""
import argparse,importlib.util,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--review-file',required=True);p.add_argument('--binary',required=True);p.add_argument('--uuid',required=True);p.add_argument('--tag',required=True);a=p.parse_args()
spec=importlib.util.spec_from_file_location('review',a.review_file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.STAGE=Path(__file__).resolve().parent;m.UUID=a.uuid
(m.STAGE/'bench').mkdir(exist_ok=True)
r=m.Review(a.tag)
r.run(a.binary,33200000000001,8000000,['--cpu-threads',0],label='GPU-only warmup')
for repeat in range(3):
 for x in (25240169579625,24938113575375,22563055139625,100179964819935):
  r.run(a.binary,x,1,['--cpu-threads',0],label=f'GPU-only fixed-x repeat {repeat}')
for x in (33200000000001,49999999475713):
 for repeat in range(3):r.run(a.binary,x,65536,['--cpu-threads',0],label=f'GPU-only CPU-matched interval repeat {repeat}')
 for repeat in range(2):r.run(a.binary,x,8000000,['--cpu-threads',0],label=f'GPU-only bulk interval repeat {repeat}')
(r.folder/'complete.json').write_text(json.dumps(dict(status='PASS',CPU_helper_threads=0,runs=len(r.rows),coverage_credited=0),indent=2)+'\n')
