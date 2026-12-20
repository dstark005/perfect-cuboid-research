#!/usr/bin/env python3
"""Read accepted search receipts and durably analyze sampled inputs separately.

No GPU commands, coordinator mutations, private worker configuration reads,
coverage credit, or production stdout protocol changes. A separate collector
bridges any exact candidate to the existing review/notification system.
"""
from pathlib import Path
from datetime import datetime, timezone
from math import isqrt
import argparse
import base64
import fcntl
import hashlib
import importlib.util
import json
import math
import os
import random
import re
import signal
import sqlite3
import sys
import threading
import time
import uuid

HERE = Path(__file__).resolve().parent
SUMMARY = re.compile(r'searched\s+(\d+)\s+odd x in\s+\[(\d+),(\d+)\).*?:\s*(\d+)\s+probe hits.*?,\s*(\d+)\s+flagged for CPU')
HASH = re.compile(r'[0-9a-f]{64}\Z')
MAX_JSON = 2*1024*1024

def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')

def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'))

def digest(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()

def read_json(path,limit=MAX_JSON):
    with Path(path).open('rb') as f:raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError('JSON size limit exceeded')
    return json.loads(raw)

def durable_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.tmp.'+uuid.uuid4().hex)
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:
        f.write(encoded(value)+'\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def uint(value):
    if type(value) is int and value>=0:return value
    if isinstance(value,str) and value.isascii() and value.isdecimal() and len(value)<=100:return int(value)
    raise ValueError('unsigned integer required')

def validate_receipt(envelope,worker,cfg):
    if not isinstance(envelope,dict) or envelope.get('endpoint')!='/complete':
        raise ValueError('completion envelope required')
    p=envelope.get('payload')
    if not isinstance(p,dict):raise ValueError('completion payload required')
    if p.get('status')!='complete':return None
    if p.get('device_id')!=worker['id']:raise ValueError('receipt device mismatch')
    x0,x1,n=map(uint,(p.get('x0'),p.get('x1'),p.get('count')))
    if not (cfg['start_odd']<=x0<x1<=cfg['end_odd']<=1<<47 and x0%2 and x1%2 and n==(x1-x0)//2):
        raise ValueError('receipt range/count mismatch')
    if uint(p.get('flagged')) or uint(p.get('fallbacks')):raise ValueError('unresolved receipt flags')
    seconds=p.get('seconds')
    if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not math.isfinite(seconds) or seconds<=0:
        raise ValueError('invalid completion timing')
    for name in ('log_sha256','exe_sha256','source_sha256','config_hash'):
        if not isinstance(p.get(name),str) or not HASH.fullmatch(p[name]):raise ValueError('invalid receipt hash')
    work=Path(worker['work_dir']).resolve();log=Path(p.get('log_path','')).resolve()
    if log.parent!=work:raise ValueError('raw log outside worker directory')
    return dict(campaign_id=cfg['campaign_id'],device_id=worker['id'],job_id=uint(p.get('job_id')),
        x0=x0,x1=x1,count=n,seconds=seconds,probes=uint(p.get('probes')),
        log_path=str(log),log_sha256=p['log_sha256'],exe_sha256=p['exe_sha256'],
        source_sha256=p['source_sha256'],config_hash=p['config_hash'])

def check_raw_log(receipt):
    path=Path(receipt['log_path'])
    if path.stat().st_size>16*1024*1024:raise ValueError('raw log exceeds research read budget')
    if sha(path)!=receipt['log_sha256']:raise ValueError('raw log hash mismatch')
    summaries=[]
    with path.open() as f:
        for line in f:
            row=json.loads(line);text=row.get('text','')
            if 'raw_base64' in row:
                raw=base64.b64decode(row['raw_base64'],validate=True)
                if raw.decode('utf-8','replace')!=text:raise ValueError('raw log text disagreement')
            found=SUMMARY.search(text)
            if found:summaries.append(tuple(map(int,found.groups())))
    expected=(receipt['count'],receipt['x0'],receipt['x1'],receipt['probes'],0)
    if summaries!=[expected]:raise ValueError('raw summary does not confirm accepted count')

def sample_inputs(campaign_id,receipt,count,seed):
    """Reproducible uniform-without-replacement PRNG sample of this chunk."""
    n=uint(receipt['count']);count=uint(count)
    if not n or not 1<=count<=8:raise ValueError('invalid sampling count')
    key=dict(scheme='chunk_uniform_v1',campaign_id=campaign_id,job_id=receipt['job_id'],
             x0=receipt['x0'],x1=receipt['x1'],seed=seed)
    rng=random.Random(int(digest(key),16))
    return [receipt['x0']+2*i for i in sorted(rng.sample(range(n),min(n,count)))]

def candidate_roots(edges):
    if not isinstance(edges,list) or len(edges)!=3:return None
    try:x,y,z=(uint(v) for v in edges)
    except ValueError:return None
    if min(x,y,z)<=0 or len({x,y,z})!=3:return None
    norms=(x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)
    roots=[isqrt(n) for n in norms]
    return list(map(str,roots)) if all(r*r==n for r,n in zip(roots,norms)) else None

class Recorder:
    def __init__(self,cfg,kernel=None):
        self.cfg=cfg;self.work=Path(cfg['work_dir']).resolve()
        if not cfg.get('campaign_id') or not cfg.get('host_id'):raise ValueError('identity required')
        if not 3<=cfg['start_odd']<cfg['end_odd']<=1<<47 or not(cfg['start_odd']%2 and cfg['end_odd']%2):
            raise ValueError('invalid campaign interval')
        if not 1<=cfg.get('samples_per_job',1)<=8:raise ValueError('invalid samples per job')
        if not cfg.get('workers') or len({w['id'] for w in cfg['workers']})!=len(cfg['workers']):
            raise ValueError('unique nonempty worker roster required')
        self.work.mkdir(parents=True,exist_ok=True);self.work.chmod(0o700)
        self.fd=os.open(self.work/'recorder.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
        try:fcntl.flock(self.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:os.close(self.fd);raise ValueError('recorder already active')
        self.db=sqlite3.connect(self.work/'recorder.sqlite3');self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS receipts(jobkey TEXT PRIMARY KEY,job_id INTEGER UNIQUE,device TEXT NOT NULL,
          payload TEXT NOT NULL,receipt_hash TEXT NOT NULL,created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS seen_files(path TEXT PRIMARY KEY,state TEXT NOT NULL,error TEXT);
        CREATE TABLE IF NOT EXISTS samples(id TEXT PRIMARY KEY,jobkey TEXT NOT NULL,ordinal INTEGER NOT NULL,
          x TEXT NOT NULL,state TEXT NOT NULL,artifact TEXT,cpu_seconds REAL NOT NULL DEFAULT 0,
          near_records INTEGER NOT NULL DEFAULT 0,error TEXT);
        CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,artifact TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS exports(seq INTEGER PRIMARY KEY AUTOINCREMENT,sample_id TEXT UNIQUE NOT NULL,
          artifact TEXT NOT NULL,sha256 TEXT NOT NULL);
        ''')
        identity={k:cfg[k] for k in ('campaign_id','host_id','start_odd','end_odd','seed','workers')}
        identity.update(samples_per_job=cfg.get('samples_per_job',1),kernel=cfg.get('kernel_sha256'),
                        kernel_options=cfg.get('kernel_options',{}))
        old=self.db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()
        if old and json.loads(old[0])!=identity:self.close();raise ValueError('persistent recorder identity mismatch')
        if not old:
            self.db.execute('INSERT INTO meta VALUES (?,?)',('identity',encoded(identity)))
            self.db.execute('INSERT INTO meta VALUES (?,?)',('started_at',encoded(utc())))
        self.identity_sha256=digest(identity)
        row=self.db.execute("SELECT value FROM meta WHERE key='cpu_seconds'").fetchone()
        self.prior_cpu=float(json.loads(row[0])) if row else 0.0;self.cpu0=time.process_time()
        self.stop=threading.Event()
        if kernel is None:
            path=HERE/'matson_math.py'
            if sha(path)!=cfg.get('kernel_sha256'):self.close();raise ValueError('kernel pin mismatch')
            spec=importlib.util.spec_from_file_location('matson_recorder_kernel',path)
            module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
            spec.loader.exec_module(module);kernel=module.analyze_x
        self.kernel=kernel
        # Candidate files are the durable authority even if a prior DB transaction failed.
        for path in (self.work/'candidates').glob('*.json'):
            record=read_json(path)
            if digest(record)!=path.stem:raise ValueError('candidate artifact hash mismatch')
            self.db.execute('INSERT OR IGNORE INTO candidates VALUES (?,?)',(path.stem,str(path)))
        # A durable result written before a crash is recovered; otherwise rerun the same sample.
        for row in self.db.execute("SELECT * FROM samples WHERE state='running'").fetchall():
            path=self.work/'samples'/(row['id']+'.json')
            if path.exists():self._commit_result(row,read_json(path),path)
            else:self.db.execute("UPDATE samples SET state='pending' WHERE id=?",(row['id'],))
        self.db.commit()

    def close(self):
        if hasattr(self,'db'):self.db.close()
        if getattr(self,'fd',None) is not None:os.close(self.fd);self.fd=None

    def ingest(self,path,worker):
        path=Path(path)
        if not path.name.startswith('complete-') or not path.name.endswith('.json.acked'):
            raise ValueError('only acknowledged completion files may be sampled')
        if self.db.execute('SELECT 1 FROM seen_files WHERE path=?',(str(path),)).fetchone():return False
        try:
            envelope=read_json(path,65536);receipt=validate_receipt(envelope,worker,self.cfg)
            if receipt is None:
                self.db.execute('INSERT INTO seen_files VALUES (?,?,NULL)',(str(path),'ignored_failed'))
                self.db.commit();return False
            check_raw_log(receipt)
            key=digest([self.cfg['campaign_id'],receipt['job_id'],receipt['x0'],receipt['x1']])
            old=self.db.execute('SELECT * FROM receipts WHERE job_id=?',(receipt['job_id'],)).fetchone()
            if old:
                if old['jobkey']!=key or json.loads(old['payload'])!=receipt:raise ValueError('conflicting acknowledged job')
            else:
                xs=sample_inputs(self.cfg['campaign_id'],receipt,self.cfg.get('samples_per_job',1),self.cfg['seed'])
                self.db.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?)',
                    (key,receipt['job_id'],worker['id'],encoded(receipt),sha(path),utc()))
                for i,x in enumerate(xs):
                    ident=digest([self.identity_sha256,key,i,x])
                    self.db.execute('INSERT INTO samples(id,jobkey,ordinal,x,state) VALUES (?,?,?,?,?)',
                        (ident,key,i,str(x),'pending'))
            self.db.execute('INSERT INTO seen_files VALUES (?,?,NULL)',(str(path),'accepted'))
            self.db.commit();return old is None
        except Exception as exc:
            self.db.rollback()
            self.db.execute('INSERT OR REPLACE INTO seen_files VALUES (?,?,?)',
                (str(path),'error',type(exc).__name__+': '+str(exc)[:240]))
            self.db.commit();return False

    def discover(self):
        known={r[0] for r in self.db.execute('SELECT path FROM seen_files')};added=0
        for worker in self.cfg['workers']:
            directory=Path(worker['work_dir'])/'outbox'
            for path in sorted(directory.glob('complete-*.json.acked')):
                if str(path) not in known:added+=self.ingest(path,worker)
        return added

    def _preserve_candidates(self,wrapper):
        for candidate in wrapper['result'].get('verified_candidates',[]):
            record=dict(candidate);record['sidecar_python_diagonals']=candidate_roots(record.get('edges'))
            record.update(campaign_id=self.cfg['campaign_id'],host_id=self.cfg['host_id'],
                source_sample_id=wrapper['sample_id'],source_sample_x=wrapper['x'],
                source_receipt=wrapper['receipt'],recorder_identity_sha256=self.identity_sha256)
            ident=digest(record);path=self.work/'candidates'/(ident+'.json')
            if not path.exists():
                try:durable_json(path,record)
                except OSError:
                    print(encoded(dict(urgent_research_candidate=record,persistence_error=True)),file=sys.stderr,flush=True)
                    raise
            self.db.execute('INSERT OR IGNORE INTO candidates VALUES (?,?)',(ident,str(path)))

    def _commit_result(self,row,wrapper,path):
        if wrapper.get('sample_id')!=row['id'] or wrapper.get('x')!=row['x']:
            raise ValueError('durable sample identity mismatch')
        expected=json.loads(self.db.execute('SELECT payload FROM receipts WHERE jobkey=?',(row['jobkey'],)).fetchone()[0])
        if (wrapper.get('campaign_id')!=self.cfg['campaign_id'] or wrapper.get('host_id')!=self.cfg['host_id']
            or wrapper.get('sample_ordinal')!=row['ordinal'] or wrapper.get('receipt')!=expected
            or wrapper.get('recorder_identity_sha256')!=self.identity_sha256
            or wrapper.get('kernel_sha256')!=self.cfg.get('kernel_sha256')):
            raise ValueError('durable sample provenance mismatch')
        result=wrapper.get('result')
        if not isinstance(result,dict) or result.get('x')!=row['x']:
            raise ValueError('durable kernel input/result mismatch')
        used=wrapper.get('analysis_cpu_seconds')
        if isinstance(used,bool) or not isinstance(used,(int,float)) or not math.isfinite(used) or used<0:
            raise ValueError('invalid durable sample CPU accounting')
        state='complete' if result.get('status')=='COMPLETE' and result.get('complete') is True else 'incomplete'
        self._preserve_candidates(wrapper)
        self.db.execute('UPDATE samples SET state=?,artifact=?,cpu_seconds=?,near_records=?,error=? WHERE id=?',
            (state,str(path),wrapper['analysis_cpu_seconds'],len(result.get('records',[])),result.get('incomplete_reason') or result.get('reason'),row['id']))
        if not self.db.execute('SELECT 1 FROM exports WHERE sample_id=?',(row['id'],)).fetchone():
            self.db.execute('INSERT INTO exports(sample_id,artifact,sha256) VALUES (?,?,?)',
                (row['id'],str(path),sha(path)))

    def process_one(self):
        if self.db.execute('SELECT 1 FROM candidates').fetchone():return False
        row=self.db.execute("SELECT s.* FROM samples s JOIN receipts r ON r.jobkey=s.jobkey WHERE s.state='pending' ORDER BY r.job_id DESC,s.ordinal LIMIT 1").fetchone()
        if row is None:return False
        receipt=json.loads(self.db.execute('SELECT payload FROM receipts WHERE jobkey=?',(row['jobkey'],)).fetchone()[0])
        self.db.execute("UPDATE samples SET state='running' WHERE id=?",(row['id'],));self.db.commit()
        wall=time.monotonic();cpu=time.process_time()
        try:
            result=self.kernel(int(row['x']),**self.cfg.get('kernel_options',{}))
            if not isinstance(result,dict) or result.get('x')!=row['x']:raise ValueError('kernel input/result mismatch')
        except Exception as exc:
            result=dict(x=row['x'],status='INCOMPLETE',complete=False,reason=type(exc).__name__+': '+str(exc)[:240],records=[],verified_candidates=[])
        wrapper=dict(schema_version=1,campaign_id=self.cfg['campaign_id'],host_id=self.cfg['host_id'],
            sample_id=row['id'],x=row['x'],sample_ordinal=row['ordinal'],receipt=receipt,
            sampling=dict(scheme='chunk_uniform_v1',seed=self.cfg['seed'],
                samples_per_chunk=min(self.cfg.get('samples_per_job',1),receipt['count']),
                inclusion_probability_numerator=min(self.cfg.get('samples_per_job',1),receipt['count']),
                inclusion_probability_denominator=receipt['count'],
                population='all odd x in this accepted chunk; PRNG sampling; capped analyses may be censored'),
            recorder_identity_sha256=self.identity_sha256,kernel_sha256=self.cfg.get('kernel_sha256'),
            analysis_cpu_seconds=time.process_time()-cpu,analysis_wall_seconds=time.monotonic()-wall,
            updated_at=utc(),result=result,coverage_credit=False)
        path=self.work/'samples'/(row['id']+'.json')
        # A positive must survive even when the larger ordinary research record cannot be written.
        self._preserve_candidates(wrapper);self.db.commit()
        durable_json(path,wrapper)
        self._commit_result(row,wrapper,path);self.db.commit();return True

    def summary(self):
        states={r['state']:r['n'] for r in self.db.execute('SELECT state,count(*) n FROM samples GROUP BY state')}
        cpu=self.prior_cpu+time.process_time()-self.cpu0
        candidates=[dict(r) for r in self.db.execute('SELECT * FROM candidates')]
        errors=[dict(r) for r in self.db.execute("SELECT path,error FROM seen_files WHERE state='error' LIMIT 10")]
        by=[]
        for w in self.cfg['workers']:
            counts={r['state']:r['n'] for r in self.db.execute('SELECT s.state,count(*) n FROM samples s JOIN receipts r ON r.jobkey=s.jobkey WHERE r.device=? GROUP BY s.state',(w['id'],))}
            records=self.db.execute('SELECT coalesce(sum(s.near_records),0) FROM samples s JOIN receipts r ON r.jobkey=s.jobkey WHERE r.device=?',(w['id'],)).fetchone()[0]
            by.append(dict(id=w['id'],sampled_odd_inputs=counts.get('complete',0),incomplete_samples=counts.get('incomplete',0),
                pending_samples=counts.get('pending',0)+counts.get('running',0),near_miss_records=records))
        result=dict(schema_version=1,campaign_id=self.cfg['campaign_id'],host_id=self.cfg['host_id'],updated_at=utc(),
            status='candidate_pending' if candidates else 'error' if errors else 'sampling',
            sampled_odd_inputs=states.get('complete',0),completed_sample_jobs=states.get('complete',0)+states.get('incomplete',0),
            incomplete_samples=states.get('incomplete',0),pending_samples=states.get('pending',0)+states.get('running',0),
            near_miss_records=self.db.execute('SELECT coalesce(sum(near_records),0) FROM samples').fetchone()[0],
            receipts_seen=self.db.execute('SELECT count(*) FROM receipts').fetchone()[0],
            ignored_failed_receipts=self.db.execute("SELECT count(*) FROM seen_files WHERE state='ignored_failed'").fetchone()[0],
            cpu_seconds=cpu,cpu_budget_percent=self.cfg.get('cpu_quota_percent',1),workers=by,
            candidate_pending_count=len(candidates),candidate_artifacts=candidates,errors=errors,
            coverage_credit=False,selection='One PRNG-selected odd input per accepted chunk by default; retained records are sampled nearest-target comparisons, not an exhaustive near-miss catalogue.')
        self.db.execute('INSERT OR REPLACE INTO meta VALUES (?,?)',('cpu_seconds',encoded(cpu)));self.db.commit()
        durable_json(self.work/'summary.json',result);return result

    def run(self,once=False,max_samples=None):
        next_poll=0;next_summary=0;done=0
        while not self.stop.is_set():
            now=time.monotonic()
            if now>=next_poll:self.discover();next_poll=time.monotonic()+self.cfg.get('poll_seconds',30)
            worked=self.process_one()
            if worked:done+=1
            if time.monotonic()>=next_summary or not worked:self.summary();next_summary=time.monotonic()+10
            if max_samples is not None and done>=max_samples:break
            if once and not worked:break
            if not worked:self.stop.wait(min(5,self.cfg.get('poll_seconds',30)))
        self.summary()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',required=True)
    p.add_argument('--once',action='store_true');p.add_argument('--max-samples',type=int)
    args=p.parse_args();cfg=read_json(args.config);os.umask(0o077)
    rec=Recorder(cfg)
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,lambda s,f:rec.stop.set())
    try:rec.run(once=args.once,max_samples=args.max_samples)
    finally:rec.close()

if __name__=='__main__':main()
