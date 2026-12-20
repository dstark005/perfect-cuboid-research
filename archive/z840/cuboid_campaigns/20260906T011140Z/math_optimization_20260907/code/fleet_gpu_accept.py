#!/usr/bin/env python3
"""Root-authorized acceptance for one idle GPU; preserves every raw result."""
import argparse,json,os,statistics
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('--id',required=True);ap.add_argument('--uuid',required=True)
ap.add_argument('--arch',choices=('sm61','sm70','sm120'),required=True)
ap.add_argument('--baseline',required=True);ap.add_argument('--phase',choices=('screen','final'),required=True)
ap.add_argument('--count',type=int,required=True)
ap.add_argument('--profile',choices=('release_prime','release_tables'),default='release_prime')
a=ap.parse_args();os.environ['CUBOID_TEST_GPU_UUID']=a.uuid
from gpu_review import Review,STAGE,controls
r=Review(a.id+'_'+a.phase)
def binary(name):return str(STAGE/'code/builds'/(name+'_'+a.arch)/('campaign_'+name+'_'+a.arch))
selected=binary(a.profile)
if a.phase=='screen':
    names=[a.baseline,*[binary(name) for name in ('fleet_prime','fleet_endpoints','fleet_tables','fleet_all')]]
    controls(r,names[1:])
    r.run(a.baseline,38000000000001,a.count,label='warmup')
    for start in (38000000000001,50000000000001-2*a.count):
        for rep in range(2):
            for exe in names if rep%2==0 else reversed(names):
                r.run(exe,start,a.count,label='matched repeat '+str(rep))
else:
    if a.profile=='release_tables':
        r.run(str(STAGE/'tables/build01/test_device_sm_70'),0,None,label='native table device control',expect_summary=False)
    controls(r,[selected])
    # Covers a complete B22 internal batch and a partial tail with a positive record.
    reference=None
    for look in (0,1):
        row,out,err=r.run(selected,117,(1<<22)+7,['--lookahead',look,'--plant',117,244,0],label='full-partial positive look'+str(look))
        assert row['probes']
        if reference is not None:assert row['probes']==reference
        reference=row['probes']
    r.run(a.baseline,38000000000001,min(a.count,20000000),label='warmup')
    for start in (38000000000001,50000000000001-2*a.count):
        for rep in range(2):
            for exe in ([a.baseline,selected] if rep%2==0 else [selected,a.baseline]):
                r.run(exe,start,a.count,label='matched repeat '+str(rep))
    if a.profile=='release_tables':
        for flag in (0,1):
            r.run(selected,38000000000001,a.count,['--factor-label',flag],label='table runtime flag '+str(flag))
    wide=binary(a.profile+'_1q')
    r.run(wide,3,1,['--selftest'],label='wide residue selftest')
    for x in (100179964819935,152125131763605,398065729532861,834833040166125,999999999999999):
        r.run(wide,x,1,label='wide natural/capacity input')
    x=834833040166125;y=(x*x-1)//2;z=3*(y//4);c=5*(y//4)
    row,_,_=r.run(wide,x,1,['--mode',2,'--plant',x,z%(1<<64),z>>64,c%(1<<64),c>>64],label='wide giant positive')
    assert (x,min(y,z),max(y,z),c) in row['probes']
groups={}
for row in r.rows:
    if row['label'].startswith('matched'):
        groups.setdefault(str(row['start']),{}).setdefault(row['name'],[]).append(row)
summary={}
for start,items in groups.items():
    summary[start]={}
    old=statistics.median(x['seconds'] for x in items[a.baseline])
    for exe,rows in items.items():
        t=statistics.median(x['seconds'] for x in rows)
        summary[start][exe]=dict(native_median=t,process_median=statistics.median(x['process_seconds'] for x in rows),
            native_range=[min(x['seconds'] for x in rows),max(x['seconds'] for x in rows)],speedup_vs_baseline=old/t,
            binary_sha256=rows[0]['binary_sha256'])
result=dict(status='PASS',device_id=a.id,phase=a.phase,architecture=a.arch,summary=summary,
            all_runs=len(r.rows),coverage_credited=0)
(r.folder/'complete.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
