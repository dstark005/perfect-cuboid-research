#!/usr/bin/env python3
"""Fail-closed campaign worker. Credentials are read only from --config.

The coordinator owns scheduling. This process owns one GPU UUID, one lease,
durable raw output, exact Python/GMP verification, and a completion outbox.
"""
import argparse
import base64
import ctypes
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import re
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.set_int_max_str_digits(0) if hasattr(sys,'set_int_max_str_digits') else None
from math import gcd,isqrt

SUMMARY=re.compile(r'searched\s+(\d+)\s+odd x in\s+\[(\d+),(\d+)\).*?:\s*(\d+)\s+probe hits.*?,\s*(\d+)\s+flagged for CPU')
DECIMAL=re.compile(r'[0-9]+\Z')
LIBC=ctypes.CDLL(None,use_errno=True)

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return h.hexdigest()

def uint(value,name):
 if type(value) is int and value>=0:return value
 if isinstance(value,str) and DECIMAL.fullmatch(value):return int(value)
 raise ValueError(name+' must be an unsigned decimal integer')

def durable_json(path,record):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_name(path.name+'.tmp.'+uuid.uuid4().hex)
 fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as f:
  json.dump(record,f,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)
 fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)

class ApiError(Exception):
 def __init__(self,message,status=None,data=None):
  super().__init__(message);self.status=status;self.data=data or {}

class API:
 def __init__(self,cfg):self.cfg=cfg
 def post(self,endpoint,payload):
  req=urllib.request.Request(self.cfg['api_url'].rstrip('/')+endpoint,
    data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+self.cfg['api_token'],'Content-Type':'application/json'},method='POST')
  try:
   with urllib.request.urlopen(req,timeout=self.cfg.get('request_timeout_seconds',10)) as response:
    raw=response.read(1<<20)
   data=json.loads(raw)
   if not isinstance(data,dict):raise ValueError('non-object response')
   return data
  except urllib.error.HTTPError as exc:
   try:data=json.loads(exc.read(1<<16))
   except Exception:data={}
   raise ApiError('coordinator HTTP '+str(exc.code),exc.code,data) from None
  except (OSError,ValueError,urllib.error.URLError) as exc:
   # Do not serialize Request objects, headers, or secret-bearing config.
   raise ApiError('coordinator unavailable or invalid response') from None

class DurableLog:
 def __init__(self,path):
  self.path=Path(path);self.lock=threading.Lock();self.file=open(path,'xb',buffering=0);os.chmod(path,0o600)
 def write(self,stream,raw):
  record=dict(time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),stream=stream,
              text=raw.decode('utf-8','replace'),raw_base64=base64.b64encode(raw).decode())
  data=(json.dumps(record,sort_keys=True)+'\n').encode()
  with self.lock:self.file.write(data);os.fsync(self.file.fileno())
 def close(self):
  with self.lock:self.file.close()

def python_verify(edges):
 x,y,z=edges
 if min(edges)<=0 or len(set(edges))!=3:return None
 rs=(x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)
 roots=tuple(isqrt(r) for r in rs)
 return roots if all(a*a==b for a,b in zip(roots,rs)) else None

def parse_probe(line):
 words=line.split()
 if len(words)!=8 or words[0]!='P':raise ValueError('malformed P record')
 values=[uint(w,'probe coordinate') for w in words[1:]]
 if any(v>=1<<64 for v in values):raise ValueError('probe word exceeds uint64')
 x,yl,yh,zl,zh,cl,ch=values
 return (x,yl+(yh<<64),zl+(zh<<64)),cl+(ch<<64)

def stop_child(proc):
 if proc is None or proc.poll() is not None:return
 try:os.killpg(proc.pid,signal.SIGTERM)
 except ProcessLookupError:return
 try:proc.wait(timeout=3)
 except subprocess.TimeoutExpired:
  try:os.killpg(proc.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  proc.wait(timeout=5)

class Worker:
 def __init__(self,cfg):
  self.cfg=cfg;self.api=API(cfg);self.stop=threading.Event();self.work=Path(cfg['work_dir']).resolve()
  self.work.mkdir(parents=True,exist_ok=True,mode=0o700);os.chmod(self.work,0o700)
  self.outbox=self.work/'outbox';self.outbox.mkdir(exist_ok=True,mode=0o700)
  self.locks=[];self.validate()
 def validate(self):
  for key in ('campaign_id','api_url','api_token','device_id','gpu_uuid','exe','exe_sha256','source_sha256','config_hash','verifier','verifier_sha256'):
   if not isinstance(self.cfg.get(key),str) or not self.cfg[key]:raise ValueError('missing config field '+key)
  for key in ('exe_sha256','source_sha256','verifier_sha256'):
   if not re.fullmatch('[0-9a-f]{64}',self.cfg[key]):raise ValueError('invalid '+key)
  for pathkey,hashkey in (('exe','exe_sha256'),('verifier','verifier_sha256')):
   self.cfg[pathkey]=str(Path(self.cfg[pathkey]).resolve())
   if sha(self.cfg[pathkey])!=self.cfg[hashkey]:raise ValueError(pathkey+' hash mismatch')
  self.cfg['body_min']=uint(self.cfg.get('body_min',1<<53),'body_min')
  if self.cfg['body_min'] not in (0,1<<53):raise ValueError('body_min must be0 or2^53 for this campaign')
  for key,default in (('heartbeat_seconds',10),('request_timeout_seconds',10),('engine_timeout_seconds',1800),('verifier_timeout_seconds',300),('idle_poll_seconds',5)):
   value=self.cfg.get(key,default)
   if type(value) not in (int,float) or not math.isfinite(value) or value<=0:raise ValueError(key+' must be positive and finite')
  self.test=bool(self.cfg.get('test_campaign',False))
  if self.test:
   host=urllib.parse.urlsplit(self.cfg['api_url']).hostname
   if not self.cfg['campaign_id'].startswith('TEST_') or host not in ('127.0.0.1','localhost','::1'):
    raise ValueError('test configuration must name a TEST_ campaign and loopback coordinator')
  if not sys.platform.startswith('linux'):raise ValueError('Linux parent-death and process-group semantics required')
 def acquire(self):
  paths=[self.work/'worker.lock',Path('/tmp')/('perfect-cuboid-gpu-'+hashlib.sha256(self.cfg['gpu_uuid'].encode()).hexdigest()+'.lock')]
  for path in paths:
   fd=os.open(path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
   try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
   except OSError:os.close(fd);raise ValueError('another worker owns this device or work directory')
   self.locks.append(fd)
 def release(self):
  for fd in self.locks:os.close(fd)
  self.locks=[]
 def metrics(self):
  if self.test:return {'test_only':True,'uuid':self.cfg['gpu_uuid']}
  try:
   run=subprocess.run(['nvidia-smi','-i',self.cfg['gpu_uuid'],
    '--query-gpu=uuid,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=3)
   values=[v.strip() for v in run.stdout.strip().split(',')]
   if run.returncode or len(values)!=6 or values[0]!=self.cfg['gpu_uuid']:return {'available':False}
   return dict(uuid=values[0],utilization_percent=values[1],memory_used_MiB=values[2],memory_total_MiB=values[3],temperature_C=values[4],power_W=values[5])
  except (OSError,subprocess.TimeoutExpired):return {'available':False}
 def lease_payload(self,job):
  return dict(device_id=self.cfg['device_id'],job_id=job['id'],lease_token=job['lease_token'])
 def validate_job(self,raw):
  if not isinstance(raw,dict) or not raw.get('id') or not isinstance(raw.get('lease_token'),str) or not raw['lease_token']:
   raise ValueError('claim lacks job id or lease token')
  job=dict(raw);job['x0']=uint(job['x0'],'x0');job['x1']=uint(job['x1'],'x1')
  if not (3<=job['x0']<job['x1']<=1<<47 and job['x0']%2 and job['x1']%2):
   raise ValueError('job must have increasing odd endpoints below2^47')
  return job
 def heartbeat(self,job,started,done,state):
  failures=0;period=float(self.cfg.get('heartbeat_seconds',10))
  while not done.is_set():
   payload=self.lease_payload(job);payload.update(state=state[0],elapsed_seconds=time.monotonic()-started,gpu_metrics=self.metrics())
   try:
    result=self.api.post('/heartbeat',payload);failures=0
    if result.get('stop') is True:self.stop.set();return
   except ApiError as exc:
    failures+=1
    if exc.status in (401,403,409) or failures>=3:self.stop.set();return
   done.wait(period)
 def submit_outbox(self,path,retry=True):
  envelope=json.loads(Path(path).read_text());delay=1
  while True:
   try:
    result=self.api.post(envelope['endpoint'],envelope['payload'])
    if result.get('stop') is True:self.stop.set()
    if result.get('accepted') is not True:raise ApiError('coordinator did not explicitly accept submission',409,result)
    os.replace(path,str(path)+'.acked');return True
   except ApiError as exc:
    if (exc.status==409 and envelope['endpoint']=='/complete'
        and exc.data.get('error')=='invalid_or_expired_lease'):
     # A lost lease cannot earn coverage. Preserve the entire submission and
     # its raw log, remove it from the live outbox, and allow startup /recover.
     durable_json(str(path)+'.rejected',dict(reason='invalid_or_expired_lease',endpoint='/complete',coverage_credited=False))
     os.replace(path,str(path)+'.stale')
     fd=os.open(Path(path).parent,os.O_RDONLY|os.O_DIRECTORY)
     try:os.fsync(fd)
     finally:os.close(fd)
     return True
    if exc.status in (401,403,409):
     durable_json(str(path)+'.rejected',dict(reason=str(exc),endpoint=envelope['endpoint']))
     self.stop.set();return False
    if not retry:return False
    # The payload already exists durably; never claim another job while it is pending.
    time.sleep(delay);delay=min(delay*2,30)
 def alert(self,job,status,record,artifact):
  payload=self.lease_payload(job);payload.update(status=status,record=record,artifact_path=str(artifact))
  path=self.outbox/('alert-'+str(time.time_ns()).zfill(20)+'-'+uuid.uuid4().hex+'.json')
  # Attempt the global alert before GMP, but an offline coordinator must not
  # prevent independent local verification. Unsent alerts remain in the outbox.
  durable_json(path,dict(endpoint='/alert',payload=payload));return self.submit_outbox(path,retry=False)
 def handle_candidate(self,job,edges,diagonals,emitted_c,proc,raw_log):
  record=dict(campaign_id=self.cfg['campaign_id'],status='CANDIDATE_PENDING',edges=list(map(str,edges)),
     diagonals=list(map(str,diagonals)),emitted_c=str(emitted_c),emitted_c_matches=emitted_c==diagonals[2],
     python_exact_pass=True,primitive=gcd(edges[0],gcd(edges[1],edges[2]))==1,
     source_sha256=self.cfg['source_sha256'],exe_sha256=self.cfg['exe_sha256'],config_hash=self.cfg['config_hash'],
     raw_log=str(raw_log),job_id=job['id'],device_id=self.cfg['device_id'])
  artifact=self.work/('candidate-'+uuid.uuid4().hex+'.json');durable_json(artifact,record)
  self.stop.set();stop_child(proc)
  self.alert(job,'CANDIDATE_PENDING',record,artifact)
  try:
   if sha(self.cfg['verifier'])!=self.cfg['verifier_sha256']:raise ValueError('verifier hash changed')
   run=subprocess.run([self.cfg['verifier'],*map(str,edges)],capture_output=True,text=True,timeout=self.cfg.get('verifier_timeout_seconds',300))
   result=json.loads(run.stdout)
   verified=(run.returncode==0 and result.get('status')=='VERIFIED' and result.get('perfect_cuboid') is True
        and result.get('edges')==list(map(str,edges)) and result.get('diagonals')==list(map(str,diagonals)))
   record.update(independent_exit=run.returncode,independent_result=result,independent_stderr=run.stderr)
  except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
   verified=False;record['independent_error']=type(exc).__name__+': '+str(exc)
  record['status']='VERIFIED' if verified else 'DISAGREEMENT';record['independently_verified']=verified
  durable_json(artifact,record);self.alert(job,record['status'],record,artifact)
  return record['status']
 def run_job(self,job):
  started=time.monotonic();attempt=uuid.uuid4().hex;log=DurableLog(self.work/('job-'+attempt+'.jsonl'))
  events=queue.Queue(maxsize=1024);summaries=[];stderr_bad=[];readers=[];hb_done=threading.Event();state=['starting'];proc=None;hb=None
  probes=flagged=0;error=None;candidate=False
  active=self.work/'active_job.json';durable_json(active,dict(job=job,attempt=attempt,log_path=str(log.path)))
  try:
   if sha(self.cfg['exe'])!=self.cfg['exe_sha256']:raise ValueError('engine hash changed')
   if not self.test and self.metrics().get('uuid')!=self.cfg['gpu_uuid']:raise ValueError('configured GPU UUID unavailable')
   args=[self.cfg['exe'],str(job['x0']),str(job['x1']),'0','--mode','0']
   if self.cfg['body_min']:args+=['--body-min',str(self.cfg['body_min'])]
   env=dict(os.environ);env['CUDA_VISIBLE_DEVICES']=self.cfg['gpu_uuid']
   parent_pid=os.getpid()
   def child_setup():
    if LIBC.prctl(1,signal.SIGTERM)!=0 or os.getppid()!=parent_pid:os._exit(126)
   proc=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True,preexec_fn=child_setup)
   durable_json(active,dict(job=job,attempt=attempt,log_path=str(log.path),engine_pid=proc.pid))
   log.write('worker',json.dumps(dict(event='engine_start',args=args,campaign_id=self.cfg['campaign_id'],config_hash=self.cfg['config_hash'])).encode())
   def reader(stream,name):
    try:
     while True:
      raw=stream.readline((1<<20)+1)
      if not raw:break
      log.write(name,raw)
      if len(raw)>1<<20:events.put(('error','engine line too long'));break
      line=raw.decode('ascii','strict').strip()
      if name=='stdout':events.put(('stdout',line))
      else:
       if re.search(r'error|overflow|incomplete',line,re.I):stderr_bad.append(line)
       match=SUMMARY.search(line)
       if match:summaries.append(tuple(map(int,match.groups())))
    except Exception as exc:events.put(('error','reader failure: '+type(exc).__name__))
    finally:stream.close();events.put(('eof',name))
   for stream,name in ((proc.stdout,'stdout'),(proc.stderr,'stderr')):
    thread=threading.Thread(target=reader,args=(stream,name),daemon=True);thread.start();readers.append(thread)
   state[0]='running';hb=threading.Thread(target=self.heartbeat,args=(job,started,hb_done,state),daemon=True);hb.start()
   eof=0
   while eof<2:
    if time.monotonic()-started>float(self.cfg.get('engine_timeout_seconds',1800)) and not candidate:
     error=error or 'engine timeout';self.stop.set();stop_child(proc)
    if self.stop.is_set() and not candidate:
     error=error or 'coordinator stop, signal, or heartbeat failure';stop_child(proc)
    try:kind,line=events.get(timeout=0.2)
    except queue.Empty:continue
    if kind=='eof':eof+=1;continue
    if kind=='error':error=error or line;self.stop.set();stop_child(proc);continue
    if not line:continue
    if line.startswith('P'):
     try:
      edges,c=parse_probe(line);probes+=1;roots=python_verify(edges)
      if roots is not None:
       candidate=True;state[0]='candidate';self.handle_candidate(job,edges,roots,c,proc,log.path)
       error='candidate requires campaign stop'
      elif not(job['x0']<=edges[0]<job['x1'] and edges[0]%2):raise ValueError('probe x outside lease')
     except ValueError as exc:error=error or str(exc);self.stop.set();stop_child(proc)
    elif line.startswith('F'):
     flagged+=1;error='flagged input or flag overflow; native fallback not enabled';self.stop.set();stop_child(proc)
    else:error=error or 'unexpected engine stdout';self.stop.set();stop_child(proc)
   returncode=proc.wait(timeout=5)
   if returncode!=0:error=error or 'engine exit '+str(returncode)
   if stderr_bad:error=error or 'engine reported error/overflow/incomplete'
   expected=(job['x1']-job['x0'])//2
   if summaries!=[(expected,job['x0'],job['x1'],probes,0)]:error=error or 'missing or inconsistent final range/count/probe summary'
  except Exception as exc:
   error=error or type(exc).__name__+': '+str(exc);self.stop.set();stop_child(proc)
  finally:
   hb_done.set()
   # Stop the sole owned engine before joining readers; no GPU process may survive.
   stop_child(proc)
   # Drain bounded queues so reader threads can finish even after an exception.
   while any(t.is_alive() for t in readers):
    try:events.get(timeout=0.1)
    except queue.Empty:pass
   for thread in readers:thread.join()
   if hb is not None:hb.join(timeout=self.cfg.get('request_timeout_seconds',10)+5)
   if hb is not None and hb.is_alive():error=error or 'heartbeat did not terminate';self.stop.set()
   log.write('worker',json.dumps(dict(event='engine_end',error=error,probes=probes,flagged=flagged)).encode());log.close()
  payload=self.lease_payload(job);payload.update(x0=job['x0'],x1=job['x1'],count=0 if error else (job['x1']-job['x0'])//2,
      seconds=time.monotonic()-started,probes=probes,flagged=flagged,fallbacks=0,config_hash=self.cfg['config_hash'],
      exe_sha256=self.cfg['exe_sha256'],source_sha256=self.cfg['source_sha256'],log_path=str(log.path),log_sha256=sha(log.path),
      status='failed' if error else 'complete')
  if error:payload['error']=error
  out=self.outbox/('complete-'+attempt+'.json');durable_json(out,dict(endpoint='/complete',payload=payload))
  for pending in sorted(self.outbox.glob('alert-*.json')):self.submit_outbox(pending)
  self.submit_outbox(out)
  durable_json(active,dict(status='finished',job_id=job['id'],attempt=attempt,completion=str(out)))
  print(json.dumps(dict(device_id=self.cfg['device_id'],job_id=job['id'],status=payload['status'],count=payload['count'],seconds=payload['seconds'])),flush=True)
  return not error
 def run(self):
  self.acquire()
  try:
   # Alerts are delivered before any recovery or new work. They always stop this worker.
   for path in sorted(self.outbox.glob('alert-*.json')):self.submit_outbox(path);self.stop.set()
   for path in sorted(self.outbox.glob('complete-*.json')):self.submit_outbox(path)
   if self.stop.is_set():return 0
   recovered=self.api.post('/recover',dict(device_id=self.cfg['device_id']))
   if recovered.get('stop') is True:return 0
   while not self.stop.is_set():
    try:response=self.api.post('/claim',dict(device_id=self.cfg['device_id']))
    except ApiError:self.stop.wait(5);continue
    status=response.get('status')
    if status=='stop':return 0
    if status=='wait':self.stop.wait(self.cfg.get('idle_poll_seconds',5));continue
    if status!='work':raise ValueError('unexpected claim status')
    job=self.validate_job(response.get('job'))
    if not self.run_job(job):return 3
   return 0
  finally:self.release()

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--config',required=True);args=parser.parse_args()
 cfg=json.loads(Path(args.config).read_text());worker=Worker(cfg)
 for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,lambda signum,frame:worker.stop.set())
 return worker.run()

if __name__=='__main__':
 try:sys.exit(main())
 except (ValueError,OSError,ApiError) as exc:
  print('campaign worker stopped: '+str(exc),file=sys.stderr,flush=True);sys.exit(2)
