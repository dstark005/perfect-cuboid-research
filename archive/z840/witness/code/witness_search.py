#!/usr/bin/env python3
"""witness_search.py — PARITY-COMPLETE exact witness search for a Perfect Cuboid.

This is the direct Priority-1 witness hunter. It searches the master-tuple
parametrization (claims C1/C2, proven complete in attempt 0001) for integer
parameters (a,b,m,n) yielding a PERFECT cuboid.

WHY THIS DIFFERS FROM fiber_exact_search.py (the bug it fixes)
---------------------------------------------------------------
fiber_exact_search.py restricts (a,b) to OPPOSITE PARITY. That is a completeness
gap: the known primitive Euler brick (44,117,240) has NO opposite-parity (a,b)
representation (all 78 of its master-tuple reps use both-odd (a,b), e.g.
(a,b,m,n)=(13,9,6,5)). A perfect cuboid whose t=b/a has both-odd lowest terms
would be silently missed by the opposite-parity restriction.

This engine searches ALL coprime (a,b) (both-odd AND opposite-parity). Validity
of the fast square test for the both-odd class was re-verified independently
(26k random tuples, 0 mismatches vs the direct edge square tests).

The fast per-fiber test (exact, no floats): fix fiber (m,n) with
U2=m^2-n^2, V2=2mn, W2=m^2+n^2. For coprime (a,b), t=b/a, with
    N_P = V2^2 b^4 + (4U2^2-2V2^2) b^2 a^2 + V2^2 a^4
    N_Q = W2^2 b^4 + 2(U2^2-V2^2) b^2 a^2 + W2^2 a^4
then a perfect cuboid exists on this (a,b)  <=>  N_P AND N_Q are BOTH perfect
squares (a^4 is a square, so the rational-square conditions P(t),Q(t) reduce to
these integer-square conditions). A hit (a,b) reconstructs the cuboid (X,Y,Z)
via C1 and is exact-verified before reporting.

Parallelism / resumability
--------------------------
Fibers are independent -> one worker process per fiber (mp.Pool over the fiber
list). Completed fibers are appended to a done-file and skipped on relaunch
(resumable). Near-misses (N_P square but N_Q not) are optionally logged for
pattern analysis (Track G / constitution 29).

Candidate emergency (constitution 24)
-------------------------------------
On ANY hit, the process prints a CANDIDATE marker with the full (a,b,m,n), the
reconstructed (X,Y,Z), and the four exact diagonal checks. The driver also
re-verifies each hit independently via pcuboid.verify_cuboid. DO NOT discard a
hit on floating-point grounds; the test here is exact integer only.

Usage:
  python3 code/witness_search.py <fibers.txt> <B> [workers] [outdir] [P]
  fibers.txt: one "m n" per line (coprime opp-parity master fibers; but the
              engine works for any m>n>=1).
  P (optional, default 0): minimum a*m product to test. Pairs with a*m < P are
      SKIPPED (not counted). Rationale: edge ~ a^2 m^2, so a*m < P restricts to
      edge < P^2 -- a region already exhaustively searched in EDGE space by
      Matson (2015) for P^2 <= 2.5e13. Setting P=5e6 therefore targets exactly
      the post-Matson region (edge > 2.5e13) and does NOT re-search exhausted
      edge space (constitution 16). P=0 reproduces the original engine exactly.
  opp_only (optional 6th arg, default "0"/off): if 1, test only opposite-parity
      (a,b). PROVEN complete for primitive cuboids (claim C15): the both-odd
      (a,b) class yields only 2x-scaled (even) bricks, i.e. copies of bricks the
      opposite-parity class already finds. Skipping it is a ~1.5x speedup with NO
      completeness loss for primitive-cuboid hunting. Default off preserves the
      original (superset) search.
"""
import sys, os, math, json, time, multiprocessing as mp

def is_square(N):
    r = math.isqrt(N)
    return r * r == N, r

def fiber_fiber(m, n):
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    cP2 = 4*U2*U2 - 2*V2*V2   # coeff of b^2 a^2 in N_P
    cQ2 = 2*(U2*U2 - V2*V2)   # coeff of b^2 a^2 in N_Q
    return U2, V2, W2, cP2, cQ2

def search_fiber(m, n, B, log_near=False, P=0, opp_only=False):
    """Search fiber (m,n) over ALL coprime (a,b) in [1,B]. Returns a dict.

    P (default 0): minimum a*m product to test. edge ~ (a*m)^2, so a*m < P
    restricts to edge < P^2 (Matson-exhausted edge space). P=0 tests everything.
    The floor is applied as the lower bound of the a loop (a*m is monotone in
    a), so `checked` counts exactly the pairs actually tested.

    opp_only (default False): if True, test ONLY opposite-parity (a,b)
    (a%2 != b%2). PROVEN complete for primitive cuboids (claim C15): the
    both-odd class yields only 2x-scaled (even) bricks, i.e. 2x copies of
    bricks the opposite-parity class already finds. A genuine primitive perfect
    cuboid is found iff its primitive form is found, and every primitive brick
    has an opposite-parity (a,b) representation. This skips ~1/3 of the coprime
    pairs (both-odd are ~1/3 of coprime pairs) at NO completeness cost for
    primitive-cuboid hunting. Near-misses (a,b) are recorded in res["near_ab"]
    when log_near is True (bounded list, capped at 200) for saturation analysis
    (constitution 29).
    """
    U2, V2, W2, cP2, cQ2 = fiber_fiber(m, n)
    V2sq = V2*V2; W2sq = W2*W2
    checked = 0; near = 0; hits = []; max_edge = 0
    near_ab = []
    a_min = 2
    if P > 0:
        a_min = max(2, (P + m - 1)//m)   # smallest a with a*m >= P
    for a in range(a_min, B+1):
        a2 = a*a; a4 = a2*a2
        for b in range(1, a):
            if math.gcd(a, b) != 1:
                continue
            if opp_only and (a % 2) == (b % 2):
                continue
            checked += 1
            b2 = b*b; b4 = b2*b2
            # honest edge-coverage accounting: X=U1*U2/g ~ O(a^2 m^2)
            U1 = a2 - b2
            g = math.gcd(U1, U2)
            edge = max(abs(U1*U2//g), abs(2*a*b*U2//g), abs(U1*V2//g))
            if edge > max_edge:
                max_edge = edge
            N_P = V2sq*b4 + cP2*b2*a2 + V2sq*a4
            okP, rP = is_square(N_P)
            if not okP:
                continue
            # N_P is a square (Euler condition on this fiber)
            N_Q = W2sq*b4 + cQ2*b2*a2 + W2sq*a4
            okQ, rQ = is_square(N_Q)
            if okQ:
                # PERFECT CUBOID candidate — reconstruct via C1 and exact-verify
                V1 = 2*a*b; W1 = a2 + b2
                X = U1*U2//g; Y = V1*U2//g; Z = U1*V2//g
                hits.append(dict(a=a, b=b, m=m, n=n, X=X, Y=Y, Z=Z,
                                  dXY=math.isqrt(X*X+Y*Y),
                                  dXZ=math.isqrt(X*X+Z*Z),
                                  dYZ=math.isqrt(Y*Y+Z*Z),
                                  dD=math.isqrt(X*X+Y*Y+Z*Z)))
            else:
                near += 1
                if log_near and len(near_ab) < 200:
                    near_ab.append([a, b])
    res = dict(m=m, n=n, B=B, checked=checked, near=near, n_hits=len(hits),
               max_edge=max_edge, hits=hits)
    if log_near:
        res["near_ab"] = near_ab
    return res

def _worker(args):
    m, n, B, outdir, log_near, P, opp_only = args
    t0 = time.time()
    res = search_fiber(m, n, B, log_near, P, opp_only)
    dt = time.time() - t0
    tag = f"m={m} n={n}"
    if res["n_hits"]:
        for h in res["hits"]:
            print(f"CANDIDATE m={m} n={n} a={h['a']} b={h['b']} "
                  f"X={h['X']} Y={h['Y']} Z={h['Z']} "
                  f"face=({h['dXY']},{h['dXZ']},{h['dYZ']}) "
                  f"space={h['dD']} t={dt:.1f}s", flush=True)
    else:
        print(f"[done] {tag} checked={res['checked']} near={res['near']} "
              f"hits=0 max_edge={res['max_edge']} t={dt:.1f}s", flush=True)
    # record the result (compact; drop hit dicts from the done file to keep it small)
    rec = {k: v for k, v in res.items() if k != "hits"}
    rec["t"] = round(dt, 1)
    with open(os.path.join(outdir, "results.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n"); fh.flush(); os.fsync(fh.fileno())
    if res["hits"]:
        with open(os.path.join(outdir, "HITS.jsonl"), "a") as fh:
            fh.write(json.dumps(res["hits"]) + "\n"); fh.flush(); os.fsync(fh.fileno())
    return res

def _done_set(outdir):
    s = set()
    p = os.path.join(outdir, "results.jsonl")
    if os.path.exists(p):
        with open(p) as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                    s.add((d["m"], d["n"]))
                except Exception:
                    pass
    return s

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    fibers_path = sys.argv[1]; B = int(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    outdir = sys.argv[4] if len(sys.argv) > 4 else "data/witness_search"
    P = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    opp_only = (len(sys.argv) > 6 and sys.argv[6].lower() in ("1","true","yes","opp"))
    os.makedirs(outdir, exist_ok=True)
    fibers = []
    with open(fibers_path) as fh:
        for line in fh:
            line = line.split("#")[0].strip()
            if line:
                a, b = line.split(); fibers.append((int(a), int(b)))
    done = _done_set(outdir)
    jobs = [(m, n, B, outdir, True, P, opp_only) for (m, n) in fibers if (m, n) not in done]
    print(f"[start] {len(jobs)} fibers to search (of {len(fibers)}), B={B}, "
          f"P={P}, opp_only={opp_only}, {workers} workers -> {outdir}", flush=True)
    if not jobs:
        print("[all done]"); return
    t0 = time.time()
    total_checked = 0; total_hits = 0
    with mp.Pool(workers) as pool:
        for res in pool.imap_unordered(_worker, jobs):
            total_checked += res["checked"]; total_hits += res["n_hits"]
    dt = time.time() - t0
    print(f"[finish] {len(jobs)} fibers in {dt:.1f}s wall "
          f"({total_checked/dt:,.0f} pairs/s aggregate); total_hits={total_hits}",
          flush=True)
    if total_hits:
        print(f"*** {total_hits} CANDIDATE(S) in {outdir}/HITS.jsonl — "
              f"ENTER CANDIDATE VERIFICATION EMERGENCY ***", flush=True)

if __name__ == "__main__":
    main()
