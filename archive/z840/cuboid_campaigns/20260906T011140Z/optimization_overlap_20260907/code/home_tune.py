#!/usr/bin/env python3
import os,sys,json,subprocess
from pathlib import Path
if len(sys.argv)==2:
 plan=json.loads(Path(sys.argv[1]).read_text()); procs=[]
 for d in plan['devices']:
  env=dict(os.environ,CUBOID_TEST_GPU_UUID=d['uuid'])
  with Path(plan['stage'],'bench','tune_'+d['id']+'.console').open('xb',buffering=0) as f:
   p=subprocess.Popen(['systemd-run','--user','--scope','--quiet','-p','MemoryMax=1G','-p','MemorySwapMax=0','-p','RuntimeMaxSec=1200','python3',__file__,sys.argv[1],d['id']],stdout=f,stderr=subprocess.STDOUT,env=env)
  procs.append((d['id'],p))
 result={k:p.wait() for k,p in procs};Path(plan['stage'],'bench','home_tune_complete.json').write_text(json.dumps(result)+'\n');print(result);sys.exit(int(any(result.values())))
from gpu_review import Review
plan=json.loads(Path(sys.argv[1]).read_text());d=next(d for d in plan['devices'] if d['id']==sys.argv[2]);r=Review('tune_'+d['id']);b=plan['binaries']['b22']
flags=['--early-cpu',1,'--lookahead',0,'--overlap-metrics',1]
configs=[(8,8192),(8,6144),(12,6144),(12,8192),(12,4097)] if d['id']!='p600' else [(8,4097),(4,4097),(6,4097),(8,4097),(8,4097)]
for x in (33500000000001,50000000000001-2*d['count']):
 for rep in range(2):
  for t,c in configs if rep==0 else configs[::-1]:r.run(b,x,d['count'],[*flags,'--cpu-threads',t,'--cpu-cutoff',c],label=f't{t} c{c} rep{rep}')
Path(r.folder,'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
