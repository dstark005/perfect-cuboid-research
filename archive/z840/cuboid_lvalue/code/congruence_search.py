#!/usr/bin/env python3
"""congruence_search.py -- constructive cuboid hunt accelerated by the C69 theorem.

C69 (PROVEN), in its CORRECTED projective form (C85/F16): for the applicable primes l,
any perfect cuboid t = b/a satisfies  l | a*b*(b^2 - a^2). C70 measured this as a median 23x cut of the
candidate space, applicable to 302 of 308 live fibers -- UNCONDITIONALLY and at
ALL heights, so it can never discard a genuine cuboid.

This lane enumerates coprime opposite-parity (a,b) with a <= A, applies the C69
filter FIRST (cheap integer test), and only then does the expensive exact
double-square test. The filter lets the same CPU budget reach ~sqrt(23) ~ 4.8x
further in A, or equivalently cover ~23x more pairs.

A hit is a PERFECT CUBOID -> CANDIDATE EMERGENCY (constitution 22): written to
HITS.jsonl and verified by exact integer arithmetic.

Usage: python3 congruence_search.py <fiber_list> [out_dir] [A]
"""
import sys, os, json, math, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REPO)
sys.path.insert(0, os.path.join(REPO, "code"))
from congruence_filter import applicable_primes


def isqrt_ok(v):
    if v < 0:
        return False
    r = math.isqrt(v)
    return r*r == v


def search(m, n, A):
    U = m*m - n*n; V = 2*m*n; W = m*m + n*n; D = U*U - V*V
    pr = applicable_primes(m, n)
    c2 = 4*U*U - 2*V*V
    V2 = V*V; W2 = W*W
    tested = kept = 0
    hits = []
    for a in range(2, A+1):
        a2 = a*a; a4 = a2*a2
        a_div = [a % l == 0 for l in pr]
        for b in range(1, a):
            if (a - b) % 2 == 0 or math.gcd(a, b) != 1:
                continue
            tested += 1
            # C69 filter, PROJECTIVE form (C85/F16): l | a*b*(b^2-a^2) for every applicable l.
            # The affine form l | b*(b^2-a^2) that stood here until 2026-08-28 DROPS THE POINT
            # AT INFINITY: when l | a the homogeneous forms reduce to N_P = V^2 b^4 and
            # N_Q = W^2 b^4, both automatically squares, so that class always survives the
            # local test. The affine test is therefore OVER-restrictive and could discard a
            # genuine cuboid (measured: 2103 of 4819 survivors wrongly cut on (32,7)).
            # `l | a` is checked once per outer iteration rather than per pair.
            ok = True
            bb = b*(b*b - a2)
            for idx, l in enumerate(pr):
                if a_div[idx]:
                    continue                      # l | a  ->  the class at infinity passes
                if bb % l:
                    ok = False
                    break
            if not ok:
                continue
            kept += 1
            b2 = b*b
            NP = V2*b2*b2 + c2*a2*b2 + V2*a4
            if not isqrt_ok(NP):
                continue
            NQ = W2*b2*b2 + 2*D*a2*b2 + W2*a4
            if isqrt_ok(NQ):
                hits.append((a, b))
    return pr, tested, kept, hits


def main():
    fl = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, "data", "congsearch")
    A = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    os.makedirs(out_dir, exist_ok=True)
    tag = os.path.basename(fl).replace(".txt", "")
    res_path = os.path.join(out_dir, f"{tag}_results.jsonl")
    HITS = os.path.join(out_dir, "HITS.jsonl")
    fibers = []
    for line in open(fl):
        line = line.strip()
        if line and not line.startswith("#"):
            m, n = (int(x) for x in line.split()[:2]); fibers.append((m, n))
    # RESUME (added 2026-08-28): this lane runs for hours, and it previously opened the
    # results file with mode "w" and no done-set -- so any restart TRUNCATED the completed
    # work and began again from fiber 1. A silent death at 94/308 would have cost the whole
    # run. Now: read what is already there, skip those fibers, and APPEND.
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path):
            try:
                r = json.loads(line)
                if r.get("A") == A:
                    done.add((r["m"], r["n"]))
            except Exception:
                pass
    todo = [f for f in fibers if f not in done]
    print(f"[congsearch] {tag}: {len(fibers)} fibers, A={A}, "
          f"{len(done)} already done, {len(todo)} to do", flush=True)
    with open(res_path, "a") as out:
        for i, (m, n) in enumerate(todo):
            t0 = time.time()
            pr, tested, kept, hits = search(m, n, A)
            rec = {"m": m, "n": n, "A": A, "primes": pr, "tested": tested,
                   "kept": kept, "cut": round(tested/max(kept, 1), 1),
                   "hits": [list(h) for h in hits],
                   "status": "CUBOID" if hits else "ok",
                   "wall_s": round(time.time()-t0, 1)}
            out.write(json.dumps(rec) + "\n"); out.flush()
            if hits:
                with open(HITS, "a") as h:
                    h.write(json.dumps(rec) + "\n")
                print(f"*** CUBOID EMERGENCY ({m},{n}) (a,b)={hits} ***", flush=True)
            print(f"[congsearch] ({m},{n}) {rec['status']} primes={pr} "
                  f"kept {kept}/{tested} (cut {rec['cut']}x) {rec['wall_s']}s "
                  f"({i+1}/{len(todo)})", flush=True)
    print("[congsearch] DONE", flush=True)


if __name__ == "__main__":
    sys.exit(main())
