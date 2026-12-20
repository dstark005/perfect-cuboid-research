"""Small auditable domain, persistence and receipt helpers."""
import hashlib
import itertools
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import norm_power_engine as engine


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def utc():
    return datetime.now(timezone.utc).isoformat()


def atomic(path, value):
    path = Path(path)
    temp = path.with_name(path.name + '.tmp')
    with temp.open('w') as out:
        json.dump(value, out, sort_keys=True, indent=2)
        out.write('\n'); out.flush(); os.fsync(out.fileno())
    os.replace(temp, path)
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def targets(bound):
    out = [{'kind': 'linear', 'coefficients': [1, 0]}]
    for a in range(1, bound + 1):
        for b in range(-bound, bound + 1):
            if math.gcd(a, b) == 1:
                out.append({'kind': 'linear', 'coefficients': [b, a]})
            for c in range(-bound, bound + 1):
                delta = b*b - 4*a*c
                if math.gcd(a, b, c) == 1 and delta > 0 and math.isqrt(delta)**2 != delta:
                    out.append({'kind': 'quadratic', 'coefficients': [c, b, a]})
    return out


def jobs(config, anchor):
    shifts = anchor['shifts']; E = len(shifts)
    pool = config['targets'] if E else [{'kind': 'linear', 'coefficients': [1, 0]}]
    for D in range(E, 2*E + 1):
        for target in pool:
            yield {'shifts': shifts, 'D': D, 'target': target}


def row_count(E, D):
    # Independent coefficient distribution; not the label generator.
    counts = [1]
    for _ in range(E):
        nxt = [0] * (len(counts) + 2)
        for i, n in enumerate(counts):
            for j in range(3):
                nxt[i+j] += n
        counts = nxt
    return (7*sum(counts[2*E-D:D+1])-1)//2


def make_config(code_dir, native, max_e=8, span=10, bound=3, wall=28800, cpus=None):
    if not 0 <= max_e <= min(10, span+1) or not 1 <= bound <= 8:
        raise ValueError('Unsupported finite domain')
    code_dir = Path(code_dir)
    names = ['norm_power_engine.py', 'campaign_common.py', 'norm_power_worker.py',
             'run_campaign.py', 'dashboard.py']
    config = {'format_version': 1, 'created_utc': utc(), 'max_e': max_e, 'span': span,
              'target_bound': bound, 'targets': targets(bound), 'wall_limit_seconds': wall,
              'native_timeout_seconds': 180, 'generation_timeout_seconds': 30,
              'anchor_timeout_seconds': 10800, 'capacity': 100000,
              'cpus': list(range(44)) if cpus is None else cpus,
              'source_hashes': {name: engine.digest(code_dir/name) for name in names},
              'native_sha256': engine.digest(native), 'anchors': [],
              'scope': 'Finite same-point polynomial-primitive norm-power identities; all zero identities retained. Not an odd-edge interval or a search of isolated roots of other defects.'}
    for E in range(max_e+1):
        subsets = [()] if E == 0 else itertools.combinations(range(1, span+1), E-1)
        for subset in subsets:
            shifts = [] if E == 0 else [0, *subset]
            anchor = {'id': 'A%04d' % len(config['anchors']), 'E': E, 'shifts': shifts}
            joblist = list(jobs(config, anchor))
            anchor['template_count'] = len(joblist)
            anchor['pairs_total'] = str(sum(row_count(E, j['D'])*(row_count(E, j['D'])-1)//2 for j in joblist))
            config['anchors'].append(anchor)
    config['anchors_total'] = len(config['anchors'])
    config['templates_total'] = sum(a['template_count'] for a in config['anchors'])
    config['pairs_total'] = str(sum(int(a['pairs_total']) for a in config['anchors']))
    return config


def check_pins(config, native):
    here = Path(__file__).resolve().parent
    for name, pin in config['source_hashes'].items():
        if engine.digest(here/name) != pin:
            raise RuntimeError('Source pin mismatch: ' + name)
    if engine.digest(native) != config['native_sha256']:
        raise RuntimeError('Native pin mismatch')


def validate_native(result, generation, returncode):
    candidates = result.get('candidates')
    good = (returncode == 0 and result.get('status') == 'COMPLETE_MODULAR_NECESSITY_SCAN'
            and result.get('complete') is True and result.get('counts_complete') is True
            and result.get('overflow') is False and result.get('threads') == 1
            and result.get('N') == generation['N']
            and result.get('modulus') == engine.MOD
            and result.get('pairs_expected') == generation['pairs_expected']
            and result.get('pairs_visited') == generation['pairs_expected']
            and isinstance(candidates, list)
            and result.get('collisions_seen') == len(candidates)
            and result.get('candidates_stored') == len(candidates))
    if not good:
        raise RuntimeError('Incomplete or inconsistent native result')
    return candidates


def append_receipt(stream, previous, payload):
    value = {'previous_sha256': previous, 'payload': payload}
    line_hash = hashlib.sha256(canonical(value)).hexdigest()
    stream.write(canonical({**value, 'sha256': line_hash}).decode() + '\n')
    stream.flush(); os.fsync(stream.fileno())
    return line_hash


def audit_journal(config, anchor, folder, verify_inputs=False):
    """Only fully verified template receipts count, including on partial anchors."""
    folder = Path(folder); previous = '0'*64
    completed = pairs = collisions = 0
    expected_jobs = list(jobs(config, anchor))
    with (folder/'RECEIPTS.jsonl').open() as inp:
        for line in inp:
            # A torn tail has no coverage credit. Complete preceding lines survive.
            if not line.endswith('\n'):
                break
            item = json.loads(line); payload = item['payload']
            calculated = hashlib.sha256(canonical({'previous_sha256': previous, 'payload': payload})).hexdigest()
            if item['previous_sha256'] != previous or item['sha256'] != calculated:
                raise RuntimeError('Receipt hash chain mismatch')
            if completed >= len(expected_jobs) or payload['job'] != expected_jobs[completed]:
                raise RuntimeError('Receipt parameter order mismatch')
            gen = payload['generation']; E = anchor['E']; D = payload['job']['D']
            N = row_count(E, D)
            if gen['N'] != N or gen['pairs_expected'] != N*(N-1)//2:
                raise RuntimeError('Independent row count mismatch')
            if gen['parameters'] != engine.normalize_job(payload['job']):
                raise RuntimeError('Generated parameter mismatch')
            if gen['engine_sha256'] != config['source_hashes']['norm_power_engine.py']:
                raise RuntimeError('Receipt engine pin mismatch')
            candidates = validate_native(payload['native'], gen, payload['returncode'])
            if len(payload['verdicts']) != len(candidates):
                raise RuntimeError('Unverified native collisions')
            for ids, verdict in zip(candidates, payload['verdicts']):
                if verdict['ids'] != ids or verdict['status'] != 'REJECTED':
                    raise RuntimeError('Discovery or unverified collision in complete receipt')
            if verify_inputs and engine.digest(folder/payload['input_file']) != gen['fingerprint_sha256']:
                raise RuntimeError('Fingerprint evidence hash mismatch')
            previous = calculated; completed += 1
            pairs += gen['pairs_expected']; collisions += len(candidates)
    return {'templates_completed': completed, 'pairs_completed': str(pairs),
            'collision_count': collisions, 'verified_count': collisions, 'journal_sha256': previous}
