#!/usr/bin/env python3
"""CPU-only native admission, old-label identity, and fresh-spawn controls."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
STAGE = BASE.parent
sys.path.insert(0, str(STAGE/'code'))
import packed_worker_v2 as entry
b = entry.label_backend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert Path(b.__file__).resolve() == BASE/'code/label_backend.py'
    assert entry.packed_worker.Worker.__module__ == 'packed_worker'
    assert b.OPTIONS['pair_cap'] == 10**10
    assert b.NATIVE_PAIR_CAP == 499999500000
    assert hashlib.sha256((STAGE/'code/matson_math_fleet.py').read_bytes()).hexdigest() == b.KERNEL_SHA
    assert (STAGE/'code/matson_math_fleet.py').read_bytes() == b.KERNEL_PATH.read_bytes()
    old_path = STAGE/'code/label_backend.py'
    spec = importlib.util.spec_from_file_location('preserved_adapter_v1', old_path)
    old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    xs = [3, 5, 15, 21, 45, 105, 315, 25025, 10**12+1,
          6*10**21+1, 7*10**21-1, (1 << 73)-1]
    with tempfile.TemporaryDirectory() as tmp:
        got = b.evaluate_batch(xs, 'native_cpu', binary=STAGE/'bin/exact_nearmiss_sm86',
                               workers=1, context_dir=tmp)
    expected = [old.oracle(x) for x in xs]
    assert [b.semantic(row) for row in got] == [old.semantic(row) for row in expected]
    hard = [4404554325575396433441, 1078440327400163323365]
    # Spawn executes this file and the production entry import in each child.
    # Old adapter resolution would return pair-cap HOLD for both original cases.
    spawned = b.pool_map(b.preflight, hard, workers=2)
    old_holds = [old.preflight(x) for x in hard]
    assert all(row['status'] == 'READY' for row in spawned)
    assert all(row['status'] == 'HOLD' and row['hold_reasons'] == ['pair_cap'] for row in old_holds)
    assert [row['pairs'] for row in spawned] == [10896053631, 30266979666]
    assert [row['partners'] for row in spawned] == [147622, 246037]
    assert all(row['kernel_sha256'] == b.KERNEL_SHA and not row['labels_computed']
               and not row['selection_changed'] for row in spawned)
    for row in spawned:
        n = row['partners']; pairs = row['pairs']
        # Isolated output-metadata fixture only: no label/cuboid result claimed.
        fixture = b.base_result(dict(x=int(row['x']), partners=[None]*n, factors=row['factors']),
                dict(n=n, pairs_processed=pairs, target_comparisons=pairs, threshold_comparisons=0),
                b.kernel()._Budget(1))
        assert fixture['limits']['pair_cap'] == b.NATIVE_PAIR_CAP
    factors = {p: 1 for p in (3,5,7,11,13,17,19,23,29,31,37,41,43,47)}
    oversized = b.preflight(math.prod(factors))
    assert oversized['status'] == 'HOLD' and 'partner_cap' in oversized['hold_reasons']
    assert not oversized['selection_changed'] and not oversized['labels_computed']
    capped = b.preflight(hard[0], max_work_bytes=1)
    assert capped['status'] == 'HOLD' and 'native_work_memory_cap' in capped['hold_reasons']
    # Residue ownership proof sampled at large and boundary IDs, using exact
    # Python integers independently of the native binary.
    for n in (0, 1, 2, 147622, 246037, 1000000):
        pairs = n*(n-1)//2
        blocks = min((pairs+127)//128, 4096)
        if not pairs: continue
        stride = blocks*128
        for pair in {0, pairs-1, pairs//2, min(pairs-1, stride), min(pairs-1, (1 << 32)+1)}:
            k, remainder = divmod(pair, stride)
            block, lane = divmod(remainder, 128)
            assert 0 <= block < blocks and 0 <= lane < 128
            assert block*128+lane+k*stride == pair
        assert 2*pairs < 1 << 64 and pairs+stride < 1 << 64
    report = dict(status='PASS', cpu_only=True, gpu_calls=0,
                  scope='Native admission and isolated metadata/spawn controls; no collection completion credit.',
                  unchanged_low_domain_labels=len(xs), original_hard_inputs=spawned,
                  old_adapter_rejects_original_hard_inputs=True, fresh_spawn_selects_v2=True,
                  truthful_large_result_limit=True, unchanged_python_oracle_limit=True,
                  partner_hold_preserved=True, memory_hold_preserved=True,
                  large_pair_id_ownership_controls=True,
                  native_pair_cap=b.NATIVE_PAIR_CAP, kernel_sha256=b.KERNEL_SHA,
                  adapter_sha256=hashlib.sha256(Path(b.__file__).read_bytes()).hexdigest(),
                  entry_sha256=hashlib.sha256(Path(entry.__file__).read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
