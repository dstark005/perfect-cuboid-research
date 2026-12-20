#!/usr/bin/env python3
"""One device per invocation; root-only GPU tests, never production receipts."""
import json,sys
from gpu_review import Review,STAGE

ident=sys.argv[1]
r=Review('final_v6_wide_'+ident+'_20')
arch='sm61' if ident=='p600' else 'sm70'
binary=str(STAGE/'code/cpu_hybrid_v6_1q_final'/('campaign_cpu_hybrid_1q_home8_'+arch))
r.run(binary,3,1,['--selftest'],label='wide native selftest')
r.run(binary,834833040166125,1,label='wide maximum-cardinality natural input')
count=4000000 if ident=='p600' else 20000000
for x in (125000000000001,500000000000001,1000000000000001-2*count):
    for repeat in range(2):r.run(binary,x,count,label=f'wide capacity throughput repeat {repeat}')
(r.folder/'acceptance.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),campaign_coverage_credited=0),indent=2)+'\n')
