#!/usr/bin/env python3
import json,sys
from gpu_review import Review,STAGE
tag,b=sys.argv[1:];r=Review('wide_defaults_'+tag)
r.run(b,3,1,['--selftest'],label='final default residue selftest')
for x in (125000000000001,500000000000001,999999992000001):r.run(b,x,4000000,['--overlap-metrics',1],label='final wide defaults confirmation')
(r.folder/'complete.json').write_text(json.dumps(dict(status='PASS',runs=len(r.rows),coverage_credited=0))+'\n')
