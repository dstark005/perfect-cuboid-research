#!/usr/bin/env python3
"""Sequential pinned one-thread benchmark; no service, network or GPU operations."""
import argparse,hashlib,json,os,resource,signal,subprocess,threading,time
from pathlib import Path

HERE=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cpu_stat():
 return {r[0]:list(map(int,r[1:])) for line in Path('/proc/stat').read_text().splitlines() if (r:=line.split())[0].startswith('cpu') and r[0]!='cpu'}
def metadata(cpu,sibling):
 frequencies={}
 for text in Path('/proc/cpuinfo').read_text().split('\n\n'):
  fields=dict(v.split(':',1) for v in text.splitlines() if ':' in v);fields={k.strip():v.strip() for k,v in fields.items()}
  if fields.get('processor') in (str(cpu),str(sibling)):frequencies[fields['processor']]=fields.get('cpu MHz')
 return dict(proc_stat=cpu_stat(),cpu_mhz_reported=frequencies)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True);ap.add_argument('--output',required=True);ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--sibling',type=int,required=True);a=ap.parse_args()
 os.sched_setaffinity(0,{a.cpu});os.nice(9)
 plan=json.loads(Path(a.plan).read_text());out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
 rows=[];reference={}
 for i,j in enumerate(plan['jobs']):
  binary=HERE/j['binary'];args=[str(binary),*[v.replace('{ROOT}',str(HERE)) for v in j.get('args',[])]]
  if digest(binary)!=j['sha256']:raise ValueError('binary pin mismatch')
  before=metadata(a.cpu,a.sibling);logbase=out/f'{i:03d}_{j["label"]}'
  start=time.monotonic();usage0=resource.getrusage(resource.RUSAGE_CHILDREN);expired=[]
  with logbase.with_suffix('.stdout').open('xb') as stdout,logbase.with_suffix('.stderr').open('xb') as stderr:
   p=subprocess.Popen(args,stdout=stdout,stderr=stderr,start_new_session=True)
   def kill():
    expired.append(True)
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
   watchdog=threading.Timer(j.get('timeout',120),kill);watchdog.start()
   rc=p.wait();watchdog.cancel();watchdog.join()
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  wall=time.monotonic()-start;usage1=resource.getrusage(resource.RUSAGE_CHILDREN);after=metadata(a.cpu,a.sibling)
  lines=logbase.with_suffix('.stdout').read_text().splitlines()
  native=[json.loads(line) for line in lines if line.startswith('{')]
  result=native[-1] if native else None
  row=dict(label=j['label'],group=j.get('group'),argv=args,binary_sha256=j['sha256'],returncode=rc,process_seconds=wall,child_cpu_seconds=usage1.ru_utime+usage1.ru_stime-usage0.ru_utime-usage0.ru_stime,native=result,before=before,after=after,affinity=sorted(os.sched_getaffinity(0)),stdout_sha256=digest(logbase.with_suffix('.stdout')),stderr_sha256=digest(logbase.with_suffix('.stderr')))
  rows.append(row);(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
  if rc==42 or any(line.startswith('P ') for line in lines):
   (out/'NATIVE_WITNESS_REQUIRES_INDEPENDENT_VERIFICATION.json').write_text(json.dumps(row,indent=2)+'\n');raise RuntimeError('native witness preserved; keep production paused for independent verification')
  if rc or expired or not result or (result.get('status') not in ('complete','PASS') and result.get('kind')!='CPU_interval_reference'):raise RuntimeError('incomplete benchmark; inspect durable logs')
  if result.get('hits',0):raise RuntimeError('unexpected hits require review')
  group=j.get('group')
  if group and 'jobs' in result:
   key=tuple(result.get(k) for k in ('jobs','legs','eligible','representations','joint_hits','wide_reconstructions','hits','checksum'))
   if group in reference and key!=reference[group]:raise RuntimeError('solver result mismatch: '+group)
   reference[group]=key
  if group and result.get('kind')=='CPU_interval_reference':
   key=tuple(result.get(k) for k in ('count','start','end_exclusive','whole_x_skipped','direct_x','gaussian_x','leg_labels','representation_classes','direct_modular_probes'))
   if group in reference and key!=reference[group]:raise RuntimeError('interval result mismatch')
   reference[group]=key
  print(json.dumps(dict(label=j['label'],wall=result.get('seconds'),thread_cpu=result.get('thread_cpu_seconds'),process=wall)),flush=True)
 (out/'complete.json').write_text(json.dumps(dict(status='PASS',jobs=len(rows),cpu=a.cpu,sibling=a.sibling,one_thread=True,affinity=[a.cpu],GPU_executed=False),indent=2)+'\n')
if __name__=='__main__':main()
