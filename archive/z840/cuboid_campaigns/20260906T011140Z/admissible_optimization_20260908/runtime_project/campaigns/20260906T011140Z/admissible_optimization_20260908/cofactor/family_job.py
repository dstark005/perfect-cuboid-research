#!/usr/bin/env python3
"""Pinned auxiliary-family launcher; no campaign coverage or GPU dispatch."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time

H = Path(__file__).resolve().parent
SOURCE_PINS = {
    'family_engine.hpp': '69aa89cd92cf8c6a34858b22e4a7bc7f752fb2c4bfb9322f01d16022290391c3',
    'family_engine.cpp': '86ff405055065b59122b7dcc63e5f2c98b6c3dc0d6d90c4655b2d7fe80b6d48c',
    'target_divisors.hpp': '41ac08a544cf4e620edc1e76df04f3463e16b4a22391408d57fc2a073417b052',
}
BUNDLE = '58dbaa9c80dcecf02df320b75698434cefeba3b59bbf726ea9e8be36c9f2cdf2'
BINARY = 'family_target_generic_v2'
BINARY_SHA = 'f24fc4602bfbbf30225cc11522876e77573a94913efa1b267398aa2ff969219f'
LOW, HIGH, LIMIT = 50000000000001, 100000000000001, 1 << 50


def require(value, text):
    if not value:
        raise ValueError(text)


def decimal(text):
    if not re.fullmatch(r'[0-9]+', text) or int(text) >= 1 << 64:
        raise argparse.ArgumentTypeError('strict unsigned 64-bit decimal required')
    return int(text)


def parser():
    p = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    p.add_argument('--profile', choices=['auto', 'legacy', 'scan'], default='auto')
    p.add_argument('--dry-run', action='store_true', help='verify pins and show effective arguments; create no job')
    p.add_argument('--selftest', action='store_true')
    p.add_argument('--version', action='store_true')
    p.add_argument('--factors')
    for name in ('x0', 'x1', 'fixed-x', 'body-min', 'annulus', 'audit-roots', 'sieve-bound',
                 'target-mode', 'target-extra-prime', 'target-max-classes', 'max-divisors',
                 'max-roots', 'max-templates', 'max-pairs', 'max-seconds'):
        p.add_argument('--' + name, type=decimal)
    p.add_argument('--candidate-log', type=Path)
    return p


def verify_pins(home=H):
    require(hashlib.sha256(json.dumps(SOURCE_PINS, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == BUNDLE,
            'internal source-bundle pin mismatch')
    for name, expected in {**SOURCE_PINS, BINARY: BINARY_SHA}.items():
        path = home / name
        require(path.is_file() and not path.is_symlink(), 'missing or nonregular pinned asset: ' + name)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, 'modified pinned asset: ' + name)
    require(os.access(home / BINARY, os.X_OK), 'pinned native binary is not executable')


def make_plan(a):
    special = [name for name in ('selftest', 'version') if getattr(a, name)]
    if special:
        require(len(special) == 1, 'selftest/version are mutually exclusive')
        excluded = {'selftest', 'version', 'dry_run', 'profile'}
        require(a.profile == 'auto' and all(v is None for k, v in vars(a).items() if k not in excluded),
                'selftest/version must be standalone native modes')
        return {'profile': 'standalone', 'native_arguments': ['--' + special[0]], 'job_required': False}
    require(a.factors is not None and re.fullmatch(r'[0-9]+:[0-9]+(?:,[0-9]+:[0-9]+)*', a.factors),
            'complete --factors p:e,p:e is required; native engine proves primality and checks product')
    fixed = a.fixed_x is not None
    if fixed:
        require(3 <= a.fixed_x < LIMIT - 2 and a.fixed_x % 2, 'fixed-x outside exact native domain')
        require(a.x0 is None and a.x1 is None, 'fixed-x cannot also specify interval bounds')
        require(a.profile != 'scan', 'fixed-x dispatcher forbids the scan profile')
        require(a.sieve_bound in (None, 0) and a.target_mode in (None, 0) and
                a.target_extra_prime in (None, 0) and a.target_max_classes is None,
                'fixed-x dispatcher forbids experimental target options or residue sieving')
        require(a.annulus in (None, 1), 'fixed-x dispatcher requires annulus=1')
        chosen = 'legacy'
        values = {'fixed-x': a.fixed_x, 'annulus': 1, 'sieve-bound': 0, 'target-mode': 0,
                  'target-extra-prime': 0, 'body-min': 0}
    else:
        x0 = 3 if a.x0 is None else a.x0
        x1 = LIMIT - 1 if a.x1 is None else a.x1
        require(3 <= x0 < x1 < LIMIT and x0 % 2 and x1 % 2, 'odd interval bounds must satisfy3<=x0<x1<2^50')
        measured = LOW <= x0 < x1 <= HIGH
        chosen = ('scan' if measured else 'legacy') if a.profile == 'auto' else a.profile
        values = {'x0': x0, 'x1': x1, 'annulus': int(chosen == 'scan'),
                  'sieve-bound': 251 if chosen == 'scan' else 0,
                  'target-mode': 4 if chosen == 'scan' else 0,
                  'target-extra-prime': int(chosen == 'scan'),
                  'body-min': (1 << 53) if chosen == 'scan' else 0}
    for name in ('body-min', 'annulus', 'audit-roots', 'sieve-bound', 'target-mode',
                 'target-extra-prime', 'target-max-classes', 'max-divisors', 'max-roots',
                 'max-templates', 'max-pairs', 'max-seconds'):
        value = getattr(a, name.replace('-', '_'))
        if value is not None:
            values[name] = value
    # An explicit disabled target mode also disables its inherited extra-prime
    # default. An explicitly contradictory extra-prime request is an error.
    if not values['target-mode'] and a.target_extra_prime is None:
        values['target-extra-prime'] = 0
    require(values['body-min'] in (0, 1 << 53), 'body-min must be0or2^53')
    for name in ('annulus', 'audit-roots', 'target-extra-prime'):
        require(values.get(name, 0) <= 1, name + ' expects0or1')
    require(values['sieve-bound'] in (0, 31, 101, 251), 'unsupported sieve-bound')
    require(values['target-mode'] <= 4 and values.get('target-max-classes', 64) <= 4096, 'target mode/class limit')
    require(values['target-mode'] or not values['target-extra-prime'], 'extra prime requires a nonzero target mode')
    require(3 <= values.get('max-divisors', 4096) <= 8192, 'max-divisors outside native capability')
    require(values.get('max-roots', 100000) <= 1000000, 'max-roots outside native capability')
    require(0 < values.get('max-seconds', 120) <= 3600, 'max-seconds outside native capability')
    native = ['--factors', a.factors]
    for name, value in values.items():
        native += ['--' + name, str(value)]
    return {'profile': chosen, 'requested_profile': a.profile, 'fixed_x_dispatcher': fixed,
            'effective_options': values, 'native_arguments': native, 'job_required': True,
            'complete_scope': 'specified odd exponent-one prime-P family or applicable fixed-x annulus; never contiguous odd-edge coverage',
            'performance_scope': 'three measured R factorizations in50T–100T, not a universal fastest-profile claim'}


def check_resources():
    require(os.sched_getaffinity(0) == {0} and os.getpriority(os.PRIO_PROCESS, 0) == 19,
            'use family_job.sh: native jobs require nice19 and core0')
    groups = [line.split('::', 1)[1] for line in Path('/proc/self/cgroup').read_text().splitlines() if line.startswith('0::')]
    require(len(groups) == 1, 'cannot confirm cgroup-v2 memory cap; use family_job.sh')
    base = Path('/sys/fs/cgroup')
    current = base / groups[0].lstrip('/')
    finite = []
    while current == base or base in current.parents:
        file = current / 'memory.max'
        if file.exists():
            text = file.read_text().strip()
            if text != 'max':
                finite.append(int(text))
        if current == base:
            break
        current = current.parent
    require(finite and min(finite) <= 1 << 30, 'use family_job.sh: effective memory cap must be at most1GiB')


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def prepare_job(candidate, home=H):
    root = home / 'jobs'
    root.mkdir(mode=0o700, exist_ok=True)
    st = root.lstat()
    require(stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and not stat.S_IMODE(st.st_mode) & 0o077,
            'jobs directory must be private and owned by current user')
    job = Path(tempfile.mkdtemp(prefix=time.strftime('%Y%m%dT%H%M%SZ_', time.gmtime()), dir=root))
    sync_dir(root)
    path = job / 'VERIFIED_CANDIDATES.jsonl' if candidate is None else candidate.absolute()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # O_NOFOLLOW/O_NONBLOCK makes FIFOs/symlinks fail before a native job starts.
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, 0o600)
    try:
        st = os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and not stat.S_IMODE(st.st_mode) & 0o077,
                'candidate log must be a private regular file owned by current user')
        os.fsync(fd)
    finally:
        os.close(fd)
    sync_dir(path.parent)
    return job, path


def main(argv=None):
    os.umask(0o077)
    args = parser().parse_args(argv)
    plan = make_plan(args)
    verify_pins()
    plan.update({'source_bundle_sha256': BUNDLE, 'binary_sha256': BINARY_SHA,
                 'binary': str(H / BINARY), 'coverage_credited': 0, 'GPU_used': False})
    if args.dry_run:
        plan['candidate_log'] = str(args.candidate_log.absolute()) if args.candidate_log else '[auto private job directory]/VERIFIED_CANDIDATES.jsonl'
        print(json.dumps(plan, indent=2))
        return 0
    check_resources()
    command = [str(H / BINARY), *plan['native_arguments']]
    if plan['job_required']:
        job, candidate = prepare_job(args.candidate_log)
        command += ['--candidate-log', str(candidate)]
        plan.update({'status': 'PREPARED_NOT_COVERAGE', 'command': command,
                     'candidate_log': str(candidate), 'job_directory': str(job),
                     'wrapper_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
        receipt = job / 'launcher_receipt.json'
        with receipt.open('x') as f:
            json.dump(plan, f, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        sync_dir(job)
        print('Family job receipt: ' + str(receipt), file=sys.stderr, flush=True)
    # Inherit native stdout, stderr and exit status. Its verified seven-length
    # candidate is fsynced before exit42; no wrapper treats that exit as empty.
    os.execv(command[0], command)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print('INCOMPLETE: ' + str(exc), file=sys.stderr, flush=True)
        raise SystemExit(2)
