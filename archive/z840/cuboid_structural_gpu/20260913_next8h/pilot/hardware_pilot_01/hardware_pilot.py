#!/usr/bin/env python3
"""Bounded new-prime input validation; immutable binaries, zero coverage credit.

Only new pilot directories are written. No worker/service/configuration is
started or changed. Candidate/nonzero/timeout signals stop further scheduling.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse, hashlib, json, os, signal, statistics, subprocess, sys, threading, time

HERE=Path(__file__).resolve().parent
KEYS=('complete','coverage_type','domain','divisors','alpha_bounds','counts','audit','hits')
PINS={
 'bin/balanced_gpu_parallel':'07b90ee053fb299b423b54279c935162764283a53971ed391e5ba81a04861c4e',
 'bin/balanced_native_t1':'62bd46eaa8de6ad25706140961d6a48cfefca9ad01fd59d2fb5895a450579e41',
 'lib/libgpu_pair_fleet.so':'e8edafda40573665d785e686d458be91fa6ab8b7cd0bee290d21972ec5ac962d',
 'lib/libgmp.so.10':'71a072c91addce36c8abd431c35a0662f942bd373b04305f06d4878066323f87',
 'lib/libgmpxx.so.4':'64a9219006b8cdfab00235e9eedc3dee03d439d10008cfacfc40d45288a597c5'}
DEVICES=(('local','rtx3050','GPU-00000000-0000-0000-0000-000000000000'),
 ('node','rtx5070ti','GPU-00000000-0000-0000-0000-000000000000'),
 ('home','v100_1','GPU-00000000-0000-0000-0000-000000000000'),
 ('home','v100_2','GPU-00000000-0000-0000-0000-000000000000'),
 ('home','v100_3','GPU-00000000-0000-0000-0000-000000000000'))

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(r):return {k:r[k] for k in KEYS}
def save(p,v):
    with Path(p).open('x') as f:
        json.dump(v,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def batch(p,jobs):
    with Path(p).open('x') as f:
        for j in jobs:
            f.write(','.join(f'{p}:{e}' for p,e in j['factors'])+f' {j["lo"]} {j["hi"]} 1\n')
        f.flush();os.fsync(f.fileno())

def execute(out,label,cmd,env,count,limit=90):
    begin=time.perf_counter();timed=False
    op=out/(label+'.stdout');ep=out/(label+'.stderr')
    with op.open('x') as fo,ep.open('x') as fe:
        p=subprocess.Popen(cmd,stdout=fo,stderr=fe,env=env,start_new_session=True)
        try:p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            timed=True;os.killpg(p.pid,signal.SIGTERM)
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
        fo.flush();fe.flush();os.fsync(fo.fileno());os.fsync(fe.fileno())
    stdout=op.read_text();stderr=ep.read_text()
    rec=dict(command=cmd,returncode=p.returncode,timed_out=timed,
             elapsed_seconds=time.perf_counter()-begin,stdout_sha256=sha(op),stderr_sha256=sha(ep))
    save(out/(label+'.process.json'),rec)
    if p.returncode==42 or 'VERIFIED_CANDIDATE' in stdout+stderr:
        save(out/(label+'.CANDIDATE_CAPTURE.json'),dict(**rec,stdout=stdout,stderr=stderr))
        raise RuntimeError('CANDIDATE INDICATION; inspect durable stdout/stderr and stop')
    assert p.returncode==0 and not timed and not stderr,(label,rec,stderr[-1000:])
    rows=[json.loads(x) for x in stdout.splitlines()]
    assert len(rows)==count and all(r['complete'] is True for r in rows),(label,len(rows))
    return rows,rec

def host_run(args):
    old=Path(args.old_base);out=Path(args.output);out.mkdir(exist_ok=False)
    controls=json.loads(Path(args.controls).read_text())
    env=os.environ.copy();env['CUDA_VISIBLE_DEVICES']=args.uuid
    env['LD_LIBRARY_PATH']=str(old/'lib')+':/usr/lib/wsl/lib'
    for name in ('cache','tmp'):(out/name).mkdir()
    env['CUDA_CACHE_PATH']=str(out/'cache');env['TMPDIR']=str(out/'tmp')
    env['PYTHONDONTWRITEBYTECODE']='1'
    os.environ.update({k:env[k] for k in ('CUDA_VISIBLE_DEVICES','LD_LIBRARY_PATH')})
    sys.path.insert(0,str(old/'source'))
    from validate_host_gpu import observed_device
    began=time.perf_counter()
    result=dict(status='RUNNING',gpu_uuid=args.uuid,pilot_coverage_credit=0,immutable_pins=PINS,
                controls_sha256=sha(args.controls),pilot_source_sha256=sha(__file__))
    try:
        assert {p:sha(old/p) for p in PINS}==PINS
        result['observed_device']=observed_device(args.uuid)
        jobs=controls['jobs'];path=out/'controls32.batch';batch(path,jobs)
        cpus=sorted(os.sched_getaffinity(0));threads=8 if args.all_sample else 2
        selected=[x for x in (0,2,4,6,8,10,12,14) if x in cpus][:threads]
        if len(selected)<threads:selected=cpus[:threads]
        candidate=out/'VERIFIED_CANDIDATES.jsonl'
        def call(label,path,n,audit):
            cmd=['taskset','-c',','.join(map(str,selected)),str(old/'bin/balanced_gpu_parallel'),
                 '--threads',str(threads),'--gpu','--batch-file',str(path),'--candidate-log',str(candidate)]
            if audit:cmd.append('--audit')
            return execute(out,label,cmd,env,n)
        rows,record=call('audit32',path,32,True)
        assert [norm(r) for r in rows]==controls['expected'],'32 CPU/GPU full intermediate mismatch'
        result['audit32']=dict(status='EXACT_CPU_REFERENCE_MATCH',process=record,
            nonempty_audit_totals={k:sum(len(r['audit'][k]) for r in rows) for k in rows[0]['audit']})
        if args.all_sample:
            sample=json.loads(Path(args.all_sample).read_text());alljobs=sample['jobs']
            path=out/'sample256.batch';batch(path,alljobs)
            rows,record=call('audit256',path,256,True)
            signatures=[norm(r) for r in rows]
            assert [signatures[i] for i in controls['sample_indices']]==controls['expected']
            for job,row in zip(alljobs,rows):
                assert row['domain']['m']==job['m'] and row['domain']['factors']==job['factors']
                assert row['domain']['p_min']==job['lo'] and row['domain']['p_max_after_proved_bound']==job['hi']
                assert row['divisors']==job['D']
                assert row['counts']['A_pair_slots']==job['A_pair_slots']
                assert row['counts']['A_compatible_pairs']==job['A_compatible_pairs']
            result['audit256']=dict(status='ALL_DOMAINS_AND_COMBINATORIAL_COUNTS_MATCH_32_CPU_FULL_REFERENCES',
                                   process=record,jobs=256)
            no_audit=[dict(s,audit=None) for s in signatures];runs=[]
            for repeat in range(3):
                rows,record=call(f'benchmark256_{repeat}',path,256,False)
                assert [norm(r) for r in rows]==no_audit,'cold benchmark full-count drift'
                totals={k:sum(r['gpu_metrics'].get(k,0) for r in rows) for k in rows[0]['gpu_metrics']
                        if k not in ('enabled','threads')}
                runs.append(dict(process=record,gpu_metrics_sum=totals))
            result['benchmark256']=dict(repeats=3,runs=runs,
                median_cold_wall_seconds=statistics.median(r['process']['elapsed_seconds'] for r in runs),
                host_threads=threads,affinity=selected,
                warning='Selected high-width/high-D controls, not an unbiased new-tier throughput sample; no search credit.')
        assert not candidate.exists()
        assert {p:sha(old/p) for p in PINS}==PINS
        result['status']='PASS'
    except BaseException as error:result.update(status='FAILED',error=repr(error))
    result['elapsed_seconds']=time.perf_counter()-began
    save(out/'SUMMARY.json',result);print(json.dumps(result),flush=True)
    return 0 if result['status']=='PASS' else 2

def orchestrate():
    sys.path.insert(0,str(HERE.parent/'near_miss_sextillion_20260911/code'))
    import fleet_admin as fleet
    out=HERE/'hardware_pilot_01';out.mkdir(exist_ok=False)
    sample=json.loads((HERE/'GPU_251_PILOT_256.json').read_text());jobs=sample['jobs']
    # Cover every observed D shape, then maximal bit width and largest-D cases.
    chosen=[]
    def add(i):
        if i not in chosen:chosen.append(i)
    add(max(range(256),key=lambda i:jobs[i]['m']))
    add(max(range(256),key=lambda i:(jobs[i]['D'],jobs[i]['m'])))
    for D in sorted({j['D'] for j in jobs}):
        add(max((i for i in range(256) if jobs[i]['D']==D),key=lambda i:jobs[i]['m']))
    for i in sorted(range(256),key=lambda i:(jobs[i]['m'].bit_length(),jobs[i]['D'],jobs[i]['m']),reverse=True):
        if len(chosen)==32:break
        add(i)
    assert len(chosen)==32
    selected=[jobs[i] for i in chosen]
    old=Path('/home/researcher/cuboid_structural_gpu/20260913')
    assert {p:sha(old/p) for p in PINS}==PINS
    env=os.environ.copy();env['LD_LIBRARY_PATH']=str(old/'lib')+':/usr/lib/wsl/lib'
    native=out/'native32';native.mkdir();candidate=native/'VERIFIED_CANDIDATES.jsonl'
    stop=threading.Event()
    def cpu(index):
        if stop.is_set():raise RuntimeError('reference halted')
        j=selected[index];cmd=['taskset','-c',str(2*(index%8)),str(old/'bin/balanced_native_t1'),
             '--factors',','.join(f'{p}:{e}' for p,e in j['factors']),
             '--lo',str(j['lo']),'--hi',str(j['hi']),'--canonical','--audit','--candidate-log',str(candidate)]
        try:return execute(native,f'reference_{index:02}',cmd,env,1)[0][0]
        except BaseException:stop.set();raise
    began=time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:references=list(pool.map(cpu,range(32)))
    assert not candidate.exists()
    controls=dict(jobs=selected,sample_indices=chosen,expected=[norm(r) for r in references],
        frozen_native_sha256=PINS['bin/balanced_native_t1'],sample_sha256=sha(HERE/'GPU_251_PILOT_256.json'),
        reference_seconds=time.perf_counter()-began,pilot_coverage_credit=0)
    cp=out/'controls32.json';save(cp,controls)
    print(json.dumps(dict(stage='CPU32',seconds=controls['reference_seconds'],max_m_bits=max(j['m'].bit_length() for j in selected))),flush=True)
    remote_pilot={h:('/home/researcher' if h=='home' else '/home/researcher')+'/cuboid_structural_gpu/20260913_next8h/pilot/hardware_pilot_01'
                  for h in ('node','home')}
    for h,base in remote_pilot.items():
        fleet.call(h,f'from pathlib import Path\nPath({base!r}).mkdir(parents=True,exist_ok=False)\nprint("created")\n',timeout=30)
        fleet.upload(h,[Path(__file__),cp],base+'/')
    def gpu(device):
        h,label,uuid=device
        if stop.is_set():raise RuntimeError('fleet pilot halted')
        oldbase=('/home/researcher' if h=='home' else '/home/researcher')+'/cuboid_structural_gpu/20260913'
        base=str(out) if h=='local' else remote_pilot[h]
        script=str(Path(__file__)) if h=='local' else base+'/hardware_pilot.py'
        cmd=['python3','-B',script,'--run-host','--old-base',oldbase,'--output',base+'/'+label,
             '--controls',base+'/controls32.json','--uuid',uuid]
        if h=='local':cmd+=['--all-sample',str(HERE/'GPU_251_PILOT_256.json')]
        code='import subprocess,json\n'+f'p=subprocess.run({cmd!r},capture_output=True,text=True,timeout=120)\n'+\
             'print(json.dumps(dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)))\n'
        capture=json.loads(fleet.call(h,code,timeout=150));save(out/(label+'_transport.json'),capture)
        result=json.loads(capture['stdout']) if capture['stdout'].strip() else dict(status='FAILED',error=capture['stderr'])
        save(out/(label+'_SUMMARY.json'),result)
        if capture['returncode'] or capture['stderr'] or result['status']!='PASS':stop.set()
        print(json.dumps(dict(stage=label,status=result['status'],seconds=result.get('elapsed_seconds'),error=result.get('error'))),flush=True)
        return result
    with ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(gpu,DEVICES))
    summary=dict(status='PASS' if all(r['status']=='PASS' for r in results) else 'FAILED',
        devices=results,source_sha256=sha(__file__),sample_sha256=sha(HERE/'GPU_251_PILOT_256.json'),
        controls_sha256=sha(cp),immutable_pins=PINS,pilot_coverage_credit=0,
        no_service_or_config_changes=True,no_old_work_changes=True)
    save(out/'SUMMARY.json',summary)
    print(json.dumps(dict(status=summary['status'],path=str(out/'SUMMARY.json'))),flush=True)
    return 0 if summary['status']=='PASS' else 2

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-host',action='store_true')
    for a in ('old-base','output','controls','uuid','all-sample'):p.add_argument('--'+a)
    args=p.parse_args();raise SystemExit(host_run(args) if args.run_host else orchestrate())
