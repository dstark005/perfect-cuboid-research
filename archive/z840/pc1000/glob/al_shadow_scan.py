#!/usr/bin/env python3
"""Parallel driver: shadow covering Selmer set (al_shadow.run) over all primitive t = p/q with q <= QMAX, 0 < t < 1.
Prints one line per fibre: t, u, |S|, survivors after bad primes, final set, EXTRA classes.  usage: QMAX NPROC"""
import sys, io, contextlib
from fractions import Fraction as F
from multiprocessing import Pool
sys.path.insert(0, '/home/researcher/pc1000/glob' if __import__('os').path.isdir('/home/researcher/pc1000/glob') else '.')
import al_shadow as A
from math import gcd
def one(t):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            cand, extra = A.run(t)
        except Exception as e:
            return f"t={t} ERROR {e!r}"
    out = buf.getvalue()
    # survivors after bad primes = last 'survivors:' line before the first 'good p='
    surv = None
    for line in out.splitlines():
        if 'survivors:' in line and 'good p' not in line: surv = line.strip()
        if 'good p=' in line: break
    u = (1 - t * t) / (1 + t * t) * (2 * t / (1 + t * t))
    return f"t={t} u={u} S={A.bad_primes(u)} after_bad={surv} final={sorted(cand)} EXTRA={extra}"
if __name__ == "__main__":
    QMAX = int(sys.argv[1]); NP = int(sys.argv[2])
    ts = [F(p, q) for q in range(2, QMAX + 1) for p in range(1, q) if gcd(p, q) == 1]
    with Pool(NP) as pool:
        for line in pool.imap_unordered(one, ts):
            print(line, flush=True)
