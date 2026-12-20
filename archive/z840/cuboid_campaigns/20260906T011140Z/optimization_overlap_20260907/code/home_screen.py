#!/usr/bin/env python3
"""Bounded independent GPU experiments. No coverage claims or campaign calls."""
import os,sys,json,subprocess
from pathlib import Path
if len(sys.argv)==2:
 plan=json.loads(Path(sys.argv[1]).read_text()); procs=[]
 for d in plan['devices']:
  env=dict(os.environ,CUBOID_TEST_GPU_UUID=d['uuid'])
  log=Path(plan['stage'])/'bench'/('home_'+d['id']+'.console')
  with log.open('xb',buffering=0) as f:
   p=subprocess.Popen(['systemd-run','--user','--scope','--quiet','-p','MemoryMax=1G','-p','MemorySwapMax=0','-p','RuntimeMaxSec=1800','python3',__file__,sys.argv[1],d['id']],stdout=f,stderr=subprocess.STDOUT,env=env)
  procs.append((d['id'],p))
 result={k:p.wait() for k,p in procs}
 Path(plan['stage'],'bench','home_screen_complete.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));sys.exit(int(any(result.values())))
from gpu_review import Review,controls
plan=json.loads(Path(sys.argv[1]).read_text());d=next(d for d in plan['devices'] if d['id']==sys.argv[2]);r=Review('screen_'+d['id'])
bins=plan['binaries'];flags=['--early-cpu',1,'--lookahead',0,'--overlap-metrics',1]
controls(r,[bins['b22']])
r.run(bins['b20'],33500000000001,d['count'],flags,label='warmup')
configs=[('baseline','baseline',[]),('r1','r1',flags),('r4','r4',flags),('r16','r16',flags),('b20','b20',flags),('b21','b21',flags),('b22','b22',flags),('cut8192','b22',flags+['--cpu-cutoff',8192]),('cut4097','b22',flags+['--cpu-cutoff',4097])]
for x in (33500000000001,50000000000001-2*d['count']):
 for rep in range(2):
  for name,key,f in configs if rep==0 else configs[::-1]:r.run(bins[key],x,d['count'],f,label=f'{name} rep{rep}')
Path(r.folder,'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
