#!/usr/bin/env python3
import os,sys,json,subprocess
from pathlib import Path
if len(sys.argv)==2:
 plan=json.loads(Path(sys.argv[1]).read_text()); procs=[]
 for d in plan['devices']:
  env=dict(os.environ,CUBOID_TEST_GPU_UUID=d['uuid'])
  with Path(plan['stage'],'bench','final_'+d['id']+'.console').open('xb',buffering=0) as f:
   p=subprocess.Popen(['systemd-run','--user','--scope','--quiet','-p','MemoryMax=1G','-p','MemorySwapMax=0','-p','RuntimeMaxSec=1800','python3',__file__,sys.argv[1],d['id']],stdout=f,stderr=subprocess.STDOUT,env=env)
  procs.append((d['id'],p))
 result={k:p.wait() for k,p in procs};Path(plan['stage'],'bench','home_accept_complete.json').write_text(json.dumps(result)+'\n');print(result);sys.exit(int(any(result.values())))
from gpu_review import Review,controls,probes
plan=json.loads(Path(sys.argv[1]).read_text());d=next(d for d in plan['devices'] if d['id']==sys.argv[2]);r=Review('final_'+d['id'])
controls(r,[d['candidate']])
# Full internal batch plus a partial batch must preserve every planted record.
previous=None
for early in (0,1):
 row,out,_=r.run(d['candidate'],117,(1<<22)+7,['--early-cpu',early,'--plant',117,244,0],label=f'full-partial positive early{early}')
 assert row['probes']
 if previous is not None:assert probes(out)==previous
 previous=probes(out)
for x in (33500000000001,50000000000001-2*d['count']):
 for rep in range(2):
  for k in ('baseline','candidate') if rep==0 else ('candidate','baseline'):
   r.run(d[k],x,d['count'],[] if k=='baseline' else ['--overlap-metrics',1],label=f'{k} rep{rep}')
Path(r.folder,'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
