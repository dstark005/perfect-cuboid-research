#!/usr/bin/env python3
import os,sys,json,subprocess
from pathlib import Path
if len(sys.argv)==2:
 plan=json.loads(Path(sys.argv[1]).read_text());procs=[]
 for d in plan['devices']:
  with Path(plan['stage'],'bench','wide_'+d['id']+'.console').open('xb',buffering=0) as f:
   p=subprocess.Popen(['systemd-run','--user','--scope','--quiet','-p','MemoryMax=1G','-p','MemorySwapMax=0','-p','RuntimeMaxSec=1200','python3',__file__,sys.argv[1],d['id']],stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,CUBOID_TEST_GPU_UUID=d['uuid']))
  procs.append((d['id'],p))
 result={k:p.wait() for k,p in procs};Path(plan['stage'],'bench','home_wide_complete.json').write_text(json.dumps(result)+'\n');print(result);sys.exit(int(any(result.values())))
from gpu_review import Review
plan=json.loads(Path(sys.argv[1]).read_text());d=next(d for d in plan['devices'] if d['id']==sys.argv[2]);r=Review('wide_'+d['id']);b=d['wide_candidate']
r.run(b,3,1,['--selftest'],label='wide residue selftest')
for x in (100179964819935,834833040166125,999999999999999):r.run(b,x,1,label='wide natural boundary')
x=834833040166125;y=(x*x-1)//2;z=3*(y//4);c=5*(y//4)
row,_,_=r.run(b,x,1,['--mode',2,'--plant',x,z%(1<<64),z>>64,c%(1<<64),c>>64],label='wide giant positive')
assert (x,min(y,z),max(y,z),c) in row['probes']
count=1000000 if d['id']=='p600' else 8000000
for x in (125000000000001,500000000000001,1000000000000001-2*count):
 for name,exe,args in [('baseline',d['wide_baseline'],[]),('candidate',b,['--overlap-metrics',1]),('higher_cutoff',b,['--cpu-cutoff',16384,'--overlap-metrics',1])]:r.run(exe,x,count,args,label=name)
Path(r.folder,'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
