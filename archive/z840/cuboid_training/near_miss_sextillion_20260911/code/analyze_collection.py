#!/usr/bin/env python3
"""Incremental exact-bundle near-miss summaries; no fitting/search mutation."""
import argparse
from collections import Counter
from datetime import datetime,timezone
from fractions import Fraction
import fcntl
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import time
import packed_worker as w

BASE=Path(__file__).resolve().parents[1]
PLAN_SHA='cfd478968bf415cc136e4148d165050713280f30caf2ed096a03ce5d1ecf0bc8'
HISTOGRAM_STEP=.1
THRESHOLDS=(20,30,40,50,60)


def now():return datetime.now(timezone.utc).isoformat()
def read(path):return json.loads(Path(path).read_bytes())
def bits(n):return w.log2int(int(n))

def empty_band(ident):
    return dict(id=ident,inputs=0,defined=0,undefined=0,sum_bits=0.,sum_bits_squared=0.,histogram={},
        tail_counts={str(k):0 for k in THRESHOLDS},by_distinct_primes={},by_exponent_pattern={},
        partners_sum=0,pairs_sum=0,physical_primitive_relative=0,comparison_primitive_relative=0,
        max_bits=None,max_x=None,best_absolute=None,best_relative=None,best_msb=None)


def record_summary(record):
    x,y,z,c=(int(record[k]) for k in ('x','y','z','c'));n=y*y+z*z;t=c*c;delta=n-t
    if not delta:raise ValueError('Exactzero cannot be summarized as a finite near miss')
    if any(v%4 for v in (y,z,c)):raise ValueError('Unexpected partner parity')
    a,b=n//16,t//16;width=max(a.bit_length(),b.bit_length());matched=width-(a^b).bit_length()
    msb=record['msb']
    if msb['matched']!=matched or msb['width']!=width:raise ValueError('Stored leading-bit metric disagrees with exact integers')
    rel=Fraction(abs(delta),t);g=math.gcd(math.gcd(x,y),math.gcd(z,c));pg=math.gcd(x,math.gcd(y,z))
    labels=record['labels'];aa,bb=sorted((int(labels['a']),int(labels['b'])));cc=int(labels['c']);lg=math.gcd(math.gcd(aa,bb),cc)
    return dict(x=str(x),y=str(y),z=str(z),target_partner=str(c),absolute_residual=str(abs(delta)),signed_residual=str(delta),
        target_square=str(t),norm=str(n),relative_fraction=dict(numerator=str(rel.numerator),denominator=str(rel.denominator)),
        closeness_bits=bits(t)-bits(abs(delta)),matched_leading_bits=matched,leading_bit_width=width,leading_bit_percent=100*matched/width,
        physical_scale_gcd=str(pg),comparison_scale_gcd=str(g),primitive_coordinates=list(map(str,(x//g,y//g,z//g,c//g))),
        primitive_absolute_residual=str(abs(delta)//(g*g)),divisor_family=':'.join(str(v//lg) for v in (aa,bb,cc)),
        family_annotation=record.get('family'))


def relkey(record):
    r=record['relative_fraction'];return Fraction(int(r['numerator']),int(r['denominator'])),int(record['x'])
def abskey(record):return int(record['absolute_residual']),relkey(record)
def msbkey(record):return -Fraction(record['matched_leading_bits'],record['leading_bit_width']),relkey(record)


def add_payload(state,payload):
    worker=payload['identity']['worker_id'];release=payload['identity']['backend_release'];costkey=worker+':'+release['backend']
    cost=state['costs'].setdefault(costkey,dict(worker_id=worker,backend=release['backend'],inputs=0,cohorts=0,
        reported_input_cpu_seconds_sum=0.,reported_input_wall_seconds_sum=0.,
        timing_scope='Reported per-input timings depend on backend; sums are not whole-cohort elapsed time or a cross-device speed ratio.'))
    cost['cohorts']+=1
    for entry in payload['entries']:
        result=entry['result'];band=state['bands'].setdefault(entry['stratum_id'],empty_band(entry['stratum_id']))
        band['inputs']+=1;cost['inputs']+=1;cost['reported_input_cpu_seconds_sum']+=result['cpu_seconds'];cost['reported_input_wall_seconds_sum']+=result['wall_seconds']
        count=result['counts'];band['partners_sum']+=count['partners_expected'];band['pairs_sum']+=count['pairs_total']
        if entry['no_eligible_comparison']:
            band['undefined']+=1;continue
        band['defined']+=1;r=record_summary(result['best_by_metric']['relative_fracT']);value=r['closeness_bits']
        if not math.isclose(value,entry['target_closeness_bits'],abs_tol=1e-10,rel_tol=0):raise ValueError('Derived target scalar mismatch')
        band['sum_bits']+=value;band['sum_bits_squared']+=value*value
        bin_id=str(math.floor(value/HISTOGRAM_STEP));band['histogram'][bin_id]=band['histogram'].get(bin_id,0)+1
        band['physical_primitive_relative']+=int(r['physical_scale_gcd']=='1');band['comparison_primitive_relative']+=int(r['comparison_scale_gcd']=='1')
        if band['max_bits'] is None or value>band['max_bits']:band['max_bits']=value;band['max_x']=entry['x']
        prime_count=str(len(result['factors']));cell=band['by_distinct_primes'].setdefault(prime_count,dict(n=0,sum_bits=0.,tail_counts={str(k):0 for k in THRESHOLDS}))
        cell['n']+=1;cell['sum_bits']+=value
        pattern=','.join(map(str,sorted(int(e) for p,e in result['factors'])))
        exact=band['by_exponent_pattern'].setdefault(pattern,dict(n=0,sum_bits=0.,partners=count['partners_expected'],pairs=count['pairs_total']))
        if (exact['partners'],exact['pairs'])!=(count['partners_expected'],count['pairs_total']):raise ValueError('Exponent pattern/pair count mismatch')
        exact['n']+=1;exact['sum_bits']+=value
        for k in THRESHOLDS:
            if int(r['absolute_residual'])*(1<<k)<=int(r['target_square']):
                band['tail_counts'][str(k)]+=1;cell['tail_counts'][str(k)]+=1
        for key,record,order in [('best_relative',r,relkey),('best_absolute',record_summary(result['best_by_metric']['absolute_residual']),abskey),
                                 ('best_msb',record_summary(result['best_by_metric']['msb_fraction']),msbkey)]:
            if band[key] is None or order(record)<order(band[key]):band[key]=record
            topkey=key.replace('best_','top_');state[topkey].append(record);state[topkey].sort(key=order);del state[topkey][25:]


def render_band(b):
    r=dict(b);n=b['defined'];total=b['inputs'];r['mean_bits']=b['sum_bits']/n if n else None
    r['sd_bits']=math.sqrt(max(0.,b['sum_bits_squared']/n-r['mean_bits']**2)) if n else None
    r['tail_rates_defined']={k:v/n if n else None for k,v in b['tail_counts'].items()}
    r['tail_rates_all_inputs']={k:v/total if total else None for k,v in b['tail_counts'].items()}
    r['mean_partners_all_inputs']=b['partners_sum']/total if total else None;r['mean_pairs_all_inputs']=b['pairs_sum']/total if total else None
    r['quantile_intervals_bits']={}
    for label,q in [('p10',.1),('median',.5),('p90',.9),('p99',.99),('p999',.999)]:
        if not n:r['quantile_intervals_bits'][label]=None;continue
        target=max(1,math.ceil(q*n));seen=0
        for key,count in sorted(b['histogram'].items(),key=lambda item:int(item[0])):
            seen+=count
            if seen>=target:
                lower=int(key)*HISTOGRAM_STEP;r['quantile_intervals_bits'][label]=[lower,lower+HISTOGRAM_STEP];break
    r['by_distinct_primes']={k:dict(v,mean=v['sum_bits']/v['n']) for k,v in b['by_distinct_primes'].items()}
    r['by_exponent_pattern']={k:dict(v,mean=v['sum_bits']/v['n']) for k,v in b['by_exponent_pattern'].items()}
    return r


def compare_prior(bands,path):
    if path is None or not Path(path).exists():return dict(status='UNAVAILABLE',reason='Previous size-closeness summary not supplied')
    prior=read(path);old=[b for b in prior['bands'] if b.get('source')==2]
    result=dict(status='COMPLETE',reference_path=str(path),reference_sha256=w.sha_file(path),earlier_fresh_bands=old,earlier_historical_bands=[b for b in prior['bands'] if b.get('source')!=2],
        reference_numeric_manifest_sha256=prior.get('manifest_sha256'),
        scope='Earlier fresh75T–100Q bands only, excluding historical source0/1rows. Unweighted descriptive comparisons conditional on each completed sampling design.',
        unavailable_from_reference=['absolute residual comparisons','leading-bit comparisons','cross-experiment exact-exponent/pair matched means'],
        unavailable_reason='The prior size-closeness JSON reports relative-score and prime-count aggregates; it does not contain these other exact comparison distributions.',
        prime_count_matched=[])
    for new in bands:
        for oldband in old:
            a=new['by_distinct_primes'];b=oldband.get('by_distinct_primes',{});shared=sorted(set(a)&set(b),key=int)
            if not shared:continue
            denom=sum(a[k]['n']+b[k]['n'] for k in shared);weights={k:(a[k]['n']+b[k]['n'])/denom for k in shared}
            nm=sum(weights[k]*a[k]['mean'] for k in shared);om=sum(weights[k]*b[k]['mean'] for k in shared)
            result['prime_count_matched'].append(dict(new_band=new['id'],old_band=oldband['id'],shared_prime_counts=list(map(int,shared)),
                weights=weights,new_standardized_mean_bits=nm,old_standardized_mean_bits=om,difference_bits=nm-om,
                adjustment='Same pooled distinct-prime-count weights on shared cells. This does not match full factor exponents/pair counts or imply causation.'))
    return result


def preserve_candidate(base,error,path):
    value=dict(status='CANDIDATE_PENDING',origin='sextillion_analysis',source_artifact=str(path),payload=getattr(error,'payload',None),coverage_credit=False)
    ident=w.digest(value);failures=[]
    for out in (base/'work/analyzer/candidate_inbox'/(ident+'.json'),base/'CANDIDATE_HALT.json'):
        try:w.atomic_json(out,value)
        except BaseException as exc:failures.append(str(exc))
    if failures:print('URGENT_FLEET_CANDIDATE '+json.dumps(dict(payload=value,storage_errors=failures)),file=sys.stderr,flush=True)
    raise error


def initialize(db,plan_path,plan,plan_sha):
    db.executescript('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL); CREATE TABLE IF NOT EXISTS plan_lines(idx INTEGER PRIMARY KEY,offset INTEGER,nbytes INTEGER,sha TEXT); CREATE TABLE IF NOT EXISTS cohorts(idx INTEGER PRIMARY KEY,worker TEXT,sha TEXT,inputs INTEGER,fingerprint TEXT);')
    prior=db.execute("SELECT value FROM meta WHERE key='plan_sha'").fetchone()
    aggregation_sha=w.digest(dict(analyzer=w.sha_file(__file__),worker=w.sha_file(w.__file__)))
    if prior:
        if prior[0]!=plan_sha:raise ValueError('Analysis cache belongs to another plan')
        version=db.execute("SELECT value FROM meta WHERE key='aggregation_sha'").fetchone()
        if not version or version[0]!=aggregation_sha:raise ValueError('Analysis aggregation code changed; use a new cache/output directory')
        return
    table=plan_path.parent.parent/plan['cohorts_path'];h=hashlib.sha256();count=0
    with db,table.open('rb') as file:
        while True:
            offset=file.tell();raw=file.readline(w.MAX_LINE_BYTES+1)
            if not raw:break
            if len(raw)>w.MAX_LINE_BYTES:raise ValueError('Oversized plan line')
            c=json.loads(raw)
            if c['cohort_index']!=count:raise ValueError('Plan cohort order changed')
            h.update(raw);db.execute('INSERT INTO plan_lines VALUES (?,?,?,?)',(count,offset,len(raw),hashlib.sha256(raw).hexdigest()));count+=1
        if count!=plan['planned_cohorts'] or h.hexdigest()!=plan['cohorts_sha256']:raise ValueError('Frozen cohort table changed')
        db.execute('INSERT INTO meta VALUES (?,?)',('plan_sha',plan_sha))
        db.execute('INSERT INTO meta VALUES (?,?)',('aggregation_sha',aggregation_sha))
        db.execute('INSERT INTO meta VALUES (?,?)',('state',json.dumps(dict(bands={},costs={},top_relative=[],top_absolute=[],top_msb=[]))))


def analyze(manifest_path,output_dir,plan_path=None,prior_path=None,expected_plan_sha=PLAN_SHA,base=BASE):
    start=time.monotonic();manifest_path=Path(manifest_path).resolve();out=Path(output_dir).resolve();out.mkdir(parents=True,exist_ok=True)
    plan_path=Path(plan_path or BASE/'data/plan.json').resolve();manifest_bytes=manifest_path.read_bytes();source=json.loads(manifest_bytes)
    manifest_sha=hashlib.sha256(manifest_bytes).hexdigest();plan_sha=w.sha_file(plan_path);plan=w.normalize_manifest(read(plan_path))
    if plan_sha!=expected_plan_sha or source.get('source_plan_sha256')!=plan_sha or source.get('coverage_credit') is not False:
        raise ValueError('Collection/plan scientific identity mismatch')
    bundles=source['bundles'];ids=[b['cohort_index'] for b in bundles]
    if len(set(ids))!=len(ids) or sum(b['inputs'] for b in bundles)!=source['complete_inputs']:raise ValueError('Collection census/duplicate mismatch')
    lock=(out/'analysis.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
    db=sqlite3.connect(out/'analysis.sqlite3');db.execute('PRAGMA journal_mode=WAL');db.execute('PRAGMA synchronous=FULL')
    new=0
    try:
        initialize(db,plan_path,plan,plan_sha);state=json.loads(db.execute("SELECT value FROM meta WHERE key='state'").fetchone()[0])
        cached={i:(worker,digest,count,stamp) for i,worker,digest,count,stamp in db.execute('SELECT idx,worker,sha,inputs,fingerprint FROM cohorts')}
        if not set(cached)<=set(ids):raise ValueError('Collection snapshot dropped previously accepted cohorts')
        table=plan_path.parent.parent/plan['cohorts_path']
        for entry in bundles:
            idx=entry['cohort_index'];expected=(entry['worker_id'],entry['sha256'],entry['inputs'])
            path=(manifest_path.parent/entry['path']).resolve()
            if not path.is_relative_to(manifest_path.parent):raise ValueError('Bundle path escapes collection directory')
            stat=path.stat();stamp=','.join(str(v) for v in (stat.st_dev,stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns))
            if idx in cached:
                if cached[idx][:3]!=expected:raise ValueError('Previously accepted cohort identity/hash changed')
                if cached[idx][3]!=stamp:
                    if w.sha_file(path)!=entry['sha256']:raise ValueError('Previously accepted raw bundle changed')
                    db.execute('UPDATE cohorts SET fingerprint=? WHERE idx=?',(stamp,idx))
                continue
            line=db.execute('SELECT offset,nbytes,sha FROM plan_lines WHERE idx=?',(idx,)).fetchone()
            if line is None:raise ValueError('Unplanned complete cohort')
            with table.open('rb') as file:file.seek(line[0]);raw=file.read(line[1])
            if hashlib.sha256(raw).hexdigest()!=line[2]:raise ValueError('Selected frozen plan line changed')
            cohort=json.loads(raw);path=(manifest_path.parent/entry['path']).resolve()
            try:payload=w.verify_bundle(path,plan,cohort,plan_sha256=plan_sha,expected_sha256=entry['sha256'])
            except w.CandidateHold as exc:preserve_candidate(Path(base),exc,path)
            if payload['identity']['worker_id']!=entry['worker_id'] or payload['input_count']!=entry['inputs']:raise ValueError('Producing worker/count mismatch')
            add_payload(state,payload)
            db.execute('INSERT INTO cohorts VALUES (?,?,?,?,?)',(idx,*expected,stamp));new+=1
            if new%16==0:
                db.execute("UPDATE meta SET value=? WHERE key='state'",(json.dumps(state,separators=(',',':')),));db.commit()
        db.execute("UPDATE meta SET value=? WHERE key='state'",(json.dumps(state,separators=(',',':')),));db.commit()
        analyzed_inputs=db.execute('SELECT coalesce(sum(inputs),0) FROM cohorts').fetchone()[0]
        if analyzed_inputs!=source['complete_inputs']:raise ValueError('Final analyzed input census mismatch')
        bands=[render_band(v) for k,v in sorted(state['bands'].items())]
        summary=dict(status='COMPLETE',collection_status=source['status'],at=now(),collection_manifest_sha256=manifest_sha,
            source_collection_manifest_sha256=manifest_sha,source_plan_sha256=plan_sha,complete_inputs=source['complete_inputs'],
            analyzed_inputs=analyzed_inputs,analyzed_cohorts=len(bundles),newly_analyzed_cohorts=new,bands=bands,
            top_relative=state['top_relative'],top_absolute=state['top_absolute'],top_msb=state['top_msb'],
            costs_by_worker_backend=list(state['costs'].values()),comparison=compare_prior(bands,prior_path),
            censoring=dict(collection_status=source['status'],deadline_epoch=source.get('deadline_epoch'),
                unresolved=source.get('unresolved_workers',source.get('unresolved',source.get('unresolved_cohorts'))),
                per_worker=source.get('per_worker',source.get('workers')),
                interpretation='Only complete listed cohorts enter these rates. Partial/uncompleted inputs remain unknown; no hardinput replacement or empty-gap inference.'),
            quantile_precision='Histogram-based quantile intervals use0.1-bit bins of floating logarithms. New sextillion tailcounts use exactinteger inequalities; prior summary counts used storedfloat64loglabels. New top residual ordering uses exactfractions.',
            elapsed_analysis_seconds=time.monotonic()-start,analyzer_sha256=w.sha_file(__file__),worker_sha256=w.sha_file(w.__file__),coverage_credit=False,
            scope='All physical partner pairs with the nearest eligible target on each side; summary minima, not an all-triples record census. Selected sextillion windows only; noNNtraining, perfect-cuboid probability or exhaustive interval credit.')
        w.atomic_json(out/'summary.json',summary);return summary
    except BaseException:
        db.rollback();raise
    finally:db.close();lock.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--prior-summary',type=Path,default=BASE/'audit/previous_size_closeness.json');args=parser.parse_args()
    if not args.prior_summary.is_file():raise ValueError('Required earlier comparison summary is missing')
    r=analyze(args.manifest,args.output_dir,prior_path=args.prior_summary)
    print(json.dumps(dict(status=r['status'],collection_status=r['collection_status'],analyzed_inputs=r['analyzed_inputs'],newly_analyzed_cohorts=r['newly_analyzed_cohorts'],collection_manifest_sha256=r['collection_manifest_sha256'])))

if __name__=='__main__':main()
