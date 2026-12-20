#!/usr/bin/env python3
"""h2_sextic_sweep.py fiber_list B out.jsonl -- Track B: PARI hyperellratpoints on the Bianchi sextic H2: y^2 = 16(1-x^2)(U^2-Dx^2)(U^2+V^2x^2)
(x = (t^2-1)/(t^2+1) chart, X = t^2 = (1+x)/(1-x)) at height B for every fiber in the list; dedupes rows (F9), classifies points as degenerate
(x in {0, +-1}) or NON-DEGENERATE; for a non-degenerate point lifts X=(1+x)/(1-x): if X is a rational square, t=sqrt(X) is tested with
lift_verify (exact edges).  One JSON row per fiber."""
import sys, os, json, subprocess, math, time
from fractions import Fraction
fl, B, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
done = set()
if os.path.exists(outp):
    for l in open(outp):
        try: r = json.loads(l); done.add((r["m"], r["n"]))
        except: pass
def sq(fr): return fr >= 0 and math.isqrt(fr.numerator)**2 == fr.numerator and math.isqrt(fr.denominator)**2 == fr.denominator
for line in open(fl):
    if not line.strip() or line.startswith("#"): continue
    m, n = map(int, line.split()[:2])
    if (m, n) in done: continue
    # FRONTIER GATE: re-read the canonical live list before every fiber; skip eliminated fibers (fail closed if the list is missing)
    _lf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "live_fibers.txt")
    if not os.path.exists(_lf): _lf = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data/trackB/live_fibers.txt")
    if not os.path.exists(_lf): print(f"FRONTIER FILE MISSING ({_lf}); stopping before ({m},{n})", flush=True); sys.exit(3)
    if (m, n) not in {tuple(map(int, l.split())) for l in open(_lf) if l.strip() and not l.startswith('#')}: print(f"SKIP ({m},{n}): not live", flush=True); continue
    U=m*m-n*n; V=2*m*n; W=m*m+n*n; D=U*U-V*V; t0 = time.time()
    r = subprocess.run(["gp","-q","-s","2000000000"], input=f"f=16*(1-x^2)*({U}^2-({D})*x^2)*({U}^2+{V}^2*x^2); v=hyperellratpoints(f,{B}); print(v); quit;\n", capture_output=True, text=True, timeout=36000)
    txt = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "[]"
    import re
    pts = set()
    for a, b in re.findall(r"\[(-?\d+(?:/\d+)?), (-?\d+(?:/\d+)?)\]", txt): pts.add((Fraction(a), abs(Fraction(b))))
    xs = sorted({p[0] for p in pts}); nondeg = [str(x) for x in xs if x not in (0, 1, -1)]
    row = {"m": m, "n": n, "B": B, "rows": txt.count("["), "distinct_x": len(xs), "nondegenerate_x": nondeg, "secs": round(time.time()-t0, 1), "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for xs_ in nondeg:
        x = Fraction(xs_); X = (1 + x) / (1 - x) if x != 1 else None
        row.setdefault("lifts", []).append({"x": xs_, "X": str(X), "X_square": bool(X is not None and sq(X))})
        if X is not None and sq(X):
            t = Fraction(math.isqrt(X.numerator), math.isqrt(X.denominator)); a, b = t.denominator, t.numerator
            v = subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gpu", "ratsieve", "lift_verify.py"), str(m), str(n), str(a), str(b)], capture_output=True, text=True)
            row["lifts"][-1]["verify"] = v.stdout.strip()[-200:]
    open(outp, "a").write(json.dumps(row) + "\n")
    print(f"({m},{n}) B={B}: {len(xs)} distinct x, non-degenerate {nondeg} [{row['secs']}s]", flush=True)
