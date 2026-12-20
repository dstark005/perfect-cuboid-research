"""Reproducible checks for the archived search and the four rotation covers.

First run cuboid_prime_patterns.cpp with stdout redirected to cuboid_patterns.txt.
Pass --archive on the Z840 to include the original Saunderson data and the
published 968-fiber package. The archive mode is read-only.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path
from zipfile import ZipFile

import sympy as sp


def algebra():
    s, B, C = sp.symbols("s B C")
    n = s+B+C
    e = s*B+s*C+B*C
    H = sp.expand(n*(n**2+16*e)**2+128*s*B*C*(16*e-n**2))
    A, D, E = s*(B+C), B*(s+C), C*(s+B)
    r = n*n+4*(A+D+E)
    K = (r*r+64*(D*E-A*D-A*E))**2-4*D*E*(8*r-64*A)**2
    assert sp.expand(K-n**3*H) == 0
    disc = -2**48*B**2*C**2*(B-C)**4*(B+C)**2*(B**2+12*B*C+4*C**2)**2 * (
        4*B**2+12*B*C+C**2)**2*(25*B**2+293*B*C+25*C**2)
    assert sp.expand(sp.discriminant(H, s)-disc) == 0
    print("Exact quintic discriminant", sp.factor(disc))
    values = [H.subs(s, v) for v in [0, -B, -C, -B-C]]
    bad = sp.prod([B,C,B-C,B+C,disc,*values]).subs({B:9,C:16})
    bad_primes = sorted(sp.factorint(abs(int(bad))))
    print("3,4 fiber exceptional primes", bad_primes)
    assert max(bad_primes) < 600000
    assert 600000 > 774**2 and 774*(774-770)+1 > 1280
    print("Euler brick control (85,132,720)")
    a,b,c = 85*732,132*725,720*157
    N = 85**2+132**2+720**2
    assert N == 85**2+732**2 == 132**2+725**2 == 720**2+157**2
    rads = [N]+[N**2+4*t*t for t in (a+b+c,a-b-c,-a+b-c,-a-b+c)]
    for mask in range(1,32):
        v = prod(w for k,w in enumerate(rads) if mask >> k & 1)
        assert isqrt(v)**2 != v
    print(rads, "all 31 nonempty products nonsquare")
    t = sp.Symbol("t")
    f = (3*t**2+1)*(t**2+3)
    g = 20*t**2-(t**2+1)**2
    assert sp.expand(f+3*g-64*t**2) == 0
    assert sp.expand(9*t**2*f-3*t**2*(3*t**2+1)*(3*t**2+9)) == 0
    print("The paired factors and rank-zero curve agree.")


def small(p):
    # Use a different chart from the C++ search. Scale x to 1, allowing
    # a zero diagonal when checking the original edge-only question.
    root = {i*i % p:i for i in range((p+1)//2)}
    mask, edge, lengths = 0, False, False
    for y,z in product(range(1,p//2+1), repeat=2):
        n = (1+y*y+z*z) % p
        f2 = [(n-x*x)%p for x in (1,y,z)]
        if not all(s in root for s in [n]+f2):
            continue
        edge = True
        if not all([n]+f2):
            continue
        lengths = True
        a,b,c = [x*root[s] for x,s in zip((1,y,z),f2)]
        R = [(n*n+4*t*t)%p for t in (a+b+c, a+b-c, a-b+c, -a+b+c)]
        if all(R):
            mask |= 1 << sum(r not in root for r in R)
    return mask, edge, lengths


def verify_patterns(path):
    lines = iter(path.read_text().splitlines())
    assert next(lines).startswith("p mask ")
    forced_edges, forced_lengths, patterns = [], [], {}
    count = 0
    for p in sp.primerange(3, 600001):
        values = list(map(int, next(lines).split()))
        pp, mask = values[:2]
        assert pp == p and 0 <= mask < 32
        if p <= 163:
            m, edge, lengths = small(p)
            assert mask == m
            if not edge:
                forced_edges.append(p)
            if not lengths:
                forced_lengths.append(p)
        else:
            assert mask == 31
        if mask != 31:
            patterns[p] = ''.join(str(k) for k in range(5) if mask >> k & 1) or '-'
        v = iter(values[2:])
        for k in range(5):
            if not (mask >> k & 1):
                continue
            count += 1
            x,y,z,f,g,h,d = (next(v) for _ in range(7))
            assert all(0 < w < p for w in (x,y,z,f,g,h,d))
            assert (x*x+y*y+z*z-d*d)%p == 0
            assert all((a*a+b*b-d*d)%p == 0 for a,b in [(x,f),(y,g),(z,h)])
            a,b,c = x*f,y*g,z*h
            signs = [pow(d**4+4*t*t, (p-1)//2, p) for t in (a+b+c,a+b-c,a-b+c,-a+b+c)]
            assert 0 not in signs and signs.count(p-1) == k
        assert next(v,None) is None
    assert next(lines,None) is None
    assert forced_edges == [3,5,7,11,19]
    assert forced_lengths == [3,5,7,11,13,17,19,29,37]
    print("Odd primes forcing a zero edge", forced_edges)
    print("Odd primes forcing a zero length", forced_lengths)
    print("Missing-pattern primes with attainable nonsquare counts",patterns)
    print("Verified",count,"witnesses with independent modular exponentiation")


def archive():
    home = Path.home()
    path = next((home/".cache").glob("cuboid-lean-audit.*/968-fibers/968_fiber_package.zip"))
    with ZipFile(path) as z:
        content = z.read("968_fiber_package/FIBER_METHOD_INDEX.csv")
        print("968 index SHA256",sha256(content).hexdigest())
        d = list(csv.DictReader(content.decode().splitlines()))
    covered = {(int(r['m']),int(r['n'])) for r in d if r['status']=="CLOSED_UNCONDITIONAL"}
    assert len(d) == len(covered) == 968
    assert all(0<n<m<=100 and gcd(m,n)==1 and (m-n)%2 for m,n in covered)
    jobs = [json.loads(l) for l in (home/"trackF/data/trackF_rank1.jsonl").read_text().splitlines()]
    F = {(r['m'],r['n']) for r in jobs}
    status = Counter(r["status"] for r in jobs)
    assert len(F)==len(jobs)==482 and F <= covered
    print("Track F in later index",len(F),status)
    print("Failure types",Counter(r["stderr_tail"].strip().splitlines()[-1] for r in jobs if r['status']!="OK"))
    print("OK rows reporting complete eliminations",sum(bool(r.get('all_cosets_eliminated')) for r in jobs))
    for tag,loc in [("B","trackB/data/trackB_gp.tsv"),("K","kroute/h2_targets_batch1.txt")]:
        pairs = {tuple(map(int,l.split()[:2])) for l in (home/loc).read_text().splitlines() if l and l[0].isdigit()}
        assert pairs <= covered
        print("Track",tag,"in later index",len(pairs))
    print("Index membership only. The external proof packages were not replayed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive",action="store_true")
    parser.add_argument("patterns",type=Path,nargs="?",default=Path("cuboid_patterns.txt"))
    args = parser.parse_args()
    algebra()
    verify_patterns(args.patterns)
    if args.archive:
        archive()
    print("All archive checks passed.")
