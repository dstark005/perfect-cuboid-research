#!/usr/bin/env python3
"""Exclusive, durable laptop GPU controls and matched interval experiments.

These experiments never claim production coverage. All raw output is fsynced;
an exact unplanted witness stops the experiment and is saved independently.
Run under code/kroute/capped.sh 1.
"""
import argparse, fcntl, hashlib, json, math, os, re, subprocess, sys, threading, time
from pathlib import Path

STAGE = Path(__file__).resolve().parents[1]
ROOT = STAGE.parents[2]
UUID = os.environ.get('CUBOID_TEST_GPU_UUID','GPU-00000000-0000-0000-0000-000000000000')
PAT = re.compile(r'searched (\d+) odd x in \[(\d+),(\d+)\) in ([\d.]+)s .*?: (\d+) probe hits, (\d+) heavy, (\d+) giant, (\d+) flagged for CPU \[sieve ([\d.]+)s light ([\d.]+)s heavy ([\d.]+)s giant ([\d.]+)s\]')
BIN = {'baseline': STAGE/'bin/baseline', 'capacity': STAGE/'bin/capacity_1q'}
for name in ('dyadic', 'target_support', 'matson_edge', 'max_partner', 'grouped_dyadic', 'combined', 'winner', 'target_capacity'):
    BIN[name] = STAGE/'code'/('campaign_'+name+'_sm86')

def probes(output):
    result = []
    for line in output.splitlines():
        if not line.startswith('P '): continue
        x, yl, yh, zl, zh, cl, ch = map(int, line.split()[1:])
        result.append((x, min(yl+(yh<<64),zl+(zh<<64)), max(yl+(yh<<64),zl+(zh<<64)), cl+(ch<<64)))
    return sorted(result)

def telemetry():
    p = subprocess.run(['nvidia-smi','--id='+UUID,'--query-gpu=temperature.gpu,clocks.sm,power.draw,utilization.gpu,memory.used','--format=csv,noheader,nounits'],capture_output=True,text=True)
    return p.stdout.strip()

class Review:
    def __init__(self, name):
        self.folder = STAGE/'bench'/name
        self.folder.mkdir(parents=True,exist_ok=False)
        self.fd = os.open('/tmp/perfect-cuboid-gpu-'+hashlib.sha256(UUID.encode()).hexdigest()+'.lock',os.O_CREAT|os.O_RDWR,0o600)
        fcntl.flock(self.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.rows = []

    def run(self, name, x, count, extra=(), label='', prefix=(), expect_summary=True):
        binary = BIN.get(name, Path(name))
        args = ([*map(str,prefix),str(binary),str(x),str(x+2*count),'0','--mode','0','--body-min','9007199254740992',*map(str,extra)] if count is not None else [str(binary),*map(str,extra)])
        seq = len(self.rows)
        path = self.folder/f'{seq:03d}_{binary.name}.raw.jsonl'
        before = telemetry(); start = time.perf_counter()
        env = dict(os.environ,CUDA_VISIBLE_DEVICES=UUID)
        collected = {'stdout':[],'stderr':[]}; errors=[]; guard=threading.Lock()
        with open(path,'xb',buffering=0) as log:
            p = subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
            def read(stream, pipe):
                for raw in iter(pipe.readline,b''):
                    text = raw.decode('utf-8','replace')
                    with guard:
                        log.write((json.dumps(dict(time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),stream=stream,text=text))+'\n').encode())
                        if stream=='stderr' or text.startswith(('P ', 'F ')): os.fsync(log.fileno())
                    collected[stream].append(text)
                    if text.startswith('P ') and '--plant' not in args:
                        try:
                            a,b,c,_ = probes(text)[0]
                            norms = (a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c)
                            roots = tuple(math.isqrt(v) for v in norms)
                            if min(a,b,c)>0 and len({a,b,c})==3 and all(r*r==v for r,v in zip(roots,norms)):
                                witness = self.folder/'EXACT_CUBOID_REQUIRES_GMP.json'
                                with open(witness,'x') as f:
                                    json.dump(dict(edges=[a,b,c],diagonals=roots,raw=text),f);f.flush();os.fsync(f.fileno())
                                errors.append('EXACT WITNESS SAVED; perform independent GMP verification and campaign notification')
                                p.terminate()
                        except Exception as e: errors.append(repr(e));p.terminate()
                pipe.close()
            threads=[threading.Thread(target=read,args=(s,getattr(p,s))) for s in collected]
            for t in threads:t.start()
            expired=[]
            def expire():
                expired.append(True)
                if p.poll() is None: p.kill()
            watchdog=threading.Timer(240,expire);watchdog.start()
            try: rc=p.wait()
            finally: watchdog.cancel();watchdog.join()
            if expired:errors.append('timeout')
            for t in threads:t.join()
            os.fsync(log.fileno())
        wall = time.perf_counter()-start
        out,err = ''.join(collected['stdout']),''.join(collected['stderr'])
        match = PAT.search(err)
        row = dict(name=name,label=label,args=args,start=x,odd_edges=count,process_seconds=wall,returncode=rc,before=before,after=telemetry(),binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),raw_log=str(path),probes=probes(out))
        if match:
            f=match.groups();row.update(seconds=float(f[3]),heavy=int(f[5]),giant=int(f[6]),flagged=int(f[7]),stages=dict(zip(('sieve','light','medium','giant'),map(float,f[8:]))))
            if tuple(map(int,f[:3]))!=(count,x,x+2*count) or int(f[4])!=len(row['probes']) or int(f[7]): errors.append('incomplete/mismatched native receipt')
        elif expect_summary: errors.append('missing success summary')
        if rc:errors.append('nonzero exit')
        if any(s.startswith('F ') for s in out.splitlines()):errors.append('fallback record')
        row['diagnostics']=[line for line in err.splitlines() if line.startswith('# ')]; row['errors']=errors; self.rows.append(row)
        (self.folder/'results.json').write_text(json.dumps(self.rows,indent=2)+'\n')
        print(json.dumps({k:row.get(k) for k in ('name','label','start','odd_edges','seconds','process_seconds','stages','before','after','errors')}),flush=True)
        if errors:raise RuntimeError(errors)
        return row,out,err

def controls(review,names):
    fixture=STAGE/'code/dyadic_device_control_sm86'
    if 'dyadic' in names:
        review.run(str(fixture),0,None,[STAGE/'code/dyadic_device_input.txt'],label='device valuation fixture',expect_summary=False)
    for name in names:
        review.run(name,3,1,['--selftest'],label='native residue selftest')
        for x,target,mode in ((117,244,0),(117,244,2),(85,732,2),(334639305,244*(5*7*11*17*19*23),1)):
            row,_,_=review.run(name,x,1,['--mode',mode,'--plant',x,target,0],label='positive control')
            if not row['probes']:raise AssertionError((name,x,'missing positive'))
        for x in (255255,32244466959705):
            y=(x*x-1)//2;z=3*(y//4);c=5*(y//4)
            extra=['--plant',x,z%2**64,z>>64,c%2**64,c>>64]
            row,_,_=review.run(name,x,1,extra,label='medium positive control')
            if (x,min(y,z),max(y,z),c) not in row['probes']:raise AssertionError((name,x,'missing medium positive'))
        for x in (85,255255,24938113575375):
            _,got,_=review.run(name,x,1,['--dump',x],label='full dump',expect_summary=False)
            baseline=review.folder/f'dump_{x}.txt'
            if baseline.exists():
                if got!=baseline.read_text():raise AssertionError((name,x,'dump differs'))
            else:baseline.write_text(got)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True);ap.add_argument('--names',nargs='+',default=['baseline','dyadic','target_support','matson_edge']);ap.add_argument('--controls',action='store_true');ap.add_argument('--count',type=int,default=8000000);ap.add_argument('--repeats',type=int,default=3);ap.add_argument('--starts',nargs='+',type=int,default=[33200000000001,37500000000001,49999984000001]);ap.add_argument('--warmup',type=int,default=20000000)
    a=ap.parse_args();review=Review(a.tag)
    if a.controls:controls(review,a.names)
    if a.warmup:review.run(a.names[0],33200000000001,a.warmup,label='warmup')
    for x in a.starts:
        for r in range(a.repeats):
            for name in a.names if r%2==0 else a.names[::-1]:
                review.run(name,x,a.count,label=f'matched repeat {r}')

if __name__=='__main__':main()
