#!/usr/bin/env python3
"""Read-only live-deployment check. Output is evidence, not search credit."""
import argparse,json,os,subprocess,time
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True)
    args=ap.parse_args();base=args.base
    state=json.loads((base/'window12h/WINDOW_STATE.json').read_text())
    status=json.loads((base/'work/status.json').read_text())
    assert state['started_epoch_ns']=='1789265345437169991'
    assert state['deadline_epoch_ns']=='1789308545437169991'
    assert state['config']['cpus']==list(range(44))
    assert status['worker_capacity']==44 and status['cpus']==list(range(44))
    assert status['status']=='RUNNING' and status['families']['failed']==0
    assert status['families']['completed']>=11417
    assert int(status['numbers']['completed_lower_bound'])>=652274082779
    assert not status.get('hits') and not status.get('errors')
    checked=[]
    # Snapshot children may already be finished: families are subsecond while
    # the public snapshot is refreshed once per second. Sample the live kernel
    # child list instead, and skip children still in the taskset launcher.
    parent=status['controller_pid']
    children=Path(f'/proc/{parent}/task/{parent}/children').read_text().split()
    for text in children:
        pid=int(text)
        try:
            command=Path(f'/proc/{pid}/comm').read_text().strip()
            if not command.startswith('balanced_native'):continue
            affinity=os.sched_getaffinity(pid)
        except (ProcessLookupError,FileNotFoundError):continue
        assert len(affinity)==1 and affinity<=set(range(44))
        checked.extend(affinity)
    assert checked,'No live worker affinity sampled'
    service=subprocess.check_output(['systemctl','--user','show','cuboid-structural-12h.service',
        '-p','ActiveState','-p','SubState','-p','MainPID','-p','MemoryCurrent','-p','MemoryPeak',
        '-p','TasksCurrent','-p','MemoryMax','-p','TasksMax'],text=True)
    assert 'ActiveState=active' in service and 'SubState=running' in service
    result=dict(status='PASS',observed_epoch_ns=str(time.time_ns()),
                scope='Live deadline, configuration, monotone committed counters and sampled actual child affinity; not a rerun of all search receipts',
                snapshot=status,affinity_checked_cpu_ids=checked,service=service,
                window_config=state['config'],started_epoch_ns=state['started_epoch_ns'],
                deadline_epoch_ns=state['deadline_epoch_ns'])
    print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
