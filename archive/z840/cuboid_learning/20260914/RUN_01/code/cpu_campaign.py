#!/usr/bin/env python3
"""Owned, bounded data-collection pool; COMPLETE credits data, not cuboid coverage.

Kernel contract: run_task(task:dict)->{status:COMPLETE|OPEN|ERROR,
counters:{name:nonnegative_integer}, hits:[{edges:[x,y,z]}], ...}.
The runtime injects task['_deadline_epoch']. COMPLETE is credited only
after durable raw results, source-pin checks and a complete receipt.
No worker hit is trusted: a separate verifier subprocess checks the four
original integer square identities. Partial tasks remain OPEN.
"""

import argparse
import datetime as dt
import hashlib
import importlib.util
import inspect
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import queue
import re
import signal
import shutil
import stat
import subprocess
import sys
import tempfile
import time

sys.set_int_max_str_digits(0)
HERE=Path(__file__).resolve().parent
SAFE=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$')
MAX_RUN_SECONDS=7200
DEFAULT_STORAGE={'max_total_bytes':16<<30,'max_total_files':200000,
                 'reserve_free_bytes':5<<30,'task_max_bytes':64<<20,
                 'task_max_files':8,'max_result_bytes':2<<20}


def utc(epoch=None):
    return dt.datetime.fromtimestamp(time.time() if epoch is None else epoch,dt.timezone.utc).isoformat()


def jsonbytes(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
def canonical_hash(value):return hashlib.sha256(jsonbytes(value)).hexdigest()
def filehash(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def fsync_directory(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def write_json(path,value,exclusive=True):
    """Atomic publish; exclusive immutable records cannot be overwritten."""
    path=Path(path);raw=jsonbytes(value)
    fd,temporary=tempfile.mkstemp(prefix='.'+path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
        if exclusive:os.link(temporary,path)
        else:os.replace(temporary,path)
        if exclusive:os.unlink(temporary)
        fsync_directory(path.parent)
    finally:
        try:os.unlink(temporary)
        except FileNotFoundError:pass


def identifier(value):
    if not isinstance(value,str) or not SAFE.fullmatch(value):raise ValueError('Unsafe or missing task/source identifier')
    return value


def count(value):
    if type(value) is int and value>=0:return value
    if isinstance(value,str) and value.isdecimal():return int(value)
    raise ValueError('Counter is not an exact nonnegative integer')


def counters(result):
    raw=result.get('counters',{})
    if not isinstance(raw,dict):raise ValueError('Kernel counters must be an object')
    return {identifier(k):str(count(v)) for k,v in raw.items()}


def check_pins(manifest,code_dir):
    code_dir=Path(code_dir)
    for name,digest in manifest['source_hashes'].items():
        identifier(name)
        if Path(name).name!=name or filehash(code_dir/name)!=digest:
            raise RuntimeError('Source pin mismatch: '+name)
    if filehash(Path(__file__))!=manifest['source_hashes']['cpu_campaign.py']:
        raise RuntimeError('Running controller does not match its source pin')


def make_manifest(tasks,code_dir,scope,cpus=None,seconds=MAX_RUN_SECONDS,
                  kernel='collect_lift_data.py',extra_sources=(),run_id='exact-lift-data-collection',counter_labels=None):
    code_dir=Path(code_dir)
    names={'cpu_campaign.py','verify_cuboid.py',identifier(kernel),*extra_sources}
    manifest={'schema_version':1,'run_id':identifier(run_id),'kernel':kernel,'callable':'run_task',
              'cpus':list(range(16)) if cpus is None else list(cpus),'duration_seconds':seconds,
              'grace_seconds':3,'termination_grace_seconds':2,'heartbeat_seconds':2,
              'status_completed_ids_limit':200,'scope':scope,'counter_labels':counter_labels or {},
              'storage_limits':dict(DEFAULT_STORAGE),
              'tasks':tasks,'source_hashes':{identifier(name):filehash(code_dir/name) for name in sorted(names)}}
    validate_manifest(manifest,code_dir)
    return manifest


def validate_manifest(manifest,code_dir):
    if not isinstance(manifest,dict) or manifest.get('schema_version')!=1:raise ValueError('Unsupported manifest schema')
    identifier(manifest['run_id']);identifier(manifest['kernel'])
    if manifest.get('callable')!='run_task':raise ValueError('Only the agreed run_task contract is accepted')
    seconds=manifest['duration_seconds']
    if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not 0<seconds<=MAX_RUN_SECONDS:
        raise ValueError('Runtime must be positive and at most 2 hours')
    cpus=manifest['cpus']
    if not isinstance(cpus,list) or not cpus or any(type(c) is not int or c<0 for c in cpus) or len(set(cpus))!=len(cpus):
        raise ValueError('CPU IDs must be nonempty, distinct nonnegative integers')
    if len(cpus)>16:raise ValueError('At most 16 worker CPUs are supported')
    tasks=manifest['tasks']
    if not isinstance(tasks,list):raise ValueError('Tasks must be an explicit finite list')
    ids=[]
    for task in tasks:
        if not isinstance(task,dict):raise ValueError('Each task must be an object')
        ids.append(identifier(task.get('id')))
        if any(k in task for k in ['_deadline_epoch','_progress_path','_candidate_path','_output_dir',
                                   '_dataset_max_bytes','_dataset_max_files']):
            raise ValueError('Runtime deadline/evidence paths are reserved, not mathematical task parameters')
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate manifest task IDs')
    scope=manifest.get('scope')
    if not isinstance(scope,dict) or not all(scope.get(k) for k in ['coverage_type','definition']):
        raise ValueError('An explicit coverage type and definition are required')
    required={'cpu_campaign.py','verify_cuboid.py',manifest['kernel']}
    if not required<=set(manifest['source_hashes']):raise ValueError('Missing load-bearing source pin')
    for key in ['grace_seconds','termination_grace_seconds']:
        if not 0<=manifest.get(key,0)<=10:raise ValueError('Cleanup grace must lie in 0..10 seconds')
    if not 0<manifest.get('heartbeat_seconds',2)<=10:raise ValueError('Heartbeat must lie in (0,10] seconds')
    if not 1<=manifest.get('status_completed_ids_limit',200)<=10000:raise ValueError('Invalid completed-ID display limit')
    limits=manifest.get('storage_limits',{})
    if set(limits)!=set(DEFAULT_STORAGE) or any(type(v) is not int or v<=0 for v in limits.values()):
        raise ValueError('Explicit positive exact storage limits are required')
    if limits['task_max_bytes']>limits['max_total_bytes'] or limits['task_max_files']>limits['max_total_files']:
        raise ValueError('Per-task storage reservation exceeds campaign cap')
    check_pins(manifest,code_dir)


def regular_tree(directory):
    """Owned output files only; never follow symlinks or open special files."""
    directory=Path(directory);records=[]
    if not directory.exists():return records
    if directory.is_symlink() or not directory.is_dir():raise RuntimeError('Unsafe owned output directory')
    for root,dirs,files in os.walk(directory,followlinks=False):
        for name in dirs:
            if (Path(root)/name).is_symlink():raise RuntimeError('Symlink in owned output tree')
        for name in files:
            p=Path(root)/name
            try:info=p.lstat()
            except FileNotFoundError:continue  # an active worker atomically published its temp file
            if not stat.S_ISREG(info.st_mode):raise RuntimeError('Nonregular file in owned output tree')
            records.append((p,info.st_size))
    return records


def storage_preflight(output,limits,active_count,closed_usage=None,metadata_slots=0):
    if closed_usage is None:
        records=regular_tree(output);used=sum(size for _,size in records);files=len(records)
    else:used,files=closed_usage
    # Conservatively reserve a full cap for every active task, even where some
    # of its bytes already appear in used. This may stop early, never late.
    reserve_tasks=active_count+1
    reserve_bytes=reserve_tasks*(limits['task_max_bytes']+4*limits['max_result_bytes'])+metadata_slots*limits['max_result_bytes']
    reserve_files=reserve_tasks*(limits['task_max_files']+12)+metadata_slots*6
    free=shutil.disk_usage(output).free
    reason=None
    if used+reserve_bytes>limits['max_total_bytes']:reason='CAMPAIGN_BYTE_RESERVATION_CAP'
    elif files+reserve_files>limits['max_total_files']:reason='CAMPAIGN_FILE_RESERVATION_CAP'
    elif free<limits['reserve_free_bytes']+reserve_bytes:reason='FREE_DISK_RESERVATION_FLOOR'
    return {'allowed':reason is None,'reason':reason,'used_bytes':str(used),
            'used_files':str(files),'reserved_bytes':str(reserve_bytes),
            'reserved_files':str(reserve_files),'free_bytes':str(free)}


def validate_artifacts(attempt,result,limits):
    """COMPLETE data requires actual bounded, pinned, finalized files."""
    coverage=result.get('coverage',{})
    if (coverage.get('type')!='data_collection' or coverage.get('complete') is not True
            or result.get('cuboid_coverage_credit')!=0):
        raise RuntimeError('Dataset COMPLETE is not an explicit zero-coverage data result')
    root=Path(attempt)/'dataset'
    records=regular_tree(root)
    if not records or len(records)>limits['task_max_files'] or sum(z[1] for z in records)>limits['task_max_bytes']:
        raise RuntimeError('Dataset artifact count/size outside task cap')
    advertised=result.get('dataset_artifacts')
    if not isinstance(advertised,list) or not advertised:raise RuntimeError('No finalized dataset artifacts supplied')
    actual={str(p.relative_to(root)):size for p,size in records};seen=set();normalized=[]
    for item in advertised:
        name=item.get('relative_path') if isinstance(item,dict) else None
        if (not isinstance(name,str) or not name or Path(name).is_absolute()
                or '..' in Path(name).parts or '\\' in name or name in seen
                or '.partial' in name or name not in actual):
            raise RuntimeError('Unsafe, duplicate, partial, or missing dataset artifact')
        seen.add(name);size=count(item.get('bytes'))
        if size!=actual[name]:raise RuntimeError('Dataset artifact size mismatch')
        digest=item.get('sha256')
        if not isinstance(digest,str) or not re.fullmatch('[0-9a-f]{64}',digest) or filehash(root/name)!=digest:
            raise RuntimeError('Dataset artifact hash mismatch')
        normalized.append({'relative_path':name,'bytes':str(size),'sha256':digest})
    if seen!=set(actual):raise RuntimeError('Unlisted or partial files remain in completed dataset')
    return normalized


def process_start(pid):
    try:return Path('/proc/%d/stat'%pid).read_text().rsplit(')',1)[1].split()[19]
    except (FileNotFoundError,ProcessLookupError):return None


def physical_cpu_keys(cpus):
    keys=[]
    for cpu in cpus:
        base=Path('/sys/devices/system/cpu/cpu%d/topology'%cpu)
        keys.append((int((base/'physical_package_id').read_text()),int((base/'core_id').read_text())))
    if len(keys)!=len(set(keys)):raise RuntimeError('CPU allocation contains SMT siblings, not distinct physical cores')
    return keys


def signal_owned(entry,sig):
    process=entry['process'];pid=process.pid
    current=process_start(pid)
    if current is not None and entry['start_ticks'] is not None and current!=entry['start_ticks']:
        raise RuntimeError('Refusing a recycled PID during cleanup')
    try:
        if os.getpgid(pid)==pid:os.killpg(pid,sig)
        else:os.kill(pid,sig)
    except ProcessLookupError:
        # A departed group leader can leave its owned native descendants.
        # If its PID is absent, an extant group with that ID is the retained
        # original group; recycled living leaders were rejected above.
        try:os.killpg(pid,sig)
        except ProcessLookupError:pass


def worker_loop(worker_id,cpu,commands,events,stop,code_dir,manifest_hash,kernel_file,source_hashes,storage_limits):
    task=None;attempt=None
    try:
        os.setsid();os.sched_setaffinity(0,{cpu})
        os.setpriority(os.PRIO_PROCESS,0,max(10,os.getpriority(os.PRIO_PROCESS,0)))
        os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
        code_dir=Path(code_dir)
        if any(filehash(code_dir/name)!=digest for name,digest in source_hashes.items()):raise RuntimeError('Worker source pin mismatch')
        sys.path.insert(0,str(code_dir))
        spec=importlib.util.spec_from_file_location('_cuboid_exact_kernel',code_dir/kernel_file)
        kernel=importlib.util.module_from_spec(spec);sys.modules[spec.name]=kernel;spec.loader.exec_module(kernel)
        if not callable(getattr(kernel,'run_task',None)):raise RuntimeError('Kernel has no run_task')
        accepts_progress='progress_callback' in inspect.signature(kernel.run_task).parameters
        events.put({'event':'READY','worker_id':worker_id,'pid':os.getpid(),'cpu':cpu,
                    'pgid':os.getpgrp(),'allowed_cpus':sorted(os.sched_getaffinity(0)),
                    'nice':os.getpriority(os.PRIO_PROCESS,0),'utc':utc()})
        while not stop.is_set():
            try:command=commands.get(timeout=.2)
            except queue.Empty:continue
            if command is None:break
            task=dict(command['task']);attempt=Path(command['attempt'])
            task['_deadline_epoch']=command['deadline_epoch']
            task['_progress_path']=str(attempt/'PROGRESS.json')
            task['_candidate_path']=str(attempt/'KERNEL_CANDIDATE.json')
            task['_output_dir']=str(attempt/'dataset')
            task['_dataset_max_bytes']=storage_limits['task_max_bytes']
            task['_dataset_max_files']=storage_limits['task_max_files']
            started=time.time();mono=time.monotonic()
            events.put({'event':'STARTED','worker_id':worker_id,'task_id':task['id'],'utc':utc(started)})
            def progress(payload):
                if not isinstance(payload,dict):raise ValueError('Kernel progress must be an object')
                if payload.get('task_id',task['id'])!=task['id']:raise ValueError('Kernel progress task mismatch')
                events.put({'event':'PROGRESS','worker_id':worker_id,'task_id':task['id'],'payload':payload,'utc':utc()})
            try:
                result=kernel.run_task(task,progress_callback=progress) if accepts_progress else kernel.run_task(task)
                if not isinstance(result,dict):raise ValueError('Kernel did not return an object')
            except BaseException as exc:result={'status':'ERROR','error':type(exc).__name__+': '+str(exc),'counters':{},'hits':[]}
            finished=time.time()
            envelope={'task_id':task['id'],'worker_id':worker_id,'cpu':cpu,'manifest_hash':manifest_hash,
                      'started_epoch':started,'finished_epoch':finished,'elapsed_seconds':time.monotonic()-mono,
                      'source_hashes':source_hashes,'result':result}
            io_error=None
            try:
                if result.get('hits'):
                    write_json(attempt/'CANDIDATE_NOTICE.json',{'task_id':task['id'],'hits':result['hits'],
                        'verified':False,'reason':'WORKER_NOTICE_REQUIRES_STANDALONE_VERIFICATION'})
                if len(jsonbytes(envelope))>storage_limits['max_result_bytes']:
                    raise RuntimeError('Worker summary exceeds explicit result byte cap')
                write_json(attempt/'RAW_RESULT.json',envelope)
            except BaseException as exc:io_error=type(exc).__name__+': '+str(exc)
            events.put({'event':'FINISHED','worker_id':worker_id,'task_id':task['id'],
                        'io_error':io_error,'emergency_hits':result.get('hits',[]) if io_error else [],'utc':utc()})
            task=attempt=None
    except BaseException as exc:
        events.put({'event':'FATAL','worker_id':worker_id,'task_id':task.get('id') if task else None,
                    'error':type(exc).__name__+': '+str(exc),'utc':utc()})


def verify_hit(hit,code_dir,manifest):
    """The only positive candidate gate: an independently pinned subprocess."""
    path=Path(code_dir)/'verify_cuboid.py'
    if filehash(path)!=manifest['source_hashes']['verify_cuboid.py']:raise RuntimeError('Verifier source pin mismatch')
    payload={'edges':hit.get('edges')} if isinstance(hit,dict) else {'edges':None}
    result=subprocess.run([sys.executable,'-B',str(path)],input=jsonbytes(payload),capture_output=True,timeout=30)
    try:answer=json.loads(result.stdout)
    except ValueError:raise RuntimeError('Standalone verifier returned invalid JSON')
    if answer.get('verifier_sha256')!=manifest['source_hashes']['verify_cuboid.py']:
        raise RuntimeError('Standalone verifier source mismatch')
    verified=(result.returncode==0 and answer.get('verified') is True
              and answer.get('status')=='VERIFIED_PERFECT_CUBOID'
              and answer.get('square_checks')==[True]*4 and answer.get('positive') is True and answer.get('primitive') is True)
    if answer.get('verified') and not verified:raise RuntimeError('Inconsistent standalone verifier result')
    return answer


def read_completions(output,manifest,manifest_hash,deadline_epoch):
    """Only full immutable COMPLETE receipts credit coverage on resume."""
    tasks={t['id']:t for t in manifest['tasks']};accepted={}
    for task_id in tasks:
        task_dir=output/'tasks'/task_id
        if not task_dir.exists():continue
        for receipt_path in sorted(task_dir.glob('attempt-*/COMPLETE.json')):
            receipt=json.loads(receipt_path.read_bytes())
            if task_id in accepted:raise RuntimeError('Duplicate completed receipts for '+task_id)
            if receipt.get('task_id')!=task_id or receipt.get('manifest_hash')!=manifest_hash or receipt.get('task_hash')!=canonical_hash(tasks[task_id]):
                raise RuntimeError('Completed receipt task/manifest linkage failed')
            if receipt.get('deadline_epoch')!=deadline_epoch:raise RuntimeError('Completed receipt belongs to a different deadline')
            task_input=json.loads((receipt_path.parent/'TASK.json').read_bytes())
            if task_input.get('task')!=tasks[task_id] or task_input.get('deadline_epoch')!=deadline_epoch or task_input.get('manifest_hash')!=manifest_hash:
                raise RuntimeError('Completed receipt task-input provenance failed')
            raw_path=receipt_path.parent/'RAW_RESULT.json'
            if filehash(raw_path)!=receipt.get('raw_sha256'):raise RuntimeError('Completed raw-result hash mismatch')
            raw=json.loads(raw_path.read_bytes())
            result=raw.get('result',{})
            if (raw.get('task_id')!=task_id or raw.get('manifest_hash')!=manifest_hash
                    or raw.get('source_hashes')!=manifest['source_hashes'] or result.get('status')!='COMPLETE' or result.get('id')!=task_id
                    or result.get('hits') or counters(result)!=receipt.get('counters')):
                raise RuntimeError('Completed receipt is not an exact complete kernel result')
            if not isinstance(raw['finished_epoch'],(int,float)) or not math.isfinite(raw['finished_epoch']) or raw['finished_epoch']>receipt['deadline_epoch']:
                raise RuntimeError('Late or invalid task timestamp incorrectly credited')
            artifacts=validate_artifacts(receipt_path.parent,result,manifest['storage_limits'])
            if artifacts!=receipt.get('dataset_artifacts'):raise RuntimeError('Resume dataset artifact receipt mismatch')
            accepted[task_id]=receipt
    return accepted


def run(manifest_path,output,code_dir=None,resume=False):
    code_dir=HERE if code_dir is None else Path(code_dir).resolve()
    manifest=json.loads(Path(manifest_path).read_bytes());validate_manifest(manifest,code_dir)
    if not set(manifest['cpus'])<=os.sched_getaffinity(0):raise RuntimeError('Requested CPU affinity unavailable')
    topology=physical_cpu_keys(manifest['cpus'])
    output=Path(output).resolve();manifest_hash=canonical_hash(manifest)
    if resume:
        if canonical_hash(json.loads((output/'MANIFEST.json').read_bytes()))!=manifest_hash:raise RuntimeError('Resume manifest mismatch')
        window=json.loads((output/'RUN.json').read_bytes())
        if window.get('manifest_hash')!=manifest_hash:raise RuntimeError('Resume window linkage mismatch')
        if list((output/'findings').glob('*.json')) or any((output/'tasks').glob('*/attempt-*/*CANDIDATE*.json')):
            raise RuntimeError('Existing candidate evidence requires independent audit before any resume')
    else:
        output.mkdir(parents=True,exist_ok=False)
        (output/'tasks').mkdir();(output/'sessions').mkdir();(output/'findings').mkdir()
        write_json(output/'MANIFEST.json',manifest)
        started=time.time();window={'start_epoch':started,'deadline_epoch':started+manifest['duration_seconds'],
            'start_utc':utc(started),'deadline_utc':utc(started+manifest['duration_seconds']),
            'duration_seconds':manifest['duration_seconds'],'manifest_hash':manifest_hash}
        write_json(output/'RUN.json',window)
        write_json(output/'CONFIG.json',{k:v for k,v in manifest.items() if k!='tasks'}|{'task_count':len(manifest['tasks']),'manifest_hash':manifest_hash,'deadline_utc':window['deadline_utc']})
    if (not math.isfinite(window['start_epoch']) or not math.isfinite(window['deadline_epoch'])
            or abs((window['deadline_epoch']-window['start_epoch'])-manifest['duration_seconds'])>1e-6):
        raise RuntimeError('Immutable run window differs from its authorized duration')
    accepted=read_completions(output,manifest,manifest_hash,window['deadline_epoch'])
    session_number=max([int(p.name) for p in (output/'sessions').iterdir() if p.name.isdecimal()]+[0])+1
    session=output/'sessions'/('%06d'%session_number);session.mkdir()
    write_json(session/'SESSION.json',{'start_utc':utc(),'resume':resume,'manifest_hash':manifest_hash,'inherited_completed':len(accepted),
        'run_window_hash':canonical_hash(window),'physical_cpu_keys':[list(k) for k in topology]})
    initial_files=regular_tree(output)
    closed_usage=[sum(size for _,size in initial_files),len(initial_files)]
    pending=[t for t in manifest['tasks'] if t['id'] not in accepted]
    task_map={t['id']:t for t in manifest['tasks']}
    ctx=mp.get_context('spawn');events=ctx.Queue();stop=ctx.Event();owned={}
    findings=[];errors=[];state='RUNNING';message='';index=0;stop_requested=False
    wall_left=max(0,window['deadline_epoch']-time.time());monotonic_deadline=time.monotonic()+wall_left
    started_session=time.monotonic();seen_hit_notices=set()
    old_handlers={}

    def stopped(signum,frame):
        nonlocal stop_requested,message
        stop_requested=True;message='Signal %d: stop requested; partial tasks remain OPEN'%signum

    if __import__('threading').current_thread() is __import__('threading').main_thread():
        for sig in (signal.SIGINT,signal.SIGTERM):old_handlers[sig]=signal.signal(sig,stopped)

    def hit_records(task_id,attempt,hits):
        nonlocal state,message
        if not isinstance(hits,list):raise ValueError('Kernel hits must be a list')
        for hit in hits:
            signature=canonical_hash({'task_id':task_id,'hit':hit})
            if signature in seen_hit_notices:continue
            seen_hit_notices.add(signature)
            try:verification=verify_hit(hit,code_dir,manifest)
            except BaseException as exc:verification={'verified':False,'status':'VERIFIER_ERROR','error':type(exc).__name__+': '+str(exc)}
            verified=verification.get('verified') is True
            finding={'type':'VERIFIED_CUBOID' if verified else 'AUDIT_REQUIRED','id':signature,
                'details':{'task_id':task_id,'attempt':str(attempt.relative_to(output)),'worker_hit':hit,'verification':verification}}
            findings.append(finding)
            # Set sticky state BEFORE attempting any fallible evidence write.
            if verified:state='VERIFIED_CUBOID';message='Independent original four-square verification succeeded; all owned work is stopping'
            elif state!='VERIFIED_CUBOID':state='AUDIT_REQUIRED';message='Worker candidate did not pass the standalone exact gate; evidence retained for audit'
            try:write_json(output/'findings'/(signature+'.json'),finding)
            except BaseException as exc:errors.append('Finding persistence error: '+str(exc))

    def handle_event(event):
        nonlocal state,message
        wid=event.get('worker_id')
        if wid not in owned:raise RuntimeError('Event from an unknown worker')
        entry=owned[wid];entry['last_update_utc']=event.get('utc',utc())
        kind=event.get('event')
        if kind=='READY':
            if event['pid']!=entry['process'].pid or event['cpu']!=entry['cpu'] or event['pgid']!=event['pid'] or event['nice']<10 or event.get('allowed_cpus')!=[entry['cpu']]:
                raise RuntimeError('Worker CPU/process isolation verification failed')
            write_json(session/(wid+'.READY.json'),event)
            entry['state']='IDLE';return
        if kind=='FATAL':raise RuntimeError('Worker initialization/execution failure: '+event.get('error','unknown'))
        task_id=event.get('task_id')
        if entry.get('task_id')!=task_id:raise RuntimeError('Worker returned a different assigned task')
        if kind=='STARTED':entry['state']='RUNNING';return
        if kind=='PROGRESS':
            payload=event['payload'];entry['phase']=payload.get('phase',payload.get('status','running'))
            entry['partial_counters']=counters(payload)
            if payload.get('hits'):hit_records(task_id,entry['attempt'],payload['hits'])
            return
        if kind!='FINISHED':raise RuntimeError('Unknown worker event')
        attempt=entry['attempt'];raw_path=attempt/'RAW_RESULT.json'
        emergency=event.get('emergency_hits',[])
        if emergency:hit_records(task_id,attempt,emergency)
        if not raw_path.exists():raise RuntimeError('Missing durable worker result: '+str(event.get('io_error')))
        raw=json.loads(raw_path.read_bytes());result=raw.get('result',{})
        if raw.get('task_id')!=task_id or raw.get('manifest_hash')!=manifest_hash or raw.get('source_hashes')!=manifest['source_hashes']:
            raise RuntimeError('Worker raw result linkage failed')
        if result.get('id',task_id)!=task_id:raise RuntimeError('Kernel result ID differs from assigned task')
        hit_records(task_id,attempt,result.get('hits',[]))
        if state in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):
            entry['state']='AUDIT_REQUIRED';return
        if event.get('io_error'):raise RuntimeError('Worker evidence I/O error: '+event['io_error'])
        check_pins(manifest,code_dir)
        outcome=result.get('status')
        if outcome not in ('COMPLETE','OPEN','ERROR'):raise RuntimeError('Invalid kernel result status')
        if outcome=='ERROR':raise RuntimeError('Kernel error at '+task_id+': '+str(result.get('error',result.get('reason','unspecified'))))
        if outcome=='OPEN' or raw['finished_epoch']>window['deadline_epoch']:
            write_json(attempt/'OPEN.json',{'task_id':task_id,'reason':'KERNEL_OPEN' if outcome=='OPEN' else 'FINISHED_AFTER_DEADLINE','manifest_hash':manifest_hash})
            entry['state']='OPEN'
            if state=='RUNNING':state='INCOMPLETE_WALL_LIMIT' if time.time()>=window['deadline_epoch'] else 'INCOMPLETE_TASK';message='Partial task remains OPEN: '+task_id
            return
        actual_counters=counters(result)
        artifacts=validate_artifacts(attempt,result,manifest['storage_limits'])
        if 'factors' in task_map[task_id] and 'm' in result:
            expected=math.prod(int(p)**int(e) for p,e in task_map[task_id]['factors'])
            if count(result['m'])!=expected:raise RuntimeError('Kernel cofactor differs from assigned factorization')
        receipt={'task_id':task_id,'task_hash':canonical_hash(task_map[task_id]),'manifest_hash':manifest_hash,
                 'raw_sha256':filehash(raw_path),'source_hashes':manifest['source_hashes'],
                 'counters':actual_counters,'deadline_epoch':window['deadline_epoch'],'completed_utc':utc(raw['finished_epoch']),
                 'attempt':str(attempt.relative_to(output)),'status':'COMPLETE',
                 'dataset_artifacts':artifacts,'cuboid_coverage_credit':0}
        write_json(attempt/'COMPLETE.json',receipt)
        finalized_files=regular_tree(attempt)
        closed_usage[0]+=sum(size for _,size in finalized_files);closed_usage[1]+=len(finalized_files)
        if task_id in accepted:raise RuntimeError('Task completion was credited twice')
        accepted[task_id]=receipt;entry['completed']+=1;entry['state']='IDLE';entry['task_id']=None;entry['attempt']=None

    def drain():
        while True:
            try:event=events.get_nowait()
            except queue.Empty:return
            handle_event(event)

    def publish(persist=True,refresh_progress=True):
        for entry in owned.values() if refresh_progress else []:
            attempt=entry.get('attempt')
            if attempt is not None and (attempt/'PROGRESS.json').exists():
                progress=json.loads((attempt/'PROGRESS.json').read_bytes())
                if progress.get('task_id')!=entry.get('task_id'):raise RuntimeError('Kernel progress belongs to a different task')
                entry['last_update_utc']=utc((attempt/'PROGRESS.json').stat().st_mtime)
        totals={key:0 for key in manifest.get('display_counter_keys',[])}
        for receipt in accepted.values():
            for name,value in receipt['counters'].items():totals[name]=totals.get(name,0)+int(value)
        rows=[{'key':'completed_tasks','label':'Complete data blocks','completed':str(len(accepted)),
               'total':str(len(manifest['tasks'])),'unit':'complete dataset receipts'}]
        displayed=set(manifest.get('display_counter_keys',totals))
        for key,value in sorted(totals.items()):
            if key not in displayed:continue
            definition=manifest.get('counter_labels',{}).get(key,{})
            rows.append({'key':key,'label':definition.get('label',key.replace('_',' ')),
                         'completed':str(value),'total':definition.get('total'),'unit':definition.get('unit','summed kernel count')})
        ids=list(accepted);limit=manifest.get('status_completed_ids_limit',200)
        visible_message=message
        if len(ids)>limit:visible_message+=' Completed task IDs list the latest %d of %d; every receipt remains on disk.'%(limit,len(ids))
        snapshot={'schema_version':1,'run_id':manifest['run_id'],'state':state,
          'start_utc':window['start_utc'],'deadline_utc':window['deadline_utc'],'last_update_utc':utc(),
          'elapsed_seconds':max(0,time.time()-window['start_epoch']),'wall_limit_seconds':manifest['duration_seconds'],
          'workers':[{'id':wid,'cpu':entry['cpu'],'state':entry['state'],'task':entry.get('task_id'),
                      'completed':str(entry['completed']),'last_update_utc':entry['last_update_utc'],
                      'phase':entry.get('phase'), 'partial_counters':entry.get('partial_counters',{}),
                      'partial_counters_receive_coverage_credit':False} for wid,entry in owned.items()],
          'counters':rows,'completed_task_ids':ids[-limit:],'completed_task_ids_total':str(len(ids)),
          'kernel_counters':{key:str(value) for key,value in sorted(totals.items())},
          'findings':findings,'errors':errors,'message':visible_message,'scope':manifest['scope'],
          'source_hashes':manifest['source_hashes'],'manifest_hash':manifest_hash,'session':session_number,
          'open_task_count':str(len(manifest['tasks'])-len(accepted))}
        if persist:write_json(output/'STATUS.json',snapshot,exclusive=False)
        return snapshot

    try:
        publish()
        # Never extend an expired authorized window merely by restarting.
        if wall_left<=0:state='INCOMPLETE_WALL_LIMIT';message='Original immutable deadline already expired; no workers launched'
        elif not pending:state='COMPLETE_DATASET';message='All manifest task receipts are already complete'
        else:
            for number,cpu in enumerate(manifest['cpus'][:len(pending)]):
                wid='W%02d'%number;commands=ctx.Queue(maxsize=1)
                process=ctx.Process(target=worker_loop,args=(wid,cpu,commands,events,stop,str(code_dir),manifest_hash,manifest['kernel'],manifest['source_hashes'],manifest['storage_limits']),name=wid)
                process.start()
                owned[wid]={'process':process,'start_ticks':process_start(process.pid),'commands':commands,'cpu':cpu,
                    'state':'STARTING','task_id':None,'attempt':None,'completed':0,'last_update_utc':utc()}
                write_json(session/(wid+'.PROCESS.json'),{'pid':process.pid,'start_ticks':owned[wid]['start_ticks'],'cpu':cpu,'session':session_number})
            last_publish=0
            while state=='RUNNING':
                drain()
                if state!='RUNNING':break
                if stop_requested:state='INCOMPLETE_STOPPED';break
                if time.monotonic()>=monotonic_deadline:state='INCOMPLETE_WALL_LIMIT';message='2-hour/manifest deadline reached; unfinished tasks remain OPEN';break
                for wid,entry in owned.items():
                    if not entry['process'].is_alive():raise RuntimeError('Owned worker exited unexpectedly: '+wid)
                    if entry['state']=='IDLE' and index<len(pending):
                        storage=storage_preflight(output,manifest['storage_limits'],sum(e.get('task_id') is not None for e in owned.values()),closed_usage,metadata_slots=len(manifest['cpus'])+8)
                        if not storage['allowed']:
                            state='INCOMPLETE_STORAGE_LIMIT';message='No new task dispatched: '+storage['reason']
                            write_json(session/'STORAGE_STOP.json',storage);break
                        task=pending[index];index+=1;task_dir=output/'tasks'/task['id'];task_dir.mkdir(exist_ok=True)
                        numbers=[int(p.name.split('-')[1]) for p in task_dir.glob('attempt-*') if p.is_dir() and p.name.split('-')[-1].isdecimal()]
                        attempt=task_dir/('attempt-%06d'%(max(numbers,default=0)+1));attempt.mkdir()
                        write_json(attempt/'TASK.json',{'task':task,'manifest_hash':manifest_hash,'deadline_epoch':window['deadline_epoch'],'session':session_number})
                        entry.update(state='DISPATCHED',task_id=task['id'],attempt=attempt,last_update_utc=utc(),phase=None,partial_counters={})
                        entry['commands'].put({'task':task,'attempt':str(attempt),'deadline_epoch':window['deadline_epoch']})
                if len(accepted)==len(manifest['tasks']):check_pins(manifest,code_dir);state='COMPLETE_DATASET';message='Every named data block has an accepted COMPLETE receipt; this is not new cuboid coverage';break
                if time.monotonic()-last_publish>=manifest.get('heartbeat_seconds',2):
                    check_pins(manifest,code_dir);publish();last_publish=time.monotonic()
                time.sleep(.05)
    except BaseException as exc:
        errors.append(type(exc).__name__+': '+str(exc))
        if state not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):state='FAILED'
        message='Exact campaign halted; no partial work receives completion credit'
    finally:
        stop.set()
        for entry in owned.values():
            try:entry['commands'].put_nowait(None)
            except queue.Full:pass
        end=time.monotonic()+manifest.get('grace_seconds',3)
        while any(entry['process'].is_alive() for entry in owned.values()) and time.monotonic()<end:
            try:drain()
            except BaseException as exc:
                errors.append('Cleanup receipt error: '+str(exc))
                if state not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):state='FAILED'
            time.sleep(.05)
        for entry in owned.values():
            try:signal_owned(entry,signal.SIGTERM)
            except BaseException as exc:errors.append('Owned SIGTERM error: '+str(exc))
        end=time.monotonic()+manifest.get('termination_grace_seconds',2)
        while any(entry['process'].is_alive() for entry in owned.values()) and time.monotonic()<end:time.sleep(.05)
        for entry in owned.values():
            try:signal_owned(entry,signal.SIGKILL)
            except BaseException as exc:errors.append('Owned SIGKILL error: '+str(exc))
            entry['process'].join(timeout=2)
        try:drain()
        except BaseException as exc:
            errors.append('Final receipt error: '+str(exc))
            if state not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):state='FAILED'
        # Recover a durable hit notice even if the worker died before its
        # queue message, or while cleanup was already in progress.
        for entry in owned.values():
            attempt=entry.get('attempt')
            if attempt is not None:
                for name in ['CANDIDATE_NOTICE.json','KERNEL_CANDIDATE.json']:
                    if not (attempt/name).exists():continue
                    try:
                        notice=json.loads((attempt/name).read_bytes())
                        reported=notice.get('hits',[notice['hit']] if 'hit' in notice else [])
                        if not reported:raise RuntimeError('Candidate notice contains no reconstructible coordinates')
                        hit_records(entry['task_id'],attempt,reported)
                    except BaseException as exc:
                        errors.append('Candidate notice recovery failed: '+str(exc))
                        if state!='VERIFIED_CUBOID':state='AUDIT_REQUIRED'
            entry['state']='STOPPED_OPEN' if entry.get('task_id') else 'STOPPED'
            entry['commands'].close()
        if state=='COMPLETE_DATASET' and len(accepted)!=len(manifest['tasks']):state='FAILED';errors.append('Completion count mismatch')
        try:
            try:final=publish()
            except BaseException as exc:
                errors.append('Final status persistence error: '+str(exc))
                if state not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):state='FAILED'
                final=publish(persist=False,refresh_progress=False)
            try:write_json(session/'FINAL.json',final)
            except BaseException as exc:
                errors.append('Final session receipt persistence error: '+str(exc))
                if state not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):state='FAILED'
                final=publish(persist=False,refresh_progress=False)
                try:write_json(output/'STATUS.json',final,exclusive=False)
                except BaseException:pass
        finally:
            events.close()
            for sig,handler in old_handlers.items():signal.signal(sig,handler)
    return final


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    make=sub.add_parser('make-manifest');make.add_argument('--tasks',type=Path,required=True);make.add_argument('--scope',type=Path,required=True)
    make.add_argument('--out',type=Path,required=True);make.add_argument('--code-dir',type=Path,default=HERE)
    make.add_argument('--kernel',default='collect_lift_data.py');make.add_argument('--sources',default='');make.add_argument('--cpus',default=','.join(map(str,range(16))))
    make.add_argument('--seconds',type=float,default=MAX_RUN_SECONDS);make.add_argument('--run-id',default='exact-lift-data-collection')
    go=sub.add_parser('run');go.add_argument('--manifest',type=Path,required=True);go.add_argument('--out',type=Path,required=True)
    go.add_argument('--code-dir',type=Path,default=HERE);go.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    if args.action=='make-manifest':
        manifest=make_manifest(json.loads(args.tasks.read_bytes()),args.code_dir,json.loads(args.scope.read_bytes()),
            list(map(int,args.cpus.split(','))),args.seconds,args.kernel,[x for x in args.sources.split(',') if x],args.run_id)
        write_json(args.out,manifest);print(json.dumps({'manifest_hash':canonical_hash(manifest),'tasks':len(manifest['tasks'])}));return 0
    result=run(args.manifest,args.out,args.code_dir,args.resume)
    exit_code=0 if result['state']=='COMPLETE_DATASET' else 42 if result['state']=='VERIFIED_CUBOID' else 43 if result['state']=='AUDIT_REQUIRED' else 1
    try:print(json.dumps({k:result[k] for k in ['state','counters','findings','errors','open_task_count']},sort_keys=True),flush=True)
    except OSError:return exit_code if exit_code in (42,43) else 1
    return exit_code


if __name__=='__main__':raise SystemExit(main())
