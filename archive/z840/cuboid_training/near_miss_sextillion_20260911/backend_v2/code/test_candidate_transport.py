#!/usr/bin/env python3
"""Bounded CPU-only adapter controls; never invokes the GPU mode."""
import argparse
import copy
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import label_backend as b


def response(prepared, oracle):
    inverse = {p[0]: i for i, p in enumerate(prepared['partners'])}
    def indices(record):
        return None if record is None else [inverse[int(record[k])] for k in ('y', 'z', 'c')]
    counts = oracle['counts']
    return dict(n=len(prepared['partners']), pairs_processed=counts['pairs_processed'],
        target_comparisons=counts['target_comparisons'], threshold_comparisons=counts['threshold_comparisons'],
        **{field: indices(oracle['best_by_metric'][name]) for name, field in b.METRICS.items()},
        top=[indices(r) for r in oracle['records']], zero=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    xs = [3, 5, 7, 15, 21, 45, 105, 945, 25025]
    prepared = [b.prepare(x) for x in xs]
    oracles = [b.oracle(x) for x in xs]
    answers = [response(p, r) for p, r in zip(prepared, oracles)]
    for p, r, answer in zip(prepared, oracles, answers):
        assert b.semantic_sha(b.annotate(p, answer)) == b.semantic_sha(r)
    # Any later batch zero channel is inspected before ordinary annotation.
    calls = []
    def detect(prep, native, callback):
        calls.append(('zero_check', prep['x']))
        if prep['x'] == 7:
            raise RuntimeError('SYNTHETIC_ZERO_CHANNEL_STOP')
    with patch.object(b, 'run_native', return_value={'schema_version': 1, 'inputs': answers[:3]}), patch.object(b, 'verify_zero', detect), patch.object(b, 'annotate', side_effect=lambda *a: calls.append(('ordinary', a[0]['x']))):
        try:
            b.evaluate_batch(xs[:3], 'native_cpu', binary='/not-executed', workers=1)
            raise AssertionError('synthetic stop was not propagated')
        except RuntimeError as exc:
            assert str(exc) == 'SYNTHETIC_ZERO_CHANNEL_STOP'
    assert calls == [('zero_check', 3), ('zero_check', 5), ('zero_check', 7)]
    invalid = dict(answers[-1], zero=answers[-1]['best_relative'])
    try:
        b.verify_zero(prepared[-1], invalid, None)
        raise AssertionError('nonzero residual accepted as exact match')
    except ArithmeticError:
        pass
    # A synthetic oracle flag tests storage/ordering only; it is never sent to
    # the real mathematical verifier or any production alert destination.
    candidate_calls = []
    synthetic = dict(synthetic_test_only=True, complete=False, status='CANDIDATE_FOUND',
                     verified_candidates=[dict(status='SYNTHETIC_NOT_A_CUBOID', edges=['3', '4', '5'])])
    with tempfile.TemporaryDirectory(prefix='adapter-candidate-control-') as temporary:
        with patch.object(b, 'oracle', side_effect=[copy.deepcopy(synthetic), AssertionError('later input was evaluated')]) as mocked:
            try:
                b.evaluate_batch([3, 5], 'python', workers=1, context_dir=temporary,
                    candidate_callback=lambda x, r: candidate_calls.append((x, r['synthetic_test_only'])))
                raise AssertionError('candidate did not stop sequential batch')
            except b.CandidateFound:
                pass
            assert mocked.call_count == 1 and candidate_calls == [(3, True)]
            assert len(list((Path(temporary) / 'candidate_inbox').glob('*.json'))) == 1
    # Even failure to write an ordinary native stderr log must not hide a
    # streamed zero warning. The verifier is mocked: no cuboid is fabricated.
    with tempfile.TemporaryDirectory(prefix='adapter-warning-control-') as temporary:
        executable = Path(temporary) / 'fake-native'
        executable.write_text('#!/usr/bin/env python3\nimport sys,time\nprint("UNVERIFIED_ZERO_INPUT input=0 i=0 j=1 k=2",file=sys.stderr,flush=True)\ntime.sleep(30)\n')
        executable.chmod(0o700)
        original_open = Path.open
        class BrokenLog:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def write(self, line): raise OSError('SYNTHETIC_LOG_FAILURE')
        def opened(path, *args, **kwargs):
            return BrokenLog() if path.name == 'stderr.log' else original_open(path, *args, **kwargs)
        warnings = []
        def found(prep, indices, callback):
            warnings.append(indices)
            raise RuntimeError('SYNTHETIC_WARNING_VERIFIED')
        with patch.object(Path, 'open', opened), patch.object(b, 'verify_warning', found):
            try:
                b.run_native([prepared[-1]], executable, 'native_cpu', context_dir=temporary)
                raise AssertionError('warning did not stop batch')
            except RuntimeError as exc:
                assert str(exc) == 'SYNTHETIC_WARNING_VERIFIED'
        assert warnings == [(0, 1, 2)]
    native_checked = 0
    if args.binary:
        result = b.run_native(prepared, args.binary, 'native_cpu', cpu_threads=1)
        for p, expected, row in zip(prepared, oracles, result['inputs']):
            assert b.semantic_sha(b.annotate(p, row)) == b.semantic_sha(expected), p['x']
            native_checked += 1
    out = dict(status='PASS', cpu_only=True, gpu_calls=0, real_candidate_alerts=0,
        source_compatible_annotation_cases=len(xs), native_cases=native_checked,
        batch_candidate_before_annotation=True, bogus_zero_rejected=True,
        sequential_oracle_candidate_before_later_input=True, warning_callback_survives_log_failure=True,
        kernel_sha256=b.KERNEL_SHA,
        adapter_sha256=b.hashlib.sha256(Path(b.__file__).read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
