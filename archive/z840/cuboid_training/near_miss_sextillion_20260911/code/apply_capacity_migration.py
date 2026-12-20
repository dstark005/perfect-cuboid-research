#!/usr/bin/env python3
"""Audited fleet handoff to the wider native work allowance; never redraw inputs."""
import json
from pathlib import Path
import subprocess
import time
import fleet_admin as f
import migrate_capacity as m
import packed_worker as pw

BASE=f.BASE;AUDIT=BASE/'audit/capacity_migration'
def read(p):return json.loads(Path(p).read_bytes())
def save(p,v):pw.atomic_json(p,v)
def sha(p):return pw.sha_file(p)

def main():
 release_path=BASE/'backend_v2/audit/RELEASE.json';backend=read(release_path)
 assert backend['status']=='VALIDATED' and backend['kernel_unchanged'] and backend['native_binaries_unchanged']
 for item in backend['files']+backend['controls']:
  assert sha(BASE/item['path'])==item['sha256'],item['path']
 controls=read(AUDIT/'controls.json');assert controls['status']=='PASS'
 for rel,h in controls['files'].items():assert sha(BASE/rel if '/' in rel else BASE/'code'/rel)==h,rel
 assert not (AUDIT/'COMPLETE.json').exists(),'Capacity migration already finished'
 plan=m.make_plan();cfg=read(BASE/'deploy/runtime.json');old_release=read(BASE/'audit/collection_release.json')
 assert cfg['release_sha256']==sha(BASE/'audit/collection_release.json')
 for rel,h in old_release['files'].items():assert sha(BASE/rel)==h,rel
 for name,value in [('release_before.json',old_release),('runtime_before.json',cfg)]:
  p=AUDIT/name
  if p.exists():assert read(p)==value
  else:save(p,value)
 paths=list(plan['files'])+['audit/capacity_migration/PLAN.json','backend_v2/audit/RELEASE.json']
 for host in ('home','node'):f.sync_files(host,paths,BASE,f.REMOTE_BASE[host],upload=True,replace=True)
 subprocess.run(['systemctl','--user','stop','cuboid-sextillion-supervisor-20260911.service'],check=True)
 for host in ('local','home','node'):
  units=[w['unit'] for w in cfg['workers'] if w['host']==host]
  f.call(host,f"import subprocess;subprocess.run(['systemctl','--user','stop',*{units!r}],check=True,timeout=150)",timeout=180)
 save(AUDIT/'STOPPED.json',dict(at_epoch=time.time(),reason='New native capacity; completed work retained, interrupted cohorts recovered before identity update'))
 receipts=[]
 for host in ('local','home','node'):
  remote=f.REMOTE_BASE[host]
  script=f'''import sys,json
from pathlib import Path
b=Path({remote!r});sys.path.insert(0,str(b/'code'));import migrate_capacity as m
plan=m.read(b/'audit/capacity_migration/PLAN.json')
rows=[m.migrate_worker(b,s,plan) for s in plan['source_runtime']['workers'] if s['host']=={host!r}]
m.save(b/'audit/capacity_migration'/('host-'+{host!r}+'.json'),rows)
print(json.dumps(rows))'''
  rows=json.loads(f.call(host,script,timeout=180));receipts.extend(rows);save(AUDIT/('host-'+host+'.json'),rows)
  print(host,'migrated',len(rows),'workers',flush=True)
 new_cfg=m.updated_runtime(cfg,receipts,plan)
 new_release=dict(old_release);new_release['files']=dict(old_release['files'])
 for rel in [*plan['files'],'backend_v2/audit/RELEASE.json','code/apply_capacity_migration.py']:
  new_release['files'][rel]=sha(BASE/rel)
 new_release['migration']=dict(parent_release_sha256=cfg['release_sha256'],
  capacity_release_sha256=sha(release_path),migration_plan_sha256=sha(AUDIT/'PLAN.json'),
  controls_sha256=sha(AUDIT/'controls.json'),reason='Remove restrictive native pair cap within previously validated partner/count/storage bounds')
 save(BASE/'audit/collection_release.json',new_release);new_cfg['release_sha256']=sha(BASE/'audit/collection_release.json')
 save(BASE/'deploy/runtime.json',new_cfg)
 for host in ('home','node'):
  f.sync_files(host,['audit/collection_release.json','deploy/runtime.json','code/apply_capacity_migration.py'],BASE,f.REMOTE_BASE[host],upload=True,replace=True)
 # Both old and new bundle identities are now explicitly admitted by the monitor.
 restart_errors={}
 try:
  for host in ('local','home','node'):
   units=[w['unit'] for w in cfg['workers'] if w['host']==host]
   if host=='node':units.append('cuboid-sextillion-20260911-keepawake.service')
   try:f.call(host,f"import subprocess;subprocess.run(['systemctl','--user','daemon-reload'],check=True);subprocess.run(['systemctl','--user','reset-failed',*{units!r}],check=False);subprocess.run(['systemctl','--user','start',*{units!r}],check=True)")
   except Exception as exc:restart_errors[host]=type(exc).__name__+': '+str(exc)
 finally:
  subprocess.run(['systemctl','--user','start','cuboid-sextillion-supervisor-20260911.service'],check=True)
 if restart_errors:
  save(AUDIT/'RESTART_ERRORS.json',dict(at_epoch=time.time(),errors=restart_errors,supervisor_started=True))
  raise RuntimeError('Partial restart remains supervised: '+str(restart_errors))
 save(AUDIT/'COMPLETE.json',dict(status='COMPLETE',at_epoch=time.time(),workers=len(receipts),
  release_sha256=new_cfg['release_sha256'],deadline_utc=cfg['deadline_utc'],sampling_changed=False,
  completed_references_preserved=True,held_cohorts_retried={r['worker_id']:r['held_retry_cohort'] for r in receipts if r['held_retry_cohort'] is not None}))
 print(json.dumps(read(AUDIT/'COMPLETE.json')))

if __name__=='__main__':main()
