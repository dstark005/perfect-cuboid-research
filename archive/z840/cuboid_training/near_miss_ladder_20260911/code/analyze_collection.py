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
PLAN_SHA='05a5d52b8a9f6d5efa9d4f9a738778061f836ece0804f19a8638570fd757d9b3'
REFERENCE_SHA='7ec99003541353e0641bf4656b860ac72bb7e85da7e2086ee23b62df9dbe6fa9'
REFERENCE_MANIFEST_SHA='324b00694234297ef043b665247ee90151565fbbadd43ff2c628b8e736720b15'
PREVIOUS_SHA='44e2cc73484c5283c0aae72502ca9e3e2e5c71d8dd06e3cb6d608b9992d9b571'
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
    worker=payload['identity']['worker_id'];release=payload['identity']['backend_release']
    heights={v.get('height_exponent') for v in payload['windows']}
    if len(heights)!=1:raise ValueError('One cohort must belong to one height')
    height=next(iter(heights));costkey=worker+':'+release['backend']+':'+str(height)
    cost=state['costs'].setdefault(costkey,dict(worker_id=worker,backend=release['backend'],height_exponent=height,inputs=0,cohorts=0,
        batch_timing_count=0,batch_wall_seconds_sum=0.,preparation_wall_seconds_sum=0.,preparation_cpu_seconds_sum=0.,native_wall_seconds_sum=0.,annotation_wall_seconds_sum=0.,
        reported_input_cpu_seconds_sum=0.,reported_input_wall_seconds_sum=0.,
        timing_scope='Reported per-input timings depend on backend; sums are not whole-cohort elapsed time or a cross-device speed ratio.'))
    cost['cohorts']+=1
    diagnostics=payload.get('diagnostics',{})
    if 'wall_seconds' in diagnostics:
        for key in ('wall_seconds','preparation_wall_seconds','preparation_cpu_seconds','native_wall_seconds','annotation_wall_seconds'):
            value=diagnostics.get(key,0.)
            if not w.finite_nonnegative(value):raise ValueError('Invalid cohort diagnostic timing')
            target='batch_wall_seconds_sum' if key=='wall_seconds' else key+'_sum'
            cost[target]+=value
        cost['batch_timing_count']+=1
    cost['batch_timing_scope']='Sum of completed labelling batches: includes factoring/preparation, native calls and annotation; excludes cohort serialization, transfer, queue/idle time and failed/unresolved work. Overlapping workers make this resource time, not fleet elapsed time.'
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
        exact=band['by_exponent_pattern'].setdefault(pattern,dict(n=0,sum_bits=0.,partners=count['partners_expected'],pairs=count['pairs_total'],tail_counts={str(k):0 for k in THRESHOLDS}))
        if (exact['partners'],exact['pairs'])!=(count['partners_expected'],count['pairs_total']):raise ValueError('Exponent pattern/pair count mismatch')
        exact['n']+=1;exact['sum_bits']+=value
        for k in THRESHOLDS:
            if int(r['absolute_residual'])*(1<<k)<=int(r['target_square']):
                band['tail_counts'][str(k)]+=1;cell['tail_counts'][str(k)]+=1;exact['tail_counts'][str(k)]+=1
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


def merge_bands(bands, ident):
    """Pool exact counters and sufficient statistics without treating samples as independent."""
    result=empty_band(ident)
    scalar=('inputs','defined','undefined','sum_bits','sum_bits_squared','partners_sum','pairs_sum',
        'physical_primitive_relative','comparison_primitive_relative')
    for band in bands:
        for key in scalar:result[key]+=band[key]
        for key,count in band['tail_counts'].items():result['tail_counts'][key]+=count
        for key,count in band['histogram'].items():result['histogram'][key]=result['histogram'].get(key,0)+count
        for dimension in ('by_distinct_primes','by_exponent_pattern'):
            for key,cell in band[dimension].items():
                target=result[dimension].setdefault(key,dict(n=0,sum_bits=0.,tail_counts={str(k):0 for k in THRESHOLDS}))
                target['n']+=cell['n'];target['sum_bits']+=cell['sum_bits']
                if dimension=='by_exponent_pattern':
                    if 'pairs' in target and (target['pairs'],target['partners'])!=(cell['pairs'],cell['partners']):raise ValueError('Pooled exponent pattern accounting mismatch')
                    target['pairs']=cell['pairs'];target['partners']=cell['partners']
                if target['tail_counts'] is not None and cell.get('tail_counts') is not None:
                    for threshold in THRESHOLDS:target['tail_counts'][str(threshold)]+=cell['tail_counts'][str(threshold)]
                else:target['tail_counts']=None
        if band['max_bits'] is not None and (result['max_bits'] is None or band['max_bits']>result['max_bits']):
            result['max_bits']=band['max_bits'];result['max_x']=band['max_x']
        for key,order in (('best_relative',relkey),('best_absolute',abskey),('best_msb',msbkey)):
            value=band[key]
            if value is not None and (result[key] is None or order(value)<order(result[key])):result[key]=value
    return result


def aggregate_levels(bands,plan,costs):
    protocol=plan['protocol'];levels=[]
    for height in protocol.get('heights',[]):
        selected=[b for b in bands if b.get('height_exponent')==height]
        if len(selected)!=4 or len({b['inputs'] for b in selected})!=1:
            raise ValueError('A height must have four equally completed relative bands')
        raw=merge_bands(selected,f'height_{height}');level=render_band(raw)
        width=protocol['width_odds'];planned=protocol['cohorts_per_height']*4*width
        if raw['inputs']%(4*width) or raw['inputs']>planned:raise ValueError('Height/cohort completion census mismatch')
        level.update(height_exponent=height,planned_inputs=planned,analyzed_inputs=raw['inputs'],
            planned_cohorts=protocol['cohorts_per_height'],complete_cohorts=raw['inputs']//(4*width),
            pending_or_unresolved_inputs=planned-raw['inputs'],progress_percent=100*raw['inputs']/planned,
            relative_band_ids=[b['id'] for b in selected])
        rows=[v for v in costs.values() if v.get('height_exponent')==height]
        seconds=sum(v.get('batch_wall_seconds_sum',0.) for v in rows)
        timed=sum(v.get('batch_timing_count',0) for v in rows)
        level['computation_cost']=dict(worker_backend_rows=rows,completed_label_batch_seconds=seconds,
            cohorts_with_batch_timing=timed,complete_cohorts=level['complete_cohorts'],
            tail_hits_per_label_batch_hour={k:count/seconds*3600 if seconds>0 and timed==level['complete_cohorts'] else None for k,count in raw['tail_counts'].items()},
            scope='Completed batch resource time summed across workers, including preparation/native/annotation. Excludes failed work, queue/idle time, storage and transfer. It is not fleet elapsed time or an old/new speedup.')
        levels.append(level)
    return levels


def pair_cells(band):
    cells={}
    for value in band['by_exponent_pattern'].values():
        key=str(value['pairs']);cell=cells.setdefault(key,dict(n=0,sum_bits=0.,tail_counts={str(k):0 for k in THRESHOLDS}))
        cell['n']+=value['n'];cell['sum_bits']+=value['sum_bits']
        if cell['tail_counts'] is not None and value.get('tail_counts') is not None:
            for threshold in THRESHOLDS:cell['tail_counts'][str(threshold)]+=value['tail_counts'][str(threshold)]
        else:cell['tail_counts']=None
    return cells


def standardized(new,old,dimension):
    a=pair_cells(new) if dimension=='pair_count' else new[dimension]
    b=pair_cells(old) if dimension=='pair_count' else old[dimension]
    shared=sorted(k for k in set(a)&set(b) if a[k]['n']>0 and b[k]['n']>0)
    if not shared:return dict(status='NO_COMMON_SUPPORT',dimension=dimension)
    na=sum(a[k]['n'] for k in shared);nb=sum(b[k]['n'] for k in shared)
    weights={k:(a[k]['n']+b[k]['n'])/(na+nb) for k in shared}
    nm=sum(weights[k]*a[k]['sum_bits']/a[k]['n'] for k in shared)
    om=sum(weights[k]*b[k]['sum_bits']/b[k]['n'] for k in shared)
    tails={}
    for threshold in THRESHOLDS:
        key=str(threshold)
        available=all(a[k].get('tail_counts') is not None and b[k].get('tail_counts') is not None and key in a[k]['tail_counts'] and key in b[k]['tail_counts'] for k in shared)
        if not available:tails[key]=dict(status='UNAVAILABLE_IN_REFERENCE');continue
        nr=sum(weights[k]*a[k]['tail_counts'][key]/a[k]['n'] for k in shared)
        oldr=sum(weights[k]*b[k]['tail_counts'][key]/b[k]['n'] for k in shared)
        tails[key]=dict(status='COMPLETE',new_rate=nr,anchor_rate=oldr,ratio=nr/oldr if oldr else None)
    return dict(status='COMPLETE',dimension=dimension,shared_cells=len(shared),shared_new_defined=na,shared_anchor_defined=nb,
        excluded_new_defined=new['defined']-na,excluded_anchor_defined=old['defined']-nb,weights=weights,
        new_standardized_mean_bits=nm,anchor_standardized_mean_bits=om,difference_bits=nm-om,tail_rates=tails,
        interpretation='Same pooled cell weights among defined cases on shared support; descriptive standardization, not a causal height effect. Prime count does not match exponents; exponent patterns/pair counts do not match prime sizes, families or runtime.')


def raw_comparison(new,old):
    ratios={}
    for threshold in THRESHOLDS:
        key=str(threshold);nr=new['tail_counts'][key]/new['inputs'] if new['inputs'] else None
        oldr=old['tail_counts'][key]/old['inputs'] if old['inputs'] else None
        ratios[key]=dict(new_count=new['tail_counts'][key],anchor_count=old['tail_counts'][key],new_rate=nr,anchor_rate=oldr,
            ratio=nr/oldr if nr is not None and oldr else None)
    return dict(new_id=new['id'],anchor_id=old['id'],new_inputs=new['inputs'],anchor_inputs=old['inputs'],tail_comparison=ratios,
        mean_bits_difference=new['mean_bits']-old['mean_bits'] if new['mean_bits'] is not None and old['mean_bits'] is not None else None,
        matched={dimension:standardized(new,old,dimension) for dimension in ('by_distinct_primes','by_exponent_pattern','pair_count')})


def compare_anchor(bands,levels,path,expected_sha):
    path=Path(path);raw=path.read_bytes();actual=hashlib.sha256(raw).hexdigest()
    if actual!=expected_sha:raise ValueError('Frozen sextillion reference changed')
    reference=json.loads(raw)
    if reference.get('status')!='COMPLETE' or reference.get('collection_status')!='OPERATOR_CHECKPOINT':raise ValueError('Reference is not a final operator checkpoint')
    if reference.get('analyzed_inputs')!=sum(b['inputs'] for b in reference['bands']):raise ValueError('Reference census mismatch')
    if expected_sha==REFERENCE_SHA and (reference.get('collection_manifest_sha256')!=REFERENCE_MANIFEST_SHA or reference['analyzed_inputs']!=5051392):
        raise ValueError('Reference scientific identity mismatch')
    old=sorted(reference['bands'],key=lambda b:b['id']);anchor=render_band(merge_bands(old,'sextillion_anchor'))
    relative=[]
    for band in bands:
        number=band.get('relative_band')
        if type(number) is int and 1<=number<=len(old):relative.append(raw_comparison(band,old[number-1]))
    return dict(status='COMPLETE',reference_path=str(path),reference_sha256=actual,
        reference_collection_manifest_sha256=reference['collection_manifest_sha256'],reference_inputs=reference['analyzed_inputs'],
        anchor_aggregate=anchor,anchor_bands=old,by_height=[raw_comparison(level,anchor) for level in levels],
        by_relative_band=relative,
        scope='Same four relative bands at each height, with equal planned allocation. Rates include undefined completed inputs; matched comparisons use defined shared cells. Completed-only live results remain conditional on computational completion.',
        limitations=['No independent-input confidence intervals: windows and repeated families are dependent.',
            'The anchor has exact tail counts by prime count, but no saved threshold counts within exact exponent/pair cells; unavailable matched tail rates are explicit.',
            'Per-input timing sums in the old anchor do not establish matched whole-batch speed ratios.'])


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
    value=dict(status='CANDIDATE_PENDING',origin='height_ladder_analysis',source_artifact=str(path),payload=getattr(error,'payload',None),coverage_credit=False)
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


def analyze(manifest_path,output_dir,plan_path=None,prior_path=None,expected_plan_sha=PLAN_SHA,base=BASE,reference_path=None,expected_reference_sha=REFERENCE_SHA):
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
        bands=[]
        for definition in plan.get('strata',[]):
            band=render_band(state['bands'].get(definition['id'],empty_band(definition['id'])))
            for key in ('height_exponent','relative_band','relative_lower','relative_upper'):band[key]=definition.get(key)
            bands.append(band)
        if not bands:bands=[render_band(v) for k,v in sorted(state['bands'].items())]
        levels=aggregate_levels(bands,plan,state['costs'])
        comparison=compare_anchor(bands,levels,reference_path or Path(base)/'audit/sextillion_reference.json',expected_reference_sha)
        wall_end=source.get('stopped_at_epoch',source.get('updated_epoch'))
        wall_start=source.get('collection_start_epoch')
        elapsed_wall=wall_end-wall_start if isinstance(wall_start,(int,float)) and isinstance(wall_end,(int,float)) and wall_end>=wall_start else None
        summary=dict(status='COMPLETE',collection_status=source['status'],at=now(),collection_manifest_sha256=manifest_sha,
            source_collection_manifest_sha256=manifest_sha,source_plan_sha256=plan_sha,complete_inputs=source['complete_inputs'],
            analyzed_inputs=analyzed_inputs,analyzed_cohorts=len(bundles),newly_analyzed_cohorts=new,bands=bands,levels=levels,planned_inputs=plan['planned_inputs'],
            pending_or_unresolved_inputs=plan['planned_inputs']-analyzed_inputs,
            collection_elapsed_wall_seconds=elapsed_wall,
            top_relative=state['top_relative'],top_absolute=state['top_absolute'],top_msb=state['top_msb'],
            costs_by_worker_backend=list(state['costs'].values()),comparison=comparison,
            historical_comparison=compare_prior(levels or bands,prior_path),
            censoring=dict(collection_status=source['status'],deadline_epoch=source.get('deadline_epoch'),
                unresolved=source.get('unresolved_workers',source.get('unresolved',source.get('unresolved_cohorts'))),
                scheduler=source.get('scheduler',source.get('assignment_states')),
                pending_or_unresolved_inputs=plan['planned_inputs']-analyzed_inputs,
                per_worker=source.get('per_worker',source.get('workers')),
                interpretation='Only complete listed cohorts enter these rates. Partial/uncompleted inputs remain unknown; no hardinput replacement or empty-gap inference.'),
            quantile_precision='Histogram-based quantile intervals use0.1-bit bins of floating logarithms. New ladder and frozen sextillion-anchor tail counts use exact integer inequalities; older size-summary counts used stored float64 log labels. New top residual ordering uses exactfractions.',
            elapsed_analysis_seconds=time.monotonic()-start,analyzer_sha256=w.sha_file(__file__),worker_sha256=w.sha_file(w.__file__),coverage_credit=False,
            scope='All physical partner pairs with the nearest eligible target on each side; summary minima, not an all-triples record census. Selected height-ladder windows only; no NN training, perfect-cuboid probability or exhaustive interval credit.')
        w.atomic_json(out/'summary.json',summary);return summary
    except BaseException:
        db.rollback();raise
    finally:db.close();lock.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--reference-summary',type=Path,default=BASE/'audit/sextillion_reference.json')
    parser.add_argument('--prior-summary',type=Path,default=BASE/'audit/previous_size_closeness.json');args=parser.parse_args()
    if not args.prior_summary.is_file() or w.sha_file(args.prior_summary)!=PREVIOUS_SHA:raise ValueError('Required earlier comparison summary is missing or changed')
    r=analyze(args.manifest,args.output_dir,prior_path=args.prior_summary,reference_path=args.reference_summary)
    print(json.dumps(dict(status=r['status'],collection_status=r['collection_status'],analyzed_inputs=r['analyzed_inputs'],
        newly_analyzed_cohorts=r['newly_analyzed_cohorts'],collection_manifest_sha256=r['collection_manifest_sha256'],reference_sha256=r['comparison']['reference_sha256'])))

if __name__=='__main__':main()
