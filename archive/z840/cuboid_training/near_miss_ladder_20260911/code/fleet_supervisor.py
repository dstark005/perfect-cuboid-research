#!/usr/bin/env python3
"""Durable sextillion collection, verified replication, and automatic comparison."""
import concurrent.futures,fcntl,gzip,hashlib,importlib.util,json,os,re,sqlite3,subprocess,sys,time
from pathlib import Path
import fleet_admin as f
import packed_worker as pw
import fleet_packet as fp
BASE=f.BASE;ROOT=f.ROOT;WORK=BASE/'work';CONFIG=BASE/'deploy/runtime.json'

def read(p):return json.loads(Path(p).read_text())
def save(p,v):pw.atomic_json(p,v)
def sha(p):return pw.sha_file(p)
def api(path='/status',payload=None):
 sys.path.insert(0,str(ROOT/'campaigns/20260909T012433Z/code'));from campaign_client import request
 cfg=read(ROOT/'campaigns/20260909T012433Z/private/rtx3050.json');return request(cfg,path,payload)
def local_state():
 p=WORK/'supervisor_state.json'
 return read(p) if p.exists() else dict(phase='COLLECTING',started_epoch=time.time(),cursors={},complete={},packets={},errors={})
def packet(host,cfg,state):
 workers=[w for w in cfg['workers'] if w['host']==host]
 req=dict(workers=workers,cursors={w['id']:state['cursors'].get(w['id'],0) for w in workers})
 script=f"import sys,json;sys.path.insert(0,{f.REMOTE_BASE[host]+'/code'!r});import fleet_packet;print(json.dumps(fleet_packet.packet(**{req!r})))"
 return json.loads(f.call(host,script,timeout=90))
def stop_workers(cfg):
 errors=[]
 for host in ('local','home','node'):
  units=[w['unit'] for w in cfg['workers'] if w['host']==host]
  try:f.call(host,f"import subprocess;subprocess.run(['systemctl','--user','stop',*{units!r}],check=True,timeout=150)",timeout=180)
  except Exception as exc:errors.append(host+': '+str(exc))
 if errors:raise RuntimeError('Some fleet stops failed: '+str(errors))
def candidate_payloads(value):
 """Accept raw adapter results, explicit outboxes, and verify_bundle's hold payload."""
 if isinstance(value,list):
  for v in value:yield from candidate_payloads(v)
 elif isinstance(value,dict):
  if value.get('edges'):yield value
  result=value.get('result')
  if isinstance(result,dict):
   for c in result.get('verified_candidates',[]):
    if isinstance(c,dict) and c.get('edges'):
     yield dict(value,edges=c['edges'],diagonals=c.get('diagonals'),candidate=c,
       origin='fleet_research_exact',source_sample_x=str(value.get('x',result.get('x'))),source_receipt=None,coverage_credit=False)
  for v in value.get('candidates',[]):yield from candidate_payloads(v)
  for key in ('payload','candidate'):
   if isinstance(value.get(key),(dict,list)):yield from candidate_payloads(value[key])

def preserve_candidates(candidates):
 paths=[];errors=[]
 for host,rel,value in candidates:
  ident=hashlib.sha256(pw.encode(value)).hexdigest()
  source=WORK/'candidate_raw'/(ident+'.json')
  try:save(source,value)
  except Exception as exc:
   errors.append(str(exc));print('URGENT_FLEET_CANDIDATE '+json.dumps(value,sort_keys=True),file=sys.stderr,flush=True)
  for payload in candidate_payloads(value):
   payload=dict(payload);payload.setdefault('host_id',host);payload.setdefault('source_sample_id',ident);payload.update(source_receipt=None,coverage_credit=False)
   dest=WORK/'candidate_normalized'/(hashlib.sha256(pw.encode(payload)).hexdigest()+'.json')
   try:save(dest,payload);paths.append(dest)
   except Exception as exc:
    errors.append(str(exc));print('URGENT_FLEET_CANDIDATE '+json.dumps(payload,sort_keys=True),file=sys.stderr,flush=True)
 try:
  halt=BASE/'CANDIDATE_HALT.json'
  if not halt.exists():save(halt,dict(status='CANDIDATE_PENDING',at_epoch=time.time(),sources=[dict(host=h,path=r) for h,r,v in candidates]))
 except Exception as exc:errors.append(str(exc))
 return paths,errors

def route_candidates(candidates):
 paths,errors=preserve_candidates(candidates)
 # Re-index prior durable normalized records too; the existing bridge deduplicates.
 paths=sorted(set(paths+list((WORK/'candidate_normalized').glob('*.json'))))
 if paths:
  import candidate_bridge
  bridge=candidate_bridge.create(WORK)
  try:
   for path in paths:bridge.submit_candidate(path)
  finally:os.close(bridge.lock)
 if errors:raise RuntimeError('Candidate persistence requires attention: '+str(len(errors))+' failed writes')

def retry_candidate_halt(cfg,state):
 """Keep the durable alert route alive while all ordinary work remains halted."""
 errors=[]
 try:route_candidates([])
 except Exception as exc:errors.append(str(exc))
 observed=[state.get('packets',{}).get(w['host'],{}).get('workers',{}).get(w['id'],{}) for w in cfg['workers']]
 if not state.get('candidate_workers_stopped') or not all(drained(w) for w in observed):
  try:stop_workers(cfg);state['candidate_workers_stopped']=True
  except Exception as exc:errors.append(str(exc))
 state['candidate_errors']=errors

def candidate_halt(cfg,state,candidates):
 # Retain coordinates before any network, service stop, or ordinary state write.
 preserve_candidates(candidates);state['phase']='CANDIDATE_HOLD'
 errors=[]
 try:save(WORK/'supervisor_state.json',state)
 except Exception as exc:errors.append(str(exc))
 try:route_candidates(candidates)
 except Exception as exc:errors.append(str(exc))
 try:stop_workers(cfg);state['candidate_workers_stopped']=True
 except Exception as exc:errors.append(str(exc))
 # Training may hold a GPU too; it must also stop on any discovered candidate.
 if cfg.get('training_argv'):
  try:f.call('home',f"import subprocess;subprocess.run(['systemctl','--user','stop',{cfg['training_unit']!r}],check=True,timeout=150)",timeout=180)
  except Exception as exc:errors.append(str(exc))
 state['candidate_errors']=errors


def table_index(plan):
 table=BASE/plan['cohorts_path'];assert sha(table)==plan['cohorts_sha256'];offsets={}
 with table.open('rb') as file:
  while True:
   pos=file.tell();line=file.readline()
   if not line:break
   r=json.loads(line)
   if r['cohort_index']!=len(offsets):raise RuntimeError('Nonconsecutive frozen table')
   offsets[r['cohort_index']]=(pos,len(line))
 if len(offsets)!=plan['planned_cohorts']:raise RuntimeError('Frozen table count mismatch')
 return offsets

def cohort_at(plan,offsets,index):
 pos,n=offsets[index]
 with (BASE/plan['cohorts_path']).open('rb') as file:file.seek(pos);return json.loads(file.read(n))

def ingest(host,packet_value,cfg,state,plan,offsets):
 for worker in [w for w in cfg['workers'] if w['host']==host]:
  if worker['id'] in packet_value.get('errors',{}):continue
  wid=worker['id'];entries=packet_value['workers'][wid]['exports'];source=f.REMOTE_BASE[host]+'/work/workers/'+wid;dest=WORK/'mirror'/wid
  for e in entries:
   if e['bundle_path']!=f"bundles/cohort-{e['cohort_index']:08d}.json.gz":raise RuntimeError('Unexpected cohort path')
  f.sync_files(host,[e['bundle_path'] for e in entries],source,dest)
  for e in entries:
   index=e['cohort_index'];p=dest/e['bundle_path']
   cohort=cohort_at(plan,offsets,index)
   try:payload=pw.verify_bundle(p,plan,cohort,plan_sha256=cfg['plan_sha256'],expected_sha256=e['bundle_sha256'])
   except pw.CandidateHold as exc:
    candidate_halt(cfg,state,[(host,e['bundle_path'],exc.payload)])
    raise
   if e['seq']!=state['cursors'].get(wid,0)+1:raise RuntimeError('Export sequence gap or replay')
   if e['cohort_id']!=payload['cohort_id'] or e['input_count']!=payload['input_count']:raise RuntimeError('Export metadata differs from exact bundle')
   identity=payload['identity'];release=identity['backend_release']
   if identity['worker_id']!=wid or identity['shard_index']!=worker['shard_index'] or identity['shard_count']!=len(cfg['workers']):raise RuntimeError('Wrong worker shard')
   allowed=cfg.get('allowed_backend_releases',{}).get(wid)
   if allowed is not None:
    if release not in allowed:raise RuntimeError('Backend release not in explicit migration history')
   elif release['worker_sha256']!=cfg['worker_sha256'] or release['binary_sha256']!=worker['binary_sha256'] or release['adapter_sha256']!=cfg['adapter_sha256']:raise RuntimeError('Unpinned backend release')
   if cfg.get('scheduling')=='durable_coordinator_claims_v1':
    if identity.get('scheduling')!=cfg['scheduling'] or index not in state['assignments'].get(wid,[]):raise RuntimeError('Completion outside durable assignment')
   else:
    expected=worker['shard_index']+len(cfg['workers'])*(e['seq']-1)
    if index!=expected:raise RuntimeError('Nonprefix worker completion')
   record=dict(cohort_index=index,cohort_id=e['cohort_id'],worker_id=wid,path=str(p.relative_to(WORK)),sha256=e['bundle_sha256'],inputs=e['input_count'])
   old=state['complete'].get(str(index))
   if old and old!=record:raise RuntimeError('Conflicting completed cohort')
   state['complete'][str(index)]=record;state['cursors'][wid]=e['seq']

def drained(value):
 u=value.get('unit',{})
 return u.get('ActiveState') in ('inactive','failed') and u.get('MainPID')=='0' and u.get('ControlPID')=='0' and not u.get('cgroup_pids',[1]) and u.get('cgroup_populated',1)==0

def completion_issues(value,cfg):
 """A drained process alone is not evidence of a clean collection stop."""
 issues=[];unit=value.get('unit',{});phase=value.get('phase')
 if value.get('status') in ('HOLD','CANDIDATE','CANDIDATE_PENDING','UNINITIALIZED'):
  issues.append('Unresolved worker status: '+str(value.get('status')))
 if unit.get('Result')!='success':issues.append('Worker unit did not exit successfully')
 if phase=='ASSIGNED_POOL_COMPLETE':
  if type(value.get('assigned_cohorts')) is not int or value.get('assigned_cohorts')!=value.get('completed_cohorts'):
   issues.append('Assigned pool completion census mismatch')
 elif phase=='STOPPED_AT_DEADLINE':
  # Workers receive ISO timestamps with microsecond precision, while the
  # coordinator retains the original sub-microsecond floating timestamp.
  canonical=pw.parse_deadline(cfg['deadline_utc']) if cfg.get('deadline_utc') else cfg['deadline_epoch']
  if abs(canonical-cfg['deadline_epoch'])>1e-6:
   issues.append('Configured deadline representations disagree')
  if value.get('deadline_epoch')!=canonical or time.time()<canonical:
   issues.append('Worker deadline does not match the elapsed collection deadline')
 else:issues.append('Worker lacks a clean terminal phase')
 if value.get('cohort_states',{}).get('RUNNING',0):issues.append('Interrupted cohort remains unresolved')
 return issues

def collect_packets(cfg,state):
 candidates=[]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  tasks={pool.submit(packet,h,cfg,state):h for h in ('local','home','node')}
  for task,h in tasks.items():
   try:
    result=task.result();state['packets'][h]=result
    state.setdefault('worker_errors',{})[h]=dict(result.get('errors',{}))
    state['errors'].pop(h,None)
    candidates.extend((h,path,value) for path,value in result.get('candidates',{}).items())
    if result.get('stage_halt') and not result.get('candidates'):
     candidates.append((h,'CANDIDATE_HALT.json',dict(status='UNRESOLVED_REMOTE_CANDIDATE_HALT')))
    if result.get('candidate_errors'):
     candidates.append((h,'candidate_transfer_errors',dict(status='UNRESOLVED_CANDIDATE_TRANSFER',errors=result['candidate_errors'])))
   except Exception as exc:state['errors'][h]=type(exc).__name__+': '+str(exc)
 return candidates

def dispatch(cfg,state,plan):
 """Claim before publication; never expire or withdraw a live worker's claim."""
 assignments=state.setdefault('assignments',{})
 valid_owners={w['id'] for w in cfg['workers']}
 if any(wid not in valid_owners or not isinstance(rows,list) or any(type(i)is not int or not 0<=i<plan['planned_cohorts'] for i in rows) for wid,rows in assignments.items()):
  raise RuntimeError('Invalid durable assignment ledger')
 claimed=[i for rows in assignments.values() for i in rows]
 if len(claimed)!=len(set(claimed)):raise RuntimeError('Duplicate durable cohort claim')
 claimed_set=set(claimed)
 unclaimed=iter(i for i in range(plan['planned_cohorts']) if i not in claimed_set)
 for w in cfg['workers']:
  wid=w['id'];rows=assignments.setdefault(wid,[])
  packet=state.get('packets',{}).get(w['host'],{}).get('workers',{}).get(wid,{})
  if wid in state.get('worker_errors',{}).get(w['host'],{}):continue
  if w['host'] in state.get('errors',{}) or packet.get('status') in ('HOLD','CANDIDATE_PENDING','CANDIDATE'):continue
  if packet.get('unit',{}).get('ActiveState') in ('inactive','failed') and state.get('phase')!='LAUNCHING':continue
  pending=sum(str(i) not in state['complete'] for i in rows)
  for _ in range(max(0,w['queue_depth']-pending)):
   i=next(unclaimed,None)
   if i is None:break
   rows.append(i)
 save(WORK/'supervisor_state.json',state)
 closed=sum(map(len,assignments.values()))==plan['planned_cohorts']
 for host in ('local','home','node'):
  if host in state.get('errors',{}):continue
  packets={w['id']:dict(plan_sha256=cfg['plan_sha256'],worker_id=w['id'],cohort_indices=assignments[w['id']],closed=closed) for w in cfg['workers'] if w['host']==host and w['id'] not in state.get('worker_errors',{}).get(host,{})}
  f.call(host,f"import sys;sys.path.insert(0,{f.REMOTE_BASE[host]+'/code'!r});from pathlib import Path;from packed_worker import atomic_json;[(atomic_json(Path({f.REMOTE_BASE[host]!r})/'work/workers'/wid/'assignment.json',value)) for wid,value in {packets!r}.items()]")
 state['all_cohorts_assigned']=closed


def manifest(cfg,state,final=False):
 bundles=sorted(state['complete'].values(),key=lambda x:x['cohort_index'])
 workers={w['id']:state['packets'].get(w['host'],{}).get('workers',{}).get(w['id'],{}) for w in cfg['workers']}
 unresolved={k:dict(v,completion_issues=completion_issues(v,cfg)) for k,v in workers.items()
  if (completion_issues(v,cfg) if final else v.get('status') in ('HOLD','CANDIDATE','CANDIDATE_PENDING') or v.get('unit',{}).get('Result') not in (None,'success'))}
 if final and sum(v['inputs'] for v in bundles)!=read(BASE/'data/plan.json')['planned_inputs']:unresolved['uncompleted_plan']=dict(expected=read(BASE/'data/plan.json')['planned_inputs'],completed=sum(v['inputs'] for v in bundles))
 value=dict(schema_version=1,status=('COMPLETE_WITH_UNRESOLVED' if unresolved else 'COMPLETE') if final else 'COLLECTING',
  source_plan_sha256=cfg['plan_sha256'],kernel_sha256=cfg['kernel_sha256'],protocol_sha256=cfg['acquisition_protocol_sha256'],
  bundles=bundles,complete_inputs=sum(v['inputs'] for v in bundles),per_worker=workers,unresolved_workers=unresolved,
  collection_start_epoch=cfg['collection_start_epoch'],deadline_epoch=cfg['deadline_epoch'],updated_epoch=time.time(),
  coverage_credit=False,stopping_policy='Fixed preregistered sample; durable nonexpiring claims. Incomplete/held work remains unknown and is never a negative label.',
  missingness='Runtime-dependent completion may bias the retained sample; all four bands occur in every completed cohort.')
 save(WORK/'collection_manifest.json',value)
 return value

def analysis_unit():
 return fp.props('cuboid-ladder-analysis-20260911.service')

def request_analysis(state,final=False):
 unit=analysis_unit()
 if unit.get('ActiveState') in ('active','activating','deactivating'):return False
 if not final and time.time()-state.get('analysis_requested_epoch',0)<300:return False
 subprocess.run(['systemctl','--user','reset-failed','cuboid-ladder-analysis-20260911.service'],check=False,capture_output=True)
 subprocess.run(['systemctl','--user','start','cuboid-ladder-analysis-20260911.service'],check=True)
 state['analysis_requested_epoch']=time.time();state['analysis_final_requested']=bool(final)
 return True

def validated_final_analysis(cfg):
 """Reject a successful but stale interim analysis of the same sampling plan."""
 path=WORK/'collection_manifest.json';snapshot=path.read_bytes();collection=json.loads(snapshot)
 summary=read(WORK/'analysis/summary.json')
 if collection.get('status') not in ('COMPLETE','COMPLETE_WITH_UNRESOLVED'):
  raise RuntimeError('Final collection manifest is not sealed')
 if collection.get('source_plan_sha256')!=cfg['plan_sha256']:
  raise RuntimeError('Final collection plan mismatch')
 if summary.get('status')!='COMPLETE' or summary.get('source_plan_sha256')!=cfg['plan_sha256']:
  raise RuntimeError('Final analysis status/plan mismatch')
 if summary.get('source_collection_manifest_sha256')!=hashlib.sha256(snapshot).hexdigest():
  raise RuntimeError('Final analysis is from a different collection snapshot')
 if summary.get('collection_status')!=collection['status']:
  raise RuntimeError('Final analysis collection status mismatch')
 expected=collection['complete_inputs']
 if type(expected) is not int or expected<0 or summary.get('complete_inputs')!=expected or summary.get('analyzed_inputs')!=expected:
  raise RuntimeError('Final analysis input census mismatch')
 if summary.get('analyzed_cohorts')!=len(collection['bundles']):
  raise RuntimeError('Final analysis cohort census mismatch')
 comparison=summary.get('comparison',{})
 if comparison.get('status')!='COMPLETE':raise RuntimeError('Earlier-data comparison is not complete')
 if comparison.get('reference_sha256')!=sha(BASE/'audit/sextillion_reference.json'):
  raise RuntimeError('Earlier-data comparison reference mismatch')
 return summary

def validate_release(cfg):
 release=read(BASE/'audit/collection_release.json')
 if sha(BASE/'audit/collection_release.json')!=cfg['release_sha256']:raise RuntimeError('Collection release changed')
 for rel,expected in release['files'].items():
  p=(BASE/rel).resolve()
  if not p.is_relative_to(BASE.resolve()) or sha(p)!=expected:raise RuntimeError('Pinned local release changed: '+rel)
 if sha(BASE/'data/plan.json')!=cfg['plan_sha256']:raise RuntimeError('Frozen plan changed')

def main():
 os.umask(0o077);WORK.mkdir(parents=True,exist_ok=True)
 lock=os.open(WORK/'supervisor.lock',os.O_CREAT|os.O_RDWR,0o600);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 cfg=read(CONFIG);validate_release(cfg);plan=read(BASE/'data/plan.json');offsets=table_index(plan);state=local_state()
 if state.get('plan_sha256',cfg['plan_sha256'])!=cfg['plan_sha256']:raise RuntimeError('Supervisor plan identity changed')
 state['plan_sha256']=cfg['plan_sha256']
 while state['phase'] not in ('COMPLETE','COMPLETE_WITH_UNRESOLVED'):
  try:
   candidates=collect_packets(cfg,state)
   if candidates and state['phase']!='CANDIDATE_HOLD':candidate_halt(cfg,state,candidates)
   elif state['phase']=='CANDIDATE_HOLD':
    if candidates:preserve_candidates(candidates)
    retry_candidate_halt(cfg,state)
   elif state['phase']=='LAUNCHING':
    launch=read(WORK/'launch_status.json')
    if launch.get('plan_sha256')!=cfg['plan_sha256']:raise RuntimeError('Launch status plan mismatch')
    if launch.get('phase') in ('COLLECTING','LAUNCH_FAILED'):
     state['phase']='COLLECTING';state['launch_errors']=launch.get('errors',{})
   elif state['phase']=='COLLECTING':
    for host in ('local','home','node'):
     if host not in state['errors']:ingest(host,state['packets'][host],cfg,state,plan,offsets)
    dispatch(cfg,state,plan)
    m=manifest(cfg,state)
    if m['complete_inputs']:request_analysis(state)
    workers=[state['packets'].get(w['host'],{}).get('workers',{}).get(w['id'],{}) for w in cfg['workers']]
    finished=not state['errors'] and all(drained(w) for w in workers)
    if finished:
     # Every committed bundle must have been independently replicated before sealing.
     if any(w.get('completed_cohorts',0)!=state['cursors'].get(spec['id'],0) for spec,w in zip(cfg['workers'],workers)):
      raise RuntimeError('Worker exports not fully replicated')
     final=manifest(cfg,state,final=True);state['collection_status']=final['status'];state['phase']='ANALYZING'
     state['analysis_final_requested']=False
   elif state['phase']=='ANALYZING':
    if not state.get('analysis_final_requested'):request_analysis(state,final=True)
    else:
     unit=analysis_unit()
     if drained({'unit':unit}):
      if unit.get('Result')!='success':raise RuntimeError('Final analysis failed; artifacts retained')
      summary=validated_final_analysis(cfg)
      terminal=state['collection_status']
      if terminal!=summary['collection_status']:raise RuntimeError('Collection completion state changed')
      save(WORK/'COMPLETE.json',dict(status=terminal,completed_epoch=time.time(),complete_inputs=summary['analyzed_inputs'],
       collection_manifest_sha256=sha(WORK/'collection_manifest.json'),analysis_summary_sha256=sha(WORK/'analysis/summary.json'),
       campaign_state='PAUSED',campaign_checkpoint=read(BASE/'audit/campaign_checkpoint.json')['contiguous_odd_frontier'],coverage_credit=False))
      state['phase']=terminal;state['analysis']=summary
   state['last_error']=None
  except Exception as exc:
   state['last_error']=type(exc).__name__+': '+str(exc);print(state['last_error'],flush=True)
  state['at_epoch']=time.time();state['completed_inputs']=sum(v['inputs'] for v in state['complete'].values())
  save(WORK/'supervisor_state.json',state)
  if state['phase'] not in ('COMPLETE','COMPLETE_WITH_UNRESOLVED'):time.sleep(10)
 os.close(lock)

if __name__=='__main__':main()
