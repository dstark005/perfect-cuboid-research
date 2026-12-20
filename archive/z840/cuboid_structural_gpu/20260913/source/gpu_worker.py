#!/usr/bin/env python3
"""Pinned, deadline-limited GPU batch worker; whole-batch certificates only.

The coordinator owns global domain allocation. This worker never invents jobs,
credits partial native output, retries failures, or changes a configured GPU.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import time
from datetime import datetime, timezone

COUNTER_HASH = '00b794bdc707c2ecc3f05c35c091d6bda751f1c5a7cd1e189c67f18492738525'
ID = re.compile(r'[A-Za-z0-9_-]{1,64}\Z')
BATCH = re.compile(r'b[0-9]{8,16}\Z')


def stamp():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            digest.update(block)
    return digest.hexdigest()


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def save(path, value):
    temporary = path.with_suffix(path.suffix+'.tmp')
    with temporary.open('w') as stream:
        json.dump(value, stream, sort_keys=True)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    fsync_dir(path.parent)


def alias(source, target):
    temporary = target.with_suffix(target.suffix+'.tmp')
    if temporary.exists():
        temporary.unlink()
    os.link(source, temporary)
    os.replace(temporary, target)
    fsync_dir(target.parent)


def relative_file(base, name):
    if not isinstance(name, str) or Path(name).is_absolute():
        raise ValueError('relative pinned path required')
    path = (base/name).resolve()
    path.relative_to(base)
    if not path.is_file():
        raise ValueError('pinned file missing: '+name)
    return path


def process_identity(pid):
    try:
        fields = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return None if fields[0] == 'Z' else fields[19]
    except (OSError, IndexError):
        return None


def verify_candidate(paths):
    """Only positive primitive edges satisfying all four integer squares pass."""
    for path in paths:
        for line in path.read_text(errors='replace').splitlines():
            try:
                obj = json.loads(line)
                if not isinstance(obj, dict) or obj.get('type') != 'VERIFIED_CANDIDATE':
                    continue
                edges = [int(v) for v in obj.get('edges', [])]
                if len(edges) != 3 or min(edges) <= 0 or math.gcd(*edges) != 1:
                    continue
                x,y,z = edges
                values = [x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z]
                roots = [math.isqrt(v) for v in values]
                if all(a*a == b for a,b in zip(roots,values)):
                    return dict(verified=True, edges=list(map(str,edges)),
                                diagonals=list(map(str,roots)), method='independent Python four-square isqrt verification')
            except (ValueError, TypeError, OverflowError):
                continue
    return None


class Worker:
    def __init__(self, base, config):
        self.base, self.config = base.resolve(), config
        if not isinstance(config.get('worker_id'), str) or not ID.fullmatch(config['worker_id']):
            raise ValueError('invalid worker_id')
        if not re.fullmatch(r'GPU-[A-Fa-f0-9-]+', config.get('gpu_uuid','')):
            raise ValueError('an exact GPU UUID is required')
        cpus = config.get('cpus')
        if not isinstance(cpus,list) or not cpus or any(type(c) is not int or c < 0 for c in cpus) or len(cpus)!=len(set(cpus)):
            raise ValueError('distinct CPU list required')
        if not set(cpus) <= os.sched_getaffinity(0):
            raise ValueError('CPU affinity unavailable')
        if type(config.get('threads')) is not int or not 1 <= config['threads'] <= 8:
            raise ValueError('thread capability1..8')
        self.deadline = int(config['deadline_epoch_ns'])
        if self.deadline <= 0:
            raise ValueError('positive absolute deadline required')
        self.folder = self.base/'work/workers'/config['worker_id']
        self.folder.mkdir(parents=True, exist_ok=True)
        self.lock = (self.folder/'worker.lock').open('a')
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in ('inbox','batches'):
            (self.folder/name).mkdir(exist_ok=True)
        self.pins = config['source_hashes']
        own = str(Path(__file__).resolve().relative_to(self.base))
        required = {config['native'],config['library'],'source/certified_edge_counts.py',own}
        if not required <= self.pins.keys() or self.pins['source/certified_edge_counts.py'] != COUNTER_HASH:
            raise ValueError('native/library/worker/frozen-counter pins required')
        self.check_pins()
        self.native = relative_file(self.base, config['native'])
        self.library = relative_file(self.base, config['library'])
        self.config_hash = hashlib.sha256(json.dumps(config,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        self.meta_path = self.folder/'WORKER_META.json'
        if self.meta_path.exists():
            self.meta = json.loads(self.meta_path.read_text())
            if self.meta['config_sha256'] != self.config_hash:
                raise ValueError('incompatible worker resume configuration/deadline')
        else:
            self.meta = dict(config_sha256=self.config_hash, started_epoch_ns=str(time.time_ns()),
                             deadline_epoch_ns=str(self.deadline), worker_id=config['worker_id'], source_hashes=self.pins)
            save(self.meta_path,self.meta)
        spec = importlib.util.spec_from_file_location('pinned_certified_edge_counts',self.base/'source/certified_edge_counts.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.count_plan = module.plan_edge_bounds
        self.completed = {}
        self.inbox_fingerprints = {}
        self.active = None
        self.child = None
        self.stop = False
        self.reason = None
        self.terminal = self.folder/'TERMINAL.json'
        for path in sorted((self.folder/'batches').glob('b*/COMPLETE.json')):
            c = json.loads(path.read_text())
            if c.get('status')!='COMPLETE' or c.get('complete') is not True or c['config_sha256']!=self.config_hash:
                raise ValueError('invalid completed batch marker')
            if c['batch_id']!=path.parent.name or c['native_sha256']!=self.pins[config['native']] or c['library_sha256']!=self.pins[config['library']]:
                raise ValueError('completed marker identity mismatch')
            if sha(path.parent/'manifest.json') != c['manifest_sha256']:
                raise ValueError('completed manifest hash mismatch')
            self.completed[c['batch_id']] = c

    def check_pins(self):
        for name, expected in self.pins.items():
            if not isinstance(expected,str) or not re.fullmatch(r'[0-9a-f]{64}',expected) or sha(relative_file(self.base,name))!=expected:
                raise ValueError('source/binary hash mismatch: '+name)

    def emit(self, state, reason=None):
        past = list(self.completed.values())
        done = sum(c['n_jobs'] for c in past)
        lower = sum(int(c['distinct_odd_edges_lower_bound']) for c in past)
        upper = sum(int(c['distinct_odd_edges_upper_bound']) for c in past)
        active = self.active or {}
        now = time.time_ns()
        elapsed_ms = max(1,(now-int(self.meta['started_epoch_ns'])+999999)//1000000)
        running = active.get('n_jobs',0) if self.child and self.child.poll() is None else 0
        failed = active.get('n_jobs',0) if state=='FAILED' else 0
        total = done+active.get('n_jobs',0)
        hits=[]
        if state=='CANDIDATE':
            proof=self.folder/'INDEPENDENT_VERIFIED_CUBOID.json'
            hits=[json.loads(proof.read_text())] if proof.exists() else [dict(verified=False,batch_id=active.get('batch_id'),message='Native or global candidate indication; independent review required')]
        value = dict(schema_version=1,job_id='gpu-worker-'+self.config['worker_id'],worker_id=self.config['worker_id'],
                     synthetic=self.config.get('synthetic') is True,
                     status=state,started_at=datetime.fromtimestamp(int(self.meta['started_epoch_ns'])/1e9,timezone.utc).isoformat(),
                     updated_at=stamp(),heartbeat_at=stamp(),gpu_uuid=self.config['gpu_uuid'],cpus=self.config['cpus'],
                     threads=self.config['threads'],native_pid=self.child.pid if self.child and self.child.poll() is None else None,
                     completed_batches=sorted(self.completed),active_batch=active.get('batch_id'),reason=reason,
                     hits=hits,errors=[reason] if state=='FAILED' and reason else [],
                     families=dict(completed=done,total=total,running=running,queued=max(0,total-done-running-failed),failed=failed),
                     numbers=dict(completed_lower_bound=str(lower),completed_upper_bound=str(upper),
                                  total_lower_bound=str(lower+int(active.get('lower',0))),
                                  per_second_lower_bound=str(lower*1000//elapsed_ms),exact=False,count_type='rigorous_prime_count_bounds',
                                  definition='Whole committed GPU batches only; partial native rows and earlier campaigns excluded'),
                     work=dict(completed=str(sum(int(c['work']['A_pair_slots']) for c in past)),
                               total_estimate=str(sum(int(c['work']['A_pair_slots']) for c in past)+int(active.get('work',0))),unit='endpoint_pair_slots'),
                     deadline_epoch_ns=str(self.deadline),remaining_seconds=max(0,(self.deadline-now)//10**9),
                     config_sha256=self.config_hash,source_hashes=self.pins,
                     coverage=dict(type='structural_families',contiguous_frontier=None,
                                   description='Coordinator-assigned disjoint batches; no credit until COMPLETE.json exists'))
        save(self.folder/'status.json',value)

    def halt(self, signum, frame):
        self.stop, self.reason = True, 'SIGNAL'
        self.terminate(signal.SIGTERM)

    def terminate(self, sig):
        if self.child and self.child.poll() is None:
            try:
                os.killpg(self.child.pid,sig)
            except ProcessLookupError:
                pass

    def fail(self, state, reason, batch=None):
        record = dict(status=state,reason=reason,batch_id=batch,active=self.active,at=stamp(),config_sha256=self.config_hash)
        save(self.terminal,record)
        self.emit(state,reason)

    def global_halt(self):
        path=self.base/'FLEET_HALT.json'
        if not path.exists():return None
        try:
            record=json.loads(path.read_text())
            state=record['status']
            if state not in ('CANDIDATE','FAILED'):raise ValueError('invalid fleet hold status')
            reason='Global fleet hold (peer/coordinator, not independently verified here): '+str(record.get('reason',state))
        except (OSError,ValueError,KeyError,TypeError):
            state,reason='FAILED','Global fleet hold unreadable or invalid; refusing dispatch'
        self.fail(state,reason,(self.active or {}).get('batch_id'))
        return state

    def recover_candidate(self, folder):
        """A crash may precede the terminal checkpoint, but not erase raw proof."""
        if (folder/'COMPLETE.json').exists():return False
        paths=[folder/'VERIFIED_CANDIDATES.jsonl',folder/'native.stdout',folder/'native.stderr']
        paths+=list((folder/'attempts').glob('*/native.stdout'))+list((folder/'attempts').glob('*/native.stderr'))
        seen=set();flagged=[]
        for path in paths:
            if not path.is_file():continue
            st=path.stat();identity=(st.st_dev,st.st_ino)
            if identity in seen:continue
            seen.add(identity)
            found=path.name=='VERIFIED_CANDIDATES.jsonl' and st.st_size>0
            if not found:
                tail=b''
                with path.open('rb') as stream:
                    for block in iter(lambda:stream.read(65536),b''):
                        if b'VERIFIED_CANDIDATE' in tail+block:found=True;break
                        tail=block[-64:]
            if found:flagged.append(path)
        if not flagged:return False
        self.active=dict(batch_id=folder.name,n_jobs=0,lower='0',upper='0',work='0')
        try:
            plan=json.loads((folder/'manifest.json').read_text());bounds=self.count_plan(plan)
            self.active.update(n_jobs=plan['job_count'],lower=str(bounds['distinct_odd_edges_lower']),
                               upper=str(bounds['distinct_odd_edges_upper']),work=str(plan['aggregate_A_pair_slots']),
                               manifest_sha256=sha(folder/'manifest.json'))
        except (OSError,ValueError,KeyError,TypeError):pass
        state_path=folder/'STATE.json'
        try:state=json.loads(state_path.read_text())
        except (OSError,ValueError):state={}
        if not isinstance(state,dict):state={}
        state.update(status='CANDIDATE',reason='Recovered retained candidate evidence before retry')
        save(state_path,state);self.fail('CANDIDATE',state['reason'],folder.name)
        for path in flagged:
            with path.open('rb') as stream:os.fsync(stream.fileno())
            fsync_dir(path.parent)
        verified=verify_candidate(flagged)
        if verified:
            save(self.folder/'INDEPENDENT_VERIFIED_CUBOID.json',verified)
            self.emit('CANDIDATE','Recovered evidence passes independent four-square verification')
        return True

    def prepare(self, inbox):
        raw = inbox.read_bytes()
        manifest_hash = hashlib.sha256(raw).hexdigest()
        plan = json.loads(raw)
        batch_id = plan.get('batch_id')
        if plan.get('schema_version')!=1 or not isinstance(batch_id,str) or not BATCH.fullmatch(batch_id) or inbox.name!=batch_id+'.json':
            raise ValueError('invalid batch identity')
        jobs = plan['jobs']
        if type(plan.get('job_count')) is not int or not 1<=len(jobs)==plan['job_count']<=4096:
            raise ValueError('batch must contain exactly1..4096 jobs')
        work = 0
        for j in jobs:
            fs = j['factors']
            if fs!=sorted(fs) or any(type(p) is not int or type(e) is not int or not 3<=p<=127 or e not in (1,2) for p,e in fs):
                raise ValueError('bounded stream factor capability')
            D = math.prod(2*e+1 for p,e in fs)
            m,lo,hi = j['m'],j['lo'],j['hi']
            if any(type(v) is not int for v in (m,lo,hi,D)) or not 1<=m<1<<63 or not 3<=lo<=hi<1<<64:
                raise ValueError('integer cofactor/prime capability')
            if j.get('canonical') is not True or 2*lo<m or hi>math.isqrt(2*m*m-1):
                raise ValueError('canonical balanced interval required')
            if D>2187 or j['D']!=D or j['A_pair_slots']!=D*(D-1)//2:
                raise ValueError('divisor/pair count mismatch')
            work += j['A_pair_slots']
        if plan['aggregate_A_pair_slots']!=work or plan['largest_declared_odd_edge_endpoint']!=max(j['m']*j['hi'] for j in jobs):
            raise ValueError('manifest aggregate mismatch')
        bounds = self.count_plan(plan)
        folder = self.folder/'batches'/batch_id
        folder.mkdir(exist_ok=True)
        snapshot = folder/'manifest.json'
        if snapshot.exists():
            if sha(snapshot)!=manifest_hash:
                raise ValueError('batch id reused with changed manifest')
        else:
            with snapshot.open('xb') as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
            fsync_dir(folder)
        self.active = dict(batch_id=batch_id,n_jobs=len(jobs),lower=str(bounds['distinct_odd_edges_lower']),
                           upper=str(bounds['distinct_odd_edges_upper']),work=str(work),manifest_sha256=manifest_hash)
        return plan,folder

    def check_rows(self, plan, text):
        lines = text.splitlines()
        if len(lines)!=len(plan['jobs']):
            raise ValueError('short/extra native output: no batch credit')
        metrics = {}
        for line,j in zip(lines,plan['jobs']):
            r = json.loads(line);d = r['domain']
            if r.get('complete') is not True or r.get('hits')!=[] or r.get('coverage_type')!='structural_domain':
                raise ValueError('native result incomplete or nonzero hit')
            if d['m']!=j['m'] or d['factors']!=j['factors'] or d['p_min']!=j['lo'] or d['p_max_requested']!=j['hi'] or d['p_max_after_proved_bound']!=j['hi']:
                raise ValueError('native exact domain mismatch')
            if d.get('canonical_largest_exponent_one_prime') is not True or d.get('odd_prime_outside_m') is not True:
                raise ValueError('native prime/canonical scope mismatch')
            compatible = (math.prod(8*e for p,e in j['factors'])-2**len(j['factors']))//2
            if r['divisors']!=j['D'] or r['counts'].get('A_pair_slots',0)!=j['A_pair_slots'] or r['counts'].get('A_compatible_pairs',0)!=compatible:
                raise ValueError('native divisor/A counts mismatch')
            gpu = r.get('gpu_metrics',{})
            if gpu.get('enabled') is not True or gpu.get('threads')!=self.config['threads']:
                raise ValueError('GPU/thread mode mismatch')
            for key,value in gpu.items():
                if key.endswith('_ms') and isinstance(value,(int,float)) and not isinstance(value,bool):
                    if not math.isfinite(value) or value<0:raise ValueError('invalid timing metric')
                    metrics[key] = metrics.get(key,0)+value
        return metrics

    def run_batch(self, plan, folder):
        if self.recover_candidate(folder):return 'CANDIDATE'
        state_path = folder/'STATE.json'
        old = json.loads(state_path.read_text()) if state_path.exists() else {}
        if old.get('status') in ('FAILED','CANDIDATE'):
            self.fail(old['status'],old.get('reason','saved terminal batch'),plan['batch_id']);return old['status']
        if old.get('native_pid') and old.get('native_start_ticks') and process_identity(old['native_pid'])==old['native_start_ticks']:
            self.emit('PAUSED','Previous native process still alive; refusing duplicate launch');return 'PAUSED'
        if old.get('status')=='RUNNING' and not old.get('native_start_ticks'):
            self.emit('PAUSED','Ambiguous prior launch checkpoint; operator review required');return 'PAUSED'
        allocated = [int(p.name) for p in (folder/'attempts').glob('*') if p.is_dir() and p.name.isdecimal()]
        attempt = max([int(old.get('attempts',0))]+allocated)+1
        attempt_dir = folder/'attempts'/f'{attempt:06d}'
        attempt_dir.mkdir(parents=True,exist_ok=False)
        output,error = attempt_dir/'native.stdout',attempt_dir/'native.stderr'
        out = output.open('xb');err = error.open('xb')
        alias(output,folder/'native.stdout');alias(error,folder/'native.stderr')
        batch_file = attempt_dir/'native.batch'
        with batch_file.open('x') as stream:
            for j in plan['jobs']:
                stream.write(','.join(f'{p}:{e}' for p,e in j['factors'])+f" {j['lo']} {j['hi']} 1\n")
            stream.flush();os.fsync(stream.fileno())
        self.check_pins()
        command = ['taskset','-c',','.join(map(str,self.config['cpus'])),str(self.native),'--gpu','--threads',str(self.config['threads']),
                   '--batch-file',str(batch_file),'--candidate-log',str(folder/'VERIFIED_CANDIDATES.jsonl'),
                   '--max-work','20000000','--max-divisors','2187','--max-seconds','300']
        environment = os.environ.copy()
        environment['CUDA_VISIBLE_DEVICES'] = self.config['gpu_uuid']
        environment['LD_LIBRARY_PATH'] = str(self.library.parent)+(os.pathsep+environment['LD_LIBRARY_PATH'] if environment.get('LD_LIBRARY_PATH') else '')
        started = time.time_ns();clock = time.monotonic();candidate=False;interruption=None
        state = dict(status='RUNNING',attempts=attempt,manifest_sha256=self.active['manifest_sha256'],started_at=stamp(),config_sha256=self.config_hash)
        save(state_path,state)
        save(attempt_dir/'command.json',dict(command=command,CUDA_VISIBLE_DEVICES=environment['CUDA_VISIBLE_DEVICES'],source_hashes=self.pins))
        held=self.global_halt()
        if held:
            out.close();err.close();state.update(status=held,reason='Global fleet hold before launch');save(state_path,state);return held
        if self.stop or time.time_ns()>=self.deadline:
            out.close();err.close();state.update(status='PAUSED',reason='deadline or signal before launch');save(state_path,state);return 'PAUSED'
        self.child = subprocess.Popen(command,stdout=out,stderr=err,env=environment,start_new_session=True)
        state.update(native_pid=self.child.pid,native_start_ticks=process_identity(self.child.pid));save(state_path,state)
        positions = {output:0,error:0};tails={output:b'',error:b''};last_status=0;terminating=None;global_state=None
        while self.child.poll() is None:
            for path in (output,error):
                with path.open('rb') as stream:stream.seek(positions[path]);chunk=stream.read();positions[path]+=len(chunk)
                if b'VERIFIED_CANDIDATE' in tails[path]+chunk:candidate=True
                tails[path]=(tails[path]+chunk)[-64:]
            if candidate and not self.terminal.exists():
                self.fail('CANDIDATE','Native candidate indication; no batch credit',plan['batch_id'])
            if global_state is None and not candidate:global_state=self.global_halt()
            if candidate or global_state or self.stop or time.time_ns()>=self.deadline or time.monotonic()-clock>=300:
                if terminating is None:
                    interruption = 'CANDIDATE' if candidate else 'GLOBAL_'+global_state if global_state else 'SIGNAL' if self.stop else 'DEADLINE' if time.time_ns()>=self.deadline else 'TIMEOUT'
                    terminating=time.monotonic();self.terminate(signal.SIGTERM)
                elif time.monotonic()-terminating>=5:self.terminate(signal.SIGKILL)
            if time.monotonic()-last_status>=0.5:
                self.emit('CANDIDATE' if candidate else global_state or ('STOPPING' if terminating else 'RUNNING'),interruption);last_status=time.monotonic()
            time.sleep(0.1)
        self.child.wait()
        for stream in (out,err):stream.flush();os.fsync(stream.fileno());stream.close()
        fsync_dir(attempt_dir);fsync_dir(folder)
        stdout,stderr=output.read_text(errors='replace'),error.read_text(errors='replace')
        candidate = candidate or self.child.returncode==42 or 'VERIFIED_CANDIDATE' in stdout+stderr
        receipt = dict(returncode=self.child.returncode,started_epoch_ns=str(started),finished_at=stamp(),
                       elapsed_seconds=time.monotonic()-clock,stdout_sha256=sha(output),stderr_sha256=sha(error),
                       manifest_sha256=self.active['manifest_sha256'],native_sha256=self.pins[self.config['native']],
                       library_sha256=self.pins[self.config['library']],interruption=interruption)
        save(attempt_dir/'RECEIPT.json',receipt)
        if candidate:
            state.update(status='CANDIDATE',reason='Native candidate indication');save(state_path,state)
            self.fail('CANDIDATE',state['reason'],plan['batch_id'])
            verified=verify_candidate((output,error))
            if verified:
                save(self.folder/'INDEPENDENT_VERIFIED_CUBOID.json',verified)
                self.emit('CANDIDATE','Independent four-square verification succeeded')
            return 'CANDIDATE'
        if global_state:
            state.update(status=global_state,reason='Global fleet hold');save(state_path,state);return global_state
        if interruption in ('SIGNAL','DEADLINE') or self.stop or time.time_ns()>=self.deadline:
            state.update(status='PAUSED',reason=interruption or 'DEADLINE');save(state_path,state);return 'PAUSED'
        if interruption=='TIMEOUT' or self.child.returncode!=0:
            raise ValueError('native nonzero exit or300-second timeout: no batch credit')
        metrics=self.check_rows(plan,stdout)
        if stderr.strip():raise ValueError('unexpected native stderr: no batch credit')
        self.check_pins()
        global_state=self.global_halt()
        if global_state:
            state.update(status=global_state,reason='Global fleet hold before commit');save(state_path,state);return global_state
        if self.stop or time.time_ns()>=self.deadline:
            state.update(status='PAUSED',reason='Deadline/signal before commit');save(state_path,state);return 'PAUSED'
        c=dict(receipt)
        c.update(schema_version=1,status='COMPLETE',complete=True,synthetic=self.config.get('synthetic') is True,batch_id=plan['batch_id'],worker_id=self.config['worker_id'],
               n_jobs=plan['job_count'],families=plan['job_count'],config_sha256=self.config_hash,
               manifest_sha256=self.active['manifest_sha256'],native_sha256=self.pins[self.config['native']],
               library_sha256=self.pins[self.config['library']],source_hashes=self.pins,
               distinct_odd_edges_lower_bound=self.active['lower'],distinct_odd_edges_upper_bound=self.active['upper'],
               numbers=dict(lower_bound=self.active['lower'],upper_bound=self.active['upper']),
               work=dict(A_pair_slots=self.active['work']),gpu_uuid=self.config['gpu_uuid'],cpus=self.config['cpus'],threads=self.config['threads'],
               native_metrics=metrics,output_rows=plan['job_count'],attempt=attempt)
        save(folder/'COMPLETE.json',c)
        self.completed[plan['batch_id']]=c
        state.update(status='COMPLETE',finished_at=stamp());save(state_path,state)
        self.active=None;self.child=None;self.emit('IDLE')
        return 'COMPLETE'

    def run(self):
        signal.signal(signal.SIGTERM,self.halt);signal.signal(signal.SIGINT,self.halt)
        for folder in sorted((self.folder/'batches').glob('b*')):
            if folder.is_dir() and self.recover_candidate(folder):return 42
        saved=None
        if self.terminal.exists():
            saved=json.loads(self.terminal.read_text());self.active=saved.get('active')
            if saved['status']=='CANDIDATE':self.emit('CANDIDATE',saved['reason']);return 42
        try:
            held=self.global_halt()
            if held:return 42 if held=='CANDIDATE' else 2
            if saved:self.emit(saved['status'],saved['reason']);return 2
            while not self.stop and time.time_ns()<self.deadline:
                held=self.global_halt()
                if held:return 42 if held=='CANDIDATE' else 2
                selected=None
                for inbox in sorted((self.folder/'inbox').glob('b*.json')):
                    batch_id=inbox.stem
                    if batch_id in self.completed:
                        st=inbox.stat();fingerprint=(st.st_size,st.st_mtime_ns,st.st_ino)
                        if self.inbox_fingerprints.get(batch_id)!=fingerprint:
                            if sha(inbox)!=self.completed[batch_id]['manifest_sha256']:
                                raise ValueError('completed batch inbox changed')
                            self.inbox_fingerprints[batch_id]=fingerprint
                        continue
                    selected=inbox;break
                if selected is None:
                    self.active=None;self.child=None;self.emit('IDLE');time.sleep(0.5);continue
                plan,folder=self.prepare(selected)
                outcome=self.run_batch(plan,folder)
                if outcome!='COMPLETE':
                    if outcome=='CANDIDATE':return 42
                    if outcome=='FAILED':return 2
                    self.emit('PAUSED',self.reason or 'Deadline, signal or prior process');return 0
            self.emit('PAUSED',self.reason or 'DEADLINE_REACHED');return 0
        except BaseException as exc:
            self.terminate(signal.SIGTERM)
            if self.child and self.child.poll() is None:
                try:self.child.wait(timeout=5)
                except subprocess.TimeoutExpired:self.terminate(signal.SIGKILL);self.child.wait()
            if self.active and self.recover_candidate(self.folder/'batches'/self.active['batch_id']):
                return 42
            if self.terminal.exists() and json.loads(self.terminal.read_text()).get('status')=='CANDIDATE':
                self.emit('CANDIDATE','Saved candidate indication');return 42
            if self.active:
                path=self.folder/'batches'/self.active['batch_id']/'STATE.json'
                old=json.loads(path.read_text()) if path.exists() else {}
                old.update(status='FAILED',reason=str(exc));save(path,old)
            self.fail('FAILED',str(exc),(self.active or {}).get('batch_id'));return 2


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,required=True);parser.add_argument('--config',type=Path,required=True)
    args=parser.parse_args()
    worker=Worker(args.base,json.loads(args.config.read_text()))
    raise SystemExit(worker.run())


if __name__=='__main__':main()
