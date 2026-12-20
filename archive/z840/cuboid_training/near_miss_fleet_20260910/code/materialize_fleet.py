#!/usr/bin/env python3
"""Validate immutable cohort archives and stream every complete case to memmaps."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import time

import numpy as np

BASE=Path(__file__).resolve().parents[1]
ORIGINAL_ROOT=Path('/home/researcher/perfect_cuboid_1000')
PLAN_SHA='d3ddc284a28bb525434021d228fe9dc33df54a22d240ee204d5d5f7163756cf4'
ACQUISITION_SHA='1b31c3fff530ff91ff4809e596f745ddc07dad0f5b089df9fe00b196dc3b712e'
TRAINING_SHA='0afe34c881732a35885a23af91ad675d4be5ad509df553525b33b12e271c8994'
ADDENDUM_SHA='a535019ebed90edcef4055dd40c9445dc6d45a5afc87fe63fbf373b0d97dd8ec'
HISTORICAL_SHA='0c1e5b4af6d0894398697cd9454183854b33ad4621bdae4924b91e7af3b48582'
PINS={'packed_worker.py':'a6fa8f05b92bb1535f13ebd47ec7726dc87ee6c2bb39657c5585c8c9ee6641cb',
      'features47.py':'b3868ee6cbf5eb32f0c6f90bdfd71835d107f061939c7c0e41dbec8701f7c78b',
      'label_backend.py':'379b68aa628c68c651ec0e23856b4d4eec939683bc5b44707feabe280e922f58'}
DTYPES={'features':'<f4','target':'<f8','x':'<u8','id':'S64','family':'S64','cohort':'<i4','stratum':'<i4','fold':'i1','source':'i1'}
HEX=re.compile(r'[a-f0-9]{64}')


def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text())


def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temporary=path.with_name('.'+path.name+'.writing')
    with temporary.open('wb') as f:f.write(encoded(value));f.flush();os.fsync(f.fileno())
    os.replace(temporary,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def helpers():
    modules={}
    for filename,digest in PINS.items():
        path=BASE/'code'/filename
        if sha(path)!=digest:raise ValueError('Materializer helper changed: '+filename)
        spec=importlib.util.spec_from_file_location('materializer_'+path.stem,path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);modules[path.stem]=module
    return modules


def asset_path(value,asset_root):
    path=Path(value)
    if path.is_absolute():
        try:return Path(asset_root)/path.relative_to(ORIGINAL_ROOT)
        except ValueError:raise ValueError('Historical asset outside pinned repository namespace')
    return Path(asset_root)/path


def namespaced(value,plan):
    prefix=plan+'::'
    return value[len(prefix):] if value.startswith(prefix) else value


def preserve_positive(payload,output,origin):
    """Raw witness first; no validity claim or fabricated search receipt."""
    entry=payload.get('entry',{}) if isinstance(payload,dict) else {}
    result=entry.get('result',payload.get('result',{}))
    if payload.get('verified_candidates'):result=dict(result,verified_candidates=payload['verified_candidates'])
    value=dict(status='PENDING_INDEPENDENT_VERIFICATION',origin=origin,payload=payload,x=payload.get('x',entry.get('x')),result=result,coverage_credit=False)
    ident=hashlib.sha256(encoded(value)).hexdigest();failures=[]
    for path in (output.parent/'materializer/candidate_inbox'/(ident+'.json'),BASE/'CANDIDATE_HALT.json'):
        try:atomic(path,value)
        except BaseException as exc:failures.append(type(exc).__name__+': '+str(exc))
    print('URGENT_QUADRILLION_CANDIDATE '+json.dumps(dict(candidate=value,persistence_failures=failures),sort_keys=True),flush=True)
    raise RuntimeError('Candidate preserved; materialization halted')


def scan_positives(payload,output,kernel):
    for entry in payload.get('entries',[]):
        result=entry.get('result',{})
        if result.get('verified_candidates'):preserve_positive(dict(entry=entry),output,'materializer_existing_candidate')
        records=list(result.get('best_by_metric',{}).values())+result.get('records',[])
        for record in records:
            if not isinstance(record,dict):continue
            try:x,y,z=(int(record[k]) for k in ('x','y','z'))
            except (KeyError,TypeError,ValueError):continue
            candidate=kernel._verify_candidate(x,y,z,'materializer_independent_four_square_recheck')
            if candidate:preserve_positive(dict(x=str(x),verified_candidates=[candidate],entry=entry),output,'materializer_independent_candidate')


def selected_indices(collection):
    if collection.get('status')!='COMPLETE_SHARD_PREFIXES':raise ValueError('A sealed assigned-shard-prefix collection is required')
    indices=collection['complete_cohorts']
    if not isinstance(indices,list) or any(type(i)is not int or i<0 for i in indices) or indices!=sorted(set(indices)):
        raise ValueError('Complete cohort indices must be sorted unique nonnegative integers')
    expected=[];workers=collection['per_worker']
    if not isinstance(workers,dict) or not workers:raise ValueError('Assigned worker-prefix receipts required')
    shards=set();counts=set()
    for worker,receipt in workers.items():
        i,n,k=(receipt.get(v) for v in ('shard_index','shard_count','completed_cohorts'))
        if any(type(v)is not int for v in (i,n,k)) or not 0<=i<n or k<0 or i in shards:raise ValueError('Invalid worker shard receipt')
        if receipt.get('next_assigned_cohort_index')!=i+n*k:raise ValueError('Noncontiguous assigned worker prefix')
        shards.add(i);counts.add(n);expected.extend(i+n*j for j in range(k))
    if len(counts)!=1 or shards!=set(range(next(iter(counts)))):raise ValueError('Missing or inconsistent worker shard receipts')
    if sorted(expected)!=indices:raise ValueError('Collection differs from union of assigned worker prefixes')
    if collection.get('complete_inputs')!=1024*len(indices):raise ValueError('Collection complete-input census disagrees')
    bundles=collection['bundles']
    if [v.get('cohort_index') for v in bundles]!=indices:raise ValueError('Bundle membership/order differs from completed cohort set')
    for entry in bundles:
        worker=workers.get(entry.get('worker_id'))
        if not worker or entry.get('inputs')!=1024 or entry['cohort_index']%worker['shard_count']!=worker['shard_index']:
            raise ValueError('Bundle ownership/count mismatch')
    return indices


class Arrays:
    def __init__(self,directory,rows,features):
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=False)
        self.rows=rows;self.names=list(features);self.position=0;self.cohorts=[];self.strata=[];self.cmap={};self.smap={};self.counts={}
        self.data={name:np.lib.format.open_memmap(self.directory/(name+'.npy'),mode='w+',dtype=dtype,
            shape=(rows,len(features)) if name=='features' else (rows,)) for name,dtype in DTYPES.items()}

    def append(self,*,x,ident,family,target,features,plan,cohort,index,stratum,fold,source):
        if self.position>=self.rows:raise ValueError('Input census exceeds allocated rows')
        if type(x)is not int or not 3<=x<1<<57 or x%2!=1 or not HEX.fullmatch(ident):raise ValueError('Invalid numeric row identity')
        if set(features)!=set(self.names) or not all(math.isfinite(float(v)) for v in features.values()):raise ValueError('Invalid feature schema/values')
        if (target is None)!=(family is None):raise ValueError('Undefined target/family mismatch')
        if target is not None and (not math.isfinite(float(target)) or not isinstance(family,str) or not family):raise ValueError('Invalid regression label/family')
        if type(index)is not int or index<0 or type(source)is not int or source not in (0,1,2) or fold not in (0,1,2):raise ValueError('Invalid fold/source metadata')
        ckey=(plan,cohort);skey=(plan,stratum)
        if ckey not in self.cmap:
            self.cmap[ckey]=len(self.cohorts);self.cohorts.append(dict(code=len(self.cohorts),plan_sha256=plan,cohort_id=cohort,index=index,source=source,raw_fold=fold))
        crow=self.cohorts[self.cmap[ckey]]
        if (crow['index'],crow['source'],crow['raw_fold'])!=(index,source,fold):raise ValueError('Cohort identity/fold changed between rows')
        if skey not in self.smap:
            self.smap[skey]=len(self.strata);self.strata.append(dict(code=len(self.strata),id=stratum,plan_sha256=plan,source=source))
        row=self.position
        self.data['features'][row]=[features[n] for n in self.names]
        self.data['target'][row]=np.nan if target is None else target
        self.data['x'][row]=x;self.data['id'][row]=ident.encode('ascii')
        self.data['family'][row]=b'' if family is None else hashlib.sha256(family.encode('ascii')).hexdigest().encode('ascii')
        self.data['cohort'][row]=self.cmap[ckey];self.data['stratum'][row]=self.smap[skey]
        self.data['fold'][row]=fold;self.data['source'][row]=source
        count=self.counts.setdefault(str(source),dict(rows=0,defined=0,no_eligible=0));count['rows']+=1
        count['defined' if target is not None else 'no_eligible']+=1;self.position+=1

    def finish(self):
        if self.position!=self.rows:raise ValueError('Incomplete final numerical census')
        result={}
        for name,array in self.data.items():
            array.flush();path=self.directory/(name+'.npy')
            with path.open('rb') as f:os.fsync(f.fileno())
            result[name]=dict(path=path.name,sha256=sha(path),dtype=str(array.dtype),shape=list(array.shape))
        return result


def historical_rows(dataset,source,writer,asset_root,features):
    path=asset_path(dataset['rows_path'],asset_root);census=asset_path(dataset['census_path'],asset_root)
    if sha(path)!=dataset['rows_sha256'] or sha(census)!=dataset['census_sha256']:raise ValueError('Pinned historical rows/census changed')
    plan=dataset['plan_sha256'];seen_ids=set();windows={};count=0;defined=0
    with gzip.open(path,'rt') as f:
        for line in f:
            row=json.loads(line);m=row['metadata'];ident=row['id'];x=int(row['x'])
            if row.get('complete') is not True or ident in seen_ids or m.get('plan_sha256')!=plan:raise ValueError('Invalid historical completeness/identity')
            seen_ids.add(ident);target=row['target_closeness_bits'];family=row['group_family']
            if row.get('no_eligible_comparison') is not (target is None):raise ValueError('Historical null-label flag mismatch')
            index=m['cohort_index'];fold=2 if index%5==4 else (1 if index%5==3 else 0)
            if m.get('raw_fold')!=('train','validation','test')[fold]:raise ValueError('Historical fold differs from frozen cohort assignment')
            wid=namespaced(m['window_id'],plan);offset=m['window_offset']
            if type(offset)is not int or not 0<=offset<256:raise ValueError('Invalid historical window offset')
            anchor=x-2*offset;state=windows.setdefault(wid,[anchor,bytearray(256)])
            if state[0]!=anchor or state[1][offset]:raise ValueError('Noncontiguous/duplicate historical position')
            state[1][offset]=1
            writer.append(x=x,ident=ident,family=family,target=target,features=features.upgrade_legacy(row['features']),plan=plan,
                cohort=namespaced(m['cohort_id'],plan),index=index,stratum=namespaced(m['stratum_id'],plan),fold=fold,source=source)
            count+=1;defined+=target is not None
    if count!=dataset['complete_inputs'] or len(windows)!=dataset['windows'] or any(not all(v[1]) for v in windows.values()):raise ValueError('Historical window/input census mismatch')
    if defined!=dataset['counts']['defined_targets']:raise ValueError('Historical defined-target census mismatch')
    return dict(source=source,rows=count,rows_path=str(path),rows_sha256=dataset['rows_sha256'],census_path=str(census),census_sha256=dataset['census_sha256'],original_descriptor=dataset)


def fleet_cohorts(collection,manifest_path,bundle_root,plan,writer,modules,output,provenance):
    packed=modules['packed_worker'];features=modules['features47'];kernel=modules['label_backend'].kernel()
    root=Path(manifest_path).parent;selected={v['cohort_index']:v for v in collection['bundles']}
    table=(root/collection['source_plan_path']).resolve().parent.parent/plan['cohorts_path']
    if sha(table)!=plan['cohorts_sha256']:raise ValueError('Frozen acquisition cohort table changed')
    processed=0;table_count=0
    with table.open('rb') as f:
        for line in f:
            cohort=json.loads(line);index=cohort['cohort_index']
            if index!=table_count:raise ValueError('Acquisition table is not in global index order')
            table_count+=1
            if index not in selected:continue
            receipt=selected[index];path=(Path(bundle_root)/receipt['path']).resolve()
            if receipt['cohort_id']!=cohort['cohort_id']:raise ValueError('Selected cohort identifier changed')
            raw=packed.load_bundle(path);scan_positives(raw,output,kernel)
            try:payload=packed.verify_bundle(path,plan,cohort,plan_sha256=PLAN_SHA,expected_sha256=receipt['sha256'])
            except packed.CandidateHold as exc:preserve_positive(exc.payload,output,'materializer_bundle_candidate')
            identity=payload['identity'];assigned=collection['per_worker'][receipt['worker_id']]
            if identity['worker_id']!=receipt['worker_id'] or any(identity[k]!=assigned[k] for k in ('shard_index','shard_count')):
                raise ValueError('Bundle producer differs from sealed assigned prefix')
            start=writer.position
            for entry in payload['entries']:
                result=entry['result'];target=entry['target_closeness_bits'];family=entry['group_family']
                best=result['best_by_metric']['relative_fracT']
                if best is not None:
                    residual=int(best['absolute_delta']);square=int(best['target_square'])
                    if residual<=0:raise ValueError('Undefined/infinite exact target cannot enter regression')
                    expected=features.log2_integer(square)-features.log2_integer(residual)
                    if not math.isfinite(target) or abs(target-expected)>1e-10:raise ValueError('Derived closeness differs from exact residual')
                x=int(entry['x']);index=entry['cohort_index'];fold=2 if index%5==4 else (1 if index%5==3 else 0)
                writer.append(x=x,ident=entry['id'],family=family,target=target,features=features.features_for(x,result['factors']),
                    plan=PLAN_SHA,cohort=entry['cohort_id'],index=index,stratum=entry['stratum_id'],fold=fold,source=2)
            provenance.write(encoded(dict(source=2,row_start=start,row_count=writer.position-start,bundle_receipt=receipt,
                bundle_path=str(path),identity=identity,windows=cohort['windows'])))
            processed+=1
            if processed%100==0:atomic(output.parent/'materialization_status.json',dict(status='PREPARING',rows_written=writer.position,planned_rows=writer.rows,complete_fleet_cohorts=processed,at=time.time()))
    if processed!=len(selected) or table_count!=plan['planned_cohorts']:raise ValueError('Missing selected cohorts or truncated acquisition table')


def materialize(collection_path,output,asset_root=ORIGINAL_ROOT,bundle_root=None):
    collection_path=Path(collection_path).resolve();output=Path(output).resolve();asset_root=Path(asset_root).resolve()
    if output.exists():raise ValueError('Materialized output is immutable; choose a new directory')
    modules=helpers();collection=read(collection_path);indices=selected_indices(collection)
    expected={'source_plan_sha256':PLAN_SHA,'protocol_sha256':ACQUISITION_SHA,'training_protocol_sha256':TRAINING_SHA,
              'training_protocol_shard_addendum_sha256':ADDENDUM_SHA,'kernel_sha256':modules['label_backend'].KERNEL_SHA}
    if any(collection.get(k)!=v for k,v in expected.items()):raise ValueError('Collection scientific provenance changed')
    plan_path=(collection_path.parent/collection['source_plan_path']).resolve()
    if sha(plan_path)!=PLAN_SHA:raise ValueError('Frozen fleet plan changed')
    plan=read(plan_path)
    historical_path=asset_path(ORIGINAL_ROOT/'research/near_miss_quadrillion_20260910/data/training_ready/combined_manifest.json',asset_root)
    if sha(historical_path)!=HISTORICAL_SHA:raise ValueError('Historical combined manifest changed')
    historical=read(historical_path)
    if historical['status']!='COMPLETE' or historical['complete_inputs']!=260096 or len(historical['datasets'])!=2:raise ValueError('Full historical corpus required')
    rows=260096+collection['complete_inputs'];temporary=output.with_name('.'+output.name+'.building')
    writer=Arrays(temporary,rows,modules['features47'].FEATURE_NAMES);started=time.monotonic()
    atomic(output.parent/'materialization_status.json',dict(status='PREPARING',planned_rows=rows,rows_written=0,at=time.time()))
    try:
        sources=[]
        for source,dataset in enumerate(historical['datasets']):sources.append(historical_rows(dataset,source,writer,asset_root,modules['features47']))
        with (temporary/'cohort_provenance.jsonl').open('wb') as provenance:
            fleet_cohorts(collection,collection_path,bundle_root or collection_path.parent,plan,writer,modules,output,provenance)
            provenance.flush();os.fsync(provenance.fileno())
        arrays=writer.finish()
        manifest=dict(status='COMPLETE',rows=rows,feature_names=writer.names,arrays=arrays,cohorts=writer.cohorts,strata=writer.strata,
            counts=writer.counts,source_manifest_path=str(collection_path),source_manifest_sha256=sha(collection_path),
            source_plan_sha256=PLAN_SHA,acquisition_protocol_sha256=ACQUISITION_SHA,training_protocol_sha256=TRAINING_SHA,
            training_addendum_sha256=ADDENDUM_SHA,kernel_sha256=modules['label_backend'].KERNEL_SHA,helper_sha256=PINS,
            materializer_sha256=sha(__file__),historical_manifest_sha256=HISTORICAL_SHA,historical_sources=sources,
            complete_fleet_cohorts=indices,source_collection=collection,cohort_provenance_path='cohort_provenance.jsonl',
            cohort_provenance_sha256=sha(temporary/'cohort_provenance.jsonl'),all_nulls_retained=True,
            family_encoding='SHA256 of canonical normalized a:b:c, without source namespace; undefined family is empty bytes.',
            fold_encoding={'0':'train','1':'validation','2':'test'},source_encoding={'0':'historical_spatial','1':'historical_quadrillion','2':'fleet'},
            label_scope='Exact target-relative closeness; no candidate is encoded as a finite target.',coverage_credit=False,
            seconds=time.monotonic()-started,at=time.time())
        atomic(temporary/'manifest.json',manifest);os.rename(temporary,output)
        fd=os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
        atomic(output.parent/'materialization_status.json',dict(status='COMPLETE',rows=rows,manifest_path=str(output/'manifest.json'),manifest_sha256=sha(output/'manifest.json'),seconds=manifest['seconds'],at=time.time()))
        return manifest
    except BaseException as exc:
        atomic(output.parent/'materialization_status.json',dict(status='HOLD',error=type(exc).__name__+': '+str(exc),rows_written=writer.position,planned_rows=rows,at=time.time()))
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--collection-manifest',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--asset-root',type=Path,default=ORIGINAL_ROOT);p.add_argument('--bundle-root',type=Path)
    args=p.parse_args();result=materialize(args.collection_manifest,args.output_dir,args.asset_root,args.bundle_root)
    print(json.dumps(dict(status=result['status'],rows=result['rows'],seconds=result['seconds'])),flush=True)


if __name__=='__main__':main()
