#!/usr/bin/env python3
import json
from gpu_review import Review,STAGE,controls,probes
r=Review('final_5070ti');b=str(STAGE/'code/engine/campaign_scalar_zen5_c6144_sm120')
controls(r,[b])
reference=None
for look in (0,1):
 row,out,_=r.run(b,117,(1<<22)+7,['--lookahead',look,'--plant',117,244,0],label=f'full-partial positive look{look}')
 assert row['probes']
 if reference is not None:assert probes(out)==reference
 reference=probes(out)
for x in (33550000000001,49999800000001):
 for rep in range(2):r.run(b,x,100000000,['--overlap-metrics',1],label=f'final100M rep{rep}')
(r.folder/'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
