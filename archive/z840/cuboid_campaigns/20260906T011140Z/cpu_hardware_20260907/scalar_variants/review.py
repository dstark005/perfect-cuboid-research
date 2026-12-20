#!/usr/bin/env python3
"""Bounded arithmetic and small exact-geometry controls, not throughput runs."""
from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
manifest=json.loads((HERE/'build_manifest.json').read_text())
OUT=HERE/'controls';OUT.mkdir(exist_ok=False)
results=[];expected=None
for build in manifest['builds']:
 binary=Path(build['binary']);assert hashlib.sha256(binary.read_bytes()).hexdigest()==build['sha256']
 key=build['variant']+'_'+build['architecture']
 record=dict(variant=build['variant'],architecture=build['architecture'],binary_sha256=build['sha256'])
 for mode,args in [('arithmetic',['--controls']),('geometry',['--input',str(HERE/'small_controls.txt'),'--body-min','0','--audit','--rows','--candidate-log',str(OUT/(key+'.candidate.jsonl'))])]:
  run=subprocess.run([str(binary),*args],capture_output=True,text=True,timeout=20)
  (OUT/(key+'.'+mode+'.stdout')).write_text(run.stdout);(OUT/(key+'.'+mode+'.stderr')).write_text(run.stderr)
  assert run.returncode==0,(key,mode,run.returncode)
  assert not any(s.startswith('P ') for s in run.stdout.splitlines()),'unexpected candidate; inspect preserved raw output'
  lines=run.stdout.splitlines();summary=json.loads(lines[-1])
  if mode=='arithmetic':assert summary['status']=='PASS'
  else:
   assert summary['hits']==0 and summary['jobs']==5 and len(lines)==6
   exact={k:v for k,v in summary.items() if k not in ('variant','seconds','thread_cpu_seconds','process_cpu_seconds')}
   result=(lines[:-1],exact)
   if expected is None:expected=result
   assert result==expected,(key,'geometry differs')
  record[mode]=summary
 results.append(record)
report=dict(status='PASS',scope='15 local ISA-compatible binaries; bounded arithmetic and five small audited fixed inputs; not timed capacity',
            arithmetic_cases_per_binary=dict(modmul=100000,modpow=2216,independent_small_primes=5000,factor=6),
            geometry_inputs=[105,117,231,315,945],all_exact_geometry_rows_equal=True,GPU_executed=False,
            source_manifest_sha256=hashlib.sha256((HERE/'source_manifest.json').read_bytes()).hexdigest(),results=results)
with (HERE/'review.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k!='results'}),flush=True)
