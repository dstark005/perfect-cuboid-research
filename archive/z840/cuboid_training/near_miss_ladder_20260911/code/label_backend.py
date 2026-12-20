#!/usr/bin/env python3
"""Exact Matson label adapter: Python oracle, native CPU, or CUDA batch engine.

This module never changes search services or imports a GPU library. Only an
explicit backend='gpu' call invokes CUDA through the supplied native binary.
Candidates are delivered to the caller's durable callback before ordinary
results are returned. The frozen reference module is imported read-only.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
import gzip
import hashlib
import importlib.util
import json
import math
import multiprocessing
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
KERNEL_PATH = BASE / 'code/matson_math_fleet.py'
KERNEL_SHA = 'ef90bf11232b6d7e755b5e49d13d3469a8125b9e563abc0a9b3c7398d8d1f965'
OPTIONS = dict(pair_cap=10**10, partner_cap=10**6, time_budget_s=1e9, top_k=3, msb_min_percent=60)
# The Python oracle retains its frozen operation limit. Native pair IDs and
# counters already cover every pair allowed by the unchanged partner bound.
NATIVE_PAIR_CAP = OPTIONS['partner_cap'] * (OPTIONS['partner_cap'] - 1) // 2
SCOPE = 'topK nearest-on-each-side comparisons only; NOT all threshold-passing triples; no interval credit'
METRICS = {'absolute_residual': 'best_absolute', 'relative_fracT': 'best_relative', 'msb_fraction': 'best_msb'}
MAX_WORK_BYTES = 1 << 30
_KERNEL = None


def kernel():
    global _KERNEL
    if _KERNEL is None:
        if hashlib.sha256(KERNEL_PATH.read_bytes()).hexdigest() != KERNEL_SHA:
            raise ValueError('pinned exact kernel hash mismatch')
        spec = importlib.util.spec_from_file_location('acceleration_pinned_matson', KERNEL_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _KERNEL = module
    return _KERNEL


class CandidateFound(RuntimeError):
    def __init__(self, x, result):
        super().__init__('exact candidate requires independent verification; batch stopped')
        self.x, self.result = x, result


def announce(x, result, callback):
    if result.get('verified_candidates'):
        if callback is not None:
            callback(x, result)
        raise CandidateFound(x, result)


def durable_json(path, value):
    raw = (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(raw); handle.flush(); os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)


def preserve_candidate(context_dir, x, result):
    payload = dict(x=str(x), kernel_sha256=KERNEL_SHA, result=result,
                   status='PENDING_INDEPENDENT_VERIFICATION', coverage_credit=False)
    ident = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    try:
        durable_json(Path(context_dir) / 'candidate_inbox' / (ident + '.json'), payload)
    except Exception as exc:
        # Persistence failure must never prevent the caller's independent
        # candidate route from trying another destination.
        print('URGENT_ADAPTER_CANDIDATE_PERSISTENCE_FAILURE ' + json.dumps(dict(error=str(exc), payload=payload)),
              file=sys.stderr, flush=True)


def initialize(core_queue=None):
    if core_queue is not None:
        os.sched_setaffinity(0, {core_queue.get()})
    kernel()


def pool_map(function, values, workers, cores=None):
    if workers == 1:
        return [function(value) for value in values]
    context = multiprocessing.get_context('spawn')
    queue = None
    if cores:
        if len(cores) < workers:
            raise ValueError('one configured CPU affinity per worker is required')
        queue = context.Queue()
        for core in cores[:workers]:
            queue.put(core)
    with ProcessPoolExecutor(max_workers=workers, mp_context=context,
                             initializer=initialize, initargs=(queue,)) as executor:
        return list(executor.map(function, values, chunksize=1))


class CapacityHold(ValueError):
    """Selected input remains unlabelled and must never be redrawn as easy data."""
    def __init__(self, report):
        self.report=report
        super().__init__(report)

    def __str__(self):
        return 'selected input requires HOLD: '+','.join(self.report['hold_reasons'])


def capacity_summary(x, factors, max_work_bytes=MAX_WORK_BYTES):
    if type(max_work_bytes) is not int or max_work_bytes<=0:
        raise ValueError('positive integer max_work_bytes required')
    tau=math.prod(2*e+1 for e in factors.values());n=(tau-1)//2;pairs=n*(n-1)//2
    blocks=min((pairs+127)//128,4096)
    # Native static_assert pins sizeof(Input)=32, State=120, Work=16.
    work_bytes=68*n+152+136*blocks
    reasons=[]
    if n>OPTIONS['partner_cap']:reasons.append('partner_cap')
    if pairs>NATIVE_PAIR_CAP:reasons.append('pair_cap')
    if blocks>0x7fffffff:reasons.append('native_launch_cap')
    if work_bytes>max_work_bytes:reasons.append('native_work_memory_cap')
    return dict(x=str(x),status='HOLD' if reasons else 'READY',factors=factors,
        tau_x_squared=tau,partners=n,pairs=pairs,native_blocks=blocks,
        native_work_bytes=work_bytes,max_work_bytes=max_work_bytes,hold_reasons=reasons,
        kernel_sha256=KERNEL_SHA,labels_computed=False,selection_changed=False)


def preflight(x, max_work_bytes=MAX_WORK_BYTES):
    """Factor one already selected x without enumerating partners or pair labels.

    READY is only a resource estimate, never a mathematical search result.
    Factor/capacity failures remain HOLD with their original selected identity.
    Sum native_work_bytes to size a batch; each input contributes its overhead.
    """
    m=kernel();m._validate(x,OPTIONS['pair_cap'],OPTIONS['partner_cap'],OPTIONS['time_budget_s'],OPTIONS['top_k'],60)
    budget=m._Budget(OPTIONS['time_budget_s'])
    try:
        factors=m._factor(x,budget);result=capacity_summary(x,factors,max_work_bytes)
    except (m._Limit,ArithmeticError) as exc:
        result=dict(x=str(x),status='HOLD',factors=None,hold_reasons=['factorization_failed'],
            error=type(exc).__name__+': '+str(exc),kernel_sha256=KERNEL_SHA,
            labels_computed=False,selection_changed=False)
    result.update(factor_iteration_ticks=budget.ops,factor_cpu_seconds=m._CPU_CLOCK()-budget.cpu0,
        factor_wall_seconds=time.monotonic()-budget.wall0)
    return result


def prepare(x):
    m = kernel()
    m._validate(x, OPTIONS['pair_cap'], OPTIONS['partner_cap'], OPTIONS['time_budget_s'], OPTIONS['top_k'], 60)
    budget = m._Budget(OPTIONS['time_budget_s'])
    factors = m._factor(x, budget)
    capacity=capacity_summary(x,factors)
    if capacity['status']!='READY':raise CapacityHold(capacity)
    n=capacity['partners']
    divisors = [1]
    for p, e in factors.items():
        new = []
        for d in divisors:
            power = 1
            for _ in range(2 * e + 1):
                new.append(d * power)
                power *= p
                budget.tick('divisor_generation')
        divisors = new
    square = x * x
    partners = []
    for d in divisors:
        if d < x:
            v = square // d
            partners.append(((v - d) // 2, d, (v + d) // 2))
    partners.sort()
    if len(partners) != n or any(y % 4 for y, _, _ in partners):
        raise ArithmeticError('partner cardinality/parity mismatch')
    scaled = [(y // 4) ** 2 for y, _, _ in partners]
    if any(not 0 < s < 1 << 538 for s in scaled) or any(a >= b for a, b in zip(scaled, scaled[1:])):
        raise ArithmeticError('invalid strictly increasing 544-bit input')
    return dict(x=x, factors=factors, partners=partners, scaled_squares=scaled,
                factor_iteration_ticks=budget.ops, preparation_cpu_seconds=m._CPU_CLOCK() - budget.cpu0,
                preparation_wall_seconds=time.monotonic() - budget.wall0, preparation_started=budget.wall0)


def write_native_input(path, prepared):
    with Path(path).open('wb') as handle:
        handle.write(b'NM544V1\0')
        handle.write(struct.pack('<I', len(prepared)))
        for item in prepared:
            values = item['scaled_squares']
            handle.write(struct.pack('<I', len(values)))
            for value in values:
                handle.write(int(value).to_bytes(68, 'little'))


def run_native(prepared, binary, backend, device=0, cpu_threads=1, candidate_callback=None, context_dir=None,
               max_work_bytes=MAX_WORK_BYTES):
    if backend not in ('gpu', 'native_cpu'):
        raise ValueError('unsupported native backend')
    context_dir = Path(context_dir) if context_dir is not None else BASE / 'work/native_contexts'
    context_dir.mkdir(parents=True, exist_ok=True)
    temporary = None
    work = tempfile.mkdtemp(prefix='batch-', dir=context_dir)
    try:
        src, dst = Path(work) / 'input.bin', Path(work) / 'output.json'
        write_native_input(src, prepared)
        with src.open('rb') as handle:
            os.fsync(handle.fileno())
        mapping = dict(kernel_sha256=KERNEL_SHA, backend=backend,
            binary_sha256=hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
            input_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
            inputs=[dict(index=i, x=str(item['x']), partners=len(item['partners'])) for i, item in enumerate(prepared)])
        with (Path(work) / 'mapping.json').open('w') as handle:
            json.dump(mapping, handle, sort_keys=True); handle.flush(); os.fsync(handle.fileno())
        for directory_path in (Path(work), Path(work).parent):
            descriptor = os.open(directory_path, os.O_RDONLY | os.O_DIRECTORY)
            try: os.fsync(descriptor)
            finally: os.close(descriptor)
        command = [str(Path(binary).resolve()), '--input', str(src), '--output', str(dst), '--device', str(device),
                   '--max-work-bytes',str(max_work_bytes)]
        if backend == 'native_cpu':
            command.extend(('--cpu-reference', '--cpu-threads', str(cpu_threads)))
        started = time.perf_counter()
        warning = re.compile(r'UNVERIFIED_ZERO_INPUT input=(\d+) i=(\d+) j=(\d+) k=(\d+)')
        stderr_path = Path(work) / 'stderr.log'
        with (Path(work) / 'stdout.log').open('w') as stdout, stderr_path.open('w') as stderr:
            proc = subprocess.Popen(command, stdout=stdout, stderr=subprocess.PIPE, text=True)
            watchdog = threading.Timer(3600, proc.kill); watchdog.daemon=True; watchdog.start()
            try:
                for line in proc.stderr:
                    match = warning.search(line)
                    if match:
                        try:
                            stderr.write(line); stderr.flush(); os.fsync(stderr.fileno())
                        except Exception as exc:
                            print('URGENT_NATIVE_WARNING_LOG_FAILURE ' + str(exc) + ' ' + line,
                                  file=sys.stderr, end='', flush=True)
                        number, i, j, k = map(int, match.groups())
                        if not 0 <= number < len(prepared):
                            raise ArithmeticError('native zero warning has invalid input identity')
                        verify_warning(prepared[number], (i, j, k), candidate_callback)
                    else:
                        stderr.write(line); stderr.flush(); os.fsync(stderr.fileno())
                proc.wait()
            except BaseException:
                if proc.poll() is None:
                    proc.terminate()
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                raise
            finally:
                watchdog.cancel()
                proc.stderr.close()
        if proc.returncode:
            raise RuntimeError('native backend failed; context=' + str(work) + ': ' + stderr_path.read_text()[-4000:])
        answer = json.loads(dst.read_text())
        if answer.get('schema_version') != 1 or len(answer.get('inputs', [])) != len(prepared):
            raise ValueError('native output schema/count mismatch')
        answer['subprocess_wall_seconds'] = time.perf_counter() - started
        answer['context_dir'] = str(work) if context_dir is not None else None
        return answer
    finally:
        if temporary is not None:
            temporary.cleanup()


def tuple_info(prepared, indices):
    if not isinstance(indices, (list, tuple)) or len(indices) != 3 or any(type(i) is not int for i in indices):
        raise ValueError('three exact integer target indices required')
    i, j, k = indices
    squares = prepared['scaled_squares']
    if not 0 <= i < j < len(squares) or not 0 <= k < len(squares) or k in (i, j):
        raise ValueError('native indices outside distinct physical/target domain')
    norm, target = squares[i] + squares[j], squares[k]
    if k not in kernel().nearest_target_indices(squares, norm, i, j):
        raise ValueError('native index is not an allowed nearest target')
    length = max(norm.bit_length(), target.bit_length())
    matched = length - (norm ^ target).bit_length()
    return (i, j, k), abs(norm - target), target, matched, length


def top_key(prepared, indices):
    key, delta, target, matched, length = tuple_info(prepared, indices)
    return (-Fraction(matched, length), Fraction(delta, target), delta, *key)


def base_result(prepared, native, budget):
    m = kernel()
    n = len(prepared['partners'])
    pairs = n * (n - 1) // 2
    if native.get('n') != n or native.get('pairs_processed') != pairs:
        raise ValueError('native did not finish exactly all physical pairs')
    targets, threshold = native.get('target_comparisons'), native.get('threshold_comparisons')
    if type(targets) is not int or not 0 <= targets <= 2 * pairs or type(threshold) is not int or not 0 <= threshold <= pairs:
        raise ValueError('invalid native comparison counts')
    if n < 3 and targets != 0:
        raise ValueError('target reported with fewer than three partners')
    result = m._base(prepared['x'], budget, SCOPE)
    result['factors'] = [[str(p), e] for p, e in prepared['factors'].items()]
    result['limits'] = dict(pair_cap=OPTIONS['pair_cap'] if pairs <= OPTIONS['pair_cap'] else NATIVE_PAIR_CAP,
                            partner_cap=OPTIONS['partner_cap'],
                            time_budget_cpu_s=OPTIONS['time_budget_s'], top_k=3, msb_min_percent=60)
    result['counts'].update(partners_expected=n, partners_generated=n, pairs_total=pairs,
                            pairs_processed=pairs, target_comparisons=targets, threshold_comparisons=threshold)
    return result


def finish(prepared, result, budget):
    budget.ops = prepared['factor_iteration_ticks']
    result = kernel()._finish(result, budget)
    result['cpu_seconds'] += prepared['preparation_cpu_seconds']
    result['wall_seconds'] = time.monotonic() - prepared['preparation_started']
    return result


def verify_zero(prepared, native, callback):
    if native.get('zero') is None:
        return
    m = kernel()
    budget = m._Budget(OPTIONS['time_budget_s'])
    result = base_result(prepared, native, budget)
    (i, j, k), delta, _, _, _ = tuple_info(prepared, native['zero'])
    if delta:
        raise ArithmeticError('native zero indicator failed exact CPU arithmetic')
    x = prepared['x']
    partners = prepared['partners']
    candidate = m._verify_candidate(x, partners[i][0], partners[j][0], 'sampled_pair_exact_target')
    if candidate is None:
        raise ArithmeticError('native zero failed all four original square equations')
    record, _ = m._record(x, partners[i], partners[j], partners[k], prepared['factors'], False)
    result.update(status='CANDIDATE_FOUND', complete=False, records=[record], verified_candidates=[candidate],
                  best_by_metric={name: record for name in METRICS})
    announce(x, finish(prepared, result, budget), callback)


def verify_warning(prepared, indices, callback):
    """Verify a streamed zero warning even if the binary cannot write output."""
    m = kernel(); budget = m._Budget(OPTIONS['time_budget_s'])
    (i, j, k), delta, _, _, _ = tuple_info(prepared, indices)
    if delta:
        raise ArithmeticError('native zero warning failed exact CPU residual check')
    x, partners = prepared['x'], prepared['partners']
    candidate = m._verify_candidate(x, partners[i][0], partners[j][0], 'sampled_pair_exact_target')
    if candidate is None:
        raise ArithmeticError('native zero warning failed the four original square equations')
    record, _ = m._record(x, partners[i], partners[j], partners[k], prepared['factors'], False)
    result = m._base(x, budget, SCOPE)
    result.update(status='CANDIDATE_FOUND', complete=False, records=[record], verified_candidates=[candidate],
                  factors=[[str(p), e] for p, e in prepared['factors'].items()],
                  best_by_metric={name: record for name in METRICS})
    # Completion counts are deliberately unknown on this early warning path.
    result['counts'].update(partners_expected=len(partners), partners_generated=len(partners),
                             pairs_total=len(partners) * (len(partners) - 1) // 2)
    announce(x, finish(prepared, result, budget), callback)


def annotate(prepared, native, callback=None):
    m = kernel()
    budget = m._Budget(OPTIONS['time_budget_s'])
    result = base_result(prepared, native, budget)
    partners, factors, x = prepared['partners'], prepared['factors'], prepared['x']
    top = native.get('top')
    if not isinstance(top, list) or len(top) != min(3, native['threshold_comparisons']):
        raise ValueError('native top-K count mismatch')
    if len({tuple(v) for v in top}) != len(top) or top != sorted(top, key=lambda v: top_key(prepared, v)):
        raise ValueError('native top-K duplicates/order mismatch')
    cache = {}
    for indices in top:
        (i, j, k), delta, _, matched, length = tuple_info(prepared, indices)
        if not delta or 100 * matched <= 60 * length:
            raise ValueError('top record violates strict 60% reporting threshold')
        record, found = m._record(x, partners[i], partners[j], partners[k], factors)
        result['records'].append(record)
        cache[i, j, k] = record
        if found:
            result.update(status='CANDIDATE_FOUND', complete=False, verified_candidates=found)
            announce(x, finish(prepared, result, budget), callback)
    for name, field in METRICS.items():
        indices = native.get(field)
        if indices is None:
            if native['target_comparisons']:
                raise ValueError('native minimum missing despite eligible comparisons')
            continue
        (i, j, k), delta, _, _, _ = tuple_info(prepared, indices)
        if not delta:
            raise ArithmeticError('exact target concealed outside native zero channel')
        if (i, j, k) not in cache:
            cache[i, j, k] = m._record(x, partners[i], partners[j], partners[k], factors, False)[0]
        result['best_by_metric'][name] = cache[i, j, k]
    return finish(prepared, result, budget)


def oracle(x):
    return kernel().analyze_x(x, **OPTIONS)


def oracle_task(task):
    x, context_dir = task
    result = oracle(x)
    if result.get('verified_candidates'):
        preserve_candidate(context_dir, x, result)
    return result


def oracle_batch(xs, workers, cores, callback, context_dir):
    if workers == 1:
        results = []
        for x in xs:
            result = oracle(x)
            announce(x, result, callback)
            results.append(result)
        return results
    context = multiprocessing.get_context('spawn')
    queue = None
    if cores:
        if len(cores) < workers: raise ValueError('insufficient CPU affinities')
        queue = context.Queue()
        for core in cores[:workers]: queue.put(core)
    executor = ProcessPoolExecutor(max_workers=workers, mp_context=context, initializer=initialize, initargs=(queue,))
    futures = {executor.submit(oracle_task, (x, str(context_dir))): i for i, x in enumerate(xs)}
    results = [None] * len(xs)
    try:
        for future in as_completed(futures):
            index = futures[future]
            result = future.result()
            announce(xs[index], result, callback)
            results[index] = result
    except BaseException:
        # These subprocesses belong exclusively to this batch. Candidates
        # have already been persisted by the worker and caller callback.
        children = list(executor._processes.values())
        for future in futures: future.cancel()
        executor.shutdown(wait=False, cancel_futures=True)
        for child in children:
            if child.is_alive(): child.terminate()
        for child in children:
            child.join(timeout=2)
            if child.is_alive(): child.kill(); child.join(timeout=2)
        raise
    else:
        executor.shutdown(wait=True)
    return results


def native_part(task):
    prepared, binary, device = task
    return run_native(prepared, binary, 'native_cpu', device)


def native_batches(prepared, max_work_bytes=MAX_WORK_BYTES):
    """Greedy, order-preserving memory packing; no factors or labels recomputed."""
    batches=[];current=[];used=0
    for item in prepared:
        report=capacity_summary(item['x'],item['factors'],max_work_bytes)
        if report['status']!='READY':raise CapacityHold(report)
        amount=report['native_work_bytes']
        if current and used+amount>max_work_bytes:
            batches.append(current);current=[];used=0
        current.append(item);used+=amount
    if current:batches.append(current)
    return batches


def evaluate_batch(xs, backend, *, binary=None, workers=1, cores=None, device=0,
                   candidate_callback=None, diagnostics=None, context_dir=None,max_work_bytes=MAX_WORK_BYTES):
    """Return full source-compatible results in input order, or stop on a candidate.

    workers controls CPU preparation; native_cpu also uses that many native
    threads. Native work is split by the exact memory bound without redrawing
    or dropping an input, with a preserved context for each binary invocation.
    The callback signature is callback(sampled_x, standard_kernel_result).
    """
    xs = list(xs)
    if len(set(xs)) != len(xs) or any(type(x) is not int for x in xs):
        raise ValueError('unique integer inputs required')
    if not xs:
        return []
    if type(workers) is not int or not 1 <= workers <= 64:
        raise ValueError('workers must be1..64')
    if type(max_work_bytes) is not int or max_work_bytes<=0:
        raise ValueError('positive integer max_work_bytes required')
    if backend not in ('python', 'native_cpu', 'gpu'):
        raise ValueError('unknown label backend')
    context_dir = Path(context_dir) if context_dir is not None else BASE / 'work/native_contexts'
    def effective_callback(x, result):
        preserve_candidate(context_dir, x, result)
        if candidate_callback is not None:
            candidate_callback(x, result)
    start = time.perf_counter()
    if backend == 'python':
        results = oracle_batch(xs, workers, cores, effective_callback, context_dir)
        if any(not r['complete'] for r in results):
            raise ValueError('incomplete Python reference result')
        if diagnostics is not None:
            diagnostics.update(backend=backend, wall_seconds=time.perf_counter() - start,
                               summed_analysis_cpu_seconds=sum(r['cpu_seconds'] for r in results))
        return results
    if binary is None:
        raise ValueError('native binary path required')
    prepared = pool_map(prepare, xs, workers, cores)
    prep_finished = time.perf_counter()
    calls = [];native_rows=[]
    for part in native_batches(prepared,max_work_bytes):
        answer = run_native(part, binary, backend, device, cpu_threads=workers,
                            candidate_callback=effective_callback, context_dir=context_dir,max_work_bytes=max_work_bytes)
        # Check the exact-match channel before launching any later subbatch.
        for item,native in zip(part,answer['inputs']):verify_zero(item,native,effective_callback)
        calls.append(dict(**{k:v for k,v in answer.items() if k!='inputs'},input_offset=len(native_rows),input_count=len(part)))
        native_rows.extend(answer['inputs'])
    native_finished = time.perf_counter()
    results = [annotate(item, native, effective_callback) for item, native in zip(prepared, native_rows)]
    if any(not r['complete'] for r in results):
        raise ValueError('incomplete native annotation')
    if diagnostics is not None:
        diagnostics.update(backend=backend, preparation_wall_seconds=prep_finished - start,
            preparation_cpu_seconds=sum(p['preparation_cpu_seconds'] for p in prepared),
            native_wall_seconds=native_finished - prep_finished, native_calls=calls,
            annotation_wall_seconds=time.perf_counter() - native_finished,
            wall_seconds=time.perf_counter() - start)
    return results


def semantic(result):
    return {k: v for k, v in result.items() if k not in ('cpu_seconds', 'wall_seconds')}


def semantic_sha(result):
    raw = json.dumps(semantic(result), sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()
