#!/usr/bin/env python3
"""One guarded 24-to-44-worker migration; never creates a fresh time window.

Stop the window service gracefully, install the display-only new window source,
then run this helper. It takes the window lock, validates every existing source
pin, and changes only config.cpus and config.window_source_sha256. Queue DBs,
receipts, manifests, cursors, counters, start time and deadline are untouched.
"""
import argparse
import copy
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import time

OLD_SOURCE_SHA256 = 'd0a6061864cf15f9d4232fda8a97097ce977a09567eb4baba41a23858a096e3b'
OLD_CPUS = list(range(4, 16)) + list(range(26, 38))
NEW_CPUS = list(range(44))
OLD_HOST = "host='Z840 · 24 physical CPU workers'"
NEW_HOST = "host=f'Z840 · {len(args.cpus)} CPU workers'"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def cpu_list(value):
    result = []
    for part in value.split(','):
        if '-' in part:
            lo, hi = map(int, part.split('-'))
            result.extend(range(lo, hi + 1))
        else:
            result.append(int(part))
    if not result or len(set(result)) != len(result):
        raise ValueError('distinct CPU ids required')
    return result


def encoded(value):
    return (json.dumps(value, sort_keys=True) + '\n').encode()


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def archive(path, data):
    # Exclusive creation: an earlier migration artifact can never be overwritten.
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o444)
    sync_directory(path.parent)


def migrate(base, requested_cpus, dry_run=False):
    base = Path(base).resolve()
    folder = base / 'window12h'
    if not folder.is_dir():
        raise ValueError('existing window12h directory required')
    if requested_cpus != NEW_CPUS:
        raise ValueError('this audited migration only permits physical CPU ids 0-43')
    lock = (folder / 'window.lock').open('a')
    try:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError('window is live/locked; stop it gracefully first') from exc
        state_path = folder / 'WINDOW_STATE.json'
        before_bytes = state_path.read_bytes()
        before = json.loads(before_bytes)
        if before.get('status') != 'PAUSED':
            raise ValueError('only a gracefully PAUSED window may be migrated')
        config = before['config']
        if config.get('cpus') != OLD_CPUS or config.get('window_source_sha256') != OLD_SOURCE_SHA256:
            raise ValueError('expected exact original 24-core configuration/source pin')
        if not (0 < int(before['started_epoch_ns']) < int(before['deadline_epoch_ns'])):
            raise ValueError('invalid original absolute start/deadline')
        paths = {
            'queue_runner.py': base / 'source/queue_runner.py',
            'certified_edge_counts.py': base / 'source/certified_edge_counts.py',
            'stream_jobs.py': base / 'source/stream_jobs.py',
            'balanced_native_t1': base / 'bin/balanced_native_t1',
        }
        actual_pins = {name: file_hash(path) for name, path in paths.items()}
        if actual_pins != config['source_hashes']:
            raise ValueError('native/queue/counter/stream source pin mismatch')
        first_plan = base / 'plans/Z840_61_PLAN.json'
        if file_hash(first_plan) != config['first_plan_sha256']:
            raise ValueError('frozen first-plan hash mismatch')
        if before.get('active'):
            active = before['active']
            if file_hash(Path(active['plan'])) != active['plan_sha256']:
                raise ValueError('active manifest hash mismatch')
            # A child queue still alive after an abnormal parent stop is unsafe.
            controller_lock = Path(active['folder']) / 'controller.lock'
            if controller_lock.exists():
                with controller_lock.open('a') as queue_lock:
                    try:
                        fcntl.flock(queue_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError as exc:
                        raise ValueError('active queue is still live/locked') from exc
        source_bytes = (base / 'source/window_runner.py').read_bytes()
        source = source_bytes.decode()
        if source.count(NEW_HOST) != 1 or OLD_HOST in source:
            raise ValueError('expected one dynamic worker display replacement')
        old_source = source.replace(NEW_HOST, OLD_HOST).encode()
        if digest(old_source) != OLD_SOURCE_SHA256:
            raise ValueError('window change is not exactly the audited display-only edit')
        after = copy.deepcopy(before)
        after['config']['cpus'] = requested_cpus
        after['config']['window_source_sha256'] = digest(source_bytes)
        # Explicit whole-object check: no hidden clock/cursor/counter adjustment.
        restored = copy.deepcopy(after)
        restored['config']['cpus'] = OLD_CPUS
        restored['config']['window_source_sha256'] = OLD_SOURCE_SHA256
        if restored != before:
            raise AssertionError('unexpected state mutation')
        after_bytes = encoded(after)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + f'-{time.time_ns()}-{os.getpid()}'
        prefix = folder / ('CPU_MIGRATION_' + stamp)
        result = dict(
            status='VALIDATED_DRY_RUN' if dry_run else 'COMMITTED',
            changed_fields=['config.cpus', 'config.window_source_sha256'],
            old_cpus=OLD_CPUS, new_cpus=requested_cpus,
            before_state_sha256=digest(before_bytes), after_state_sha256=digest(after_bytes),
            old_window_source_sha256=OLD_SOURCE_SHA256, new_window_source_sha256=digest(source_bytes),
            source_hashes_unchanged=actual_pins,
            started_epoch_ns=before['started_epoch_ns'], deadline_epoch_ns=before['deadline_epoch_ns'],
            stage_index=before['stage_index'], cursor=before['cursor'], batch_serial=before['batch_serial'],
            all_other_state_fields_unchanged=True, databases_and_receipts_not_modified=True,
            before_state_archive=str(prefix) + '.before.json',
            after_state_archive=str(prefix) + '.after.json',
            old_source_archive=str(prefix) + '.old_window_runner.py',
            record=str(prefix) + '.record.json',
        )
        if dry_run:
            return result
        archive(Path(result['before_state_archive']), before_bytes)
        archive(Path(result['after_state_archive']), after_bytes)
        archive(Path(result['old_source_archive']), old_source)
        # Durable prepared record permits reconciliation after power loss between
        # the atomic state replacement and the final commit receipt.
        archive(Path(str(prefix) + '.prepared.json'), encoded(dict(result, status='PREPARED')))
        temporary = Path(str(prefix) + '.state.tmp')
        with temporary.open('xb') as stream:
            stream.write(after_bytes)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, state_path)
        sync_directory(folder)
        archive(Path(result['record']), encoded(result))
        return result
    finally:
        lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--cpus', type=cpu_list, required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    print(json.dumps(migrate(args.base, args.cpus, args.dry_run), sort_keys=True))


if __name__ == '__main__':
    main()
