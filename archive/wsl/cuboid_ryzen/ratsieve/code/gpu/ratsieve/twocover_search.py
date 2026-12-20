#!/usr/bin/env python3
"""twocover_search.py m n {E1|E2} B [gpu] [--cpu-baseline] -- Track A generator search: GPU quadratic-residue sieve for rational points
x=a/b (|a|,b <= B) on the 2-covering quartics of the Bianchi curve E_i of fiber (m,n) (PARI ell2cover), every survivor verified exactly
(big-int square), mapped to E_i through the covering map (PARI), checked on-curve, torsion-tested; any point of infinite order is saved to
data/kroute/iso/h2_gen_found_m_n_E{i}.json (consumed by h2_qc_run.py's transfer_point).  Output also appended to data/kroute/twocover_log.jsonl."""
import sys, os, json, subprocess, time, re
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
m, n, which, B = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); gpu = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 0
baseline = "--cpu-baseline" in sys.argv
import sympy as sp
U=m*m-n*n; V=2*m*n; W=m*m+n*n; D=U*U-V*V; x=sp.symbols('x'); f=sp.Poly(sp.expand(16*(1-x**2)*(U**2-D*x**2)*(U**2+V**2*x**2)),x)
a6,a4,a2,a0=[int(f.coeff_monomial(x**k)) for k in (6,4,2,0)]
E = [0,a4,0,a2*a6,a0*a6*a6] if which == "E1" else [0,a2,0,a0*a4,a0*a0*a6]
def gp(script, timeout=7200):
    r = subprocess.run(["gp","-q","-s","4000000000"], input=script+"\nquit;\n", capture_output=True, text=True, timeout=timeout)
    return r.stdout.replace("\x1b[0;31m","").replace("\x1b[0m","")
out = gp(f'E=ellinit({E}); C=ell2cover(E); print(#C); for(i=1,#C, print(C[i][1]));')
lines = [l for l in out.splitlines() if l.strip()]; nc = int(lines[0]); quartics = lines[1:1+nc]
def coeffs(q): P = sp.Poly(sp.sympify(q.replace("^","**")), x); return [int(P.coeff_monomial(x**k)) for k in range(4,-1,-1)]
print(f"[2cover] ({m},{n}) {which}: {nc} covers; quartic coefficient sizes {[max(len(str(abs(c))) for c in coeffs(q)) for q in quartics]} digits", flush=True)
res = []; t00 = time.time(); rates = []
for i, q in enumerate(quartics):
    t0 = time.time()
    r = subprocess.run(["python3", os.path.join(REPO,"code/gpu/ratsieve/ratsieve.py"), "--forms", ",".join(map(str,coeffs(q))), "--B", str(B), "--gpu", str(gpu)], capture_output=True, text=True)
    pts = [tuple(map(int,l.split())) for l in r.stdout.splitlines() if l.strip()]
    rate = re.search(r"\(([^)]*) pairs/s\)", r.stderr); rates.append(rate.group(1) if rate else "?")
    print(f"[2cover] quartic {i+1}: {len(pts)} rational points with |a|,b <= {B} in {time.time()-t0:.0f}s ({rates[-1]} pairs/s): {pts[:6]}", flush=True)
    if baseline:
        t1=time.time(); o = gp(f'Q={q}; v=hyperellratpoints(Q,{B}); print(#v);'); print(f"[2cover]   CPU baseline hyperellratpoints(B={B}) quartic {i+1}: {o.strip().splitlines()[-1]} rows in {time.time()-t1:.1f}s", flush=True)
    for (a,b) in pts:
        o = gp(f'E=ellinit({E}); C=ell2cover(E); Q=C[{i+1}][1]; M=C[{i+1}][2]; X={a}/{b}; Y2=subst(Q,x,X); if(!issquare(Y2),print("NOSQ");quit); Y=sqrtint(numerator(Y2))/sqrtint(denominator(Y2)); P=[subst(subst(M[1],x,X),y,Y), subst(subst(M[2],x,X),y,Y)]; print(ellisoncurve(E,P)); print(ellorder(E,P)); print(P); print(ellheight(E,P));')
        L = [l for l in o.strip().splitlines() if l.strip()]
        if L and L[0] == "1":
            order, P, h = int(L[1]), L[2], L[3]; res.append({"cover": i+1, "a": a, "b": b, "point": P, "order": order, "height": h}); print(f"[2cover]   cover {i+1} x={a}/{b} -> E point of order {order}, canonical height {h[:12]}", flush=True)
        else: print(f"[2cover]   cover {i+1} x={a}/{b}: {L[:1]}", flush=True)
inf = [r for r in res if r["order"] == 0]; rec = {"m": m, "n": n, "curve": which, "B": B, "covers": nc, "points": len(res), "infinite": len(inf), "secs": round(time.time()-t00), "rates": rates, "gpu": gpu, "host": os.uname().nodename, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
if inf:
    best = min(inf, key=lambda r: float(r["height"])); Pq = re.findall(r"-?\d+(?:/\d+)?", best["point"])[:2]
    outf = os.path.join(REPO, f"data/kroute/iso/h2_gen_found_{m}_{n}_{which}.json")
    json.dump({"curve": [str(c) for c in E], "P": Pq, "height": best["height"], "source": f"twocover_search GPU sieve cover {best['cover']} x={best['a']}/{best['b']} B={B}", "time": rec["time"]}, open(outf, "w"), indent=1)
    rec["found"] = {"P": Pq, "height": best["height"]}; print(f"[2cover] FOUND point of infinite order on {which} ({m},{n}), canonical height {best['height'][:10]} -> {outf}")
else: print(f"[2cover] NO POINT of infinite order on {which} ({m},{n}) with quartic coordinates <= {B}")
open(os.path.join(REPO, "data/kroute/twocover_log.jsonl"), "a").write(json.dumps(rec) + "\n")
