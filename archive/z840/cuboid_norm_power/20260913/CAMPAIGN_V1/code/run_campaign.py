#!/usr/bin/env python3
"""Own only this campaign's worker groups; complete receipts define coverage."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import norm_power_engine as engine
from campaign_common import atomic, audit_journal, check_pins, make_config, utc


def terminate(process):
    # Kill the owned group even when its group leader has already exited.
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=3)


def run(config_path, output, native):
    config_path = Path(config_path).resolve(); output = Path(output).resolve()
    config = json.loads(config_path.read_text()); native = Path(native).resolve()
    check_pins(config, native)
    if len(set(config['cpus'])) != len(config['cpus']) or not set(config['cpus']) <= os.sched_getaffinity(0):
        raise RuntimeError('Invalid or unavailable CPU allocation')
    output.mkdir(exist_ok=False)
    engine.write_json_exclusive(output/'CONFIG.json', config)
    (output/'anchors').mkdir()
    began = time.monotonic(); started = utc(); owned = {}; records = {}; next_index = 0
    state = 'RUNNING'; message = ''; findings = []; stop_requested = False

    def handle_signal(signum, frame):
        nonlocal stop_requested, message
        stop_requested = True; message = 'Received signal %d; stopping only owned workers' % signum

    signal.signal(signal.SIGTERM, handle_signal); signal.signal(signal.SIGINT, handle_signal)

    def publish():
        visible = dict(records)
        for index, entry in owned.items():
            status_path = entry['folder']/'STATUS.json'
            if status_path.exists():
                item = json.loads(status_path.read_text())
            else:
                a = config['anchors'][index]
                item = {'anchor_id': a['id'], 'E': a['E'], 'cpu': entry['cpu'],
                        'state': 'STARTING', 'templates_completed': 0, 'template_count': a['template_count'],
                        'pairs_completed': '0', 'collision_count': 0, 'verified_count': 0}
            visible[index] = item
        result = {'state': state, 'start_utc': started, 'last_update_utc': utc(),
                  'elapsed_seconds': time.monotonic()-began, 'wall_limit_seconds': config['wall_limit_seconds'],
                  'worker_count': len(owned), 'workers': [visible[i] for i in owned],
                  'anchors_total': config['anchors_total'],
                  'anchors_completed': sum(v['state'] == 'COMPLETE_ANCHOR' for v in visible.values()),
                  'templates_total': config['templates_total'],
                  'templates_completed': sum(v['templates_completed'] for v in visible.values()),
                  'pairs_total': config['pairs_total'],
                  'pairs_completed': str(sum(int(v['pairs_completed']) for v in visible.values())),
                  'collision_count': sum(v['collision_count'] for v in visible.values()),
                  'verified_count': sum(v['verified_count'] for v in visible.values()),
                  'findings': findings, 'message': message, 'scope': config['scope'],
                  'source_hashes': config['source_hashes'], 'native_sha256': config['native_sha256'],
                  'config_sha256': engine.digest(output/'CONFIG.json')}
        atomic(output/'STATUS.json', result)
        return result

    try:
        publish()
        while state == 'RUNNING':
            if stop_requested:
                state = 'INCOMPLETE_STOPPED'; break
            if time.monotonic()-began >= config['wall_limit_seconds']:
                state = 'INCOMPLETE_WALL_LIMIT'; message = 'Completed receipt prefix retained; full domain NOT claimed'; break
            for index in list(owned):
                entry = owned[index]; process = entry['process']
                if process.poll() is None:
                    continue
                if process.returncode in (42, 43):
                    state = 'CANDIDATE' if process.returncode == 42 else 'FAMILY_DISCOVERY'
                    message = 'Sticky worker discovery exit; independent evidence audit required'
                    findings.append({'anchor_id': config['anchors'][index]['id'], 'state': state,
                                     'evidence': str(entry['folder']), 'returncode': process.returncode})
                # Keep group owned until all metadata auditing finishes successfully.
                folder = entry['folder']; result = json.loads((folder/'RESULT.json').read_text())
                audited = audit_journal(config, config['anchors'][index], folder, verify_inputs=True)
                for key, value in audited.items():
                    if result[key] != value:
                        raise RuntimeError('Worker terminal totals differ from durable journal: '+key)
                records[index] = result
                if result['state'] in ('FAMILY_DISCOVERY', 'CANDIDATE'):
                    findings.append({'anchor_id': result['anchor_id'], 'state': result['state'],
                                     'evidence': str(folder/'FINDING.json'), 'finding': result.get('finding')})
                    state = result['state']; message = 'Paused for independent exact discovery audit'
                elif process.returncode != 0 or result['state'] != 'COMPLETE_ANCHOR' or result['templates_completed'] != config['anchors'][index]['template_count']:
                    raise RuntimeError('Incomplete worker '+result['anchor_id']+': '+result.get('error', 'unknown failure'))
                terminate(process); entry['log'].close(); del owned[index]
                if state != 'RUNNING':
                    break
            if state != 'RUNNING':
                break
            busy = {e['cpu'] for e in owned.values()}
            for cpu in config['cpus']:
                if cpu in busy or next_index == config['anchors_total']:
                    continue
                index = next_index; anchor = config['anchors'][index]; folder = output/'anchors'/anchor['id']
                log = (output/'anchors'/(anchor['id']+'.log')).open('x')
                command = ['taskset', '-c', str(cpu), sys.executable, '-B',
                           str(Path(__file__).with_name('norm_power_worker.py')),
                           '--config', str(output/'CONFIG.json'), '--anchor', str(index),
                           '--output', str(folder), '--native', str(native), '--cpu', str(cpu)]
                try:
                    p = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                                         env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1'))
                except BaseException:
                    log.close(); raise
                # Register before ANY fallible metadata action, so finally cannot leak children.
                owned[index] = {'process': p, 'log': log, 'folder': folder, 'cpu': cpu}
                engine.write_json_exclusive(output/'anchors'/(anchor['id']+'.PROCESS.json'),
                                            {'pid': p.pid, 'cpu': cpu, 'command': command, 'started_utc': utc()})
                next_index += 1
            if next_index == config['anchors_total'] and not owned:
                check_pins(config, native); state = 'COMPLETE_SPECIFIED_DOMAIN'
            publish()
            if state == 'RUNNING':
                time.sleep(2)
    except BaseException as exc:
        if state not in ('CANDIDATE', 'FAMILY_DISCOVERY'):
            state = 'FAILED'
        message = type(exc).__name__+': '+str(exc)
    finally:
        for index, entry in list(owned.items()):
            try:
                terminate(entry['process'])
                folder = entry['folder']; status_path = folder/'STATUS.json'
                if (folder/'RECEIPTS.jsonl').exists():
                    audited = audit_journal(config, config['anchors'][index], folder, verify_inputs=True)
                    item = json.loads(status_path.read_text()) if status_path.exists() else {}
                    if item.get('state') in ('CANDIDATE', 'FAMILY_DISCOVERY'):
                        state = 'CANDIDATE' if item['state'] == 'CANDIDATE' else state if state == 'CANDIDATE' else 'FAMILY_DISCOVERY'
                        findings.append({'anchor_id': config['anchors'][index]['id'], 'state': item['state'],
                                         'evidence': str(folder/'FINDING.json'), 'finding': item.get('finding')})
                    records[index] = {**item, **audited,
                                      'state': item.get('state', 'INCOMPLETE'),
                                      'anchor_id': config['anchors'][index]['id']}
            except BaseException as exc:
                message += '; cleanup/audit error '+str(exc)
                if state not in ('CANDIDATE', 'FAMILY_DISCOVERY'):
                    state = 'FAILED'
            finally:
                # An alert can finish while cleanup is already in progress,
                # after the normal completed-worker loop last polled it.
                # Inspect both sticky exit status and engine candidate files
                # even if RESULT/STATUS/journal reads failed above. A partial
                # candidate file is a reason to stop for audit, NOT evidence
                # from which this controller asserts a verified cuboid.
                exit_code = entry['process'].poll()
                if exit_code in (42, 43):
                    alert = 'CANDIDATE' if exit_code == 42 else 'FAMILY_DISCOVERY'
                    if alert == 'CANDIDATE' or state != 'CANDIDATE':
                        state = alert
                    findings.append({'anchor_id': config['anchors'][index]['id'],
                                     'state': alert, 'returncode': exit_code,
                                     'evidence': str(entry['folder']),
                                     'alert_basis': 'STICKY_EXIT_DURING_CLEANUP'})
                    message += '; sticky worker alert during cleanup; independent evidence audit required'
                candidate_paths = sorted(entry['folder'].glob('*.CANDIDATE.*.json'))
                if candidate_paths:
                    state = 'CANDIDATE'
                    findings.append({'anchor_id': config['anchors'][index]['id'],
                                     'state': 'CANDIDATE',
                                     'evidence_files': [str(path) for path in candidate_paths],
                                     'alert_basis': 'ENGINE_CANDIDATE_FILE_REQUIRES_AUDIT',
                                     'verified_from_file': False})
                    message += '; candidate evidence file retained (possibly partial); independent exact audit required'
                entry['log'].close(); del owned[index]
        final = publish()
        engine.write_json_exclusive(output/'FINAL.json', final)
    return 0 if state == 'COMPLETE_SPECIFIED_DOMAIN' else 42 if state == 'CANDIDATE' else 43 if state == 'FAMILY_DISCOVERY' else 1


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    make = sub.add_parser('make-config'); make.add_argument('--native', required=True); make.add_argument('--output', required=True)
    make.add_argument('--max-e', type=int, default=8); make.add_argument('--span', type=int, default=10)
    make.add_argument('--bound', type=int, default=3); make.add_argument('--wall', type=int, default=28800)
    make.add_argument('--cpus', default=','.join(map(str, range(44))))
    go = sub.add_parser('run'); go.add_argument('--config', required=True); go.add_argument('--output', required=True); go.add_argument('--native', required=True)
    args = parser.parse_args()
    if args.command == 'make-config':
        config = make_config(Path(__file__).parent, args.native, args.max_e, args.span, args.bound, args.wall,
                             list(map(int, args.cpus.split(','))))
        engine.write_json_exclusive(args.output, config)
        print(json.dumps({k: config[k] for k in ('anchors_total', 'templates_total', 'pairs_total')})); return 0
    return run(args.config, args.output, args.native)


if __name__ == '__main__':
    sys.exit(main())
