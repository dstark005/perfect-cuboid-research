#!/usr/bin/env python3
"""Inspect actual primality-machine code; instruction counts are static only."""
from pathlib import Path
import hashlib,json,re,subprocess
HERE=Path(__file__).resolve().parent
OUT=HERE/'assembly';OUT.mkdir(exist_ok=False)
manifest=json.loads((HERE/'build_manifest.json').read_text());rows=[]
for b in manifest['builds']:
 p=Path(b['binary']);assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']
 assembly=subprocess.run(['objdump','-d','-C',str(p)],capture_output=True,text=True,check=True).stdout
 functions=re.split(r'(?m)^([0-9a-f]+ <[^\n]+>:)\n',assembly)
 selected=[]
 for i in range(1,len(functions)-1,2):
  if 'campaign_cpu::radical_raw_prime(unsigned long)' in functions[i]:selected.append(functions[i]+'\n'+functions[i+1])
 assert len(selected)==1,(b['variant'],b['architecture'])
 text=selected[0];key=b['variant']+'_'+b['architecture'];(OUT/(key+'.primality.asm')).write_text(text)
 rows.append(dict(variant=b['variant'],architecture=b['architecture'],binary_sha256=b['sha256'],
  static_umodti3_calls=len(re.findall(r'call\s+.*<__umodti3',text)),
  static_div_instructions=len(re.findall(r'\bdiv[q]?\s',text)),
  static_mulx_instructions=len(re.findall(r'\bmulx\s',text)),
  static_adcx_instructions=len(re.findall(r'\badcx\s',text)),
  static_adox_instructions=len(re.findall(r'\badox\s',text))))
report=dict(scope='Actual standalone primality function disassembly; static instruction counts are not dynamic work or speedups',rows=rows)
with (HERE/'assembly_review.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
print(json.dumps(report,indent=2))
