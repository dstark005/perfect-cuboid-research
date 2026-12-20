#!/usr/bin/env python3
"""mw_gensearch.py list.txt out.jsonl -- higher-effort generator search (PARI ellrank effort 6, capped) for the MW no-generator curves
(lines 'm n P|Q'); writes found points (exact rationals on the integral model used by mwsieve3) so the MW lane can re-run those fiber-curves."""
import sys, os, json, subprocess, time
sys.set_int_max_str_digits(0)
GP = os.environ.get("GP", "gp"); lst, outp = sys.argv[1], sys.argv[2]
done = set()
if os.path.exists(outp):
    for l in open(outp):
        try: r = json.loads(l); done.add((r["m"], r["n"], r["curve"]))
        except Exception: pass
for line in open(lst):
    m, n, c = line.split()[:3]; m, n = int(m), int(n)
    if (m, n, c) in done: continue
    U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
    A, cc = (V, 4*U*U-2*V*V) if c == "P" else (W, 2*D); a = 2*A; E = [0, cc, 0, a*(-2*A**3), a*a*(-A*A*cc)]
    t0 = time.time()
    try:
        r = subprocess.run([GP, "-q", "-s", "4000000000"], input=f"E=ellinit({E}); r=ellrank(E,6); print(r[1],\" \",r[2],\" \",#r[4]); print(r[4]); print(ellglobalred(E)[1]); if(#r[4]>0, print(ellheight(E,r[4][1])), print(-1)); quit;\n", capture_output=True, text=True, timeout=1800)
        L = [l for l in r.stdout.strip().splitlines() if l.strip()]; lo, hi, npts = [int(x) for x in L[0].split()]
        row = dict(m=m, n=n, curve=c, rank=[lo, hi], npts=npts, points=L[1] if npts else None, cond=int(L[2]), height=L[3].strip()[:14], secs=round(time.time()-t0, 1), status=("FOUND" if npts else "none"))
    except subprocess.TimeoutExpired: row = dict(m=m, n=n, curve=c, status="timeout", secs=1800)
    except Exception as e: row = dict(m=m, n=n, curve=c, status="error", err=str(e)[:100])
    open(outp, "a").write(json.dumps(row) + "\n"); print(json.dumps(row)[:160], flush=True)
