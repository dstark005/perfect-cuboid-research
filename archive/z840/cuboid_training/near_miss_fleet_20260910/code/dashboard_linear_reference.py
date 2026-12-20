#!/usr/bin/env python3
"""Read-only same-fold ridge references for the live fleet NN dashboard.

Only this sidecar's output is mutable. No training, model, protocol, or input
artifact is changed. CPU-only; uses the running trainer's exact functions and
saved train/validation row IDs, never test predictions or labels for selection.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import threading
import time

BASE = Path(__file__).resolve().parents[1]
EXPECTED_DRIVER_SHA = 'b46b7f717842daf4e44b7ef21d75df415253ea8d6b3df92e4cb96cb34e981da6'


def read(path):
    return json.loads(Path(path).read_text())


def checked(path, expected, digest):
    actual = digest(path)
    if actual != expected:
        raise ValueError('Pinned artifact changed: ' + str(path))
    return actual


def array_from_ref(directory, ref, np, digest):
    path = Path(ref['path'])
    path = path if path.is_absolute() else Path(directory) / path
    checked(path, ref['sha256'], digest)
    array = np.load(path, mmap_mode='r', allow_pickle=False)
    if list(array.shape) != ref['shape'] or array.dtype != np.dtype(ref['dtype']):
        raise ValueError('Array shape/dtype mismatch: ' + str(path))
    return array


def compute(args):
    # Keep each BLAS reduction identical to the active run; independent arms
    # run concurrently on separate available physical cores.
    for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
                'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
        os.environ[key] = '1'
    import numpy as np
    import train_streamed as trainer

    started = time.monotonic()
    output = args.output
    result = dict(schema_version=1, status='COMPUTING', started_at=trainer.now(),
                  arms={}, coverage_credit=False, phase='VERIFYING_READ_ONLY_INPUTS',
                  note='Same fleet validation rows as the NN; validation is for monitoring and model selection, not the final independent test.')
    lock = threading.Lock()

    def publish(**fields):
        with lock:
            result.update(fields)
            result['at'] = trainer.now()
            trainer.atomic(output, result)

    publish()
    try:
        checked(BASE / 'code/train_streamed.py', EXPECTED_DRIVER_SHA, trainer.digest)
        freeze = read(args.models / 'input_freeze.json')
        run = read(args.models / 'run.json')
        if freeze['driver_sha256'] != EXPECTED_DRIVER_SHA or run['driver_sha256'] != EXPECTED_DRIVER_SHA:
            raise ValueError('Active model uses another trainer')
        checked(args.dataset, freeze['dataset_manifest_sha256'], trainer.digest)
        checked(args.models / 'splits.json', freeze['splits_sha256'], trainer.digest)
        checked(BASE / 'audit/training_protocol.json', trainer.PROTOCOL_SHA, trainer.digest)
        checked(BASE / 'audit/training_protocol_shard_addendum.json', trainer.ADDENDUM_SHA, trainer.digest)
        if run['dataset_manifest_sha256'] != freeze['dataset_manifest_sha256']:
            raise ValueError('Run/input freeze mismatch')
        if run['versions']['numpy'] != np.__version__ or run['versions']['python'] != platform.python_version():
            raise ValueError('Sidecar numeric/Python versions differ from active model')
        manifest = read(args.dataset)
        splits = read(args.models / 'splits.json')
        protocol = read(BASE / 'audit/training_protocol.json')
        if manifest['status'] != 'COMPLETE' or splits['status'] != 'COMPLETE':
            raise ValueError('Incomplete numeric data or split')
        if manifest['training_protocol_sha256'] != trainer.PROTOCOL_SHA or manifest['training_addendum_sha256'] != trainer.ADDENDUM_SHA:
            raise ValueError('Dataset training protocol mismatch')
        # All bytes are hashed, but only saved training/validation rows are
        # interpreted numerically; no test-index file is opened.
        arrays = {name: array_from_ref(args.dataset.parent, manifest['arrays'][name], np, trainer.digest)
                  for name in ('features', 'target', 'cohort', 'stratum')}
        train_all = array_from_ref(args.models, splits['arrays']['train'], np, trainer.digest)
        validation = array_from_ref(args.models, splits['arrays']['fleet_validation'], np, trainer.digest)
        if np.intersect1d(train_all, validation).size:
            raise ValueError('Train/validation overlap')
        for indices in (train_all, validation):
            if not len(indices) or indices[0] < 0 or indices[-1] >= manifest['rows'] or not (np.diff(indices) > 0).all():
                raise ValueError('Invalid saved split indices')
        if not np.isfinite(arrays['target'][validation]).all() or not np.isfinite(arrays['target'][train_all]).all():
            raise ValueError('Undefined labels in saved split')
        lookup = {int(c['code']): c for c in manifest['cohorts']}
        y = np.asarray(arrays['target'][validation])
        strata = np.asarray(arrays['stratum'][validation])
        provenance = dict(
            driver_sha256=EXPECTED_DRIVER_SHA,
            helper_sha256=trainer.digest(__file__),
            dataset_manifest_sha256=freeze['dataset_manifest_sha256'],
            splits_sha256=freeze['splits_sha256'],
            train_split_sha256=splits['arrays']['train']['sha256'],
            validation_split_sha256=splits['arrays']['fleet_validation']['sha256'],
            protocol_sha256=trainer.PROTOCOL_SHA, addendum_sha256=trainer.ADDENDUM_SHA,
            training_invocation=run['training_invocation'],
            versions=dict(python=platform.python_version(), numpy=np.__version__),
            blas_threads_per_arm=1, active_run_blas_threads=1,
            arm_cpu_cores=args.cores, validation_rows=len(validation),
            method='Frozen trainer cohort_subset, normalizer, ridge_models, baseline_predict, macro_top_mean.',
            numerical_policy='Same NumPy/Python versions and single-threaded BLAS reductions as active run. Official saved baseline values take precedence when available.',
            test_rows_used=0,
        )
        publish(provenance=provenance, phase='COMPUTING_REFERENCES')

        def one_fraction(arm, core):
            os.sched_setaffinity(0, {core})
            begin = time.monotonic()
            train = trainer.cohort_subset(train_all, arm['fraction'], arrays, lookup, protocol['protocol_id'], np)
            norm = trainer.normalizer(arrays, train, np)
            baseline = trainer.ridge_models(arrays, train, validation, norm, manifest['feature_names'], np)
            arm_result = dict(status='COMPUTING_RANK', fraction=arm['fraction'],
                              training_rows=len(train), validation_rows=len(validation),
                              baseline_source='recomputed_with_frozen_trainer_functions',
                              train_indices_raw_int64_sha256=hashlib.sha256(train.tobytes()).hexdigest(),
                              normalizer_sha256=hashlib.sha256(json.dumps(norm, sort_keys=True, allow_nan=False).encode()).hexdigest(),
                              baseline_models=baseline, baselines={})
            for label, spec in baseline.items():
                if spec['kind'] == 'ridge':
                    mse = spec['validation_mse']
                else:
                    mse = float(np.mean((y - spec['value']) ** 2))
                arm_result['baselines'][label] = dict(validation_mse=mse, validation_rmse=math.sqrt(mse),
                                                      validation_macro_top5_mean=None,
                                                      alpha=spec.get('alpha'))
            with lock:
                result['arms'][arm['id']] = arm_result
            publish()
            for label, spec in baseline.items():
                pred = trainer.baseline_predict(spec, arrays, validation, norm, np)
                rank = trainer.macro_top_mean(y, pred, strata, np)
                with lock:
                    arm_result['baselines'][label]['validation_macro_top5_mean'] = rank
                publish()
            with lock:
                arm_result.update(status='COMPLETE', seconds=time.monotonic() - begin)
            publish()
            return arm['id'], arm_result

        unique = [arm for arm in protocol['modeling']['arms'] if arm['id'] != 'tail_full']
        with ThreadPoolExecutor(max_workers=min(len(args.cores), len(unique))) as pool:
            futures = [pool.submit(one_fraction, arm, args.cores[i % len(args.cores)]) for i, arm in enumerate(unique)]
            for future in as_completed(futures):
                name, arm_result = future.result()
                if name == 'mse_full':
                    with lock:
                        result['arms']['tail_full'] = dict(arm_result, identical_reference_to='mse_full')
                    publish()
        checked(args.dataset, freeze['dataset_manifest_sha256'], trainer.digest)
        checked(args.models / 'splits.json', freeze['splits_sha256'], trainer.digest)
        checked(BASE / 'code/train_streamed.py', EXPECTED_DRIVER_SHA, trainer.digest)
        publish(status='COMPLETE', phase='COMPLETE', completed_at=trainer.now(), seconds=time.monotonic() - started)
        return result
    except BaseException as exc:
        publish(status='HOLD', error=type(exc).__name__ + ': ' + str(exc), seconds=time.monotonic() - started)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=BASE / 'work/numeric/manifest.json')
    parser.add_argument('--models', type=Path, default=BASE / 'models/fleet_run_001')
    parser.add_argument('--output', type=Path, default=BASE / 'work/dashboard/linear_reference.json')
    parser.add_argument('--cores', default='36,37,38')
    args = parser.parse_args()
    args.cores = [int(v) for v in args.cores.split(',')]
    if not args.cores or len(set(args.cores)) != len(args.cores) or not set(args.cores) <= os.sched_getaffinity(0):
        raise ValueError('Unavailable or duplicate sidecar CPU cores')
    result = compute(args)
    print(json.dumps(dict(status=result['status'], seconds=result['seconds'], output=str(args.output))), flush=True)


if __name__ == '__main__':
    main()
