#!/usr/bin/env python3
"""Owned-unit materialization/training handoff with independently checked completion receipt."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE=Path(__file__).resolve().parents[1]
PROTOCOL_SHA='0afe34c881732a35885a23af91ad675d4be5ad509df553525b33b12e271c8994'
ADDENDUM_SHA='a535019ebed90edcef4055dd40c9445dc6d45a5afc87fe63fbf373b0d97dd8ec'
ARMS={'mse_25':3,'mse_50':3,'mse_full':6,'tail_full':6}


def now():return datetime.now(timezone.utc).isoformat()
def read(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(4<<20),b''):h.update(b)
    return h.hexdigest()


def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    try:
        with os.fdopen(fd,'w') as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)


def candidate_guard(base):
    work=base/'work'
    paths=[p for p in (base/'CANDIDATE_HALT.json',work/'CANDIDATE_HALT.json') if p.exists()]
    for pattern in ('**/outbox/candidate-*.json','**/*candidate_inbox/*.json','**/candidate_raw/*.json',
                    '**/candidate_normalized/*.json','**/normalized/candidate*.json','**/native_contexts/**/candidate*.json'):
        paths.extend(work.glob(pattern))
    paths=sorted(set(paths))
    if not paths:return
    recovered=[]
    for path in paths:
        try:recovered.append(dict(path=str(path),sha256=sha(path),payload=read(path)))
        except BaseException as exc:recovered.append(dict(path=str(path),read_error=str(exc)))
    payload=dict(status='CANDIDATE_PENDING',origin='fleet_training_wrapper_recovery',source_artifacts=recovered,coverage_credit=False)
    if not (base/'CANDIDATE_HALT.json').exists():
        try:atomic(base/'CANDIDATE_HALT.json',payload)
        except BaseException as exc:
            print('URGENT_QUADRILLION_CANDIDATE '+json.dumps(dict(payload=payload,persistence_error=str(exc))),file=sys.stderr,flush=True)
    raise RuntimeError('Preserved exact candidate blocks ordinary training completion')


def checked_release(base,release_path):
    release=read(release_path)
    required={'code/run_fleet_training.py','code/train_streamed.py','code/materialize_fleet.py','code/features47.py',
              'audit/training_protocol.json','audit/training_protocol_shard_addendum.json'}
    if not required<=set(release['files']):raise ValueError('Incomplete training release')
    for relative,digest in release['files'].items():
        path=(base/relative).resolve()
        if not path.is_relative_to(base.resolve()) or sha(path)!=digest:raise ValueError('Released training file changed: '+relative)
    if sha(base/'audit/training_protocol.json')!=PROTOCOL_SHA or sha(base/'audit/training_protocol_shard_addendum.json')!=ADDENDUM_SHA:
        raise ValueError('Wrong frozen scientific protocol')
    materializer_spec(base,release)
    return release


def materializer_spec(base,release):
    """Execution settings are part of the hashed release, never mutable CLI knobs."""
    relative=release.get('materializer_path','code/materialize_fleet.py')
    if relative not in {'code/materialize_fleet.py','code/materialize_fleet_parallel.py'}:
        raise ValueError('Unsupported released materializer path')
    path=(Path(base)/relative).resolve()
    if not path.is_relative_to(Path(base).resolve()) or relative not in release['files'] or sha(path)!=release['files'][relative]:
        raise ValueError('Selected materializer is not pinned by the training release')
    workers=release.get('materializer_workers',1);cores=release.get('materializer_cores',[])
    if type(workers)is not int or not 1<=workers<=88 or not isinstance(cores,list):
        raise ValueError('Invalid materializer worker allocation')
    if any(type(c)is not int or c<0 for c in cores) or len(cores)!=len(set(cores)):
        raise ValueError('Invalid materializer CPU allocation')
    if relative.endswith('/materialize_fleet.py'):
        if workers!=1 or cores:raise ValueError('Serial materializer cannot accept a parallel allocation')
    elif len(cores)!=workers:
        raise ValueError('Parallel materializer requires one distinct CPU per worker')
    return dict(path=relative,workers=workers,cores=cores,sha256=sha(path))


def verify_models(base,out,source_sha,numeric_sha,invocation):
    run_path=out/'run.json';run=read(run_path)
    required=dict(status='COMPLETE',source_manifest_sha256=source_sha,dataset_manifest_sha256=numeric_sha,
        protocol_sha256=PROTOCOL_SHA,addendum_sha256=ADDENDUM_SHA,training_invocation=invocation,
        driver_sha256=sha(base/'code/train_streamed.py'))
    if any(run.get(k)!=v for k,v in required.items()) or set(run.get('arms',{}))!=set(ARMS):
        raise ValueError('Model completion belongs to another source, protocol, release or unit')
    model_hashes={};weights={}
    for arm,count in ARMS.items():
        entry=run['arms'][arm];path=(out/entry['model_path']).resolve()
        if path!=(out/arm/'model.json').resolve() or sha(path)!=entry['model_sha256']:
            raise ValueError('Model path/hash mismatch: '+arm)
        model=read(path)
        if model.get('protocol_sha256')!=PROTOCOL_SHA or model.get('addendum_sha256')!=ADDENDUM_SHA or len(model.get('feature_names',[]))!=47:
            raise ValueError('Model scientific identity mismatch')
        files={member['weights']:member['sha256'] for trial in model['trials'] for member in trial['members']}
        if len(files)!=count or {p.name for p in path.parent.glob('*.pt')}!=set(files):
            raise ValueError('Missing or unexpected neural checkpoints: '+arm)
        for filename,digest in files.items():
            file=(path.parent/filename).resolve()
            if file.parent!=path.parent or sha(file)!=digest:raise ValueError('Checkpoint hash mismatch')
            weights[str(file.relative_to(out))]=digest
        model_hashes[arm]=entry['model_sha256']
    if len(weights)!=18:raise ValueError('All18frozen neural fits must be retained')
    return run,model_hashes,weights


def run_pipeline(base,collection,numeric,out,asset_root,bundle_root,device,release_path,runner=subprocess.run):
    base=Path(base);collection=Path(collection);numeric=Path(numeric);out=Path(out)
    invocation=os.environ.get('INVOCATION_ID')
    if not invocation:raise RuntimeError('Owned systemd invocation required')
    status_path=base/'work/training_pipeline_status.json';receipt_path=base/'work/TRAINING_COMPLETE.json'
    if receipt_path.exists():raise ValueError('Immutable training completion already exists')
    try:
        candidate_guard(base);release=checked_release(base,release_path);materializer=materializer_spec(base,release)
        source_sha=sha(collection);source=read(collection)
        if source.get('status')!='COMPLETE_SHARD_PREFIXES':raise ValueError('Final complete shard-prefix source manifest required')
        atomic(status_path,dict(status='MATERIALIZING',at=now(),source_manifest_sha256=source_sha,training_invocation=invocation,materializer=materializer))
        cmd=[sys.executable,'-B',str(base/materializer['path']),'--collection-manifest',str(collection),'--output-dir',str(numeric),'--asset-root',str(asset_root)]
        if bundle_root is not None:cmd+=['--bundle-root',str(bundle_root)]
        if materializer['path'].endswith('/materialize_fleet_parallel.py'):
            cmd+=['--workers',str(materializer['workers']),'--cores',','.join(map(str,materializer['cores']))]
        runner(cmd,check=True)
        candidate_guard(base);checked_release(base,release_path)
        if sha(collection)!=source_sha:raise ValueError('Collection manifest changed during materialization')
        manifest=numeric/'manifest.json';materialized=read(manifest)
        if (materialized.get('status')!='COMPLETE' or materialized.get('source_manifest_sha256')!=source_sha
            or materialized.get('rows')!=260096+source['complete_inputs'] or materialized.get('all_nulls_retained') is not True
            or materialized.get('materializer_sha256')!=materializer['sha256']):
            raise ValueError('Numeric dataset belongs to an incomplete/different collection')
        numeric_sha=sha(manifest)
        atomic(status_path,dict(status='TRAINING',at=now(),source_manifest_sha256=source_sha,
            materialized_manifest_sha256=numeric_sha,training_invocation=invocation))
        runner([sys.executable,'-B',str(base/'code/train_streamed.py'),'--dataset',str(manifest),'--asset-root',str(asset_root),
                '--device',device,'--out-dir',str(out)],check=True)
        candidate_guard(base);checked_release(base,release_path)
        if sha(collection)!=source_sha or sha(manifest)!=numeric_sha:raise ValueError('Frozen training inputs changed during fitting')
        run,models,weights=verify_models(base,out,source_sha,numeric_sha,invocation)
        receipt=dict(status='COMPLETE',at=now(),source_manifest_sha256=source_sha,materialized_manifest_sha256=numeric_sha,
            source_manifest_path=str(collection),materialized_manifest_path=str(manifest),protocol_sha256=PROTOCOL_SHA,
            training_addendum_sha256=ADDENDUM_SHA,training_invocation=invocation,run_path=str(out/'run.json'),run_sha256=sha(out/'run.json'),
            wrapper_sha256=sha(base/'code/run_fleet_training.py'),trainer_sha256=sha(base/'code/train_streamed.py'),
            materializer_sha256=materializer['sha256'],materializer_path=materializer['path'],
            materializer_workers=materializer['workers'],materializer_cores=materializer['cores'],release_sha256=sha(release_path),
            models=models,weights=weights,retained_checkpoints=len(weights),materialized_rows=materialized['rows'],
            training_wall_seconds=run['training_wall_seconds'],coverage_credit=False)
        atomic(receipt_path,receipt);atomic(status_path,dict(status='COMPLETE',at=now(),receipt_sha256=sha(receipt_path)))
        return receipt
    except BaseException as exc:
        atomic(status_path,dict(status='HOLD',at=now(),error=type(exc).__name__+': '+str(exc),training_invocation=invocation))
        raise
    finally:
        try:candidate_guard(base)
        except BaseException as exc:
            atomic(status_path,dict(status='HOLD',at=now(),error=type(exc).__name__+': '+str(exc),training_invocation=invocation))
            raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--collection-manifest',type=Path,default=BASE/'work/training_input_manifest.json')
    p.add_argument('--numeric-dir',type=Path,default=BASE/'work/numeric');p.add_argument('--out-dir',type=Path,default=BASE/'models/fleet_run_001')
    p.add_argument('--asset-root',type=Path,default=BASE/'assets/repository');p.add_argument('--bundle-root',type=Path)
    p.add_argument('--device',default='cuda:0');p.add_argument('--release',type=Path,default=BASE/'audit/training_release.json')
    a=p.parse_args();result=run_pipeline(BASE,a.collection_manifest,a.numeric_dir,a.out_dir,a.asset_root,a.bundle_root,a.device,a.release)
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':main()
