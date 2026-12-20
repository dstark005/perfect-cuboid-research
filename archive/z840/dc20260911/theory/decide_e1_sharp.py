#!/usr/bin/env python3
"""decide_e1_sharp.py -- SHARPENED decision procedure for e = 1 (Theorem D2, referee-strengthened form:
for EVERY odd prime p not dividing m, a primitive perfect cuboid with odd edge m*p forces Z = p^2 to be a
positive integer root of Q_A, Q_B or Q_D for some divisor labels b_i | m^2).

Pure python3 (no sympy/numpy) + the C kernel e1kernel.so (same directory, built from e1kernel.c; loaded via ctypes).  Two regimes, both complete:

  SMALL regime (roots Z <= m^2, i.e. p < m) -- all three families over ALL valid labels, exactly the
    enumeration of decide_e1.py (case A: b1 < b2, b3 not in {b1,b2}; case D: b1 < b2, b3 < m; case B: b1,
    b3 != b1, b2 < m -- the excluded label coincidences are y = z, c = y, c = z, which no Pythagorean
    triple of distinct positive partners can have).  The C kernel drops a quadratic only when its
    discriminant D = beta^2 - 4 alpha gamma is a non-square residue modulo one of five moduli
    (products of odd primes); D must be a perfect square for ANY integer root ((2 alpha Z + beta)^2 = D),
    so this is an exact necessary condition.  Every survivor is solved exactly here; every positive
    integer root is examined, so in fact ALL integer roots of ALL quadratics are found (not only Z <= m^2),
    which makes the large regime below a redundant cross-check inside a 'full' run.
  LARGE regime (roots Z > m^2, i.e. p > m) -- Lemma B*: case B has no root p^2 > m^2 (skip Q_B);
    Lemma D1* (this track, proof in the report): for e = 1 case D has no root p^2 > m^2 (skip Q_D);
    Lemma A*: a case-A root p^2 > m^2 forces A = a1^2+a2^2-a3^2 = 1, so only the A = 1 label triples are
    solved: Z^2 - 2 m^2 Z + B = 0, B = b1^2+b2^2-b3^2.  Cost O(tau^2) per m (kernel 'large' mode).

Any root Z = p^2 with p an odd prime, p not | m, is a PERFECT CUBOID CANDIDATE: it is re-verified from the
actual partner set of x = m*p (exact integer arithmetic) and reported loudly either way.

usage: decide_e1_sharp.py M0 [--lo L] [--workers W] [--mode full|large] [--out FILE] [--check FILE]
                          [--kernel PATH] [--chunk C]
"""
import sys, os, json, time, subprocess, argparse, array
from math import isqrt, gcd
from multiprocessing import Pool

DEBUG_PDIV = os.environ.get("E1_DEBUG_PDIV") == "1"   # test hook: also push p | m roots through the candidate path
HERE = os.path.dirname(os.path.abspath(__file__))
KERNEL = os.path.join(HERE, "e1kernel")

# ---------- exact number theory (no sympy) ----------
def _small_primes(n):
    s = bytearray([1]) * (n + 1); s[0] = s[1] = 0
    for i in range(2, isqrt(n) + 1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n + 1) if s[i]]
SP = _small_primes(100000)

def factorint(n):
    f = {}
    for p in SP:
        if p * p > n: break
        while n % p == 0: f[p] = f.get(p, 0) + 1; n //= p
    if n > 1:
        if n >= 10**10 and not isprime(n): raise ValueError("factorint: %d too large" % n)
        f[n] = f.get(n, 0) + 1
    return f

def divisors_of_square(m):
    ds = [1]
    for p, e in factorint(m).items():
        ds = [d * p**k for d in ds for k in range(2 * e + 1)]
    return sorted(ds)

_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)   # deterministic for n < 3.3e24
def isprime(n):
    if n < 2: return False
    for p in _MR_BASES:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in _MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True   # exact for n < 3.3e24; larger n (never reached here) would be treated as prime = candidate

def int_roots(al, be, ga):
    """positive integer roots Z of al Z^2 + be Z + ga = 0 (al != 0)"""
    D = be * be - 4 * al * ga
    if D < 0: return []
    r = isqrt(D)
    if r * r != D: return []
    out = []
    for s in (r, -r):
        num = -be + s
        if num % (2 * al) == 0:
            Z = num // (2 * al)
            if Z > 0: out.append(Z)
    return out

def verify_cuboid(m, p):
    """exact check from the actual partner set of x = m p: is there a primitive in-set triple y^2+z^2=c^2?"""
    x = m * p
    part = sorted((x * x // d - d) // 2 for d in divisors_of_square(x) if d < x)
    S = {y * y: y for y in part}
    hits = []
    for i in range(len(part)):
        for j in range(i + 1, len(part)):
            s = part[i]**2 + part[j]**2
            if s in S and gcd(gcd(x, part[i]), part[j]) == 1:
                hits.append((part[i], part[j], S[s]))
    return hits

# ---------- kernel binding (ctypes shared library; falls back to the CLI over a pipe) ----------
import ctypes
class _MStat(ctypes.Structure):
    _fields_ = [("m", ctypes.c_ulonglong), ("tau", ctypes.c_int), ("nsmall", ctypes.c_int),
                ("nA", ctypes.c_ulonglong), ("nB", ctypes.c_ulonglong), ("nD", ctypes.c_ulonglong),
                ("nS", ctypes.c_ulonglong), ("nT", ctypes.c_ulonglong)]
_LIB = None
def _lib():
    global _LIB
    if _LIB is None:
        so = KERNEL + ".so" if not KERNEL.endswith(".so") else KERNEL
        _LIB = ctypes.CDLL(so)
        _LIB.e1_run.restype = ctypes.c_longlong
        _LIB.e1_run.argtypes = [ctypes.c_ulonglong, ctypes.c_int, ctypes.POINTER(_MStat), ctypes.POINTER(ctypes.POINTER(ctypes.c_int32))]
    return _LIB
def kernel_m(m, full):
    """returns (stat, records) for one odd m; records = flat list [case,i,j,k,...] with case 0=A 1=B 2=D 3=T"""
    lib = _lib(); st = _MStat(); out = ctypes.POINTER(ctypes.c_int32)()
    n = lib.e1_run(m, 1 if full else 0, ctypes.byref(st), ctypes.byref(out))
    if not n: return st, None
    rec = array.array("i"); rec.frombytes(ctypes.string_at(ctypes.addressof(out.contents), 16 * n))   # one memcpy of the kernel buffer
    return st, rec

def run_chunk(args):
    lo, hi, mode, check = args
    t0 = time.time(); full = (mode == "full")
    stats = {"m": 0, "quadA": 0, "quadB": 0, "quadD": 0, "surv": 0, "solved": 0, "roots": 0, "A1": 0,
             "psq_small": 0, "psq_large_A1": 0, "lemma_viol": 0}
    cands = []; allroots = {} if check else None; lemma_viol = []
    for m in range(lo | 1, hi + 1, 2):
        st, rec = kernel_m(m, full)
        stats["m"] += 1; stats["quadA"] += st.nA; stats["quadB"] += st.nB; stats["quadD"] += st.nD
        stats["surv"] += st.nS; stats["A1"] += st.nT
        if rec is None: continue
        Bs = divisors_of_square(m); tau = len(Bs)
        assert tau == st.tau, (m, tau, st.tau)
        m2 = m * m; A = [m2 // b for b in Bs]; a2 = [a * a for a in A]; b2 = [b * b for b in Bs]
        m4x4 = 4 * m2 * m2; twom2 = 2 * m2
        for t in range(0, len(rec), 4):
            c, i, j, k = rec[t], rec[t + 1], rec[t + 2], rec[t + 3]
            if c == 3:      # A = 1 triple (Lemma A*): a1=Bs[i], a2=Bs[j], a3=Bs[k]; solve Z^2 - 2m^2 Z + B = 0, roots > m^2
                a1, a2_, a3 = Bs[i], Bs[j], Bs[k]; b1, b2_, b3 = m2 // a1, m2 // a2_, m2 // a3
                Zs = [Z for Z in int_roots(1, -twom2, b1 * b1 + b2_ * b2_ - b3 * b3) if Z > m2]
                for Z in Zs:
                    p = isqrt(Z)
                    if p * p == Z and p % 2 == 1 and m % p and isprime(p):
                        stats["psq_large_A1"] += 1; cands.append((m, p, "A1", b1, b2_, b3, Z, "large"))
                if allroots is not None: allroots.setdefault(m, []).extend(("A1", b1, b2_, b3, Z) for Z in Zs)
                continue
            stats["solved"] += 1
            if c == 0:      # case A
                al = a2[i] + a2[j] - a2[k]; ga = b2[i] + b2[j] - b2[k]; be = -twom2
                D = m4x4 - 4 * al * ga
            elif c == 2:    # case D (b3 = Bs[k] < m, w = (a3-b3)/2)
                w = (A[k] - Bs[k]) // 2; al = a2[i] + a2[j]; be = -(4 * m2 + 4 * w * w); ga = b2[i] + b2[j]
                D = be * be - 4 * al * ga
            else:           # case B (b2 = Bs[j] < m, u = (a2-b2)/2, b1 = Bs[i], b3 = Bs[k])
                u = (A[j] - Bs[j]) // 2; al = a2[i] - a2[k]; be = 4 * u * u; ga = b2[i] - b2[k]
                D = be * be - 4 * al * ga
            if D < 0: continue
            r = isqrt(D)
            if r * r != D: continue
            case = "ABD"[c]; b1, b2_, b3 = Bs[i], Bs[j], Bs[k]
            for s in (r, -r):
                num = -be + s
                if num % (2 * al): continue
                Z = num // (2 * al)
                if Z <= 0: continue
                stats["roots"] += 1
                if allroots is not None: allroots.setdefault(m, []).append((case, b1, b2_, b3, Z))
                p = isqrt(Z)
                if p * p == Z and p % 2 == 1 and p > 1 and (m % p or DEBUG_PDIV) and isprime(p):
                    tag = "small" if Z <= m2 else "large"
                    if m % p == 0: tag += "_pdivm_DEBUG"
                    cands.append((m, p, case, b1, b2_, b3, Z, tag))
                    if m % p == 0: continue
                    if Z <= m2: stats["psq_small"] += 1
                    elif case != "A": lemma_viol.append((m, case, b1, b2_, b3, Z)); stats["lemma_viol"] += 1
    verified = []
    for (m, p, case, b1, b2_, b3, Z, tag) in cands:
        hits = verify_cuboid(m, p)
        verified.append({"m": m, "p": p, "case": case, "labels": [b1, b2_, b3], "Z": Z, "regime": tag,
                         "partner_set_hits": hits, "PERFECT_CUBOID": bool(hits)})
    return {"lo": lo, "hi": hi, "stats": stats, "candidates": verified, "lemma_violations": lemma_viol,
            "allroots": allroots, "sec": time.time() - t0}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("M0", type=int); ap.add_argument("--lo", type=int, default=3)
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--mode", default="full", choices=["full", "large"])
    ap.add_argument("--out", default=None); ap.add_argument("--check", default=None)
    ap.add_argument("--kernel", default=None); ap.add_argument("--chunk", type=int, default=0)
    ap.add_argument("--progress", default=None)
    a = ap.parse_args()
    global KERNEL
    if a.kernel: KERNEL = a.kernel
    M0 = a.M0; lo = a.lo | 1
    # chunks: small near the top (large m are costlier); interleave so every worker sees all sizes
    C = a.chunk or max(2, min(2000, (M0 - lo) // (a.workers * 40) | 1))
    starts = list(range(lo, M0 + 1, C))
    jobs = [(s, min(s + C - 1, M0), a.mode, bool(a.check)) for s in starts]
    jobs.sort(key=lambda j: -j[0])          # biggest m first for load balance
    t0 = time.time()
    tot = {}; cands = []; viol = []; allroots = {}; done = 0
    prog = open(a.progress, "a") if a.progress else None
    with Pool(a.workers) as pool:
        for r in pool.imap_unordered(run_chunk, jobs):
            for k, v in r["stats"].items(): tot[k] = tot.get(k, 0) + v
            cands += r["candidates"]; viol += r["lemma_violations"]; done += 1
            if r["allroots"]: allroots.update(r["allroots"])
            if prog:
                prog.write(json.dumps({"lo": r["lo"], "hi": r["hi"], "stats": r["stats"], "cands": r["candidates"], "sec": r["sec"], "t": time.time() - t0}) + "\n"); prog.flush()
            if r["candidates"]:
                print("!!! CANDIDATE(S) in chunk [%d,%d]: %s" % (r["lo"], r["hi"], r["candidates"]), flush=True)
            if done % max(1, len(jobs) // 20) == 0:
                print("  %d/%d chunks, %.0fs, m done=%d, screened=%s, solved=%s" % (done, len(jobs), time.time() - t0, tot["m"],
                      f"{tot['quadA']+tot['quadB']+tot['quadD']:,}", f"{tot['solved']:,}"), flush=True)
    wall = time.time() - t0
    nq = tot["quadA"] + tot["quadB"] + tot["quadD"]
    res = {"M0": M0, "lo": lo, "mode": a.mode, "m_values": tot["m"], "quadratics_screened": nq,
           "quadratics_by_case": {"A": tot["quadA"], "B": tot["quadB"], "D": tot["quadD"]},
           "survivors_solved_exactly": tot["solved"], "positive_integer_roots": tot["roots"],
           "A1_triples": tot["A1"], "prime_square_roots_p_not_dividing_m_small": tot["psq_small"],
           "prime_square_roots_large_A1": tot["psq_large_A1"], "lemma_violations": viol,
           "candidates": cands, "cuboids": sum(1 for c in cands if c["PERFECT_CUBOID"]),
           "wall_s": wall, "workers": a.workers, "kernel": KERNEL, "host": os.uname().nodename}
    out = a.out or os.path.join(HERE, "decide_e1_sharp_%d.json" % M0)
    json.dump(res, open(out, "w"), indent=1)
    if a.check:
        json.dump({str(m): sorted(v) for m, v in allroots.items()}, open(a.check, "w"))
    print(f"odd m in [{lo},{M0}] ({a.mode}): {tot['m']} values; quadratics screened {nq:,}; survivors solved exactly {tot['solved']:,}; "
          f"integer roots {tot['roots']:,}; A=1 triples {tot['A1']:,}; wall {wall:.0f}s on {a.workers} workers")
    print(f"  prime-square roots with p not | m: small regime {tot['psq_small']}, large regime (A=1) {tot['psq_large_A1']}; lemma violations {len(viol)}")
    if cands:
        print("!!! PERFECT CUBOID CANDIDATES (each re-verified from the partner set):")
        for c in cands: print("   ", c)
    print("verified perfect cuboids:", res["cuboids"])
    print("CERTIFICATE:", ("no primitive perfect cuboid has odd edge m*p for any odd m in [%d,%d] and any prime p not | m (%s)" % (lo, M0, "all p" if a.mode == "full" else "p > m only"))
          if not res["cuboids"] else "HIT -- investigate")

if __name__ == "__main__":
    main()
