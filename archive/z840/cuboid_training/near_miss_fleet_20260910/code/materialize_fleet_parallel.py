#!/usr/bin/env python3
"""Pinned serial semantics, parallel cohort validation, disjoint numerical writes.

Each process owns exactly one preassigned 1024-row slice at a time. Numerical
arrays are sealed only after every cohort receipt and the full census agree.
The small historical anchor is streamed with the unchanged serial reader.
"""
import argparse
import concurrent.futures
import hashlib
import json
import math
import multiprocessing
import os
from pathlib import Path
import sys
import time

# No BLAS thread fanout inside the CPU process pool.
for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[_key] = '1'
import numpy as np
import materialize_fleet as serial

SERIAL_SHA = '644ad2a21317f7280415a0875f5a2a5ba27f4b3cff6e24a11b4a2b3c47b2821f'
_STATE = None
_CHILD = None


def checked_serial():
    if serial.sha(serial.__file__) != SERIAL_SHA:
        raise ValueError('Pinned serial materializer changed')


def guard_candidate(output):
    for path in (serial.BASE/'CANDIDATE_HALT.json',
                 Path(output).parent/'materializer/candidate_inbox'):
        if path.is_file() or (path.is_dir() and any(path.glob('*.json'))):
            raise RuntimeError('Preserved candidate blocks materialization')


def prepare_jobs(collection, manifest_path, bundle_root, plan, writer):
    """Freeze offsets and serial first-appearance codes before creating workers."""
    root = Path(manifest_path).parent
    selected = {v['cohort_index']: v for v in collection['bundles']}
    table = (root/collection['source_plan_path']).resolve().parent.parent/plan['cohorts_path']
    if serial.sha(table) != plan['cohorts_sha256']:
        raise ValueError('Frozen acquisition cohort table changed')
    jobs = []
    table_count = 0
    offset = writer.position
    with table.open('rb') as source:
        for line in source:
            cohort = json.loads(line)
            index = cohort['cohort_index']
            if index != table_count:
                raise ValueError('Acquisition table is not in global index order')
            table_count += 1
            if index not in selected:
                continue
            receipt = selected[index]
            if receipt['cohort_id'] != cohort['cohort_id']:
                raise ValueError('Selected cohort identifier changed')
            ckey = (serial.PLAN_SHA, cohort['cohort_id'])
            fold = 2 if index % 5 == 4 else (1 if index % 5 == 3 else 0)
            if ckey in writer.cmap:
                raise ValueError('Duplicate fleet cohort identity')
            code = len(writer.cohorts)
            writer.cmap[ckey] = code
            writer.cohorts.append(dict(code=code, plan_sha256=serial.PLAN_SHA,
                cohort_id=cohort['cohort_id'], index=index, source=2, raw_fold=fold))
            smap = {}
            for window in cohort['windows']:
                skey = (serial.PLAN_SHA, window['stratum_id'])
                if skey not in writer.smap:
                    scode = len(writer.strata)
                    writer.smap[skey] = scode
                    writer.strata.append(dict(code=scode, id=window['stratum_id'],
                        plan_sha256=serial.PLAN_SHA, source=2))
                smap[skey] = writer.smap[skey]
            jobs.append(dict(cohort=cohort, receipt=receipt,
                path=str((Path(bundle_root)/receipt['path']).resolve()),
                assigned=collection['per_worker'][receipt['worker_id']],
                row_start=offset + 1024*len(jobs), cmap={ckey:code}, smap=smap))
    if len(jobs) != len(selected) or table_count != plan['planned_cohorts']:
        raise ValueError('Missing selected cohorts or truncated acquisition table')
    if offset + 1024*len(jobs) != writer.rows:
        raise ValueError('Fixed slice census disagrees with allocated arrays')
    return jobs


def child_init(core_queue):
    global _CHILD
    checked_serial()
    core = core_queue.get()
    os.sched_setaffinity(0, {core})
    modules = serial.helpers()
    _CHILD = dict(modules=modules, kernel=modules['label_backend'].kernel(),
        arrays={name: np.load(Path(_STATE['directory'])/(name+'.npy'), mmap_mode='r+')
                for name in serial.DTYPES}, core=core)


def _process_cohort(ordinal):
    state = _STATE
    child = _CHILD
    output = Path(state['output'])
    guard_candidate(output)
    job = state['jobs'][ordinal]
    cohort, receipt = job['cohort'], job['receipt']
    path = Path(job['path'])
    packed = child['modules']['packed_worker']
    features = child['modules']['features47']
    raw = packed.load_bundle(path)
    serial.scan_positives(raw, output, child['kernel'])
    del raw
    try:
        payload = packed.verify_bundle(path, state['plan'], cohort,
            plan_sha256=serial.PLAN_SHA, expected_sha256=receipt['sha256'])
    except packed.CandidateHold as exc:
        serial.preserve_positive(exc.payload, output, 'materializer_bundle_candidate')
    identity, assigned = payload['identity'], job['assigned']
    if identity['worker_id'] != receipt['worker_id'] or any(
            identity[k] != assigned[k] for k in ('shard_index','shard_count')):
        raise ValueError('Bundle producer differs from sealed assigned prefix')
    start = job['row_start']
    # Reuse append itself, not a lookalike implementation. Maps/codes are frozen
    # in exact serial first-appearance order; each view bounds its own writes.
    writer = serial.Arrays.__new__(serial.Arrays)
    writer.directory = Path(state['directory'])
    writer.rows, writer.position = 1024, 0
    writer.names = state['names']
    writer.cohorts, writer.strata = state['cohorts'], state['strata']
    writer.cmap, writer.smap = dict(job['cmap']), dict(job['smap'])
    writer.counts = {}
    writer.data = {name: a[start:start+1024] for name,a in child['arrays'].items()}
    for entry in payload['entries']:
        result, target, family = entry['result'], entry['target_closeness_bits'], entry['group_family']
        best = result['best_by_metric']['relative_fracT']
        if best is not None:
            residual, square = int(best['absolute_delta']), int(best['target_square'])
            if residual <= 0:
                raise ValueError('Undefined/infinite exact target cannot enter regression')
            expected = features.log2_integer(square)-features.log2_integer(residual)
            if not math.isfinite(target) or abs(target-expected) > 1e-10:
                raise ValueError('Derived closeness differs from exact residual')
        x, index = int(entry['x']), entry['cohort_index']
        fold = 2 if index % 5 == 4 else (1 if index % 5 == 3 else 0)
        if ((serial.PLAN_SHA,entry['cohort_id']) not in writer.cmap or
                (serial.PLAN_SHA,entry['stratum_id']) not in writer.smap):
            raise ValueError('Row escaped preassigned cohort/stratum map')
        writer.append(x=x,ident=entry['id'],family=family,target=target,
            features=features.features_for(x,result['factors']),plan=serial.PLAN_SHA,
            cohort=entry['cohort_id'],index=index,stratum=entry['stratum_id'],
            fold=fold,source=2)
    if writer.position != 1024 or writer.counts['2']['rows'] != 1024:
        raise ValueError('Incomplete disjoint cohort slice')
    guard_candidate(output)
    return dict(ordinal=ordinal,rows=writer.position,counts=writer.counts,
        provenance=dict(source=2,row_start=start,row_count=writer.position,
            bundle_receipt=receipt,bundle_path=str(path),identity=identity,windows=cohort['windows']))


def process_cohort(ordinal):
    try:
        return _process_cohort(ordinal)
    except BaseException as exc:
        # Pinned helpers are loaded under temporary module names. Their custom
        # exceptions are not pickleable across a process queue; preserve the
        # failure class/message in a standard exception after candidate writes.
        raise RuntimeError(f'Cohort {ordinal}: {type(exc).__name__}: {exc}') from None


def parallel_cohorts(collection,manifest_path,bundle_root,plan,writer,output,provenance,
                     *,workers,cores,max_pending=None,status_callback=None):
    global _STATE
    checked_serial()
    if type(workers) is not int or not 1 <= workers <= 256:
        raise ValueError('Expected 1..256 materialization processes')
    cores = list(cores)
    if len(cores) != workers or len(set(cores)) != workers or any(
            type(c) is not int or c not in os.sched_getaffinity(0) for c in cores):
        raise ValueError('Every worker requires a distinct available logical CPU')
    max_pending = 2*workers if max_pending is None else max_pending
    if type(max_pending) is not int or max_pending < workers:
        raise ValueError('Pending bound must be at least the worker count')
    jobs = prepare_jobs(collection,manifest_path,bundle_root,plan,writer)
    _STATE = dict(jobs=jobs,plan=plan,directory=str(writer.directory),output=str(output),
                  names=writer.names,cohorts=writer.cohorts,strata=writer.strata)
    context = multiprocessing.get_context('fork')
    core_queue = context.Queue()
    for core in cores:
        core_queue.put(core)
    completed = 0
    submitted = 0
    next_emit = 0
    buffered = {}
    futures = {}
    started = time.monotonic()
    pool = concurrent.futures.ProcessPoolExecutor(max_workers=workers,
        mp_context=context,initializer=child_init,initargs=(core_queue,))
    try:
        while next_emit < len(jobs):
            guard_candidate(output)
            # Bound both in-flight IPC and completed out-of-order receipts.
            while submitted < len(jobs) and submitted < next_emit+max_pending:
                future = pool.submit(process_cohort,submitted)
                futures[future] = submitted
                submitted += 1
            if not futures:
                raise RuntimeError('Parallel materialization scheduler stalled')
            done,_ = concurrent.futures.wait(futures,timeout=5,
                return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                ordinal = futures.pop(future)
                receipt = future.result()
                if receipt['ordinal'] != ordinal or receipt['rows'] != 1024:
                    raise ValueError('Worker completion receipt identity/count mismatch')
                buffered[ordinal] = receipt
                completed += 1
            while next_emit in buffered:
                receipt = buffered.pop(next_emit)
                provenance.write(serial.encoded(receipt['provenance']))
                writer.position += receipt['rows']
                for source,counts in receipt['counts'].items():
                    merged = writer.counts.setdefault(source,dict(rows=0,defined=0,no_eligible=0))
                    for name,count in counts.items():
                        merged[name] += count
                next_emit += 1
            if status_callback is not None:
                status_callback(dict(status='PREPARING',rows_written=writer.position,
                    planned_rows=writer.rows,complete_fleet_cohorts=completed,
                    ordered_fleet_cohorts=next_emit,parallel_workers=workers,
                    physical_cpu_ids=cores,bounded_pending=max_pending,
                    in_flight=len(futures),buffered_receipts=len(buffered),
                    fleet_seconds=time.monotonic()-started,at=time.time()))
        if completed != len(jobs) or futures or buffered:
            raise ValueError('Parallel completion ledger mismatch')
        guard_candidate(output)
    except BaseException:
        for future in futures:
            future.cancel()
        # Running cohort validation remains bounded; wait for those checks so a
        # candidate already in memory reaches its durable inbox before exit.
        pool.shutdown(wait=True,cancel_futures=True)
        raise
    else:
        pool.shutdown(wait=True)
    finally:
        core_queue.close()
        core_queue.join_thread()
        _STATE = None
    return dict(workers=workers,physical_cpu_ids=cores,max_pending=max_pending,
                cohort_count=completed,seconds=time.monotonic()-started)


def materialize(collection_path,output,asset_root=serial.ORIGINAL_ROOT,bundle_root=None,
                *,workers=44,cores=None):
    checked_serial()
    collection_path = Path(collection_path).resolve()
    output = Path(output).resolve()
    asset_root = Path(asset_root).resolve()
    if output.exists():
        raise ValueError('Materialized output is immutable; choose a new directory')
    cores = list(range(workers)) if cores is None else list(cores)
    modules = serial.helpers()
    collection = serial.read(collection_path)
    indices = serial.selected_indices(collection)
    expected = {'source_plan_sha256':serial.PLAN_SHA,'protocol_sha256':serial.ACQUISITION_SHA,
        'training_protocol_sha256':serial.TRAINING_SHA,
        'training_protocol_shard_addendum_sha256':serial.ADDENDUM_SHA,
        'kernel_sha256':modules['label_backend'].KERNEL_SHA}
    if any(collection.get(k) != v for k,v in expected.items()):
        raise ValueError('Collection scientific provenance changed')
    plan_path = (collection_path.parent/collection['source_plan_path']).resolve()
    if serial.sha(plan_path) != serial.PLAN_SHA:
        raise ValueError('Frozen fleet plan changed')
    plan = serial.read(plan_path)
    historical_path = serial.asset_path(serial.ORIGINAL_ROOT/
        'research/near_miss_quadrillion_20260910/data/training_ready/combined_manifest.json',asset_root)
    if serial.sha(historical_path) != serial.HISTORICAL_SHA:
        raise ValueError('Historical combined manifest changed')
    historical = serial.read(historical_path)
    if historical['status'] != 'COMPLETE' or historical['complete_inputs'] != 260096 or len(historical['datasets']) != 2:
        raise ValueError('Full historical corpus required')
    rows = 260096+collection['complete_inputs']
    temporary = output.with_name('.'+output.name+'.building')
    writer = serial.Arrays(temporary,rows,modules['features47'].FEATURE_NAMES)
    started = time.monotonic()
    status_path = output.parent/'materialization_status.json'
    serial.atomic(status_path,dict(status='PREPARING',planned_rows=rows,rows_written=0,
        parallel_workers=workers,stage='historical_anchor',at=time.time()))
    try:
        guard_candidate(output)
        sources = []
        for source,dataset in enumerate(historical['datasets']):
            sources.append(serial.historical_rows(dataset,source,writer,asset_root,modules['features47']))
        last_status = [0.0]
        def status_update(value):
            if time.monotonic()-last_status[0] >= 2 or value['rows_written'] == rows:
                serial.atomic(status_path,value)
                last_status[0] = time.monotonic()
        with (temporary/'cohort_provenance.jsonl').open('wb') as provenance:
            parallel = parallel_cohorts(collection,collection_path,
                bundle_root or collection_path.parent,plan,writer,output,provenance,
                workers=workers,cores=cores,status_callback=status_update)
            provenance.flush()
            os.fsync(provenance.fileno())
        guard_candidate(output)
        arrays = writer.finish()
        guard_candidate(output)
        manifest = dict(status='COMPLETE',rows=rows,feature_names=writer.names,arrays=arrays,
            cohorts=writer.cohorts,strata=writer.strata,counts=writer.counts,
            source_manifest_path=str(collection_path),source_manifest_sha256=serial.sha(collection_path),
            source_plan_sha256=serial.PLAN_SHA,acquisition_protocol_sha256=serial.ACQUISITION_SHA,
            training_protocol_sha256=serial.TRAINING_SHA,training_addendum_sha256=serial.ADDENDUM_SHA,
            kernel_sha256=modules['label_backend'].KERNEL_SHA,helper_sha256=serial.PINS,
            materializer_sha256=serial.sha(__file__),serial_reference_sha256=SERIAL_SHA,
            parallel_materialization=parallel,historical_manifest_sha256=serial.HISTORICAL_SHA,
            historical_sources=sources,complete_fleet_cohorts=indices,source_collection=collection,
            cohort_provenance_path='cohort_provenance.jsonl',
            cohort_provenance_sha256=serial.sha(temporary/'cohort_provenance.jsonl'),
            all_nulls_retained=True,
            family_encoding='SHA256 of canonical normalized a:b:c, without source namespace; undefined family is empty bytes.',
            fold_encoding={'0':'train','1':'validation','2':'test'},
            source_encoding={'0':'historical_spatial','1':'historical_quadrillion','2':'fleet'},
            label_scope='Exact target-relative closeness; no candidate is encoded as a finite target.',
            coverage_credit=False,seconds=time.monotonic()-started,at=time.time())
        serial.atomic(temporary/'manifest.json',manifest)
        guard_candidate(output)
        os.rename(temporary,output)
        fd = os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        serial.atomic(status_path,dict(status='COMPLETE',rows=rows,
            manifest_path=str(output/'manifest.json'),manifest_sha256=serial.sha(output/'manifest.json'),
            seconds=manifest['seconds'],parallel_workers=workers,at=time.time()))
        return manifest
    except BaseException as exc:
        serial.atomic(status_path,dict(status='HOLD',error=type(exc).__name__+': '+str(exc),
            rows_written=writer.position,planned_rows=rows,parallel_workers=workers,at=time.time()))
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--collection-manifest',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--asset-root',type=Path,default=serial.ORIGINAL_ROOT)
    p.add_argument('--bundle-root',type=Path)
    p.add_argument('--workers',type=int,default=44)
    p.add_argument('--cores',help='Comma-separated distinct logical CPUs, one per physical core')
    args = p.parse_args()
    cores = [int(v) for v in args.cores.split(',')] if args.cores else None
    result = materialize(args.collection_manifest,args.output_dir,args.asset_root,args.bundle_root,
        workers=args.workers,cores=cores)
    print(json.dumps(dict(status=result['status'],rows=result['rows'],seconds=result['seconds'],
                         workers=args.workers)),flush=True)


if __name__ == '__main__':
    main()
