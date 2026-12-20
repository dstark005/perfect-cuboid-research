#!/usr/bin/env python3
"""A sleeping, deadline-locked payload for an external Windows wsl.exe client.

No services, power policy, GPU API, search process or distribution setting is
changed. Exits no later than the original remaining wall/monotonic duration.
"""
from pathlib import Path
import argparse
import fcntl
import hashlib
import json
import os
import re
import signal
import time

ORIGINAL_DEADLINE_NS=1789308545437169991
BASE=Path('/home/researcher/cuboid_structural_gpu/20260913')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--deadline-ns',type=int,required=True)
    p.add_argument('--receipt-dir',type=Path,required=True)
    p.add_argument('--distro',required=True)
    p.add_argument('--nonce',required=True)
    args=p.parse_args()
    assert args.deadline_ns==ORIGINAL_DEADLINE_NS
    assert args.receipt_dir.resolve()==BASE/'work/wsl_lifetime_guard'
    assert args.distro in ('PerfectCuboid','Ubuntu-24.04')
    assert os.environ.get('WSL_DISTRO_NAME')==args.distro
    assert os.getuid()==1000
    assert re.fullmatch('[0-9a-f]{32}',args.nonce)
    remaining=args.deadline_ns-time.time_ns()
    assert 0<remaining<=12*3600*1000000000
    args.receipt_dir.mkdir(parents=True,exist_ok=True)
    lock=(args.receipt_dir/'lease.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    started=time.time_ns();monotonic_end=time.monotonic_ns()+remaining
    pid=os.getpid()
    start_ticks=int(Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19])
    stopped=[False]
    def halt(signum,frame):stopped[0]=True
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
    fixed=dict(distro=args.distro,nonce=args.nonce,pid=pid,ppid=os.getppid(),uid=os.getuid(),
               process_start_ticks=start_ticks,deadline_epoch_ns=args.deadline_ns,
               started_epoch_ns=started,
               source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               purpose='keep one explicit Windows-owned WSL client alive until the original compute deadline',
               no_GPU_or_search_work=True,no_power_or_system_setting_changes=True)
    def record(status):
        row=dict(fixed,status=status,heartbeat_epoch_ns=time.time_ns())
        target=args.receipt_dir/'LEASE.json';temp=args.receipt_dir/f'LEASE.{pid}.tmp'
        with temp.open('w') as stream:
            json.dump(row,stream,sort_keys=True);stream.write('\n');stream.flush();os.fsync(stream.fileno())
        os.replace(temp,target)
    while not stopped[0]:
        left=min(args.deadline_ns-time.time_ns(),monotonic_end-time.monotonic_ns())
        if left<=0:break
        record('RUNNING')
        time.sleep(min(30,left/1000000000))
    record('STOPPED_EARLY' if stopped[0] else 'DEADLINE_COMPLETED')
    lock.close()


if __name__=='__main__':main()
