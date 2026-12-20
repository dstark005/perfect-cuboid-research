#!/usr/bin/env python3
"""validate_gpu.py - build hunt256_cpu (../hunt256.c) and hunt256_gpu (hunt256_gpu.cu), feed both the same request
lines, and compare the JSON replies.

Comparison rule: each reply is parsed with key order AND numeric literal text preserved (parse_int/parse_float=str),
"seconds" is dropped, the extra GPU-only field "hit_overflow" is dropped (and counted), the "hits" array is sorted.
Everything else must be identical -> equivalent to byte-identical output modulo hits order and the seconds field.

Groups (see the task description):  a  300 smooth edges in [1e7,1e10], mode 1, budget 3e7
  b  100 edges in [2e11,1e13], mode 1, budget 3e8        c  100 edges in [2^53,1e16], mode 3, budget 3e8
  d  truncation (budget 0..1e6 on edges with >1e5 policy pairs)        e  too_many_partners path
  f  mode 0 on 30 edges < 30000        g  GPU path forced on tiny edges (HUNT256_GPU_MIN_PAIRS=0), all modes
  h  mode 2        i  budget-boundary stress with a tiny chunk (HUNT256_GPU_CHUNK=777) and random budgets
  j  W variety (0, 0.5, 1, 3, 10, 100, -1)
Usage: ./validate_gpu.py [--groups a,b,...] [--cpu-procs 6] [--seed 1] [--no-build]
"""
import argparse, json, math, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CPU = os.path.join(HERE, 'hunt256_cpu.new')
GPU = os.path.join(HERE, 'hunt256_gpu.new')
NVCC = os.environ.get('NVCC', '/usr/local/cuda/bin/nvcc')
SMALL10 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
MRP = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

# ----------------------------------------------------------------------------- build
def build():
    info = {}
    t = time.time()
    subprocess.run(['gcc', '-O3', '-march=native', '-o', CPU, os.path.join(HERE, '..', 'hunt256.c'), '-lm'], check=True, cwd=HERE)
    info['cpu_build_s'] = round(time.time() - t, 1)
    gen_both = ['-gencode', 'arch=compute_86,code=sm_86', '-gencode', 'arch=compute_120,code=sm_120']
    t = time.time()
    r = subprocess.run([NVCC, '-O3', '-std=c++17', *gen_both, '-o', GPU, os.path.join(HERE, 'hunt256_gpu.cu')], cwd=HERE, capture_output=True, text=True)
    if r.returncode == 0:
        info['gencode'] = 'sm_86 + sm_120'
    else:
        print('nvcc with sm_120 failed, falling back to sm_86 only:\n' + r.stderr[-2000:], file=sys.stderr)
        subprocess.run([NVCC, '-O3', '-std=c++17', '-gencode', 'arch=compute_86,code=sm_86', '-o', GPU, os.path.join(HERE, 'hunt256_gpu.cu')], check=True, cwd=HERE)
        info['gencode'] = 'sm_86 only (sm_120 not embeddable with this toolchain)'
    info['gpu_build_s'] = round(time.time() - t, 1)
    cu = os.path.join(os.path.dirname(NVCC), 'cuobjdump')
    if os.path.exists(cu):
        r = subprocess.run([cu, '--list-elf', GPU], capture_output=True, text=True)
        info['embedded_elf'] = sorted(set(re.findall(r'sm_\d+', r.stdout)))
    return info

# ----------------------------------------------------------------------------- number theory helpers
def is_prime(n):
    if n < 2: return False
    for p in MRP:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in MRP:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def next_prime(n):
    while not is_prime(n): n += 1
    return n

def np_expect(x, fac):
    nd = 1
    for p, e in fac.items(): nd *= (2 * e - 2 if (p == 2 and x % 2 == 0) else 2 * e) + 1
    return (nd - 1) // 2

def isqrt(n): return math.isqrt(n)

def gen_smooth(rng, lo, hi, np_lo=10, np_hi=50000, nbig=(1, 2), kmax=8, odd=None):
    """product of small prime powers times 1-2 random primes, x in [lo,hi], partner count in [np_lo,np_hi]"""
    for _ in range(20000):
        k = rng.randint(1, kmax)
        ps = rng.sample(SMALL10, k)
        if odd is True and 2 in ps: continue
        if odd is False and 2 not in ps: ps[0] = 2
        exps = {p: rng.randint(1, {2: 6, 3: 4, 5: 3}.get(p, 2)) for p in ps}
        core = 1
        for p, e in exps.items(): core *= p ** e
        if core * 101 > hi: continue
        nb = rng.choice(nbig)
        rem_lo, rem_hi = max(lo // core + 1, 101), hi // core
        if rem_hi <= rem_lo + 10: continue
        if nb == 1:
            bigs = [next_prime(rng.randint(rem_lo, rem_hi))]
        else:
            a, b = max(101, isqrt(rem_lo)), isqrt(rem_hi)
            if b <= a + 10: continue
            P1 = next_prime(rng.randint(a, b))
            lo2, hi2 = max(rem_lo // P1 + 1, 101), rem_hi // P1
            if hi2 <= lo2 + 10: continue
            P2 = next_prime(rng.randint(lo2, hi2))
            if P2 == P1: continue
            bigs = [P1, P2]
        x = core
        for P in bigs: x *= P
        if not (lo <= x <= hi): continue
        fac = dict(exps)
        for P in bigs: fac[P] = fac.get(P, 0) + 1
        ne = np_expect(x, fac)
        if not (np_lo <= ne <= np_hi): continue
        return x, ne
    raise RuntimeError('generator failed')

def line(x, mode, W, budget): return f'{x} {mode} {W} {budget}\n'

# ----------------------------------------------------------------------------- test groups
def make_groups(seed):
    rng = random.Random(seed)
    G = {}
    # (a) 300 random smooth edges in [1e7,1e10], mode 1, budget 3e7; W mostly 3.0 (driver default) with some variety
    a = []
    for i in range(300):
        want_big = rng.random() < 0.35
        x, ne = gen_smooth(rng, 10**7, 10**10, np_lo=3000 if want_big else 10, np_hi=50000)
        a.append(line(x, 1, rng.choice([3.0, 3.0, 3.0, 2.0, 5.0]), 30000000))
    G['a'] = a
    # (b) 100 edges in [2e11,1e13], mode 1, budget 3e8
    G['b'] = [line(gen_smooth(rng, 2 * 10**11, 10**13, np_lo=200, np_hi=50000)[0], 1, 3.0, 300000000) for _ in range(100)]
    # (c) 100 edges in [2^53,1e16], mode 3, budget 3e8 (some will be edge_excluded: the early-return path is part of the test)
    G['c'] = [line(gen_smooth(rng, 2**53, 10**16, np_lo=200, np_hi=50000)[0], 3, 3.0, 300000000) for _ in range(100)]
    # (d) truncation: edges with many pairs and tiny budgets
    d = []
    for i in range(40):
        x, ne = gen_smooth(rng, 10**8, 10**12, np_lo=8000, np_hi=60000)
        mode = rng.choice([1, 1, 2, 0])
        d.append(line(x, mode, rng.choice([3.0, 6.0]), rng.choice([0, 1, 2, 5000, 5000, 4999, 5001, 123456, 1000000])))
    G['d'] = d
    # (e) too_many_partners: np_expect > 4e6
    e = []
    for x, fac in [(2**5 * 3**3 * 5**2 * 7**2 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37, {2: 5, 3: 3, 5: 2, 7: 2, 11: 1, 13: 1, 17: 1, 19: 1, 23: 1, 29: 1, 31: 1, 37: 1}),
                   (2**3 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23 * 29 * 31 * 37 * 41 * 43 * 47, {2: 3} | {p: 1 for p in [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]}),
                   (3**3 * 5**3 * 7**2 * 11**2 * 13 * 17 * 19 * 23 * 29 * 31 * 37 * 41, {3: 3, 5: 3, 7: 2, 11: 2} | {p: 1 for p in [13, 17, 19, 23, 29, 31, 37, 41]})]:
        assert x < 2**63 and np_expect(x, fac) > 4000000, (x, np_expect(x, fac))
        e.append(line(x, rng.choice([1, 3, 0]), 3.0, 30000000))
    G['e'] = e
    # (f) mode 0 on 30 edges < 30000
    f = []
    hc = [720, 1260, 1680, 2520, 5040, 7560, 10080, 15120, 20160, 25200, 27720, 2 * 27720 // 2, 3 * 9240, 4 * 6930, 21600, 28800, 29400, 14400]
    for i in range(30):
        x = hc[i] if i < len(hc) else rng.randint(1000, 29999)
        f.append(line(x, 0, 3.0, rng.choice([10**9, 10**9, 10**9, 100, 3000, 0])))
    G['f'] = f
    # (g) GPU path forced on tiny edges, all modes (env HUNT256_GPU_MIN_PAIRS=0)
    g = []
    for i in range(80):
        x, ne = gen_smooth(rng, 10**4, 10**7, np_lo=3, np_hi=2000, kmax=5)
        g.append(line(x, i % 5, rng.choice([1.0, 3.0, 8.0]), rng.choice([10**9, 10**9, 50, 1000, 0])))
    G['g'] = g
    # (h) mode 2
    G['h'] = [line(gen_smooth(rng, 10**9, 10**12, np_lo=100, np_hi=20000)[0], 2, 3.0, 30000000) for _ in range(40)]
    # (i) boundary stress: tiny chunk, random budgets, all modes (env HUNT256_GPU_CHUNK=777, MIN_PAIRS=0)
    i_ = []
    for i in range(60):
        x, ne = gen_smooth(rng, 10**6, 10**10, np_lo=50, np_hi=5000)
        mode = [1, 2, 0, 1][i % 4]
        i_.append(line(x, mode, rng.choice([2.0, 3.0, 5.0]), rng.choice([0, 1, 7, 100, 1234, 20000, 200000, rng.randint(0, 300000)])))
    for i in range(10):   # mode 3 boundary needs x > 5e11 and compatible pairs; budgets tiny so truncation is likely
        x, ne = gen_smooth(rng, 2**53, 10**16, np_lo=1000, np_hi=30000)
        i_.append(line(x, 3, 3.0, rng.choice([0, 1, 3, 10])))
    G['i'] = i_
    # (j) W variety
    j = []
    for i in range(30):
        x, ne = gen_smooth(rng, 10**8, 10**11, np_lo=100, np_hi=20000)
        j.append(line(x, 1, [0.0, 0.5, 1.0, 3.0, 10.0, 100.0, -1.0][i % 7], 30000000))
    G['j'] = j
    # (k) hit-rich: highly composite edges, every pair examined (mode 0, or mode 2 with a huge W), plus mode 1 with W=200
    k = []
    for i in range(40):
        exps = {2: rng.randint(2, 7), 3: rng.randint(1, 4), 5: rng.randint(1, 3), 7: rng.randint(0, 2), 11: rng.randint(0, 1), 13: rng.randint(0, 1)}
        x = 1
        for p, e_ in exps.items(): x *= p ** e_
        if x > 2 * 10**7 or x < 10**4: continue
        k.append(line(x, [0, 2, 1, 0][i % 4], 200.0, 10**9))
    for base in [(44, 117, 240), (85, 132, 720), (140, 480, 693), (160, 231, 792), (240, 252, 275), (720, 132, 85)]:
        for s in (1, 7, 13, 1001):          # scaled Euler bricks: B hits, primitive only for s=1
            k.append(line(base[0] * s, 2, 4.0, 10**9))
    G['k'] = k
    # (l) hit-buffer overflow: same edges, device hit buffer capped at 2 entries (HUNT256_GPU_HITCAP=2)
    G['l'] = list(k)
    # (m) heavy throughput: 20k-60k partners, W=3, budget 3e8, modes 1 / 2 / 3 (mode 3 above 2^53 so novelty is live)
    m = []
    for i in range(12): m.append(line(gen_smooth(rng, 10**12, 10**14, np_lo=20000, np_hi=60000, odd=False)[0], 1, 3.0, 300000000))
    for i in range(6): m.append(line(gen_smooth(rng, 10**12, 10**14, np_lo=20000, np_hi=60000, odd=False)[0], 2, 3.0, 300000000))
    for i in range(12): m.append(line(gen_smooth(rng, 2**53, 10**16, np_lo=20000, np_hi=60000, odd=False)[0], 3, 3.0, 300000000))
    for i in range(8): m.append(line(gen_smooth(rng, 10**12, 10**14, np_lo=20000, np_hi=60000, odd=False)[0], 4, 3.0, 300000000))
    G['m'] = m
    # (n) mode 4 (live territory, every congruence class): the production policy. Sizes where the live share is partial and
    # where it is total, plus tiny budgets so the truncation boundary is exercised on the filtered stream.
    n = []
    for i in range(40): n.append(line(gen_smooth(rng, 5 * 10**11, 10**14, np_lo=200, np_hi=50000)[0], 4, rng.choice([3.0, 3.0, 2.0, 6.0]), 300000000))
    for i in range(20): n.append(line(gen_smooth(rng, 2**53, 10**16, np_lo=1000, np_hi=40000)[0], 4, 3.0, rng.choice([0, 1, 3, 10, 5000, 123456])))
    for i in range(15): n.append(line(gen_smooth(rng, 10**8, 10**12, np_lo=50, np_hi=8000)[0], 4, 3.0, rng.choice([0, 1, 7, 1234, 10**9])))
    G['n'] = n
    return G

GROUP_ENV = {'g': {'HUNT256_GPU_MIN_PAIRS': '0'}, 'i': {'HUNT256_GPU_MIN_PAIRS': '0', 'HUNT256_GPU_CHUNK': '777'},
             'k': {'HUNT256_GPU_MIN_PAIRS': '0'}, 'l': {'HUNT256_GPU_MIN_PAIRS': '0', 'HUNT256_GPU_HITCAP': '2'}}
HITCAP_L = 2

# ----------------------------------------------------------------------------- running and comparing
def run_binary(path, lines, env_extra=None, procs=1):
    """feed lines to `procs` processes round-robin; returns (stdout lines aligned with input, stderr text)"""
    env = dict(os.environ); env.update(env_extra or {})
    parts = [lines[k::procs] for k in range(procs)]
    def one(chunk):
        if not chunk: return [], ''
        r = subprocess.run([path], input=''.join(chunk), capture_output=True, text=True, env=env, cwd=HERE)
        out = r.stdout.splitlines()
        return out, r.stderr
    with ThreadPoolExecutor(max_workers=procs) as ex: res = list(ex.map(one, parts))
    outs = [None] * len(lines); err = ''
    for k, (o, e) in enumerate(res):
        err += e
        for idx, ln in enumerate(o):
            if k + idx * procs < len(lines): outs[k + idx * procs] = ln
    return outs, err

def parse_keep(text):
    return json.loads(text, object_pairs_hook=lambda p: p, parse_int=str, parse_float=str)

def canon(text):
    """ordered (key,value) structure with literals preserved; seconds/hit_overflow removed; hits sorted"""
    obj = parse_keep(text)
    out = []; overflow = False
    for k, v in obj:
        if k == 'seconds': continue
        if k == 'hit_overflow': overflow = True; continue
        if k == 'hits': v = sorted(v, key=lambda h: json.dumps(h))
        out.append((k, v))
    return out, overflow

def compare_group(name, lines, cpu_out, gpu_out):
    identical = 0; mismatches = []; overflow = 0; truncated = 0; too_many = 0; excluded = 0; gpu_hits = 0
    for ln, c, g in zip(lines, cpu_out, gpu_out):
        if c is None or g is None:
            mismatches.append({'input': ln.strip(), 'reason': 'missing output', 'cpu': c, 'gpu': g}); continue
        cc, _ = canon(c); gg, ov = canon(g)
        overflow += ov
        d = dict((k, v) for k, v in cc)
        truncated += d.get('complete') == False
        too_many += 'skipped' in d
        excluded += d.get('edge_excluded') is not None
        gpu_hits += len(d.get('hits', []))
        if name == 'l' and 'hits' in d:
            # overflow group: everything except the hits list must be identical; the GPU list must be a sub-multiset of
            # the CPU list, and the flag must be set exactly when the CPU list exceeds the device buffer cap (one chunk here)
            ch, gh = d['hits'], dict(gg).get('hits', [])
            rest_c = [(k, v) for k, v in cc if k != 'hits']; rest_g = [(k, v) for k, v in gg if k != 'hits']
            ok = rest_c == rest_g and (ov == (len(ch) > HITCAP_L)) and (gh == ch if not ov else (len(gh) == HITCAP_L and all(json.dumps(h) in set(map(json.dumps, ch)) for h in gh)))
            if ok: identical += 1
            else: mismatches.append({'input': ln.strip(), 'differing_keys': ['<overflow rule>'], 'cpu': c, 'gpu': g})
            continue
        if cc == gg: identical += 1
        else:
            diff = [k for (k, v), (k2, v2) in zip(cc, gg) if (k, v) != (k2, v2)] or ['<key set differs>']
            mismatches.append({'input': ln.strip(), 'differing_keys': diff, 'cpu': c, 'gpu': g})
    return {'group': name, 'edges': len(lines), 'identical': identical, 'mismatches': len(mismatches), 'truncated_runs': truncated,
            'too_many_partners': too_many, 'edge_excluded': excluded, 'hits_total': gpu_hits, 'hit_overflow_flags': overflow, 'mismatch_details': mismatches}

def throughput(cpu_out, gpu_out):
    def agg(outs):
        ex = sec = 0.0; per = []
        for o in outs:
            if o is None: continue
            d = json.loads(o)
            if 'examined' in d and 'seconds' in d and d['seconds'] > 0:
                ex += d['examined']; sec += d['seconds']; per.append(d['examined'] / d['seconds'])
        return {'examined': int(ex), 'seconds': round(sec, 3), 'pairs_per_s': round(ex / sec) if sec else None, 'max_edge_pairs_per_s': round(max(per)) if per else None}
    return {'cpu': agg(cpu_out), 'gpu': agg(gpu_out)}

def trace_stats(err):
    paths = re.findall(r'path=(\S+)', err)
    return {'gpu': paths.count('gpu'), 'gpu+boundary': paths.count('gpu+boundary'), 'cpu': paths.count('cpu')}

def gpu_scan_rate(err):
    """window pairs scanned per second of pair-loop time on GPU-path edges (from the trace lines)"""
    wp = ls = 0.0; per = []
    for m in re.finditer(r'window_pairs=(\d+) path=gpu\S* loop_seconds=([0-9.]+)', err):
        w, s = int(m.group(1)), float(m.group(2))
        if s > 0: wp += w; ls += s; per.append(w / s)
    return {'window_pairs': int(wp), 'loop_seconds': round(ls, 3), 'window_pairs_per_s': round(wp / ls) if ls else None, 'max_edge_window_pairs_per_s': round(max(per)) if per else None}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--groups', default='a,b,c,d,e,f,g,h,i,j,k,l,m,n')
    ap.add_argument('--cpu-procs', type=int, default=6)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--no-build', action='store_true')
    args = ap.parse_args()
    report = {'seed': args.seed, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    if not args.no_build:
        report['build'] = build(); print('build:', report['build'])
    st = subprocess.run([GPU, '--selftest-gpu-isqrt'], capture_output=True, text=True, timeout=600)
    report['isqrt_selftest'] = st.stdout.strip().splitlines()[-1] if st.stdout.strip() else 'no output'
    print('isqrt self-test:', report['isqrt_selftest'], '(exit %d)' % st.returncode)
    groups = make_groups(args.seed)
    results = []; tp = {}
    for name in args.groups.split(','):
        lines = groups[name]
        env = dict(GROUP_ENV.get(name, {})); env['HUNT256_GPU_TRACE'] = '1'
        t0 = time.time(); cpu_out, _ = run_binary(CPU, lines, procs=args.cpu_procs); t_cpu = time.time() - t0
        t0 = time.time(); gpu_out, gerr = run_binary(GPU, lines, env_extra=env, procs=1); t_gpu = time.time() - t0
        r = compare_group(name, lines, cpu_out, gpu_out)
        r['wall_cpu_s'] = round(max(t_cpu, 0.0), 1); r['wall_gpu_s'] = round(max(t_gpu, 0.0), 1); r['gpu_paths'] = trace_stats(gerr)
        r['gpu_stderr_other'] = [l for l in gerr.splitlines() if not l.startswith('trace ')][:20]
        if name in ('a', 'b', 'c', 'h', 'k', 'm', 'n'): tp[name] = throughput(cpu_out, gpu_out) | {'gpu_scan': gpu_scan_rate(gerr)}
        results.append(r)
        print(f"group {name}: edges={r['edges']} identical={r['identical']} mismatches={r['mismatches']} truncated={r['truncated_runs']} "
              f"too_many={r['too_many_partners']} excluded={r['edge_excluded']} hits={r['hits_total']} overflow_flags={r['hit_overflow_flags']} "
              f"paths={r['gpu_paths']} wall cpu={r['wall_cpu_s']}s ({args.cpu_procs} procs) gpu={r['wall_gpu_s']}s")
        for m in r['mismatch_details'][:5]:
            print('  MISMATCH', m.get('differing_keys', m.get('reason')), m['input']); print('   cpu:', (m['cpu'] or '')[:600]); print('   gpu:', (m['gpu'] or '')[:600])
        if r['gpu_stderr_other']: print('  gpu stderr:', r['gpu_stderr_other'][:5])
        if name in tp: print('  throughput (examined pairs/s, per process):', tp[name])
        sys.stdout.flush()
    report['groups'] = [{k: v for k, v in r.items() if k != 'mismatch_details'} | {'mismatch_details': r['mismatch_details'][:20]} for r in results]
    report['throughput'] = tp
    with open(os.path.join(HERE, 'validation_results.json'), 'w') as fh: json.dump(report, fh, indent=1)
    tot_m = sum(r['mismatches'] for r in results)
    print('TOTAL edges=%d identical=%d mismatches=%d' % (sum(r['edges'] for r in results), sum(r['identical'] for r in results), tot_m))
    return 1 if tot_m else 0

if __name__ == '__main__':
    sys.exit(main())
