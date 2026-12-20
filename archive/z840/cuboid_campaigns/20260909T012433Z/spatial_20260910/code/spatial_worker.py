#!/usr/bin/env python3
"""Durable consecutive-odd research windows; one exact CPU analysis at a time.

This worker does not alter GPU search, emit coverage receipts, train models or
contact external services. Root's independent bridge consumes candidate outbox.
"""
import argparse
import contextlib
import datetime
import fcntl
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import tarfile
import time

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
KERNEL = ROOT/'campaigns/20260909T012433Z/near_miss_telemetry_20260909/code/matson_math.py'
KERNEL_SHA = 'cd2e30b55bbecca1febb94617a3dc7500beeeece44a00c09c6e519f2e6dab742'
OPTIONS = dict(pair_cap=10**10,partner_cap=10**6,time_budget_s=1e9,top_k=3,msb_min_percent=60)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path,data):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp = tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        directory = os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextlib.contextmanager
def exclusive(instance):
    instance.mkdir(parents=True,exist_ok=True)
    with open(instance/'worker.lock','a+b') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


class CandidateDetected(RuntimeError):
    pass


class WindowHold(RuntimeError):
    pass


def validate_window(w):
    if not isinstance(w.get('id'),str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,96}',w['id']):
        raise ValueError('unsafe window id')
    lo,hi = w['start_odd'],w['end_odd_exclusive']
    if type(lo) is not int or type(hi) is not int or not 3 <= lo < hi <= 1<<47 or lo%2!=1 or hi%2!=1:
        raise ValueError('invalid odd window boundaries')
    if type(w.get('cohort_id')) not in (str,int):
        raise ValueError('explicit cohort id required')
    width = (hi-lo)//2
    if w.get('width_odds',width) != width:
        raise ValueError('window width mismatch')
    if all(k in w for k in ('cell_start_odd','cell_end_odd_exclusive','starts_allowed')):
        cell0,cell1,A = w['cell_start_odd'],w['cell_end_odd_exclusive'],w['starts_allowed']
        if not 3<=cell0<=lo<hi<=cell1 or cell0%2!=1 or cell1%2!=1 or A != (cell1-cell0)//2-width+1:
            raise ValueError('cell design or start probability mismatch')
    return width


def log2int(n):
    n = int(n)
    if n<=0:
        raise ValueError('positive logarithm argument required')
    shift = max(0,n.bit_length()-53)
    return math.log2(n>>shift)+shift


def validate_complete(x,result):
    if result.get('x') != str(x):
        raise ValueError('result x mismatch')
    if type(result.get('complete')) is not bool or result['complete'] != (result.get('status')=='COMPLETE'):
        raise ValueError('result completeness/status mismatch')
    if not result.get('complete') or result.get('status')!='COMPLETE':
        return False
    factors = [(int(p),int(e)) for p,e in result['factors']]
    if any(p<3 or e<1 for p,e in factors) or math.prod(p**e for p,e in factors)!=x:
        raise ValueError('factor reconstruction mismatch')
    n = (math.prod(2*e+1 for _,e in factors)-1)//2
    c = result['counts']
    if c['partners_expected']!=n or c['partners_generated']!=n or c['pairs_total']!=n*(n-1)//2 or c['pairs_processed']!=c['pairs_total']:
        raise ValueError('incomplete partner/pair enumeration labelled complete')
    if result.get('incomplete_reason') is not None or not math.isfinite(result['cpu_seconds']) or result['cpu_seconds']<0:
        raise ValueError('invalid complete outcome metadata')
    for record in result['best_by_metric'].values():
        if record is None:
            continue
        y,z,target = (int(record[k]) for k in ('y','z','c'))
        if record['x']!=str(x) or len({y,z,target})!=3 or min(y,z,target)<=0:
            raise ValueError('invalid comparison identity')
        norm,T = y*y+z*z,target*target
        if int(record['norm'])!=norm or int(record['target_square'])!=T or int(record['absolute_delta'])!=abs(norm-T):
            raise ValueError('comparison arithmetic mismatch')
        if norm==T:
            raise ValueError('exact target missing urgent candidate event')
        if any(math.isqrt(x*x+a*a)**2 != x*x+a*a for a in (y,z,target)):
            raise ValueError('comparison outside exact partner set')
    if n>=3 and result['best_by_metric']['relative_fracT'] is None:
        raise ValueError('eligible comparisons omitted')
    return True


class Worker:
    def __init__(self,instance,host_id='laptop',campaign_id='20260909T012433Z',kernel_path=KERNEL,kernel=None):
        self.instance = Path(instance).resolve()
        self.instance.mkdir(parents=True,exist_ok=True)
        self.host_id,self.campaign_id = host_id,campaign_id
        self.kernel_path,self.kernel = Path(kernel_path),kernel
        self.last_status_write=0
        self.identity = sha(encode(dict(host_id=host_id,campaign_id=campaign_id,kernel_sha256=KERNEL_SHA,kernel_options=OPTIONS)))
        self.db = sqlite3.connect(self.instance/'checkpoint.sqlite3')
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS plans(sha256 TEXT PRIMARY KEY,path TEXT NOT NULL,protocol_sha256 TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS windows(id TEXT PRIMARY KEY,seq INTEGER UNIQUE NOT NULL,cohort_id TEXT NOT NULL,
            plan_sha256 TEXT NOT NULL,window_json TEXT NOT NULL,status TEXT NOT NULL,next_x INTEGER NOT NULL,
            completed_edges INTEGER NOT NULL DEFAULT 0,hold_reason TEXT,updated_at TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS edges(window_id TEXT NOT NULL,x INTEGER NOT NULL,status TEXT NOT NULL,
            full_path TEXT NOT NULL,full_sha256 TEXT NOT NULL,row_path TEXT NOT NULL,row_sha256 TEXT NOT NULL,
            cpu_seconds REAL NOT NULL,PRIMARY KEY(window_id,x));
          CREATE TABLE IF NOT EXISTS exports(seq INTEGER PRIMARY KEY,window_id TEXT UNIQUE NOT NULL,
            entry_json TEXT NOT NULL);
        ''')
        row = self.db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()
        if row and row[0]!=self.identity:
            raise ValueError('instance identity changed')
        self.db.execute("INSERT OR IGNORE INTO meta VALUES ('identity',?)",(self.identity,))
        self.db.commit()
        self._exports()
        self.publish_status(force=True)

    def close(self):
        self.db.close()

    def publish_status(self,force=False):
        if force or time.monotonic()-self.last_status_write>=5:
            atomic(self.instance/'status.json',encode(dict(status(self.instance),updated_at=now(),host_id=self.host_id)))
            self.last_status_write=time.monotonic()

    def _exports(self):
        entries=[json.loads(r[0]) for r in self.db.execute('SELECT entry_json FROM exports ORDER BY seq')]
        atomic(self.instance/'exports.json',encode(dict(schema_version=1,entries=entries,coverage_credit=False)))

    def register(self,manifest_path,protocol_path=None):
        raw = Path(manifest_path).read_bytes();plan = json.loads(raw);digest = sha(raw)
        if plan['kernel_sha256']!=KERNEL_SHA or not re.fullmatch(r'[a-f0-9]{64}',plan['protocol_sha256']):
            raise ValueError('unrecognized kernel/protocol identity')
        if protocol_path is not None:
            protocol_raw = Path(protocol_path).read_bytes()
            if sha(protocol_raw)!=plan['protocol_sha256']:
                raise ValueError('protocol file hash mismatch')
            atomic(self.instance/'protocols'/(plan['protocol_sha256']+'.json'),protocol_raw)
        widths = [validate_window(w) for w in plan['windows']]
        if not widths or len({w['id'] for w in plan['windows']})!=len(widths):
            raise ValueError('empty plan or duplicate window id')
        existing = self.db.execute('SELECT path FROM plans WHERE sha256=?',(digest,)).fetchone()
        if existing:
            if sha(Path(existing[0]).read_bytes())!=digest:
                raise ValueError('registered plan file changed')
            return dict(status='ALREADY_REGISTERED',plan_sha256=digest,windows=len(widths),odd_inputs=sum(widths))
        old = [json.loads(r[0]) for r in self.db.execute('SELECT window_json FROM windows')]
        combined = sorted(old+plan['windows'],key=lambda w:w['start_odd'])
        if any(a['end_odd_exclusive']>c['start_odd'] for a,c in zip(combined,combined[1:])):
            raise ValueError('overlapping planned windows')
        path = self.instance/'plans'/(digest+'.json')
        if path.exists() and sha(path.read_bytes())!=digest:
            raise ValueError('immutable plan collision')
        atomic(path,raw)
        seq = self.db.execute('SELECT coalesce(max(seq),-1)+1 FROM windows').fetchone()[0]
        with self.db:
            self.db.execute('INSERT INTO plans VALUES (?,?,?)',(digest,str(path),plan['protocol_sha256']))
            for i,w in enumerate(plan['windows']):
                self.db.execute('INSERT INTO windows VALUES (?,?,?,?,?,?,?,?,?,?)',
                    (w['id'],seq+i,str(w['cohort_id']),digest,encode(w).decode(),'PENDING',w['start_odd'],0,None,now()))
        self.publish_status(force=True)
        return dict(status='REGISTERED',plan_sha256=digest,windows=len(widths),odd_inputs=sum(widths))

    def _load_window(self,row):
        p = self.db.execute('SELECT * FROM plans WHERE sha256=?',(row['plan_sha256'],)).fetchone()
        raw = Path(p['path']).read_bytes()
        if sha(raw)!=p['sha256']:
            raise ValueError('registered plan changed before math')
        w = json.loads(row['window_json'])
        candidates = [x for x in json.loads(raw)['windows'] if x['id']==w['id']]
        if len(candidates)!=1 or candidates[0]!=w:
            raise ValueError('checkpoint window differs from immutable plan')
        validate_window(w)
        return w,p['protocol_sha256']

    def _math(self):
        if self.kernel is None:
            if sha(self.kernel_path.read_bytes())!=KERNEL_SHA:
                raise ValueError('pinned exact kernel changed')
            spec = importlib.util.spec_from_file_location('spatial_pinned_matson',self.kernel_path)
            self.kernel = importlib.util.module_from_spec(spec);spec.loader.exec_module(self.kernel)
        return self.kernel

    def _candidate(self,result,w,x,plan_sha,protocol_sha):
        candidates = result.get('verified_candidates',[])
        if not candidates:
            return
        sample_id = sha(encode(dict(plan_sha256=plan_sha,window_id=w['id'],x=str(x))))
        for candidate in candidates:
            ident = sha(encode(dict(source_sample_id=sample_id,candidate=candidate)))
            payload = dict(schema_version=1,kind='SPATIAL_EXACT_CANDIDATE',status='PENDING_INDEPENDENT_VERIFICATION',
                candidate_id=ident,edges=candidate['edges'],diagonals=candidate['diagonals'],candidate=candidate,
                origin='spatial_window_exact',host_id=self.host_id,campaign_id=self.campaign_id,
                source_sample_id=sample_id,source_sample_x=str(x),source_receipt=None,window_id=w['id'],
                plan_sha256=plan_sha,protocol_sha256=protocol_sha,kernel_sha256=KERNEL_SHA,
                created_at=now(),kernel_result=result,coverage_credit=False)
            path = self.instance/'outbox'/('candidate-'+ident+'.json')
            try:
                atomic(path,encode(payload))
            except Exception as exc:
                print('URGENT_SPATIAL_CANDIDATE_PERSISTENCE_FAILURE '+json.dumps(dict(error=str(exc),payload=payload)),file=sys.stderr,flush=True)
                raise CandidateDetected('candidate persistence failure; full coordinates in stderr') from exc
            print('URGENT_SPATIAL_CANDIDATE '+str(path),flush=True)
        try:
            atomic(self.instance/'candidate_halt.json',encode(dict(status='CANDIDATE_PENDING',source_sample_id=sample_id,at=now())))
        except Exception as exc:
            print('URGENT_SPATIAL_CANDIDATE_HALT_MARKER_FAILED '+str(exc),file=sys.stderr,flush=True)
        raise CandidateDetected('candidate preserved; independent bridge must verify')

    def _row(self,full,w,raw_path,raw_sha):
        result=full['result'];x=int(full['x']);complete=bool(result['complete']);best=result['best_by_metric']['relative_fracT']
        no_eligible = complete and best is None
        target = log2int(best['target_square'])-log2int(best['absolute_delta']) if complete and best else None
        labels=best['labels'] if best else None
        family=None
        if labels:
            a,b=sorted((int(labels['a']),int(labels['b'])));c=int(labels['c']);g=math.gcd(math.gcd(a,b),c)
            family=':'.join(str(n//g) for n in (a,b,c))
        pi=None
        if all(k in w for k in ('cell_start_odd','cell_end_odd_exclusive','starts_allowed')):
            width=(w['end_odd_exclusive']-w['start_odd'])//2;M=(w['cell_end_odd_exclusive']-w['cell_start_odd'])//2;t=(x-w['cell_start_odd'])//2
            numerator=max(0,min(t,M-width)-max(0,t-width+1)+1)
            if numerator<=0:
                raise ValueError('sampled edge has zero design probability')
            pi=dict(numerator=str(numerator),denominator=str(w['starts_allowed']))
        return dict(schema_version=1,id=sha(encode(dict(window=w['id'],plan=full['plan_sha256'],x=str(x)))),
            x=str(x),window_id=w['id'],cohort_id=w['cohort_id'],stratum_id=w.get('stratum_id'),
            index_in_window=(x-w['start_odd'])//2,complete=complete,no_eligible_comparison=no_eligible,
            window_offset=(x-w['start_odd'])//2,cell_offset=(x-w['cell_start_odd'])//2 if 'cell_start_odd' in w else None,
            inclusion_probability_numerator=pi['numerator'] if pi else None,
            inclusion_probability_denominator=pi['denominator'] if pi else None,
            status='COMPLETE' if complete else 'INCOMPLETE',raw_result_path=raw_path,raw_result_sha256=raw_sha,
            outcome='NO_ELIGIBLE_COMPARISON' if no_eligible else ('COMPLETE_COMPARISON' if complete else 'INCOMPLETE_HOLD'),
            target_closeness_bits=target,group_family=family,best_by_metric=result['best_by_metric'],
            factors=result['factors'],counts=result['counts'],incomplete_reason=result.get('incomplete_reason'),
            cpu_seconds=result['cpu_seconds'],wall_seconds=result['wall_seconds'],edge_inclusion_probability=pi,
            plan_sha256=full['plan_sha256'],protocol_sha256=full['protocol_sha256'],kernel_sha256=KERNEL_SHA,
            selection_scope='Every consecutive odd input in a frozen spatial window; no interval coverage credit.',coverage_credit=False)

    def _hold(self,w,x,reason):
        with self.db:
            self.db.execute("UPDATE windows SET status='HOLD',hold_reason=?,next_x=?,updated_at=? WHERE id=?",
                            (reason,x,now(),w['id']))

    def process_window(self,dbrow):
        try:
            w,protocol_sha=self._load_window(dbrow)
        except Exception as exc:
            self._hold(dict(id=dbrow['id']),dbrow['next_x'],'plan integrity: '+str(exc))
            self.publish_status(force=True)
            raise WindowHold('plan integrity: '+str(exc)) from exc
        plan_sha=dbrow['plan_sha256']
        with self.db:
            self.db.execute("UPDATE windows SET status='RUNNING',updated_at=? WHERE id=?",(now(),w['id']))
        for x in range(w['start_odd'],w['end_odd_exclusive'],2):
            full_path=self.instance/'edges'/w['id']/(str(x)+'.json.gz')
            row_path=self.instance/'rows'/w['id']/(str(x)+'.json')
            try:
                prior=self.db.execute('SELECT * FROM edges WHERE window_id=? AND x=?',(w['id'],x)).fetchone()
                if full_path.exists():
                    packed=full_path.read_bytes()
                    if prior and sha(packed)!=prior['full_sha256']:
                        raise ValueError('completed edge content hash changed')
                    full=json.loads(gzip.decompress(packed))
                    if full.get('x')!=str(x) or full.get('window_id')!=w['id'] or full.get('plan_sha256')!=plan_sha or full.get('protocol_sha256')!=protocol_sha or full.get('kernel_sha256')!=KERNEL_SHA or full.get('kernel_options')!=OPTIONS or full.get('instance_identity_sha256')!=self.identity:
                        raise ValueError('edge checkpoint identity mismatch')
                    self._candidate(full['result'],w,x,plan_sha,protocol_sha)
                    if not validate_complete(x,full['result']):
                        raise WindowHold('preserved incomplete result requires review')
                else:
                    if prior:
                        raise ValueError('checkpointed edge artifact missing')
                    atomic(self.instance/'activity.json',encode(dict(at=now(),window_id=w['id'],x=str(x),status='ANALYZING')))
                    result=self._math().analyze_x(x,**OPTIONS)
                    self._candidate(result,w,x,plan_sha,protocol_sha)  # Before every ordinary write/checkpoint.
                    complete=validate_complete(x,result)
                    full=dict(schema_version=1,x=str(x),window_id=w['id'],plan_sha256=plan_sha,
                        protocol_sha256=protocol_sha,kernel_sha256=KERNEL_SHA,kernel_options=OPTIONS,
                        instance_identity_sha256=self.identity,computed_at=now(),result=result,coverage_credit=False)
                    packed=gzip.compress(encode(full),mtime=0);atomic(full_path,packed)
                row=self._row(full,w,str(full_path.relative_to(self.instance)),sha(packed));row_raw=encode(row)
                if row_path.exists() and row_path.read_bytes()!=row_raw:
                    raise ValueError('edge row changed or disagrees with complete result')
                if not row_path.exists():
                    atomic(row_path,row_raw)
                if prior and sha(row_raw)!=prior['row_sha256']:
                    raise ValueError('checkpointed row digest changed')
                with self.db:
                    self.db.execute('INSERT OR REPLACE INTO edges VALUES (?,?,?,?,?,?,?,?)',
                        (w['id'],x,'COMPLETE' if row['complete'] else 'INCOMPLETE',str(full_path),sha(packed),str(row_path),sha(row_raw),row['cpu_seconds']))
                    count=self.db.execute("SELECT count(*) FROM edges WHERE window_id=? AND status='COMPLETE'",(w['id'],)).fetchone()[0]
                    self.db.execute('UPDATE windows SET completed_edges=?,next_x=?,updated_at=? WHERE id=?',
                                    (count,x+2 if row['complete'] else x,now(),w['id']))
                self.publish_status()
                if not row['complete']:
                    raise WindowHold(full['result'].get('incomplete_reason') or 'incomplete exact analysis')
            except CandidateDetected:
                with self.db:
                    self.db.execute("UPDATE windows SET status='CANDIDATE',next_x=?,updated_at=? WHERE id=?",(x,now(),w['id']))
                self.publish_status(force=True)
                raise
            except Exception as exc:
                self._hold(w,x,type(exc).__name__+': '+str(exc))
                self.publish_status(force=True)
                raise WindowHold(str(exc)) from exc
        edge_rows=self.db.execute('SELECT * FROM edges WHERE window_id=? ORDER BY x',(w['id'],)).fetchall()
        expected=list(range(w['start_odd'],w['end_odd_exclusive'],2))
        if [r['x'] for r in edge_rows]!=expected or any(r['status']!='COMPLETE' for r in edge_rows):
            self._hold(w,w['start_odd'],'final contiguous edge census mismatch');raise WindowHold('window not complete')
        rows=b''.join(Path(r['row_path']).read_bytes() for r in edge_rows)
        sealed=dict(window=w,plan_sha256=plan_sha,protocol_sha256=protocol_sha,kernel_sha256=KERNEL_SHA,
                    complete=True,edge_count=len(edge_rows),cpu_seconds=sum(r['cpu_seconds'] for r in edge_rows),
                    rows_sha256=sha(rows),edges=[dict(x=str(r['x']),full_sha256=r['full_sha256'],row_sha256=r['row_sha256']) for r in edge_rows],coverage_credit=False)
        rows_path=self.instance/'windows'/(w['id']+'.rows.jsonl.gz')
        seal_path=self.instance/'windows'/(w['id']+'.complete.json')
        rows_packed=gzip.compress(rows,mtime=0)
        atomic(rows_path,rows_packed);atomic(seal_path,encode(sealed))
        bundle_path=self.instance/'windows'/(w['id']+'.bundle.tar.gz')
        fd,tmp=tempfile.mkstemp(prefix='.'+bundle_path.name,dir=bundle_path.parent)
        try:
            with os.fdopen(fd,'wb') as stream:
                with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0) as compressed:
                    with tarfile.open(fileobj=compressed,mode='w|') as archive:
                        files=[Path(r['full_path']) for r in edge_rows]+[Path(r['row_path']) for r in edge_rows]+[rows_path,seal_path]
                        for path in files:
                            info=archive.gettarinfo(str(path),arcname=str(path.relative_to(self.instance)))
                            info.mtime=0;info.uid=0;info.gid=0;info.uname='';info.gname=''
                            with open(path,'rb') as source:
                                archive.addfile(info,source)
                stream.flush();os.fsync(stream.fileno())
            os.replace(tmp,bundle_path)
            directory=os.open(bundle_path.parent,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(directory)
            finally:os.close(directory)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        export=dict(seq=dbrow['seq']+1,window_id=w['id'],bundle_path=str(bundle_path.relative_to(self.instance)),
            bundle_sha256=sha(bundle_path.read_bytes()),bundle_bytes=bundle_path.stat().st_size,
            rows_path=str(rows_path.relative_to(self.instance)),rows_sha256=sha(rows_packed),
            seal_path=str(seal_path.relative_to(self.instance)),seal_sha256=sha(seal_path.read_bytes()),
            plan_sha256=plan_sha,protocol_sha256=protocol_sha,edge_count=len(edge_rows),cpu_seconds=sealed['cpu_seconds'])
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO exports VALUES (?,?,?)',(export['seq'],w['id'],encode(export).decode()))
            self.db.execute("UPDATE windows SET status='COMPLETE',next_x=?,updated_at=? WHERE id=?",(w['end_odd_exclusive'],now(),w['id']))
        self._exports();self.publish_status(force=True)

    def run(self,max_windows=3):
        if (self.instance/'candidate_halt.json').exists() or list((self.instance/'outbox').glob('candidate-*.json*')):
            raise CandidateDetected('preserved candidate blocks further research work')
        first=self.db.execute("SELECT * FROM windows WHERE status!='COMPLETE' ORDER BY seq LIMIT 1").fetchone()
        if first is None:
            return dict(status='ALL_PLANNED_COMPLETE',windows_processed=0)
        cohort=first['cohort_id'];done=0
        # Never spill into another cohort because some of this one was already done.
        for row in self.db.execute("SELECT * FROM windows WHERE cohort_id=? AND plan_sha256=? AND status!='COMPLETE' ORDER BY seq",(cohort,first['plan_sha256'])).fetchall():
            if row['status']=='CANDIDATE':
                raise CandidateDetected('cohort blocked by preserved candidate state')
            if row['status']=='HOLD':
                raise WindowHold('cohort blocked by '+row['id']+': '+str(row['hold_reason']))
            if done>=max_windows:
                break
            try:
                self.process_window(row)
            except (CandidateDetected,WindowHold):
                raise
            except Exception as exc:
                current=self.db.execute('SELECT next_x FROM windows WHERE id=?',(row['id'],)).fetchone()[0]
                self._hold(dict(id=row['id']),current,'window finalization: '+str(exc))
                self.publish_status(force=True)
                raise WindowHold('window finalization: '+str(exc)) from exc
            done+=1
        left=self.db.execute("SELECT count(*) FROM windows WHERE cohort_id=? AND plan_sha256=? AND status!='COMPLETE'",(cohort,first['plan_sha256'])).fetchone()[0]
        atomic(self.instance/'activity.json',encode(dict(at=now(),cohort_id=cohort,status='IDLE')))
        return dict(status='COHORT_COMPLETE' if left==0 else 'COHORT_PARTIAL',cohort_id=cohort,windows_processed=done,remaining_in_cohort=left)


def status(instance):
    path=Path(instance)/'checkpoint.sqlite3'
    result=dict(status='UNINITIALIZED',windows={},edges_complete=0,edges_incomplete=0,cpu_seconds=0,coverage_credit=False)
    if not path.exists():
        return result
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=1)
    try:
        db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='windows'").fetchone():
            return result
        states=dict(db.execute('SELECT status,count(*) FROM windows GROUP BY status'))
        edges=dict(db.execute('SELECT status,count(*) FROM edges GROUP BY status'))
        planned=[json.loads(r[0]) for r in db.execute('SELECT window_json FROM windows')]
        cohorts=list(db.execute("SELECT plan_sha256,cohort_id,count(*),sum(status='COMPLETE') FROM windows GROUP BY plan_sha256,cohort_id"))
        pending=bool(states.get('CANDIDATE')) or (Path(instance)/'candidate_halt.json').exists() or bool(list((Path(instance)/'outbox').glob('candidate-*.json*')))
        state='CANDIDATE_PENDING' if pending else ('HOLD' if states.get('HOLD') else ('ALL_PLANNED_COMPLETE' if planned and states.get('COMPLETE')==len(planned) else 'READY'))
        result.update(status=state,planned_windows=len(planned),planned_inputs=sum((w['end_odd_exclusive']-w['start_odd'])//2 for w in planned),
            planned_cohorts=len(cohorts),completed_cohorts=sum(n==done for _,_,n,done in cohorts),
            windows=states,edges_complete=edges.get('COMPLETE',0),edges_incomplete=edges.get('INCOMPLETE',0),
            cpu_seconds=db.execute('SELECT coalesce(sum(cpu_seconds),0) FROM edges').fetchone()[0],
            current_windows=[dict(id=i,cohort_id=c,status=s,next_x=str(x),completed_edges=n,hold_reason=h)
                             for i,c,s,x,n,h in db.execute("SELECT id,cohort_id,status,next_x,completed_edges,hold_reason FROM windows WHERE status IN ('RUNNING','HOLD','CANDIDATE')")])
        return result
    finally:
        db.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--instance-dir','--instance',dest='instance_dir',type=Path,default=BASE/'work/laptop')
    p.add_argument('--host-id',default='laptop');p.add_argument('--campaign-id',default='20260909T012433Z')
    p.add_argument('--kernel-path','--kernel',dest='kernel_path',type=Path,default=KERNEL)
    sub=p.add_subparsers(dest='action',required=True)
    plan=sub.add_parser('plan');plan.add_argument('--manifest',type=Path,required=True);plan.add_argument('--protocol',type=Path)
    run=sub.add_parser('run');run.add_argument('--max-windows',type=int,default=3)
    sub.add_parser('status');args=p.parse_args()
    if args.action=='status':
        print(json.dumps(status(args.instance_dir)),flush=True);return
    if args.action=='run' and args.max_windows<1:
        raise ValueError('positive max-windows required')
    with exclusive(args.instance_dir):
        worker=Worker(args.instance_dir,args.host_id,args.campaign_id,args.kernel_path)
        try:
            result=worker.register(args.manifest,args.protocol) if args.action=='plan' else worker.run(args.max_windows)
            print(json.dumps(result),flush=True)
        except CandidateDetected as exc:
            print(json.dumps(dict(status='CANDIDATE_PENDING',message=str(exc))),flush=True);raise SystemExit(3)
        except WindowHold as exc:
            print(json.dumps(dict(status='HOLD',message=str(exc))),flush=True);raise SystemExit(2)
        finally:
            worker.close()


if __name__=='__main__':
    main()
