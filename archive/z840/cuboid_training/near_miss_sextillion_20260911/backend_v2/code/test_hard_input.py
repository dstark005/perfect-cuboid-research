#!/usr/bin/env python3
"""Full native GPU run of an original capacity-held input; no coverage receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import time

import label_backend as backend

BASE = Path(__file__).resolve().parents[1]
STAGE = BASE.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--x', type=int, required=True)
    parser.add_argument('--binary', type=Path, default=STAGE/'bin/exact_nearmiss_sm70')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    preflight = backend.preflight(args.x)
    backend.durable_json(args.output_dir/'preflight.json', preflight)
    if preflight['status'] != 'READY':
        raise RuntimeError('Original input remains held: '+str(preflight))
    prepared = backend.prepare(args.x)
    preparation_seconds = time.monotonic()-start
    backend.durable_json(args.output_dir/'STATUS.json', dict(phase='NATIVE_GPU', x=str(args.x),
                         partners=len(prepared['partners']), pairs=preflight['pairs']))
    def candidate(x, result):
        payload = dict(x=str(x), result=result, origin='original_capacity_held_input_control',
                       status='PENDING_INDEPENDENT_VERIFICATION', coverage_credit=False)
        backend.preserve_candidate(args.output_dir, x, result)
        try:
            backend.durable_json(STAGE/'CANDIDATE_HALT.json', payload)
        finally:
            backend.durable_json(args.output_dir/'CANDIDATE_FOUND.json', payload)
        raise backend.CandidateFound(x, result)
    answer = backend.run_native([prepared], args.binary, 'gpu', candidate_callback=candidate,
                                context_dir=args.output_dir/'native_contexts')
    native = answer['inputs'][0]
    backend.verify_zero(prepared, native, candidate)
    result = backend.annotate(prepared, native, candidate)
    assert result['complete'] and result['counts']['pairs_processed'] == preflight['pairs']
    assert result['limits']['pair_cap'] == backend.NATIVE_PAIR_CAP
    backend.durable_json(args.output_dir/'native.json', answer)
    backend.durable_json(args.output_dir/'result.json', result)
    report = dict(status='PASS', x=str(args.x), partners=preflight['partners'],
                  pairs=preflight['pairs'], comparisons=result['counts']['target_comparisons'],
                  candidate_count=len(result['verified_candidates']), exact_zero_comparisons=native['zero_comparisons'],
                  preparation_seconds=preparation_seconds, elapsed_seconds=time.monotonic()-start,
                  native_timings_ms=answer['timings_ms'], device=answer['device'],
                  device_memory_bytes=answer['device_memory_bytes'],
                  exact_returned_witnesses_verified=True, full_independent_cpu_scan=False,
                  kernel_sha256=backend.KERNEL_SHA,
                  adapter_sha256=hashlib.sha256(Path(backend.__file__).read_bytes()).hexdigest(),
                  binary_sha256=hashlib.sha256(args.binary.read_bytes()).hexdigest(),
                  scope='Original held input evaluated completely by unchanged exact GPU engine; operational-cap recovery control only, not original-cohort completion credit.')
    backend.durable_json(args.output_dir/'RESULT.json', report)
    backend.durable_json(args.output_dir/'STATUS.json', dict(phase='COMPLETE', x=str(args.x)))
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
