#!/usr/bin/env python3
"""Remote exact-search worker for the OpenEvolve campaign (runs on workstation; pulls jobs from oe_remote_hub.py on the Z840).

Each job is one judge-v5 run: the candidate program, a seed, the edge band and a core-second budget that the Z840 has
already divided by this machine's measured speed ratio. The hunt256 kernels stay alive between jobs.
usage: oe_remote_worker.py --hub http://192.0.2.1:8805 --name dgame --cpus 2,3,... --lab DIR --binary hunt256
       --rathbun-keys rathbun_keys.json --token-file token --until-file RUN_UNTIL.json
"""
import argparse,json,sys,threading,time,urllib.request
from datetime import datetime
from pathlib import Path


def main():
    ap=argparse.ArgumentParser()
    for k in ('--hub','--name','--cpus','--lab','--binary','--rathbun-keys','--token-file','--until-file'):ap.add_argument(k,required=True)
    a=ap.parse_args();token=Path(a.token_file).read_text().strip()
    sys.path.insert(0,a.lab);sys.path.insert(0,a.lab+'/oe')
    import os
    os.environ.setdefault('CUBOID_OE_LAB',a.lab);os.environ.setdefault('CUBOID_OE_BINARY',a.binary);os.environ.setdefault('CUBOID_OE_RATHBUN',a.rathbun_keys)
    os.environ.setdefault('CUBOID_OE_RUN',a.lab+'/oe_run');os.environ.setdefault('CUBOID_OE_GROUPS','[]')
    os.makedirs(a.lab+'/oe_run',exist_ok=True)
    from evolve_proposer import Evaluator
    rathbun=set((k[0],tuple(int(v) for v in k[1])) for k in json.load(open(a.rathbun_keys)))
    cpus=[int(c) for c in a.cpus.split(',')]
    ev=Evaluator(a.binary,cpus,rathbun,10**7,10**10,60,30_000_000)
    url=lambda p:f"{a.hub}{p}?worker={a.name}&token={token}"

    def ping():
        while True:
            try:urllib.request.urlopen(url('/ping'),timeout=10).read()
            except Exception:pass
            time.sleep(20)
    threading.Thread(target=ping,daemon=True).start()
    log=Path(a.lab)/'oe_remote_worker.jsonl'
    while True:
        try:
            if time.time()>datetime.fromisoformat(json.load(open(a.until_file))['until_utc'].replace('Z','+00:00')).timestamp():
                time.sleep(60);continue
        except Exception:pass
        try:
            r=urllib.request.urlopen(url('/claim'),timeout=20)
            if r.status==204:time.sleep(1);continue
            job=json.loads(r.read())
        except Exception:
            time.sleep(5);continue
        t0=time.time()
        try:
            if job.get('type')=='deployment':
                # judge v6: exact run at hunt scale with the yield model; this machine's speed ratio is already in the budget
                import cuboid_oe_core as core
                fit,info,_,_=core._deployment_local(job['code'],job['seed'],tuple(job['band']),job['core_seconds'],'dgame',cpus,time.time())
            else:
                fit,info=ev.evaluate(job['code'],seed=job['seed'],lo=job['band'][0],hi=job['band'][1],core_seconds=job['core_seconds'])
            out={'id':job['id'],'fit':fit,'info':info if isinstance(info,dict) else None,'error':None if isinstance(info,dict) else str(info)}
        except Exception as e:
            out={'id':job['id'],'fit':None,'info':None,'error':f'worker error: {e!r}'[:400]}
        out['wall_seconds']=round(time.time()-t0,1)
        for attempt in range(5):
            try:
                req=urllib.request.Request(url('/result'),data=json.dumps(out).encode(),headers={'Content-Type':'application/json'},method='POST')
                urllib.request.urlopen(req,timeout=30).read();break
            except Exception:time.sleep(3)
        with open(log,'a') as fh:fh.write(json.dumps({'utc':time.time(),'id':job['id'],'fit':out['fit'],'wall':out['wall_seconds'],
                                                     'edges':(out['info'] or {}).get('edges'),'core_seconds':(out['info'] or {}).get('core_seconds')})+'\n')


if __name__=='__main__':main()
