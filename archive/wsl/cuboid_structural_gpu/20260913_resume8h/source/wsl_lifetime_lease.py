#!/usr/bin/env python3
"""New-run-only sleeping Windows-owned WSL client; no search or settings."""
import argparse,fcntl,hashlib,json,os,re,signal,time
from pathlib import Path

BASE=Path('/home/researcher/cuboid_structural_gpu/20260913_resume8h')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--deadline-ns',type=int,required=True)
    p.add_argument('--distro',required=True)
    p.add_argument('--nonce',required=True)
    p.add_argument('--window-sha256',required=True)
    args=p.parse_args()
    raw=(BASE/'source/RUN_WINDOW.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==args.window_sha256
    window=json.loads(raw);deadline=int(window['deadline_epoch_ns'])
    assert deadline-int(window['started_epoch_ns'])==int(window['duration_seconds'])*10**9==28800*10**9
    assert args.deadline_ns==deadline
    assert args.distro in ('PerfectCuboid','Ubuntu-24.04')
    assert os.environ.get('WSL_DISTRO_NAME')==args.distro and os.getuid()==1000
    assert re.fullmatch('[0-9a-f]{32}',args.nonce)
    left=deadline-time.time_ns();assert 0<left<=28800*10**9
    folder=BASE/'work/wsl_lifetime_guard';folder.mkdir(parents=True,exist_ok=True)
    lock=(folder/'lease.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    stop=[False]
    signal.signal(signal.SIGTERM,lambda *_:stop.__setitem__(0,True))
    signal.signal(signal.SIGINT,lambda *_:stop.__setitem__(0,True))
    mono_end=time.monotonic_ns()+left
    fixed=dict(nonce=args.nonce,distro=args.distro,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),
        process_start_ticks=int(Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19]),
        deadline_epoch_ns=str(deadline),started_epoch_ns=str(time.time_ns()),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        window_sha256=args.window_sha256,
        purpose='Explicit Windows-owned WSL client for the authorized eight-hour resumed GPU run',
        no_GPU_or_search_work=True,no_power_or_system_setting_changes=True)
    def record(status):
        value=dict(fixed,status=status,heartbeat_epoch_ns=str(time.time_ns()))
        target=folder/'LEASE.json';temp=folder/'LEASE.tmp'
        with temp.open('w') as f:json.dump(value,f,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(temp,target);fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    try:
        while not stop[0]:
            left=min(deadline-time.time_ns(),mono_end-time.monotonic_ns())
            if left<=0:break
            record('RUNNING');time.sleep(min(30,left/10**9))
        record('STOPPED_EARLY' if stop[0] else 'DEADLINE_COMPLETED')
    finally:lock.close()

if __name__=='__main__':main()
