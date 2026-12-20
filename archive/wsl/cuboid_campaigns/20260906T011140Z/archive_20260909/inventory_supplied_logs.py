#!/usr/bin/env python3
"""Bounded read-only log checks for a supplied final-receipt inventory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time


def audit(rows, base):
    assert len(rows) <= 50000
    available, missing = [], []
    for r in rows:
        p = Path(r['path'])
        assert p.is_relative_to(base) and 'private' not in p.parts
        if p.is_file():
            available.append((r, p.stat().st_size))
        else:
            missing.append({'job_id': r['job_id'], 'path': r['path']})
    total = sum(size for _, size in available)
    assert total <= 1 << 30, 'full log check exceeds1GiB I/O bound'
    start = time.monotonic()
    mismatches = []
    for row, _ in available:
        h = hashlib.sha256()
        with Path(row['path']).open('rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
        if h.hexdigest() != row['sha256']:
            mismatches.append({'job_id': row['job_id'], 'actual_sha256': h.hexdigest()})
    return {'status': 'PASS' if not mismatches else 'HASH_MISMATCH',
            'expected_files': len(rows), 'available_files': len(available),
            'available_bytes': total, 'hash_checked_files': len(available),
            'missing_files': missing, 'hash_mismatches': mismatches,
            'hash_seconds': time.monotonic() - start,
            'source_files_modified': False, 'private_configs_read': False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('inventory', type=Path)
    p.add_argument('base', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    assert os.sched_getaffinity(0) == {0} and os.getpriority(os.PRIO_PROCESS, 0) == 19
    os.umask(0o077)
    result = audit(json.loads(a.inventory.read_text()), a.base)
    with a.output.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
