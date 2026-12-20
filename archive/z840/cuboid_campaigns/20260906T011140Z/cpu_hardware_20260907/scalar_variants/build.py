#!/usr/bin/env python3
"""Sequential one-process builds. Run under capped.sh1; no benchmark execution."""
from pathlib import Path
import hashlib,json,subprocess,time
HERE=Path(__file__).resolve().parent
manifest=json.loads((HERE/'source_manifest.json').read_text())
builds=[]
for architecture in ['generic','broadwell','tigerlake']:
 for variant in manifest['variants']:
  output=HERE/variant/('driver_'+architecture)
  assert not output.exists()
  flags=['-O3','-std=c++17','-DNDEBUG','-pthread']
  if architecture!='generic':flags+=['-march='+architecture]
  argv=['g++',*flags,'-I',str(HERE/variant),'-DHARDWARE_VARIANT="'+variant+'"',str(HERE/'driver.cpp'),'-o',str(output)]
  start=time.monotonic()
  with output.with_suffix('.compile.stdout').open('x') as out,output.with_suffix('.compile.stderr').open('x') as err:
   result=subprocess.run(argv,stdout=out,stderr=err,timeout=60)
  assert result.returncode==0,(variant,architecture,result.returncode)
  builds.append(dict(variant=variant,architecture=architecture,argv=argv,seconds=time.monotonic()-start,
                     binary=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest()))
  print(json.dumps({'built':variant,'architecture':architecture}),flush=True)
report=dict(status='COMPILE_PASS',GPU_executed=False,sequential=True,CPU_memory_cap='1GiB outer capped.sh',
            compiler=subprocess.run(['g++','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0],
            driver_sha256=hashlib.sha256((HERE/'driver.cpp').read_bytes()).hexdigest(),builds=builds)
with (HERE/'build_manifest.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
