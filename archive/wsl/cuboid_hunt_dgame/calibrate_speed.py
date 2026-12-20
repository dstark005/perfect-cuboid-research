#!/usr/bin/env python3
"""Measure exact-search work per core-second on this machine for given programs (same seed, same budget)."""
import json,sys,time
lab,binary,rathbun_path,cpus,progs_path,budget=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],float(sys.argv[6])
sys.path.insert(0,lab)
from evolve_proposer import Evaluator
rathbun=set((k[0],tuple(int(v) for v in k[1])) for k in json.load(open(rathbun_path)))
ev=Evaluator(binary,[int(c) for c in cpus.split(',')],rathbun,10**7,10**10,budget,30_000_000)
out=[]
for code in json.load(open(progs_path)):
    t=time.time();fit,info=ev.evaluate(code,seed=12345,core_seconds=budget)
    out.append({'fit':fit,'edges':info['edges'],'core_seconds':info['core_seconds'],'edges_per_core_second':info['edges']/info['core_seconds'],'wall':round(time.time()-t,1)})
for k in ev.kernels:k.kill()
print(json.dumps(out))
