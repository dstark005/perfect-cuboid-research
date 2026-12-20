#!/usr/bin/env python3
"""Read-only fleet packet; candidate channels survive ordinary status failures."""
import argparse,json,os,sqlite3,subprocess
from pathlib import Path
import packed_worker as pw
BASE=Path(__file__).resolve().parents[1]

def props(unit):
 p=subprocess.run(['systemctl','--user','show',unit,'--property=ActiveState,SubState,MainPID,ControlPID,ControlGroup,Result,ExecMainStatus,InvocationID'],capture_output=True,text=True,check=True,timeout=15)
 d=dict(s.split('=',1) for s in p.stdout.splitlines() if '=' in s)
 if unit.endswith('.timer'):
  d.setdefault('MainPID','0');d.setdefault('ControlPID','0')
 cg=d.get('ControlGroup');root=Path('/sys/fs/cgroup')/cg.lstrip('/') if cg else None
 files=sorted(set([root/'cgroup.procs',*root.glob('**/cgroup.procs')])) if root and root.exists() else []
 d['cgroup_pids']=sorted({int(x) for f in files for x in f.read_text().split()})
 events=dict(line.split() for line in (root/'cgroup.events').read_text().splitlines()) if root and (root/'cgroup.events').exists() else {}
 d['cgroup_populated']=int(events.get('populated','0'));return d

def candidate_paths(base):
 """Prune ordinary data; include raw native and training persistence fallbacks."""
 base=Path(base);paths=[]
 if (base/'CANDIDATE_HALT.json').exists():paths.append(base/'CANDIDATE_HALT.json')
 for directory,dirs,files in os.walk(base/'work'):
  dirs[:]=[d for d in dirs if d not in {'bundles','mirror','numeric','models','rows','edges','assets','archive'}]
  p=Path(directory)
  for name in files:
   if name in {'HALT.json','CANDIDATE_HALT.json'} or (name.endswith('.json') and
       ((p.name=='outbox' and name.startswith('candidate-')) or 'candidate_inbox' in p.name or p.name in {'candidate_raw','candidate_normalized'})):
    paths.append(p/name)
 return sorted(set(paths))

def candidate_log_records(base):
 """Bounded-memory scan of small owned logs, including all-write-failure fallback."""
 found={};errors={};base=Path(base)
 markers=('URGENT_FLEET_CANDIDATE ','URGENT_QUADRILLION_CANDIDATE ',
          'URGENT_ADAPTER_CANDIDATE_PERSISTENCE_FAILURE ')
 for path in [base/'work/training.log',*sorted((base/'work').glob('worker-*.log'))]:
  if not path.exists():continue
  try:
   with path.open('rb') as file:
    while True:
     offset=file.tell();line=file.readline(16<<20)
     if not line:break
     for marker in markers:
      at=line.find(marker.encode())
      if at<0:continue
      key=str(path.relative_to(base))+':byte'+str(offset)
      try:found[key]=json.loads(line[at+len(marker):])
      except Exception:errors[key]='Malformed urgent candidate log payload retained at source'
      break
  except Exception as exc:errors[str(path.relative_to(base))]=type(exc).__name__
 return found,errors

def hold_snapshot(instance,status):
 """Read the original HOLD plus its uncredited DB row; no recovery or writes."""
 if status.get('status')!='HOLD':return {}
 path=instance/'HOLD.json'
 if path.stat().st_size>1<<20:raise ValueError('Oversized HOLD provenance')
 raw=path.read_bytes();hold=json.loads(raw)
 db=sqlite3.connect((instance/'checkpoint.sqlite3').resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
 try:
  db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
  row=db.execute('select * from cohorts where cohort_index=?',(hold['cohort_index'],)).fetchone()
  identity=json.loads(db.execute("select value from meta where key='identity_json'").fetchone()[0])
 finally:db.close()
 artifacts=[]
 for item in [path,instance/'holds'/f"cohort-{hold['cohort_index']:08d}.json.gz",instance/'native_contexts'/f"cohort-{hold['cohort_index']:08d}"]:
  if item.exists():artifacts.append(dict(path=str(item.relative_to(instance)),kind='directory' if item.is_dir() else 'file',retained=True))
 return dict(hold_report=hold,hold_file_sha256=__import__('hashlib').sha256(raw).hexdigest(),
  hold_report_canonical_sha256=pw.digest(hold),held_cohort=dict(row) if row else None,held_identity=identity,held_artifacts=artifacts)

def packet(workers,cursors):
 r={'workers':{},'candidates':{},'candidate_errors':{},'errors':{},'stage_halt':(BASE/'CANDIDATE_HALT.json').exists()}
 for p in candidate_paths(BASE):
  rel=str(p.relative_to(BASE))
  try:
   if p.stat().st_size>16<<20:raise ValueError('Candidate artifact exceeds transfer cap; preserved at source')
   r['candidates'][rel]=json.loads(p.read_text())
  except Exception as exc:r['candidate_errors'][rel]=type(exc).__name__+': '+str(exc)
 logs,errors=candidate_log_records(BASE);r['candidates'].update(logs);r['candidate_errors'].update(errors)
 for w in workers:
  try:
   if not pw.SAFE_NAME.fullmatch(w['id']):raise ValueError('Unsafe worker ID')
   instance=BASE/'work/workers'/w['id'];s={}
   if (instance/'status.json').exists():s.update(json.loads((instance/'status.json').read_text()))
   s.update(pw.read_status(instance));s.update(hold_snapshot(instance,s))
   if s.get('status') in {'HOLD','CANDIDATE','CANDIDATE_PENDING'}:s['phase']=s['status']
   s['unit']=props(w['unit']);s['exports']=pw.read_exports(instance,cursors.get(w['id'],0),limit=10000) if (instance/'checkpoint.sqlite3').exists() else []
   r['workers'][w['id']]=s
  except Exception as exc:r['errors'][w['id']]=type(exc).__name__+': '+str(exc)
 try:
  smi='/usr/lib/wsl/lib/nvidia-smi' if Path('/usr/lib/wsl/lib/nvidia-smi').exists() else 'nvidia-smi'
  p=subprocess.run([smi,'--query-gpu=index,uuid,name,utilization.gpu,memory.used,memory.total,temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=10)
  r['gpus']=p.stdout.strip().splitlines()
 except Exception as exc:r['gpus']=[];r['telemetry_error']=type(exc).__name__
 return r

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--request',required=True);args=a.parse_args();req=json.loads(args.request);print(json.dumps(packet(req['workers'],req['cursors'])))
