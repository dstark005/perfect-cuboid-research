#!/usr/bin/env python3
"""Prepare/apply an explicitly drained-worker capacity migration; never starts/stops services."""
import argparse
import copy
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import time
import packed_worker as pw

BASE=Path(__file__).resolve().parents[1]
NEW_ADAPTER='backend_v2/code/label_backend.py'
NEW_ENTRY='code/packed_worker_v2.py'


def read(path):return json.loads(Path(path).read_bytes())
def sha(path):return pw.sha_file(path)
def save(path,value):pw.atomic_json(path,value)

def load_adapter(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def complete_digest(db):
    return pw.digest(dict(cohorts=[dict(r) for r in db.execute("SELECT * FROM cohorts WHERE status='COMPLETE' ORDER BY cohort_index")],
        exports=[dict(r) for r in db.execute('SELECT * FROM exports ORDER BY seq')]))


def assignment_digest(db):
    return pw.digest([dict(r) for r in db.execute('SELECT cohort_index,cohort_id,byte_offset,byte_count,line_sha256,input_count FROM cohorts ORDER BY cohort_index')])


def idle_unit(unit):
    result=subprocess.check_output(['systemctl','--user','show',unit,'--property=ActiveState,MainPID,ControlPID,ControlGroup,DropInPaths'],text=True)
    props=dict(line.split('=',1) for line in result.splitlines() if '=' in line)
    if props.get('ActiveState') not in ('inactive','failed') or props.get('MainPID')!='0' or props.get('ControlPID')!='0':
        raise RuntimeError('Worker must be drained and inactive before migration: '+unit)
    group=props.get('ControlGroup')
    if group and any(p.read_text().strip() for p in (Path('/sys/fs/cgroup')/group.lstrip('/')).glob('**/cgroup.procs')):
        raise RuntimeError('Worker cgroup still has processes: '+unit)
    if props.get('DropInPaths'):raise RuntimeError('Resolve worker unit overrides before migration: '+unit)
    return props


def make_plan(base=BASE):
    base=Path(base);cfg_path=base/'deploy/runtime.json';cfg=read(cfg_path)
    if cfg.get('capacity_backend_v2_migrated'):raise ValueError('Capacity migration already completed')
    files=['code/migrate_capacity.py','code/packed_worker.py','code/label_backend.py','code/matson_math_fleet.py',NEW_ENTRY,NEW_ADAPTER,
           'backend_v2/code/matson_math_fleet.py']
    pins={p:sha(base/p) for p in files}
    if pins['code/matson_math_fleet.py']!=pins['backend_v2/code/matson_math_fleet.py'] or pins['code/matson_math_fleet.py']!=cfg['kernel_sha256']:
        raise ValueError('Migration may not change oracle mathematics')
    if pins['code/packed_worker.py']!=cfg['worker_sha256'] or pins['code/label_backend.py']!=cfg['adapter_sha256']:
        raise ValueError('Existing frozen release changed')
    binaries={}
    for spec in cfg['workers']:
        relative='bin/exact_nearmiss_'+spec['arch'];actual=sha(base/relative)
        if actual!=spec['binary_sha256']:raise ValueError('Existing binary changed: '+relative)
        binaries[relative]=actual
    plan=dict(schema_version=1,status='PREPARED',created_at_epoch=time.time(),source_runtime_sha256=sha(cfg_path),
        source_runtime=cfg,source_plan_sha256=cfg['plan_sha256'],files=pins,binaries=binaries,
        old_adapter_sha256=pins['code/label_backend.py'],new_adapter_sha256=pins[NEW_ADAPTER],
        new_entrypoint_sha256=pins[NEW_ENTRY],allowed_hold_reasons=['pair_cap'],
        policy='Root drains/stops workers and supervisor first. Preserve completed references and original shard/input assignments. Retry only resolved pair-cap HOLD at its original cohort; no redraw. This script never starts/stops/reloads services.')
    target=base/'audit/capacity_migration/PLAN.json'
    if target.exists():
        prior=read(target)
        if any(prior.get(k)!=plan.get(k) for k in ('source_runtime_sha256','files','binaries')):raise ValueError('Existing migration plan differs')
        return prior
    save(target,plan);return plan


def verify_plan_files(base,plan,binary_relative=None):
    refs=dict(plan['files'])
    refs.update(plan['binaries'] if binary_relative is None else {binary_relative:plan['binaries'][binary_relative]})
    for relative,expected in refs.items():
        path=(base/relative).resolve()
        if not path.is_relative_to(base.resolve()) or sha(path)!=expected:raise ValueError('Migration source file changed: '+relative)
    if sha(base/'data/plan.json')!=plan['source_plan_sha256']:raise ValueError('Acquisition plan changed')


def migrate_worker(base,spec,plan,*,unit_path=None,idle_check=idle_unit):
    base=Path(base);verify_plan_files(base,plan,'bin/exact_nearmiss_'+spec['arch']);idle_check(spec['unit'])
    if (base/'CANDIDATE_HALT.json').exists():raise RuntimeError('Candidate blocks release migration')
    instance=base/'work/workers'/spec['id'];audit=base/'audit/capacity_migration'/spec['id']
    unit_path=Path(unit_path or Path.home()/'.config/systemd/user'/spec['unit'])
    done=audit/'MIGRATED.json'
    if done.exists():
        receipt=read(done);lock=os.open(instance/'worker.lock',os.O_RDWR)
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException:os.close(lock);raise
        db=sqlite3.connect(instance/'checkpoint.sqlite3');db.row_factory=sqlite3.Row
        try:
            current=read_meta(db)
            if current!=receipt['new_identity'] or complete_digest(db)!=receipt['completed_references_sha256'] or assignment_digest(db)!=receipt['assignment_sha256']:
                raise ValueError('Previously migrated instance changed; no automatic repeat')
            if sha(unit_path)!=receipt['unit_after_sha256']:raise ValueError('Migrated unit changed')
        finally:db.close();os.close(lock)
        return receipt
    db=sqlite3.connect((instance/'checkpoint.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)
    try:prior=read_meta(db)
    finally:db.close()
    release=prior['backend_release'];cfg=plan['source_runtime']
    if (prior['worker_id']!=spec['id'] or prior['shard_index']!=spec['shard_index'] or prior['shard_count']!=len(cfg['workers'])
        or prior['plan_sha256']!=plan['source_plan_sha256'] or release['adapter_sha256']!=plan['old_adapter_sha256']
        or release['worker_sha256']!=plan['files']['code/packed_worker.py'] or release['binary_sha256']!=spec['binary_sha256']):
        raise ValueError('Old instance release/assignment differs from migration plan')
    old_adapter=load_adapter(base/'code/label_backend.py','capacity_old_adapter')
    new_adapter=load_adapter(base/NEW_ADAPTER,'capacity_new_adapter')
    binary=base/'bin'/('exact_nearmiss_'+spec['arch'])
    kwargs=dict(worker_id=spec['id'],shard_index=prior['shard_index'],shard_count=prior['shard_count'],backend=release['backend'],binary=binary,
        cpu_workers=release['cpu_workers'],cores=release['cores'],device=release['device'],deadline=None,
        max_work_bytes=release['max_work_bytes'],retain_native_context=release['retain_native_context'])
    # Constructor acquires worker.lock and recovers old-version durable orphans
    # before any identity change. Keep that same lock through the migration.
    old=pw.Worker(base/'data/plan.json',instance,backend_module=old_adapter,**kwargs)
    try:
        if old.identity!=prior:raise ValueError('Old constructor identity mismatch')
        if old.db.execute("SELECT 1 FROM cohorts WHERE status='RUNNING' LIMIT 1").fetchone():raise ValueError('Unrecovered active cohort')
        hold_path=instance/'HOLD.json';held=read(hold_path) if hold_path.exists() else None
        hold_rows=list(old.db.execute("SELECT cohort_index FROM cohorts WHERE status='HOLD'"))
        if bool(hold_rows)!=bool(held) or len(hold_rows)>1:raise ValueError('Missing/ambiguous durable HOLD record')
        if held:
            report=held.get('exception_report') or {}
            if report.get('hold_reasons')!=plan['allowed_hold_reasons'] or int(held['cohort_index'])!=hold_rows[0][0]:
                raise ValueError('Only the specifically resolved pair-cap HOLD may retry')
            if release['backend'] not in ('gpu','native_cpu'):raise ValueError('This fix does not lift the Python oracle cap')
            if report.get('partners',10**30)>new_adapter.OPTIONS['partner_cap'] or report.get('pairs',10**30)>new_adapter.NATIVE_PAIR_CAP:
                raise ValueError('Held case remains outside new capacity')
            if report.get('native_work_bytes',10**30)>release['max_work_bytes']:raise ValueError('Held case remains outside memory capacity')
            row=old.db.execute('SELECT * FROM cohorts WHERE cohort_index=?',(held['cohort_index'],)).fetchone();cohort=old._cohort(row);x=int(report['x'])
            if not any(int(window['start_odd'])<=x<int(window['end_odd_exclusive']) and (x-int(window['start_odd']))%2==0 for window in cohort['windows']):
                raise ValueError('HOLD coordinates are outside their original cohort')
            if old._bundle_path(held['cohort_index']).exists():raise ValueError('Unexpected bundle on capacity-held cohort; requires old-version review')
        original_unit=unit_path.read_text();old_entry=str(base/'code/packed_worker.py');new_entry=str(base/NEW_ENTRY)
        if original_unit.count(old_entry)!=1:raise ValueError('Unit entrypoint does not match old release exactly once')
        new_unit=original_unit.replace(old_entry,new_entry)
        audit.mkdir(parents=True,exist_ok=True)
        if (audit/'before.sqlite3').exists():raise ValueError('Unfinished prior migration backup exists; explicit recovery required')
        backup=sqlite3.connect(audit/'before.sqlite3')
        try:old.db.backup(backup)
        finally:backup.close()
        before=complete_digest(old.db);assignment=assignment_digest(old.db)
        if held:save(audit/'HOLD_before.json',held)
        pw.atomic_bytes(audit/'unit_before.txt',original_unit.encode())
        current=copy.deepcopy(prior);current['backend_release']['adapter_sha256']=plan['new_adapter_sha256']
        with old.db:
            old.db.execute("UPDATE meta SET value=? WHERE key='identity'",(pw.digest(current),))
            old.db.execute("UPDATE meta SET value=? WHERE key='identity_json'",(pw.encode(current).decode(),))
            if held:old.db.execute("UPDATE cohorts SET status='PENDING',error=? WHERE cohort_index=? AND status='HOLD'",
                ('Explicit resolved pair-cap retry; original HOLD retained in migration audit',held['cohort_index']))
        if complete_digest(old.db)!=before or assignment_digest(old.db)!=assignment:raise ValueError('Completed data or selected coordinates changed')
        if held:hold_path.rename(audit/'HOLD_original.json')
        if (instance/'status.json').exists():(instance/'status.json').rename(audit/'status_original.json')
        pw.atomic_bytes(unit_path,new_unit.encode())
        record=dict(status='MIGRATED',worker_id=spec['id'],host=spec['host'],old_identity=prior,new_identity=current,
            old_identity_sha256=pw.digest(prior),new_identity_sha256=pw.digest(current),
            completed_references_sha256=before,assignment_sha256=assignment,checkpoint_backup_sha256=sha(audit/'before.sqlite3'),
            unit_before_sha256=hashlib.sha256(original_unit.encode()).hexdigest(),unit_after_sha256=sha(unit_path),
            held_retry_cohort=held['cohort_index'] if held else None,source_migration_plan_sha256=pw.digest(plan),
            sampling_changed=False,bundle_files_written=0,deadline_unchanged=True,at_epoch=time.time())
    finally:old.close()
    # Dry constructor validates new identity without evaluating any selected input.
    check=pw.Worker(base/'data/plan.json',instance,backend_module=new_adapter,**kwargs)
    try:
        if check.identity!=current:raise ValueError('New worker constructor does not match migrated identity')
        if complete_digest(check.db)!=before or assignment_digest(check.db)!=assignment:raise ValueError('New constructor altered completed data/assignments')
    finally:check.close()
    save(done,record);return record


def read_meta(db):
    row=db.execute("SELECT value FROM meta WHERE key='identity_json'").fetchone()
    if row is None:raise ValueError('Existing worker identity required')
    value=json.loads(row[0]);key=db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()
    if key is None or key[0]!=pw.digest(value):raise ValueError('Canonical identity digest mismatch')
    return value


def updated_runtime(cfg,receipts,plan):
    current=copy.deepcopy(cfg);workers={v['worker_id']:v for v in receipts}
    if len(receipts)!=len(cfg['workers']) or set(workers)!={v['id'] for v in cfg['workers']}:raise ValueError('Every worker receipt is required before updating runtime')
    history=current.setdefault('allowed_backend_releases',{})
    for worker in current['workers']:
        receipt=workers[worker['id']];items=history.setdefault(worker['id'],[])
        for release in (receipt['old_identity']['backend_release'],receipt['new_identity']['backend_release']):
            if release not in items:items.append(release)
        worker['backend_version']='capacity_v2'
    current.update(adapter_sha256=plan['new_adapter_sha256'],backend_entrypoint_sha256=plan['new_entrypoint_sha256'],
        capacity_backend_v2_migrated=True,capacity_migration_plan_sha256=pw.digest(plan))
    return current


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('plan');apply=sub.add_parser('apply-local');apply.add_argument('--migration-plan',type=Path,required=True);apply.add_argument('--host',required=True)
    args=parser.parse_args()
    if args.command=='plan':print(json.dumps(make_plan(),indent=2));return
    plan=read(args.migration_plan);receipts=[migrate_worker(BASE,spec,plan) for spec in plan['source_runtime']['workers'] if spec['host']==args.host]
    if not receipts:raise ValueError('Host has no assigned workers')
    save(BASE/'audit/capacity_migration'/('host-'+args.host+'.json'),receipts)
    print(json.dumps(receipts,sort_keys=True))

if __name__=='__main__':main()
