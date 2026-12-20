#!/usr/bin/env python3
"""One finite anchor, one CPU, immutable inputs and fsynced exact receipts."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import norm_power_engine as engine
from campaign_common import (append_receipt, atomic, check_pins, jobs, row_count,
                             utc, validate_native)


def stop_signal(signum, frame):
    raise InterruptedError('Worker received signal %d' % signum)


def run(config, anchor, folder, native, cpu):
    folder = Path(folder); folder.mkdir(exist_ok=False)
    began = time.monotonic(); child = None
    state = {'state': 'RUNNING', 'anchor_id': anchor['id'], 'E': anchor['E'], 'cpu': cpu,
             'started_utc': utc(), 'templates_completed': 0, 'pairs_completed': '0',
             'collision_count': 0, 'verified_count': 0,
             'template_count': anchor['template_count'], 'journal_sha256': '0'*64}
    code = 1
    try:
        check_pins(config, native)
        if os.sched_getaffinity(0) != {cpu}:
            raise RuntimeError('Worker must have exactly its assigned physical CPU')
        engine.write_json_exclusive(folder/'ANCHOR.json', anchor)
        with (folder/'RECEIPTS.jsonl').open('x') as journal:
            for index, job in enumerate(jobs(config, anchor)):
                if time.monotonic()-began > config['anchor_timeout_seconds']:
                    raise TimeoutError('Anchor wall limit')
                state.update(current_job=job, current_index=index, last_update_utc=utc())
                atomic(folder/'STATUS.json', state)
                stem = '%04d' % index; input_path = folder/(stem+'.bin')
                generation = engine.generate_fp(job, input_path, max_seconds=config['generation_timeout_seconds'])
                N = row_count(anchor['E'], job['D'])
                if generation['N'] != N or generation['pairs_expected'] != N*(N-1)//2:
                    raise RuntimeError('Generator disagrees with independent row count')
                command = [str(native), '--input', str(input_path), '--threads', '1',
                           '--capacity', str(config['capacity']), '--max-pairs', str(generation['pairs_expected'])]
                env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
                with (folder/(stem+'.native.json')).open('x') as out, (folder/(stem+'.stderr')).open('x') as err:
                    # Child shares only THIS worker's owned process group.
                    child = subprocess.Popen(command, stdout=out, stderr=err, env=env)
                    child.wait(timeout=config['native_timeout_seconds'])
                native_result = json.loads((folder/(stem+'.native.json')).read_text())
                candidates = validate_native(native_result, generation, child.returncode)
                returncode = child.returncode; child = None
                verdicts = []
                for collision_index, ids in enumerate(candidates):
                    if time.monotonic()-began > config['anchor_timeout_seconds']:
                        raise TimeoutError('Anchor verification wall limit')
                    verdict = engine.verify_collision(job, ids, folder/(stem+'.CANDIDATE.%d.json' % collision_index))
                    if verdict['status'] not in ('REJECTED', 'FAMILY_DISCOVERY', 'CANDIDATE'):
                        raise RuntimeError('Unrecognized exact verifier result')
                    verdicts.append({'ids': ids, **verdict})
                    if verdict['status'] != 'REJECTED':
                        # Exit status is sticky even if every subsequent evidence write fails.
                        code = 42 if verdict['status'] == 'CANDIDATE' else 43
                        finding = {'job': job, 'generation': generation, 'native': native_result,
                                   'verdict': verdict, 'ids': ids, 'source_hashes': config['source_hashes']}
                        # Sticky result first: no alert may become completed-negative coverage.
                        state.update(state=verdict['status'], finding=finding, last_update_utc=utc())
                        atomic(folder/'STATUS.json', state)
                        engine.write_json_exclusive(folder/'FINDING.json', finding)
                        return code
                payload = {'index': index, 'job': job, 'input_file': input_path.name,
                           'generation': generation, 'native': native_result, 'returncode': returncode,
                           'verdicts': verdicts, 'completed_utc': utc()}
                state['journal_sha256'] = append_receipt(journal, state['journal_sha256'], payload)
                state['templates_completed'] += 1
                state['pairs_completed'] = str(int(state['pairs_completed']) + generation['pairs_expected'])
                state['collision_count'] += len(candidates); state['verified_count'] += len(candidates)
                state['last_update_utc'] = utc()
                atomic(folder/'STATUS.json', state)
        check_pins(config, native)
        state['state'] = 'COMPLETE_ANCHOR'; code = 0
        return code
    except BaseException as exc:
        if state['state'] not in ('FAMILY_DISCOVERY', 'CANDIDATE'):
            state.update(state='INCOMPLETE', error=type(exc).__name__+': '+str(exc))
        return code
    finally:
        if child is not None and child.poll() is None:
            child.kill(); child.wait(timeout=5)
        state.update(last_update_utc=utc(), elapsed_seconds=time.monotonic()-began)
        try:
            atomic(folder/'STATUS.json', state)
            engine.write_json_exclusive(folder/'RESULT.json', state)
        except BaseException as exc:
            try:
                print(json.dumps({'sticky_worker_state': state, 'persistence_error': str(exc)}),
                      file=sys.stderr, flush=True)
            except BaseException:
                pass
            if code not in (42, 43):
                raise
        if code in (42, 43):
            return code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True); parser.add_argument('--anchor', type=int, required=True)
    parser.add_argument('--output', required=True); parser.add_argument('--native', required=True)
    parser.add_argument('--cpu', type=int, required=True)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stop_signal); signal.signal(signal.SIGINT, stop_signal)
    config = json.loads(Path(args.config).read_text())
    return run(config, config['anchors'][args.anchor], Path(args.output), Path(args.native).resolve(), args.cpu)


if __name__ == '__main__':
    sys.exit(main())
