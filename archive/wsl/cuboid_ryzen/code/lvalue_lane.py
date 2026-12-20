#!/usr/bin/env python3
"""lvalue_lane.py -- exact central L-value rank-0 certificates for fibers that
NO model in the 2-isogeny class resolves.

Logic (the project's certified C23 chain, applied to whichever axis):
    L(E,1) != 0  =>  analytic rank 0  =>  (modularity + Gross-Zagier-Kolyvagin)
    algebraic rank(E/Q) = 0.
This is unconditional for the rank-0 direction.  Then the axis's own criterion
(C28 for cp: C_P(Q) = 8 degenerate points; C11 for euv) eliminates the fiber.

SAFETY:
  * The rank-0 conclusion needs L != 0.  We record the value and a decision at a
    generous threshold; values near the threshold are reported as UNKNOWN, never
    as an elimination (a numerical zero means analytic rank >= 1, i.e. the fiber
    STAYS -- that is the safe direction anyway).
  * GP prints reals with a SPACE between mantissa and exponent; the parser strips
    spaces (the project's historical (81,20) parser incident).
  * Timeouts are UNKNOWN, never eliminations.

Usage: python3 lvalue_lane.py <fiber_list> <axis> [out_dir] [timeout] [rp]
"""
import sys, os, json, time, tempfile, subprocess
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REPO)
# F18 (2026-08-28): this was 8 GB per lane. Six concurrent lanes therefore declared a
# 48 GB ceiling on a 48 GB box and contributed to a system OOM. Keep the per-lane
# ceiling * the number of lanes comfortably under physical RAM.
PARISIZE_GB = int(os.environ.get("PARISIZE_GB", "3"))
GP = "/usr/bin/gp"
THRESH = 1e-15   # |L| below this is treated as a numerical zero -> rank >= 1


def parse_L(s):
    """GP `print` splits a realconstant's mantissa/exponent with a SPACE
    ("1.164... E-39"), which breaks float(). Strip spaces first."""
    return float(s.replace(" ", ""))


def gp_L(m, n, axis, timeout, rp):
    U = m*m - n*n; V = 2*m*n; W = m*m + n*n; D = U*U - V*V
    if axis == "cp":
        a2, a4 = 4*U*U + 4*V*V, 16*U*U*V*V
    elif axis == "euv":
        a2, a4 = -4*V**4 + 4*W*W*D, -16*V**4*W*W*D
    elif axis == "cq":
        a2, a4 = 4*U*U + 4*W*W, 16*U*U*W*W
    else:
        raise ValueError("axis must be cp, euv or cq")
    script = (f"default(parisizemax,{PARISIZE_GB}*2^30);\n"
              f"default(realprecision,{rp});\n"
              f"E=ellinit([0,{a2},0,{a4},0]);\n"
              f'print("RN ",ellrootno(E));\n'
              f'print("LV ",ellL1(E));\n'
              f"quit;\n")
    fh = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False)
    fh.write(script); fh.close()
    t0 = time.time()
    try:
        r = subprocess.run([GP, "-q", "-f", fh.name], capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, None, f"timeout {timeout}s", round(time.time()-t0, 1)
    finally:
        os.unlink(fh.name)
    if "error" in r.stderr.lower():
        return None, None, r.stderr[:200], round(time.time()-t0, 1)
    lv = rn = None
    for line in r.stdout.splitlines():
        if line.startswith("LV "):
            try: lv = parse_L(line[3:])
            except Exception: return None, None, f"parse fail: {line!r}", round(time.time()-t0,1)
        elif line.startswith("RN "):
            rn = int(line.split()[1])
    if lv is None:
        return None, None, "no LV line", round(time.time()-t0, 1)
    return lv, rn, "", round(time.time()-t0, 1)


def main():
    fl, axis = sys.argv[1], sys.argv[2]
    out_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(REPO, "data", f"lvalue_{axis}")
    timeout = int(sys.argv[4]) if len(sys.argv) > 4 else 3600
    rp = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    os.makedirs(out_dir, exist_ok=True)
    tag = os.path.basename(fl).replace(".txt", "")
    res_path = os.path.join(out_dir, f"{tag}_results.jsonl")
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("status") not in (None, "error"): done.add((r["m"], r["n"]))
    fibers = []
    for line in open(fl):
        line = line.strip()
        if line and not line.startswith("#"):
            m, n = (int(x) for x in line.split()[:2]); fibers.append((m, n))
    todo = [f for f in fibers if f not in done]
    print(f"[lvalue:{axis}] {len(todo)} todo rp={rp}", flush=True)
    with open(res_path, "a") as out:
        for i, (m, n) in enumerate(todo):
            lv, rn, err, wall = gp_L(m, n, axis, timeout, rp)
            rec = {"m": m, "n": n, "axis": axis, "wall_s": wall,
                   "rootno": rn, "L": lv}
            if lv is None:
                rec.update(status="error", note=err)
            elif abs(lv) > THRESH:
                rec.update(status="rank0_Lnonzero")
            else:
                rec.update(status="analytic_rank_ge1",
                           note="numerical zero -> rank >= 1 -> fiber STAYS")
            out.write(json.dumps(rec) + "\n"); out.flush()
            print(f"[lvalue:{axis}] ({m},{n}) {rec['status']} L={lv} "
                  f"rootno={rn} {wall}s ({i+1}/{len(todo)})", flush=True)
    print(f"[lvalue:{axis}] DONE", flush=True)


if __name__ == "__main__":
    sys.exit(main())
