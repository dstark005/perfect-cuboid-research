#!/usr/bin/env python3
"""Collect immutable experiment results from the authorized Broadwell host."""
from pathlib import Path
import json
import hashlib
import subprocess
import sys
import time
import psutil

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT/'research/near_miss_ladder_20260911/code'))
import fleet_admin
from expansion_runner import atomic,read,digest

REMOTE='/home/researcher/cuboid_training/near_miss_expansion_20260911'
SCRIPT='''import json,pathlib,os
b=pathlib.Path("/home/researcher/cuboid_training/near_miss_expansion_20260911")
def read(p):
 try:return json.loads(p.read_bytes())
 except FileNotFoundError:return None
status=read(b/"work/status.json")
results=[str(p.relative_to(b)) for p in sorted((b/"work/results").glob("*.json.gz"))]
summaries=[str(p.relative_to(b)) for p in sorted((b/"work/summaries").glob("*.json"))]
alerts=[str(p.relative_to(b)) for p in sorted((b/"alerts").glob("*.json"))]
if (b/"CANDIDATE_HALT.json").exists():alerts.append("CANDIDATE_HALT.json")
print(json.dumps(dict(status=status,results=results,summaries=summaries,alerts=alerts,logical_cpu_count=os.cpu_count(),release=read(b/"release.json")),separators=(",",":")))
'''


def notify_local(case_id,phase):
    marker=BASE/'audit/notifications'/(case_id+'_'+phase+'.json')
    if marker.exists():return
    message=('A perfect cuboid passed independent integer checks.' if phase=='verified' else
        'An exact cuboid candidate was captured. The search has paused for independent verification.')
    atomic(marker,dict(case_id=case_id,phase=phase,at=time.time(),message=message))
    print('\a'+message+' Open http://localhost:8794/',flush=True)
    executable=Path('/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe')
    if executable.exists():
        command="Add-Type -AssemblyName System.Windows.Forms; [System.Media.SystemSounds]::Exclamation.Play(); [System.Windows.Forms.MessageBox]::Show('"+message+" Open http://localhost:8794/','Cuboid search alert')"
        subprocess.Popen([str(executable),'-NoProfile','-NonInteractive','-Command',command],
            stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)


def candidate_pipeline(packet,notifications=True):
    """Verification outlives the remote worker group that stops on a zero."""
    status=packet['status']
    if not status.get('alerts',{}).get('candidate_count'):return True
    pending=[p for p in packet['alerts'] if p.endswith('_pending.json')]
    if not pending:return False
    finished=True
    for rel in pending:
        path=BASE/rel
        if not path.exists():finished=False;continue
        source=read(path);case_id=source['case_id']
        if not (BASE/'work/cases'/(case_id+'.json')).is_file():
            raise ValueError('Candidate does not name an admitted case')
        source_sha=digest(path)
        output=BASE/'audit/independent_candidates'/(case_id+'.json')
        result=read(output)
        if result and (result.get('source_pending_sha256')!=source_sha or result.get('case_id')!=case_id):
            raise ValueError('Independent verification provenance mismatch')
        if notifications:notify_local(case_id,'pending')
        if result is not None:
            status['alerts']['local_independent_status']=result['status']
            if result.get('verified'):
                status['alerts']['verified_count']=max(1,status['alerts'].get('verified_count',0))
                if notifications:notify_local(case_id,'verified')
            elif result['status']=='ERROR':
                status['error']='Independent candidate verification needs attention; the original coordinates remain saved.'
            continue
        finished=False
        job_path=BASE/'work/verification_jobs'/(case_id+'.json')
        job=read(job_path,{})
        active=False
        try:
            process=psutil.Process(job['pid'])
            active=abs(process.create_time()-job['created_at'])<.01 and process.status()!=psutil.STATUS_ZOMBIE
        except (KeyError,psutil.Error):pass
        if not active:
            output.parent.mkdir(parents=True,exist_ok=True)
            log=open(output.with_suffix('.log'),'ab',buffering=0)
            cmd=[sys.executable,str(BASE/'code/extreme_verify_alert.py'),'--pending',str(path),'--output',str(output),
                '--expected-sha256',source_sha,'--expected-case-id',case_id]
            process=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
            log.close()
            atomic(job_path,dict(pid=process.pid,created_at=psutil.Process(process.pid).create_time(),source_sha256=source_sha))
        status['alerts']['local_independent_status']='VERIFYING'
    return finished


def main():
    last_log=0
    while True:
        try:
            packet=json.loads(fleet_admin.call('home',SCRIPT,30))
            if packet['release']!=read(BASE/'release.json'):
                raise ValueError('Remote release differs from local frozen release')
            status=packet['status']
            if status is None:
                raise RuntimeError('Remote experiment has no runner status yet')
            status['mirror_received_at']=time.time()
            status['host_logical_cpus']=packet['logical_cpu_count']
            status['host_cpu_percent']={'z840 Broadwell':status.get('host_cpu_percent')}
            status['host_cpu_observed_at']=status.get('updated_at')
            atomic(BASE/'work/status.json',status)
            all_files=packet['results']+packet['summaries']+packet['alerts']
            missing=[p for p in all_files if not (BASE/p).exists()]
            best=[]
            for level in status.get('levels',[]):
                for key in ('best_case',):
                    record=level.get(key)
                    if record and record.get('record_path') in missing:
                        best.append(record['record_path'])
            ordered=list(dict.fromkeys(packet['alerts']+best+missing))[:100]
            if ordered:
                fleet_admin.sync_files('home',ordered,REMOTE,str(BASE))
            verified_finished=candidate_pipeline(packet)
            atomic(BASE/'work/status.json',packet['status'])
            remaining=[p for p in all_files if not (BASE/p).exists()]
            atomic(BASE/'work/mirror_state.json',dict(status='HEALTHY',updated_at=time.time(),
                remote_results=len(packet['results']),local_results=len(packet['results'])-sum(p in packet['results'] for p in remaining),
                remaining_files=len(remaining),release_sha256=digest(BASE/'release.json')))
            if time.time()-last_log>60:
                print(json.dumps(dict(status=status['status'],completed=sum(l['completed'] for l in status['levels']),
                    local_result_files=sum((BASE/p).exists() for p in packet['results']))),flush=True)
                last_log=time.time()
            if status['status'] in ('COMPLETE','INCOMPLETE','BUDGET_REACHED','CANDIDATE_HALT','STOPPED') and not remaining and verified_finished:
                atomic(BASE/'audit/collection_receipt.json',dict(status=status['status'],at=time.time(),
                    completed=sum(l['completed'] for l in status['levels']),collected_results=len(packet['results']),
                    release_sha256=digest(BASE/'release.json')))
                return
        except Exception as exc:
            message=type(exc).__name__+': '+str(exc)[-1200:]
            atomic(BASE/'work/mirror_state.json',dict(status='ERROR',updated_at=time.time(),error=message))
            status=read(BASE/'work/status.json',{})
            status['status']='COLLECTION_ERROR'
            status['job_status']='COLLECTION_ERROR'
            status['error']='Broadwell collection: '+message
            atomic(BASE/'work/status.json',status)
            print(message,flush=True)
        time.sleep(5)


if __name__=='__main__':
    main()
