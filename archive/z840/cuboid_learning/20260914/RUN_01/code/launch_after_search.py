#!/usr/bin/env python3
"""Queue a new bounded data job without touching the existing exact search."""
from datetime import datetime,timezone
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

OLD_UNIT='cuboid-correlated-rotation-20260914-v1.service'
OLD_STATUS=Path('/home/researcher/cuboid_novel_exact/20260914/RUN_01/run/STATUS.json')
NOT_BEFORE=datetime.fromisoformat('2026-09-14T19:17:38.709912+00:00').timestamp()


def now():return datetime.now(timezone.utc).isoformat()


def publish(path,value):
    tmp=path.with_name(path.name+'.tmp.'+str(os.getpid()))
    with tmp.open('w') as out:
        json.dump(value,out,sort_keys=True,separators=(',',':'));out.write('\n')
        out.flush();os.fsync(out.fileno())
    os.replace(tmp,path)


def gate(status,unit_state,epoch):
    if status.get('findings') or status.get('state') in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):
        return 'HOLD','Prior search has a candidate requiring attention'
    if status.get('errors') or status.get('state')=='FAILED':
        return 'HOLD','Prior search reports an error; new data job is held for review'
    if epoch<NOT_BEFORE:return 'WAIT','Waiting for the original 16-hour deadline'
    if unit_state in ('active','activating','deactivating','reloading'):
        return 'WAIT','Waiting for the original search unit to finish cleanup'
    if status.get('state') not in ('INCOMPLETE_WALL_LIMIT','COMPLETE_SPECIFIED_DOMAIN'):
        return 'WAIT','Prior search does not yet have an accepted terminal status'
    return 'READY','Prior search stopped; beginning the separate data-collection window'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True)
    ap.add_argument('--max-wait-seconds',type=int,default=3600)
    args=ap.parse_args();base=args.base.resolve();code=base/'code';public=base/'public'
    sys.path.insert(0,str(code))
    from cpu_campaign import validate_manifest
    manifest=json.loads((base/'DATA_MANIFEST.json').read_bytes())
    validate_manifest(manifest,code)
    assert public.is_dir() and not (base/'run').exists()
    stop=False;child=None
    def stopping(signum,frame):
        nonlocal stop
        stop=True
    for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,stopping)
    queued_at=now();started=time.monotonic()
    status={
        'state':'QUEUED','start_utc':None,'deadline_utc':None,
        'last_update_utc':queued_at,'elapsed_seconds':0,'wall_limit_seconds':7200,
        'workers':[],'counters':[{'key':'completed_tasks','label':'Complete data blocks',
            'completed':'0','total':str(len(manifest['tasks'])),'unit':'not cuboid coverage'}],
        'findings':[],'errors':[],'scope':manifest['scope'],
        'source_hashes':manifest['source_hashes'],
        'message':'Queued behind the unchanged original search; no dataset runtime consumed yet.',
        'queued_utc':queued_at,
    }
    publish(public/'CONFIG.json',{k:v for k,v in manifest.items() if k!='tasks'}|
            {'task_count':len(manifest['tasks'])})
    publish(public/'STATUS.json',status)
    try:
        while not stop:
            if time.monotonic()-started>args.max_wait_seconds:
                raise RuntimeError('Queue wait limit reached without starting a new workload')
            previous=json.loads(OLD_STATUS.read_bytes())
            result=subprocess.run(['systemctl','--user','show',OLD_UNIT,'--property=ActiveState','--value'],
                                  text=True,capture_output=True,timeout=10)
            unit=result.stdout.strip() or 'unknown'
            decision,message=gate(previous,unit,time.time())
            status.update(last_update_utc=now(),message=message,
                prior_search_state=previous.get('state'),prior_unit_state=unit)
            if decision=='HOLD':
                status.update(state='AUDIT_REQUIRED',message=message)
                publish(public/'STATUS.json',status);return 43
            if decision=='READY':break
            publish(public/'STATUS.json',status)
            for _ in range(20):
                if stop:break
                time.sleep(1)
        if stop:
            status.update(state='INCOMPLETE_STOPPED',last_update_utc=now(),message='Queue stopped; no new arithmetic job launched')
            publish(public/'STATUS.json',status);return 1
        validate_manifest(manifest,code)
        child=subprocess.Popen([sys.executable,'-B',str(code/'cpu_campaign.py'),'run',
            '--manifest',str(base/'DATA_MANIFEST.json'),'--out',str(base/'run'),'--code-dir',str(code)],
            start_new_session=True)
        while child.poll() is None:
            if stop:
                child.send_signal(signal.SIGTERM);break
            current=base/'run/STATUS.json'
            if current.exists():publish(public/'STATUS.json',json.loads(current.read_bytes()))
            config=base/'run/CONFIG.json'
            if config.exists():publish(public/'CONFIG.json',json.loads(config.read_bytes()))
            time.sleep(2)
        if child.poll() is None:
            try:child.wait(timeout=20)
            except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
        current=base/'run/STATUS.json'
        if not current.exists():raise RuntimeError('Data controller exited without a status receipt')
        final=json.loads(current.read_bytes());publish(public/'STATUS.json',final)
        publish(base/'LAUNCH_RESULT.json',{'queued_utc':queued_at,'finished_utc':now(),
            'controller_returncode':child.returncode,'state':final.get('state'),
            'prior_search_untouched':True})
        return child.returncode
    except BaseException as exc:
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGTERM)
            try:child.wait(timeout=20)
            except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
        current=base/'run/STATUS.json'
        if current.exists():
            try:status=json.loads(current.read_bytes())
            except (ValueError,OSError):pass
        # Never replace a discovered candidate with a generic failure status.
        if status.get('state') not in ('VERIFIED_CUBOID','AUDIT_REQUIRED'):status['state']='FAILED'
        status.setdefault('errors',[]).append(type(exc).__name__+': '+str(exc))
        status['last_update_utc']=now();publish(public/'STATUS.json',status)
        raise


if __name__=='__main__':raise SystemExit(main())
