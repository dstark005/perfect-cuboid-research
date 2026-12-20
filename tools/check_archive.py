"""Recheck published records with Python 3.10+ and the standard library."""
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'evidence'
CAMPAIGNS = EVIDENCE / 'odd-edge'
ATLAS = ROOT / 'archive/z840/cuboid_atlas/20260914/RUN_01'


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_intervals():
    start = 25_000_000_000_001
    hits = {}
    for name, stop, jobs in [('20260906T011140Z', 50_000_000_000_001, 29573),
                             ('20260909T012433Z', 65_309_939_486_393, 14269)]:
        seen, total, matched = set(), 0, 0
        with (CAMPAIGNS / (name + '.csv')).open() as stream:
            for row in csv.DictReader(stream):
                job, a, b, n, probes = (int(row[k]) for k in ('job_id', 'x0', 'x1', 'count', 'probes'))
                where = name, job
                require(job not in seen and row['status'] == 'complete', where)
                require(start == a and a % 2 and b > a and b - a == 2*n, where)
                require(int(row['flagged']) == int(row['fallbacks']) == 0, where)
                if probes:
                    require(probes == 1 and job not in hits, where)
                    hits[job] = a, b
                seen.add(job)
                start = b
                total += n
                matched += int(row['raw_hash_rechecked'])
        require(start == stop and len(seen) == jobs, name)
        print(f'{name}  {jobs:,} jobs, {total:,} odd inputs, {matched:,} historical logs matched at export')
    for hit in json.loads((CAMPAIGNS / 'probes.json').read_text()):
        a, b = hits.pop(hit['job'])
        x, yl, yh, zl, zh, cl, ch = map(int, hit['words'].split()[1:])
        y, z = yl + (yh << 64), zl + (zh << 64)
        require(a <= x < b and x % 2 and [x, y, z] == hit['edges'], hit)
        require(cl + (ch << 64) == hit['auxiliary'], hit)
        u, v, w = x*x, y*y, z*z
        squares = [u+v, u+w, v+w, u+v+w]
        flags = [is_square(s) for s in squares]
        require(list(map(math.isqrt, squares)) == hit['floor_roots'], hit)
        require(flags == hit['is_square'] == [True, True, False, False], hit)
        print(f"Probe {hit['job']}  third face and body both fail")
    require(not hits, hits)


def is_square(n):
    return n >= 0 and math.isqrt(n)**2 == n


def check_catalog(folder):
    seen, counts = set(), Counter()
    for line in (folder / 'catalog.jsonl').read_text().splitlines():
        row = json.loads(line)
        k = row['kind']
        a, b, c = (int(row[letter])**2 for letter in 'xyz')
        # E and I encode one diagonal in place of an edge.
        key = {'B': (a, b, c), 'F': (a, b, c),
               'E': (a, b, c-b), 'I': (a, c, b-c)}[k]
        require(sorted(key) == list(map(int, row['key'])), row)
        ident = (k, tuple(sorted(key)))
        require(ident not in seen, ident)
        seen.add(ident)
        u, v, w = key
        require(min(a, b, c) > 0 and is_square(a+b) and is_square(a+c), ident)
        require(is_square({'B': b+c, 'F': a+b+c, 'E': a+c-b, 'I': abs(a+b-c)}[k]), ident)
        require(k != 'I' or a+b != c, ident)
        require(min(key) <= 0 or not all(map(is_square, [u,v,w,u+v,u+w,v+w,u+v+w])), ident)
        counts[k] += 1
    summary = json.loads((folder / 'catalog_summary.json').read_text())
    require(dict(counts) == summary['by_kind'] and len(seen) == summary['objects'], folder)
    print(f'{folder.name}  {len(seen):,} distinct keys, {dict(counts)}')
    return seen


def check_sources():
    with (EVIDENCE / 'lean-checks.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    expected = set(ROOT.glob('*.lean')) | set((ROOT / 'research').glob('*.lean'))
    for row in rows:
        path = ROOT / row['file']
        expected.remove(path)
        digest = hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        require(digest == row['sha256'] and int(row['exit_code']) == 0, path)
    require(not expected, expected)
    print(f'{len(rows)} Lean sources match the recorded checks')


if __name__ == '__main__':
    check_intervals()
    small, large = (check_catalog(ATLAS / name) for name in ['catalog', 'catalog_final'])
    print(f'Catalogue overlap  {len(small & large):,} keys, {len(small | large):,} in their union')
    check_sources()
