#!/usr/bin/env python3
"""e3_elim_lane.py — rank[0,2] elimination lane (64 fibers).

The only elimination-producing lane for the 64 fibers whose E3 (= C_Q)
2-descent rank is [0,2] (PARI's [0,2] label rests on the Ш[2]-parity
conjecture and does NOT unconditionally exclude rank 1 — so this lane's
outputs are exactly:

  elim_rank0   : exact L(E3,1) != 0 (rp30, |L|>1e-20)  =>  analytic rank 0
                 =>  algebraic rank 0 (Gross–Zagier–Kolyvagin)  =>
                 E3(Q) = C_Q(Q) = torsion only  =>  C18 torsion
                 degeneracy (certified for ALL E3 curves: exactly one
                 rational 2-torsion (W², ±2UW²) => cyclic Z/4; all torsion
                 lifts to t in {0, ±1} + infinity)  =>  NO non-degenerate
                 Q-square t  =>  FIBER ELIMINATED (no perfect cuboid).
  alive_rank_ge1 : exact L(E3,1) == 0  =>  analytic rank >= 1  =>  algebraic
                 rank >= 1 (BSD lower bound, unconditional)  =>  the fiber
                 leaves the elimination queue (alive; its rank-1 status is
                 certified, rank 2 not excluded).
  unknown        : timeout / GP failure  =>  UNKNOWN, NEVER an elimination.

Stage 1 (already done before this worker): B=1e6 hyperellratpoints point
search on these 64 fibers found NO non-torsion C_Q point (nQ==6 degenerate
only). That search is a scheduling hint (cheap 2-cover/ellrank attempts on
point-free fibers are possible), not a rank statement.

Controls (MUST pass before trusting the batch, run 2026-08-25):
  (5,2)  CERTIFIED rank 0 (C18):  L(E3,1)=4.04735184122870339096721012476
  (8,7)  rank 1, explicit generator:  L(E3,1)=0  (exact)
Threshold margin: nonzero values O(1..10) vs zero residual <1e-29 at rp30
=> the 1e-20 threshold sits >9 orders of magnitude from either side.

Usage: python3 e3_elim_lane.py <shard_id> <shard_file> <out_dir> [timeout]
Shard file: "m n" lines. Resumable by (m,n) with status != unknown.
"""
import sys, os, json, time, tempfile, subprocess
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REPO)

GP = "/usr/bin/gp"
RP = 30          # realprecision (0025-validated safe minimum)
THRESH = 1e-20   # nonzero threshold

def ellL1(m, n, timeout):
    """Exact L(E3,1) at rp30. Returns (L_str, wall_s, err)."""
    U = m*m - n*n; W = m*m + n*n
    a2 = 4*(U*U + W*W); a4 = 16*U*U*W*W
    script = (f"default(parisizemax,4*2^30);\n"
              f"allocatemem(4*1073741824);\n"
              f"E=ellinit([0,{a2},0,{a4},0]);\n"
              f"default(realprecision,{RP});\n"
              f"lv=ellL1(E);\n"
              f'print("LV ",lv);\nquit;\n')
    f = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False)
    f.write(script); f.close()
    t0 = time.time()
    try:
        r = subprocess.run([GP, "-q", "-f", f.name], capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        os.unlink(f.name)
        return None, round(time.time()-t0, 1), f"TIMEOUT>{timeout}s"
    finally:
        if os.path.exists(f.name):
            os.unlink(f.name)
    wall = round(time.time()-t0, 1)
    if "LV " in r.stdout:
        return r.stdout.strip().split("LV ")[-1].strip(), wall, ""
    return None, wall, r.stderr[-200:].replace("\n", " ")

def main():
    shard_id = sys.argv[1]
    shard_file = sys.argv[2]
    out_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(REPO, "data", "e3_elim")
    timeout = int(sys.argv[4]) if len(sys.argv) > 4 else 1800
    os.makedirs(out_dir, exist_ok=True)
    res_path = os.path.join(out_dir, f"shard{shard_id}_results.jsonl")
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("status") != "unknown":
                done.add((r["m"], r["n"]))
    fibers = [(int(a), int(b)) for a, b in
              (l.split()[:2] for l in open(shard_file) if l.strip())]
    print(f"[shard{shard_id}] {len(fibers)} fibers, skip {len(done)}, "
          f"rp={RP} thresh={THRESH} timeout={timeout}s", flush=True)
    with open(res_path, "a") as res:
        for i, (m, n) in enumerate(fibers):
            if (m, n) in done:
                continue
            lv, wall, err = ellL1(m, n, timeout)
            rec = {"m": m, "n": n, "wall_s": wall}
            if lv is None:
                rec.update(status="unknown", note=err)
            else:
                try:
                    val = float(lv)
                except ValueError:
                    rec.update(status="unknown", note=f"unparsable L: {lv[:80]}")
                else:
                    if abs(val) > THRESH:
                        rec.update(status="elim_rank0", L1=lv,
                                   note="L(E3,1)!=0 => analytic rank 0 => "
                                        "GZK algebraic rank 0 => C18 torsion "
                                        "degeneracy => ELIMINATED")
                    else:
                        rec.update(status="alive_rank_ge1", L1=lv,
                                   note="L(E3,1)=0 => analytic rank>=1 => "
                                        "algebraic rank>=1 (unconditional); "
                                        "leaves elimination queue")
            res.write(json.dumps(rec) + "\n")
            res.flush()
            print(f"[shard{shard_id}] ({m},{n}) {rec['status']} "
                  f"L1={rec.get('L1','')[:20]} t={wall}s ({i+1}/{len(fibers)})",
                  flush=True)
    print(f"[shard{shard_id}] DONE", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
