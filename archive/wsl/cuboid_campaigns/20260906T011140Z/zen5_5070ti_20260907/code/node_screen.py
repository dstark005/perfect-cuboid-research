#!/usr/bin/env python3
import json
from gpu_review import Review,STAGE,controls
r=Review('screen_5070ti');scalar=str(STAGE/'code/engine/campaign_scalar_zen5_sm120');ifma=str(STAGE/'code/engine_ifma/campaign_ifma_zen5_sm120')
controls(r,[scalar,ifma])
r.run(scalar,33550000000001,20000000,label='warmup')
configs=[('scalar8c4097',scalar,8,4097),('scalar8c6144',scalar,8,6144),('scalar8c8192',scalar,8,8192),('scalar8c16384',scalar,8,16384),('scalar12c4097',scalar,12,4097),('scalar16c4097',scalar,16,4097),('ifma8c4097',ifma,8,4097),('ifma8c8192',ifma,8,8192)]
for x in (33550000000001,49999960000001):
 for rep in range(2):
  for name,b,t,c in configs if rep==0 else configs[::-1]:r.run(b,x,20000000,['--cpu-threads',t,'--cpu-cutoff',c,'--overlap-metrics',1],label=f'{name} rep{rep}')
(r.folder/'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
