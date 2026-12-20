#!/usr/bin/env python3
"""Lossless cohort bundles with one SQLite writer; no search-coverage receipts."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parents[1]
DOMAIN_LIMIT = 1 << 136
MAX_LINE_BYTES = 1 << 20
MAX_BUNDLE_JSON_BYTES = 256 << 20
SAFE_NAME = re.compile(r'[A-Za-z0-9_-]{1,128}')


class DataHold(RuntimeError): pass
class CandidateHold(DataHold):
    def __init__(self, message, payload=None):
        super().__init__(message); self.payload = payload


def now(): return datetime.now(timezone.utc).isoformat()
def encode(value): return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
def digest(value): return hashlib.sha256(encode(value)).hexdigest()
def read(path): return json.loads(Path(path).read_bytes())


def sha_file(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)


def atomic_bytes(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.'+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(value); f.flush(); os.fsync(f.fileno())
        os.replace(temp, path); fsync_dir(path.parent)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def atomic_json(path, value): return atomic_bytes(path, encode(value))


def immutable_gzip(path, value):
    """Publish only a complete gzip; link refuses replacing an existing bundle."""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.'+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as raw:
            with gzip.GzipFile(filename='', fileobj=raw, mode='wb', compresslevel=1, mtime=0) as zipped:
                # One C-encoder pass and one compressor call avoid hundreds of
                # thousands of tiny Python writes. Cohort size is plan-bounded.
                raw_json=encode(value)
                if len(raw_json)>MAX_BUNDLE_JSON_BYTES:raise DataHold('Expanded cohort bundle exceeds configured bound')
                zipped.write(raw_json)
            raw.flush(); os.fsync(raw.fileno())
        os.link(temp, path); os.unlink(temp); fsync_dir(path.parent)
        return sha_file(path)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def finite_nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def positive_integer(value):
    if type(value) is int and value > 0: return value
    if isinstance(value, str) and value.isascii() and value.isdecimal() and 0 < len(value) <= 512:
        v = int(value)
        if v > 0: return v
    raise DataHold('Positive integer required')


def log2int(value):
    shift = max(0, value.bit_length()-53)
    return math.log2(value >> shift)+shift


def normalize_manifest(value):
    """Schema2 uses the frozen planner's existing count/protocol fields."""
    m=dict(value)
    if m.get('schema_version')==2:
        p=m['protocol'];count=m['planned_cohorts'];windows=m['planned_windows']
        if type(count)is not int or count<=0 or type(windows)is not int or windows%count:
            raise DataHold('Invalid schema2 cohort/window totals')
        for key,expected in dict(cohort_count=count,windows_per_cohort=windows//count,width_odds=p['width_odds'],strata=p['strata']).items():
            if key in m and m[key]!=expected:raise DataHold('Conflicting normalized plan field: '+key)
            m[key]=expected
        if p.get('planned_inputs')!=m['planned_inputs'] or p.get('planned_windows')!=windows or p.get('cohorts')!=count:
            raise DataHold('Plan/protocol counts disagree')
    elif m.get('schema_version')!=1:raise DataHold('Unsupported plan schema')
    return m


def design_entry(x, window):
    width = window['width_odds']; size = window['cell_odds']
    offset = (x-positive_integer(window['start_odd']))//2; position = (x-positive_integer(window['cell_start_odd']))//2
    numerator = max(0, min(position, size-width)-max(0, position-width+1)+1)
    if numerator <= 0: raise DataHold('Selected input has zero design probability')
    return dict(window_offset=offset, cell_offset=position,
        inclusion_probability_numerator=str(numerator), inclusion_probability_denominator=str(size-width+1))


def validate_window(w, manifest, index, cohort_id):
    if not isinstance(w.get('id'), str) or not SAFE_NAME.fullmatch(w['id']): raise DataHold('Unsafe window ID')
    lo, hi = positive_integer(w['start_odd']), positive_integer(w['end_odd_exclusive'])
    if type(lo) is not int or type(hi) is not int or not 3 <= lo < hi <= DOMAIN_LIMIT or lo%2 != 1 or hi%2 != 1:
        raise DataHold('Invalid odd-input boundaries')
    width = manifest['width_odds']
    if w.get('width_odds') != width or hi-lo != 2*width: raise DataHold('Window width mismatch')
    if w.get('cohort_index') != index or w.get('cohort_id') != cohort_id: raise DataHold('Cohort/window identity mismatch')
    a, b = positive_integer(w['cell_start_odd']), positive_integer(w['cell_end_odd_exclusive'])
    if type(a) is not int or type(b) is not int or not 3 <= a <= lo < hi <= b <= DOMAIN_LIMIT or a%2 != 1 or b%2 != 1:
        raise DataHold('Invalid cell boundaries')
    size = (b-a)//2
    if w.get('cell_odds') != size or w.get('starts_allowed') != size-width+1: raise DataHold('Invalid sampling design')
    if w.get('start_offset') != (lo-a)//2: raise DataHold('Start offset mismatch')
    bands = {v['id']:v for v in manifest.get('strata', [])}
    if bands:
        band = bands.get(w.get('stratum_id'))
        if band is None or not positive_integer(band['start_odd']) <= a < b <= positive_integer(band['end_odd_exclusive']):
            raise DataHold('Cell is outside declared stratum')
    return width


def validate_result(x, result):
    if result.get('x') != str(x) or result.get('complete') is not True or result.get('status') != 'COMPLETE':
        raise DataHold('An incomplete or inconsistent input cannot complete a cohort')
    if result.get('incomplete_reason') is not None: raise DataHold('Complete result has an incomplete reason')
    if not finite_nonnegative(result.get('cpu_seconds')) or not finite_nonnegative(result.get('wall_seconds')):
        raise DataHold('Invalid result timing')
    factors = [(positive_integer(p), e) for p,e in result['factors']]
    if (any(p < 3 or p%2 == 0 or type(e) is not int or not 1 <= e <= 85 for p,e in factors)
            or len({p for p,e in factors}) != len(factors) or math.prod(p**e for p,e in factors) != x):
        raise DataHold('Factor reconstruction mismatch')
    n = (math.prod(2*e+1 for p,e in factors)-1)//2; pairs = n*(n-1)//2; counts = result['counts']
    for key,value in [('partners_expected',n),('partners_generated',n),('pairs_total',pairs),('pairs_processed',pairs)]:
        if type(counts.get(key)) is not int or counts[key] != value: raise DataHold('Incomplete partner/pair accounting')
    targets = counts.get('target_comparisons')
    if type(targets) is not int or not (pairs <= targets <= 2*pairs if n >= 3 else targets == 0):
        raise DataHold('Invalid target-comparison accounting')
    best = result['best_by_metric']
    if set(best) != {'absolute_residual','relative_fracT','msb_fraction'}: raise DataHold('Missing exact minima')
    if any((record is None) != (n < 3) for record in best.values()): raise DataHold('Null/minimum mismatch')
    seen = set()
    for record in list(best.values()) + result.get('records', []):
        if record is None: continue
        y,z,c = (positive_integer(record[k]) for k in ('y','z','c'))
        key = (y,z,c)
        if key in seen: continue
        seen.add(key)
        if record.get('x') != str(x) or len({y,z,c}) != 3: raise DataHold('Comparison identity mismatch')
        norm,target = y*y+z*z,c*c; delta = norm-target
        if int(record['norm']) != norm or int(record['target_square']) != target or int(record['absolute_delta']) != abs(delta) or int(record['signed_delta']) != delta:
            raise DataHold('Comparison arithmetic mismatch')
        for label,leg in zip((record['labels'][k] for k in ('a','b','c')), (y,z,c)):
            label = positive_integer(label)
            if not label < x or x*x%label or x*x//label-label != 2*leg: raise DataHold('Comparison outside exact partner pool')
        if delta == 0: raise DataHold('Exact target lacks its urgent candidate event')
    return n,pairs


def derived_entry(plan_sha, cohort, window, x, result):
    best = result['best_by_metric']['relative_fracT']; family = None; target = None
    if best is not None:
        a,b = sorted(int(best['labels'][k]) for k in ('a','b')); c = int(best['labels']['c']); g = math.gcd(math.gcd(a,b),c)
        family = ':'.join(str(v//g) for v in (a,b,c))
        target = log2int(int(best['target_square']))-log2int(int(best['absolute_delta']))
    return dict(id=digest(dict(plan=plan_sha,window=window['id'],x=str(x))), x=str(x),
        window_id=window['id'],cohort_id=cohort['cohort_id'],cohort_index=cohort['cohort_index'],
        stratum_id=window['stratum_id'],**design_entry(x,window),complete=True,status='COMPLETE',
        no_eligible_comparison=best is None,target_closeness_bits=target,group_family=family,result=result)


def load_bundle(path):
    with gzip.open(path,'rb') as f:raw=f.read(MAX_BUNDLE_JSON_BYTES+1)
    if len(raw)>MAX_BUNDLE_JSON_BYTES:raise DataHold('Expanded bundle exceeds configured bound')
    return json.loads(raw)


def candidate_results(results):
    """Find every explicit or independently exact positive before ordinary checks."""
    positives=[]
    for result in results:
        if isinstance(result,dict) and result.get('verified_candidates'):
            positives.append(dict(x=result.get('x'),result=result))
    for result in results:
        if not isinstance(result,dict) or result.get('verified_candidates'):continue
        best=result.get('best_by_metric',{})
        if not isinstance(best,dict):continue
        for record in best.values():
            if not isinstance(record,dict):continue
            try:
                if int(record.get('absolute_delta',1))!=0:continue
                edges=[positive_integer(record[k]) for k in ('x','y','z')]
                a,b,c=edges;norms=(a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c);roots=[math.isqrt(v) for v in norms]
            except (ValueError,KeyError,TypeError,DataHold):continue
            if all(r*r==v for r,v in zip(roots,norms)):
                positive=dict(result);positive['verified_candidates']=[dict(edges=list(map(str,edges)),diagonals=list(map(str,roots)),origin='packed_independent_zero_recheck')]
                positives.append(dict(x=result.get('x'),result=positive));break
    return positives


def verify_bundle(path, manifest, cohort, *, plan_sha256, expected_sha256=None, expected_identity=None):
    """Pure reader for local/remote collectors; no database, files, API or GPU writes.

    CandidateHold.payload retains any explicit positive discovered before
    ordinary validation, so callers can route it independently and stop.
    """
    payload=load_bundle(path)
    positives=candidate_results([e.get('result') for e in payload.get('entries',[]) if isinstance(e,dict)])
    if positives:raise CandidateHold('Candidate found in purported complete bundle',dict(bundle=payload,candidates=positives))
    if expected_sha256 is not None and sha_file(path)!=expected_sha256:raise DataHold('Bundle hash mismatch')
    m=normalize_manifest(manifest);identity=payload.get('identity')
    if (not isinstance(identity,dict) or digest(identity)!=payload.get('identity_sha256')
            or identity.get('plan_sha256')!=plan_sha256 or identity.get('cohorts_sha256')!=m['cohorts_sha256']
            or identity.get('protocol_sha256')!=m['protocol_sha256']):raise DataHold('Bundle identity mismatch')
    if expected_identity is not None and identity!=expected_identity:raise DataHold('Unexpected producing worker/build')
    if (payload.get('kind')!='EXACT_NEAR_MISS_COHORT' or payload.get('status')!='COMPLETE' or payload.get('complete') is not True
            or payload.get('plan_sha256')!=plan_sha256 or payload.get('protocol_sha256')!=m['protocol_sha256']
            or payload.get('kernel_sha256')!=m['kernel_sha256'] or payload.get('coverage_credit') is not False
            or payload.get('cohort_index')!=cohort['cohort_index'] or payload.get('cohort_id')!=cohort['cohort_id']
            or payload.get('windows')!=cohort['windows']):raise DataHold('Bundle provenance/status/cohort mismatch')
    if identity.get('backend_release',{}).get('kernel_sha256')!=m['kernel_sha256']:raise DataHold('Bundle kernel mismatch')
    i=identity.get('shard_index');n=identity.get('shard_count')
    if type(i)is not int or type(n)is not int or not 0<=i<n:raise DataHold('Invalid worker shard identity')
    if identity.get('scheduling')!='durable_coordinator_claims_v1' and cohort['cohort_index']%n!=i:raise DataHold('Cohort assigned to a different shard')
    contexts={}
    for window in cohort['windows']:
        validate_window(window,m,cohort['cohort_index'],cohort['cohort_id'])
        for x in range(positive_integer(window['start_odd']),positive_integer(window['end_odd_exclusive']),2):
            if x in contexts:raise DataHold('Duplicate cohort input')
            contexts[x]=window
    entries=payload.get('entries',[])
    if len(entries)!=len(contexts) or payload.get('input_count')!=len(contexts) or payload.get('expected_inputs')!=len(contexts):
        raise DataHold('Bundle input count mismatch')
    for (x,window),entry in zip(contexts.items(),entries):
        result=entry['result'];validate_result(x,result)
        if entry!=derived_entry(plan_sha256,cohort,window,x,result):raise DataHold('Bundle entry/design mismatch')
    return payload


def verified_bundle(path, manifest, cohort, *, plan_sha256, expected_sha256=None, expected_identity=None):
    """Convenience collector API returning (verified_payload, compressed_sha256)."""
    value=verify_bundle(path,manifest,cohort,plan_sha256=plan_sha256,
        expected_sha256=expected_sha256,expected_identity=expected_identity)
    return value,sha_file(path)


class Worker:
    def __init__(self, plan_path, instance, *, worker_id, shard_index, shard_count, backend='gpu',
                 binary=None, cpu_workers=8, cores=None, device=0, deadline=None, max_work_bytes=1<<30,
                 retain_native_context=False, backend_module=None, clock=time.time, assignment_path=None):
        self.instance = Path(instance).resolve(); self.instance.mkdir(parents=True, exist_ok=True)
        self.lock = os.open(self.instance/'worker.lock', os.O_CREAT|os.O_RDWR, 0o600)
        try: fcntl.flock(self.lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException: os.close(self.lock); raise
        self.db = None; self.clock = clock; self.deadline = deadline
        self.assignment_path = Path(assignment_path) if assignment_path else None
        self.assignment_closed = False
        try:
            if not SAFE_NAME.fullmatch(worker_id) or type(shard_count) is not int or not 1 <= shard_count <= 4096 or not 0 <= shard_index < shard_count:
                raise DataHold('Invalid immutable worker assignment')
            if backend not in ('gpu','native_cpu','python') or type(cpu_workers) is not int or not 1 <= cpu_workers <= 64:
                raise DataHold('Invalid backend settings')
            self.plan_path = Path(plan_path).resolve(); self.manifest_bytes=self.plan_path.read_bytes()
            self.manifest = normalize_manifest(json.loads(self.manifest_bytes)); self.plan_sha=hashlib.sha256(self.manifest_bytes).hexdigest()
            self.root = self.plan_path.parent.parent
            self.table = (self.root/self.manifest['cohorts_path']).resolve()
            if not self.table.is_relative_to(self.root): raise DataHold('Cohort table escapes experiment root')
            if self.manifest.get('protocol_path'):
                protocol_path=(self.root/self.manifest['protocol_path']).resolve()
                if not protocol_path.is_relative_to(self.root) or sha_file(protocol_path)!=self.manifest['protocol_sha256']:
                    raise DataHold('Acquisition protocol changed')
                if self.manifest.get('protocol')!=read(protocol_path):raise DataHold('Embedded protocol mismatch')
            self.worker_id,self.shard_index,self.shard_count = worker_id,shard_index,shard_count
            self.backend,self.binary,self.cpu_workers,self.cores,self.device = backend,Path(binary).resolve() if binary else None,cpu_workers,cores,device
            self.max_work_bytes,self.retain_native_context = max_work_bytes,retain_native_context
            if type(max_work_bytes) is not int or max_work_bytes <= 0: raise DataHold('Invalid native memory limit')
            self.adapter = backend_module
            if self.adapter is None:
                sys.path.insert(0,str(BASE/'code'))
                import label_backend
                self.adapter = label_backend
            adapter_path = getattr(self.adapter,'__file__',None)
            kernel_sha = getattr(self.adapter,'KERNEL_SHA',None)
            if kernel_sha != self.manifest['kernel_sha256']: raise DataHold('Plan/backend kernel pin mismatch')
            self.release = dict(worker_sha256=sha_file(__file__),adapter_sha256=sha_file(adapter_path) if adapter_path else 'TEST_ONLY_INJECTED',
                kernel_sha256=kernel_sha,binary_sha256=sha_file(self.binary) if self.binary else None,
                backend=backend,cpu_workers=cpu_workers,cores=cores,device=device,max_work_bytes=max_work_bytes,
                retain_native_context=retain_native_context)
            self.identity = dict(schema_version=1,plan_sha256=self.plan_sha,cohorts_sha256=self.manifest['cohorts_sha256'],
                protocol_sha256=self.manifest['protocol_sha256'],worker_id=worker_id,shard_index=shard_index,
                shard_count=shard_count,backend_release=self.release)
            self.identity_sha = digest(self.identity)
            if self.assignment_path is not None:
                self.identity['scheduling']='durable_coordinator_claims_v1'
                self.identity_sha=digest(self.identity)
            self.db = sqlite3.connect(self.instance/'checkpoint.sqlite3'); self.db.row_factory = sqlite3.Row
            self.db.execute('PRAGMA journal_mode=WAL'); self.db.execute('PRAGMA synchronous=FULL')
            self.db.executescript('''CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS cohorts(cohort_index INTEGER PRIMARY KEY,cohort_id TEXT UNIQUE NOT NULL,
                byte_offset INTEGER NOT NULL,byte_count INTEGER NOT NULL,line_sha256 TEXT NOT NULL,input_count INTEGER NOT NULL,
                status TEXT NOT NULL,bundle_path TEXT,bundle_sha256 TEXT,error TEXT,started_at TEXT,completed_at TEXT);
              CREATE TABLE IF NOT EXISTS exports(seq INTEGER PRIMARY KEY AUTOINCREMENT,cohort_index INTEGER UNIQUE NOT NULL,
                cohort_id TEXT NOT NULL,bundle_path TEXT NOT NULL,bundle_sha256 TEXT NOT NULL,input_count INTEGER NOT NULL);''')
            old = self.db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()
            if old and old[0] != self.identity_sha: raise DataHold('Existing instance identity differs')
            if not old: self._register()
            elif sha_file(self.table) != self.manifest['cohorts_sha256']: raise DataHold('Immutable cohort table changed')
            self._candidate_scan()
            self._recover()
        except BaseException:
            self.close(); raise

    def close(self):
        if self.db is not None: self.db.close(); self.db = None
        if self.lock is not None: os.close(self.lock); self.lock = None

    def _register(self):
        m = self.manifest
        if m.get('schema_version') not in (1,2): raise DataHold('Unsupported plan schema')
        for key in ('cohort_count','windows_per_cohort','width_odds','planned_inputs'):
            if type(m.get(key)) is not int or m[key] <= 0: raise DataHold('Invalid planned count')
        if m['planned_inputs'] != m['cohort_count']*m['windows_per_cohort']*m['width_odds']: raise DataHold('Plan totals disagree')
        if not re.fullmatch('[a-f0-9]{64}',m['protocol_sha256']): raise DataHold('Invalid protocol hash')
        intervals=[]; window_ids=set(); cohort_ids=set(); total=0; h=hashlib.sha256()
        with self.db:
            with self.table.open('rb') as f:
                for index in range(m['cohort_count']):
                    offset=f.tell(); line=f.readline(MAX_LINE_BYTES+1)
                    if not line or len(line)>MAX_LINE_BYTES: raise DataHold('Missing or oversized cohort line')
                    h.update(line); cohort=json.loads(line)
                    ident=cohort.get('cohort_id')
                    if cohort.get('cohort_index') != index or not isinstance(ident,str) or not SAFE_NAME.fullmatch(ident) or ident in cohort_ids:
                        raise DataHold('Duplicate or out-of-order cohort identity')
                    cohort_ids.add(ident); windows=cohort['windows']
                    if len(windows)!=m['windows_per_cohort'] or len({w['stratum_id'] for w in windows})!=len(windows): raise DataHold('Incomplete cohort strata')
                    count=0
                    for w in windows:
                        count+=validate_window(w,m,index,ident)
                        if w['id'] in window_ids: raise DataHold('Duplicate window ID')
                        window_ids.add(w['id']); intervals.append((positive_integer(w['start_odd']),positive_integer(w['end_odd_exclusive'])))
                    total+=count
                    if self.assignment_path is not None or index%self.shard_count == self.shard_index:
                        self.db.execute('INSERT INTO cohorts VALUES (?,?,?,?,?,?,?,NULL,NULL,NULL,NULL,NULL)',
                            (index,ident,offset,len(line),hashlib.sha256(line).hexdigest(),count,'WAITING' if self.assignment_path else 'PENDING'))
                if f.read(1): raise DataHold('Unexpected extra cohort lines')
            if h.hexdigest()!=m['cohorts_sha256'] or total!=m['planned_inputs']: raise DataHold('Cohort table hash/census mismatch')
            intervals.sort()
            if any(a[1]>b[0] for a,b in zip(intervals,intervals[1:])): raise DataHold('Overlapping planned windows')
            self.db.execute('INSERT INTO meta VALUES (?,?)',('identity',self.identity_sha))
            self.db.execute('INSERT INTO meta VALUES (?,?)',('identity_json',encode(self.identity).decode()))
        atomic_bytes(self.instance/'plan_manifest.json',self.manifest_bytes)

    def _cohort(self, row):
        with self.table.open('rb') as f: f.seek(row['byte_offset']); line=f.read(row['byte_count'])
        if hashlib.sha256(line).hexdigest()!=row['line_sha256']: raise DataHold('Selected cohort definition changed')
        cohort=json.loads(line)
        if cohort['cohort_index']!=row['cohort_index'] or cohort['cohort_id']!=row['cohort_id']: raise DataHold('Indexed cohort identity mismatch')
        return cohort

    def _preserve_candidate(self, x, result, cohort=None, window=None, source_artifact=None, raise_after=True):
        raw=dict(kind='PACKED_RAW_CANDIDATE',status='PENDING_INDEPENDENT_VERIFICATION',x=str(x),result=result,
            plan_sha256=self.plan_sha,protocol_sha256=self.identity['protocol_sha256'],kernel_sha256=self.release['kernel_sha256'],
            worker_id=self.worker_id,cohort_id=cohort['cohort_id'] if cohort else None,
            cohort_index=cohort['cohort_index'] if cohort else None,window_id=window['id'] if window else None,
            source_artifact=str(source_artifact) if source_artifact else None,coverage_credit=False)
        failures=[]
        def preserve(path,value):
            try: atomic_json(path,value)
            except BaseException as exc: failures.append(dict(path=str(path),error=str(exc)))
        ident=digest(dict(plan=self.plan_sha,x=str(x),cohort=raw['cohort_index'],candidates=result.get('verified_candidates',[])))
        preserve(self.instance/'candidate_inbox'/(ident+'.json'),raw)
        preserve(self.instance/'HALT.json',raw)
        for candidate in result.get('verified_candidates',[]):
            payload=dict(raw);payload.update(edges=candidate.get('edges'),diagonals=candidate.get('diagonals'),candidate=candidate,
                origin='packed_near_miss_exact',host_id=self.worker_id,source_sample_x=str(x),source_sample_id=ident,
                source_receipt=None,candidate_id=digest(dict(source=ident,candidate=candidate)))
            preserve(self.instance/'outbox'/('candidate-'+payload['candidate_id']+'.json'),payload)
        if cohort is not None:
            try:
                with self.db:self.db.execute("UPDATE cohorts SET status='CANDIDATE',error=? WHERE cohort_index=?",('Candidate preserved; independent verification required',cohort['cohort_index']))
            except BaseException as exc:failures.append(dict(step='candidate_database',error=str(exc)))
        message='URGENT_FLEET_CANDIDATE '+json.dumps(dict(payload=raw,storage_errors=failures),sort_keys=True)
        for stream in (sys.stderr,sys.stdout):
            try:print(message,file=stream,flush=True)
            except BaseException:pass
        if raise_after:raise CandidateHold('Candidate preserved; all further cohort work stopped',raw)
        return raw

    def _candidate_scan(self):
        paths=list((self.instance/'candidate_inbox').glob('*.json'))+list((self.instance/'native_contexts').glob('**/candidate_inbox/*.json'))
        for path in paths:
            value=read(path);result=value.get('result',{})
            if result.get('verified_candidates'):self._preserve_candidate(value.get('x'),result,source_artifact=path)
            raise CandidateHold('Unresolved candidate artifact: '+str(path))
        if (self.instance/'HALT.json').exists() or list((self.instance/'outbox').glob('candidate-*.json')) or self.db.execute("SELECT 1 FROM cohorts WHERE status='CANDIDATE' LIMIT 1").fetchone():
            raise CandidateHold('Existing candidate blocks work')

    def _scan_results(self, cohort, contexts, results):
        positives=candidate_results(results);preserved=[]
        for item in positives:
            x=item['x'];w=contexts.get(int(x)) if str(x).isdecimal() else None
            preserved.append(self._preserve_candidate(x,item['result'],cohort,w,raise_after=False))
        if positives:raise CandidateHold('Candidates preserved before ordinary cohort validation',preserved)

    def _payload(self, cohort, results, diagnostics, status='COMPLETE', error=None):
        windows=cohort['windows'];contexts={x:w for w in windows for x in range(positive_integer(w['start_odd']),positive_integer(w['end_odd_exclusive']),2)}
        self._scan_results(cohort,contexts,results)
        expected=list(contexts)
        if status=='COMPLETE' and (len(results)!=len(expected) or [r.get('x') for r in results]!=list(map(str,expected))):
            raise DataHold('Cohort results have missing, duplicate or reordered inputs')
        entries=[]
        for x,result in zip(expected,results):
            if status=='COMPLETE':validate_result(x,result);entries.append(derived_entry(self.plan_sha,cohort,contexts[x],x,result))
            else:entries.append(dict(x=str(x),window_id=contexts[x]['id'],result=result))
        payload=dict(schema_version=1,kind='EXACT_NEAR_MISS_COHORT',status=status,complete=status=='COMPLETE',
            identity=self.identity,identity_sha256=self.identity_sha,plan_sha256=self.plan_sha,
            protocol_sha256=self.identity['protocol_sha256'],kernel_sha256=self.release['kernel_sha256'],
            cohort_index=cohort['cohort_index'],cohort_id=cohort['cohort_id'],windows=windows,
            expected_inputs=len(expected),input_count=len(entries),entries=entries,diagnostics=diagnostics,
            completed_at=now(),error=error,coverage_credit=False,
            interpretation='Complete selected cohort only. Deadline/capacity-stopped collection is conditional on completion; no exhaustive interval or unbiased population claim.')
        if status!='COMPLETE':payload['raw_results']=results
        return payload

    def _bundle_path(self,index):return self.instance/'bundles'/f'cohort-{index:08d}.json.gz'

    def _commit(self,row,path,digest_value):
        with self.db:
            self.db.execute("UPDATE cohorts SET status='COMPLETE',bundle_path=?,bundle_sha256=?,error=NULL,completed_at=? WHERE cohort_index=?",
                (str(path.relative_to(self.instance)),digest_value,now(),row['cohort_index']))
            old=self.db.execute('SELECT bundle_sha256 FROM exports WHERE cohort_index=?',(row['cohort_index'],)).fetchone()
            if old and old[0]!=digest_value:raise DataHold('Conflicting completion receipt')
            if not old:self.db.execute('INSERT INTO exports(cohort_index,cohort_id,bundle_path,bundle_sha256,input_count) VALUES (?,?,?,?,?)',
                (row['cohort_index'],row['cohort_id'],str(path.relative_to(self.instance)),digest_value,row['input_count']))

    def _verify_bundle(self,row,path):
        payload=load_bundle(path)
        if payload.get('identity')!=self.identity or payload.get('identity_sha256')!=self.identity_sha or payload.get('status')!='COMPLETE' or payload.get('complete') is not True:
            raise DataHold('Uncommitted bundle identity/status mismatch')
        cohort=self._cohort(row)
        if payload.get('windows')!=cohort['windows'] or payload.get('cohort_index')!=row['cohort_index'] or payload.get('cohort_id')!=row['cohort_id']:
            raise DataHold('Bundle/cohort definition mismatch')
        results=[entry['result'] for entry in payload['entries']]
        rebuilt=self._payload(cohort,results,payload['diagnostics'])
        if (payload.get('input_count')!=row['input_count'] or payload.get('expected_inputs')!=row['input_count']
                or payload['entries']!=rebuilt['entries'] or payload.get('coverage_credit') is not False):
            raise DataHold('Bundle input census/entry mismatch')
        verify_bundle(path,self.manifest,cohort,plan_sha256=self.plan_sha,expected_identity=self.identity)
        return sha_file(path)

    def _recover(self):
        for row in self.db.execute("SELECT * FROM cohorts WHERE status IN ('PENDING','RUNNING') ORDER BY cohort_index").fetchall():
            path=self._bundle_path(row['cohort_index'])
            if path.exists():
                try:self._commit(row,path,self._verify_bundle(row,path))
                except CandidateHold:raise
                except BaseException as exc:
                    self._hold(row,exc);raise DataHold('Uncommitted bundle recovery failed') from exc
            elif row['status']=='RUNNING':
                with self.db:self.db.execute("UPDATE cohorts SET status='PENDING',error='Interrupted before durable bundle' WHERE cohort_index=?",(row['cohort_index'],))

    def _hold(self,row,exc,results=None,diagnostics=None):
        reason=type(exc).__name__+': '+str(exc)
        if results is not None:
            try:immutable_gzip(self.instance/'holds'/f"cohort-{row['cohort_index']:08d}.json.gz",self._payload(self._cohort(row),results,diagnostics or {},'INCOMPLETE',reason))
            except CandidateHold:raise
            except BaseException as store_error:print('PACKED_HOLD_PRESERVATION_ERROR '+str(store_error),file=sys.stderr,flush=True)
        with self.db:self.db.execute("UPDATE cohorts SET status='HOLD',error=? WHERE cohort_index=?",(reason,row['cohort_index']))
        atomic_json(self.instance/'HOLD.json',dict(status='HOLD',cohort_index=row['cohort_index'],error=reason,
            exception_report=getattr(exc,'report',None),at=now(),coverage_credit=False))

    def refresh_assignment(self):
        if self.assignment_path is None:return
        if not self.assignment_path.exists():return
        value=read(self.assignment_path)
        if value.get('plan_sha256')!=self.plan_sha or value.get('worker_id')!=self.worker_id:
            raise DataHold('Coordinator assignment identity changed')
        indices=value.get('cohort_indices')
        if not isinstance(indices,list) or any(type(i)is not int or not 0<=i<self.manifest['cohort_count'] for i in indices) or len(set(indices))!=len(indices):
            raise DataHold('Invalid coordinator assignment')
        known={r[0] for r in self.db.execute("SELECT cohort_index FROM cohorts WHERE status!='WAITING'")}
        if not known.issubset(indices):raise DataHold('Coordinator attempted to withdraw existing work')
        if type(value.get('closed'))is not bool:raise DataHold('Invalid assignment closure')
        with self.db:
            self.db.executemany("UPDATE cohorts SET status='PENDING' WHERE cohort_index=? AND status='WAITING'",[(i,) for i in indices])
        self.assignment_closed=value['closed']

    def process_one(self):
        self._candidate_scan()
        self.refresh_assignment()
        row=self.db.execute("SELECT * FROM cohorts WHERE status NOT IN ('COMPLETE','WAITING') ORDER BY cohort_index LIMIT 1").fetchone()
        if row is None:return False
        if row['status'] in ('HOLD','CANDIDATE'):raise DataHold('Assignment is held at cohort '+str(row['cohort_index']))
        cohort=self._cohort(row);contexts={x:w for w in cohort['windows'] for x in range(positive_integer(w['start_odd']),positive_integer(w['end_odd_exclusive']),2)}
        context=self.instance/'native_contexts'/f"cohort-{row['cohort_index']:08d}"
        results=None;diagnostics={}
        try:
            with self.db:self.db.execute("UPDATE cohorts SET status='RUNNING',started_at=? WHERE cohort_index=?",(now(),row['cohort_index']))
            def candidate(x,result):self._preserve_candidate(x,result,cohort,contexts.get(int(x)))
            results=self.adapter.evaluate_batch(list(contexts),self.backend,binary=self.binary,workers=self.cpu_workers,
                cores=self.cores,device=self.device,candidate_callback=candidate,diagnostics=diagnostics,
                context_dir=context,max_work_bytes=self.max_work_bytes)
            payload=self._payload(cohort,results,diagnostics)
            self._candidate_scan()
            path=self._bundle_path(row['cohort_index']);bundle_sha=immutable_gzip(path,payload)
            self._commit(row,path,bundle_sha)
        except CandidateHold:raise
        except KeyboardInterrupt:raise  # A written bundle is recovered; otherwise original inputs are retried.
        except BaseException as exc:
            self._hold(row,exc,results,diagnostics);raise DataHold('Cohort held; no completion credit') from exc
        self._candidate_scan()
        if not self.retain_native_context and context.exists():
            try:
                if context.is_symlink() or not context.resolve().is_relative_to(self.instance/'native_contexts'):raise DataHold('Unsafe intermediate context')
                shutil.rmtree(context)
            except OSError as exc:print('PACKED_CONTEXT_CLEANUP_WARNING '+str(exc),file=sys.stderr,flush=True)
        print(json.dumps(dict(event='PACKED_COHORT_COMPLETE',worker_id=self.worker_id,cohort_index=row['cohort_index'],
            input_count=row['input_count'],bundle_path=str(path),bundle_sha256=bundle_sha,coverage_credit=False)),flush=True)
        return True

    def run(self,max_cohorts=None):
        completed=0
        while max_cohorts is None or completed<max_cohorts:
            self._candidate_scan()
            if self.deadline is not None and self.clock()>=self.deadline:
                phase='STOPPED_AT_DEADLINE';break
            if not self.process_one():
                if self.assignment_path is not None and not self.assignment_closed:
                    atomic_json(self.instance/'status.json',dict(read_status(self.instance),phase='WAITING_FOR_ASSIGNMENT',at=now(),deadline_epoch=self.deadline))
                    time.sleep(2);continue
                phase='ASSIGNED_POOL_COMPLETE';break
            completed+=1
            atomic_json(self.instance/'status.json',dict(read_status(self.instance),phase='RUNNING',at=now(),deadline_epoch=self.deadline))
        else:phase='COHORT_LIMIT_REACHED'
        result=dict(read_status(self.instance),phase=phase,at=now(),deadline_epoch=self.deadline,
            stop_policy='Finish active cohort, then stop before starting another.',new_cohorts=completed)
        atomic_json(self.instance/'status.json',result);return result


def read_status(instance):
    instance=Path(instance);path=instance/'checkpoint.sqlite3'
    if not path.exists():return dict(status='UNINITIALIZED',completed_inputs=0,completed_cohorts=0,coverage_credit=False)
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
        rows=list(db.execute('SELECT status,count(*),coalesce(sum(input_count),0) FROM cohorts GROUP BY status'))
        states={s:n for s,n,total in rows};total=sum(n for s,n,t in rows if s!='WAITING')
        pending=bool(states.get('CANDIDATE')) or (instance/'HALT.json').exists() or bool(list((instance/'outbox').glob('candidate-*.json')))
        return dict(status='CANDIDATE_PENDING' if pending else ('HOLD' if states.get('HOLD') else 'READY'),
            cohort_states=states,assigned_cohorts=total,completed_cohorts=states.get('COMPLETE',0),
            completed_inputs=sum(t for s,n,t in rows if s=='COMPLETE'),
            next_cohort_index=db.execute("SELECT min(cohort_index) FROM cohorts WHERE status NOT IN ('COMPLETE','WAITING')").fetchone()[0],
            exported_cohorts=db.execute('SELECT count(*) FROM exports').fetchone()[0],coverage_credit=False)
    finally:db.close()


def read_exports(instance,after=0,limit=32):
    db=sqlite3.connect((Path(instance)/'checkpoint.sqlite3').resolve().as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
    try:return [dict(r) for r in db.execute('SELECT * FROM exports WHERE seq>? ORDER BY seq LIMIT ?',(after,limit))]
    finally:db.close()


def parse_deadline(value):
    date=datetime.fromisoformat(value.replace('Z','+00:00'))
    if date.tzinfo is None:raise ValueError('Deadline requires an explicit timezone')
    return date.timestamp()


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True)
    status=sub.add_parser('status');status.add_argument('--instance',type=Path,required=True)
    exports=sub.add_parser('exports');exports.add_argument('--instance',type=Path,required=True);exports.add_argument('--after',type=int,default=0);exports.add_argument('--limit',type=int,default=32)
    run=sub.add_parser('run');run.add_argument('--plan',type=Path,required=True);run.add_argument('--instance',type=Path,required=True)
    run.add_argument('--worker-id',required=True);run.add_argument('--shard-index',type=int,required=True);run.add_argument('--shard-count',type=int,required=True)
    run.add_argument('--backend',choices=('gpu','native_cpu','python'),default='gpu');run.add_argument('--binary',type=Path)
    run.add_argument('--cpu-workers',type=int,default=8);run.add_argument('--cores');run.add_argument('--device',type=int,default=0)
    run.add_argument('--deadline-utc',type=parse_deadline);run.add_argument('--assignment-path',type=Path);run.add_argument('--max-work-bytes',type=int,default=1<<30)
    run.add_argument('--retain-native-context',action='store_true');run.add_argument('--max-cohorts',type=int)
    args=parser.parse_args()
    if args.action=='status':print(json.dumps(read_status(args.instance)));return
    if args.action=='exports':print(json.dumps(read_exports(args.instance,args.after,args.limit)));return
    worker=None
    try:
        worker=Worker(args.plan,args.instance,worker_id=args.worker_id,shard_index=args.shard_index,shard_count=args.shard_count,
            backend=args.backend,binary=args.binary,cpu_workers=args.cpu_workers,cores=[int(v) for v in args.cores.split(',')] if args.cores else None,
            device=args.device,deadline=args.deadline_utc,max_work_bytes=args.max_work_bytes,retain_native_context=args.retain_native_context,assignment_path=args.assignment_path)
        print(json.dumps(worker.run(args.max_cohorts)),flush=True)
    except CandidateHold as exc:
        print(json.dumps(dict(status='CANDIDATE_PENDING',error=str(exc),coverage_credit=False)),flush=True);raise SystemExit(3)
    except BaseException as exc:
        print(json.dumps(dict(status='HOLD',error=type(exc).__name__+': '+str(exc),coverage_credit=False)),flush=True);raise
    finally:
        if worker is not None:worker.close()


if __name__=='__main__':main()
