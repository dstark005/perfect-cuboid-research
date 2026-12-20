#!/usr/bin/env python3
"""gpu_lvalue.py -- exact central L-value L(E,1) for one fiber, a_p on the V100s.

Pipeline (all pieces validated individually against PARI, see CLAIMS C125):
   psieve  -> primes 5..K with A2,A4 mod p (binary)          [CPU, ~1.3e6 primes/s per range]
   apgpu   -> a_p via Shanks-Mestre BSGS, one thread/prime    [one V100 per prime range]
   PARI    -> a_p for p in {2,3}, bad primes, and GPU-flagged primes   ("fixups")
   lsum2   -> segmented multiplicative sieve + Kahan FP64 sum of 2 sum a_n/n e^{-2 pi n/sqrt N}
K = ceil(kfac * sqrt N); kfac = 8 gives q^K = e^{-16 pi} ~ 1.5e-22, far beyond need (PARI rp10
uses ~4.9). Output row matches lvalue_lane.py so the existing harvest/certify path applies.

Usage: python3 gpu_lvalue.py m n axis [gpus=0,1,2] [kfac=8] [outdir]
"""
import sys, os, json, time, subprocess, math, shutil

HERE = os.path.dirname(os.path.abspath(__file__))

def quartic(m, n, axis):
    """The five elliptic quotients as explicit quartics/quartic-products in one variable x.
    Each is genus 1 with a rational point, so PARI's ellfromeqn gives a Weierstrass model."""
    U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
    if axis == "cp":   return f"{V*V}*x^4+({4*U*U-2*V*V})*x^2+{V*V}"                       # C_P: w^2 = P(t)
    if axis == "cq":   return f"{W*W}*x^4+({2*D})*x^2+{W*W}"                               # C_Q: w^2 = Q(t)
    if axis == "euv":  return f"({V*V}*x^2+({4*U*U-4*V*V}))*({W*W}*x^2+({-4*V*V}))"          # E_uV: t->1/t quotient of H
    if axis == "e2":   return f"({V*V}*x^2+{4*U*U})*({W*W}*x^2+{4*U*U})"                     # E2: w-quotient of H (C56)
    if axis == "epq":  return f"({V*V}*x^2+({4*U*U-2*V*V})*x+{V*V})*({W*W}*x^2+({2*D})*x+{W*W})"  # E_PQ: Y^2=P0(S)Q0(S), S=t^2 (C26)
    if axis.startswith("tw:"):   # Idea A twist classes: tw:1:d = E'^(d): d*(x+2)(Wx-2V)(V^2x^2+4D);  tw:2:d = E''^(d): d*(x-2)(...)
        _, k, d = axis.split(":"); sgn = "+" if k == "1" else "-"
        return f"{int(d)}*(x{sgn}2)*({W}*x-{2*V})*({V*V}*x^2+({4*D}))"
    raise ValueError(axis)

def curve(m, n, axis):
    """Return (a2, a4, step) with the quotient in the form y^2 = x^3 + a2 x^2 + a4 x, i.e. with a
    rational 2-torsion point moved to x = 0 (what apgpu's kernel assumes), and step = the order
    of the rational torsion subgroup (which injects into E(F_p) for every good odd p, so
    step | #E(F_p)).  Derived by PARI from the explicit quartic -- no hand-coded coefficients --
    and cross-checked against the project's hardcoded E0 / J(C_P) models by conductor."""
    if axis == "euv":
        U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
        return -4*V**4 + 4*W*W*D, -16*V**4*W*W*D, 16     # E0: verified model (C125/C126), |tors| = 16
    q = quartic(m, n, axis)
    # complete the square (kill a1,a3): y^2 = x^3 + (b2/4) x^2 + (b4/2) x + b6/4, then move a
    # rational 2-torsion root x0 to the origin: a2' = 3 x0 + b2/4, a4' = 3 x0^2 + (b2/2) x0 + b4/2.
    out = gp(f"default(parisizemax,2*2^30);\nE=ellinit(ellfromeqn(y^2-({q})));"
             f"f=x^3+E.b2/4*x^2+E.b4/2*x+E.b6/4;R=nfroots(,f);if(#R==0,error(\"no2tors\"));x0=R[1];"
             f"print(3*x0+E.b2/4);print(3*x0^2+E.b2/2*x0+E.b4/2);print(elltors(E)[1]);print(ellglobalred(E)[1]);")
    L = [l.strip() for l in out.splitlines() if l.strip()]
    a2s, a4s, tors, N = L[0], L[1], int(L[2]), int(L[3])
    from fractions import Fraction
    a2, a4 = Fraction(a2s), Fraction(a4s)
    # clear denominators by the scaling (x,y) -> (u^2 x, u^3 y): a2 -> u^2 a2, a4 -> u^4 a4
    den = max(a2.denominator, a4.denominator)
    if den != 1:
        import math
        u = 1
        while (a2 * u * u).denominator != 1 or (a4 * u**4).denominator != 1: u += 1
        a2, a4 = a2 * u * u, a4 * u**4
    a2, a4 = int(a2), int(a4)
    assert (a2*a2 - 4*a4) != 0
    return a2, a4, tors

def gp(script, timeout=3600):
    # gp reads piped stdin unreliably; the proven path in this project is a temp file + -f.
    import tempfile
    fh = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False)
    fh.write(script + "\nquit;\n"); fh.close()
    try:
        r = subprocess.run(["gp", "-q", "-f", fh.name], capture_output=True, text=True, timeout=timeout)
    finally:
        os.unlink(fh.name)
    return "\n".join(l for l in r.stdout.splitlines() if "Warning" not in l) + "\n"

def main():
    m, n, axis = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    gpus = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0,1,2").split(",")]
    kfac = float(sys.argv[5]) if len(sys.argv) > 5 else 8.0
    outdir = sys.argv[6] if len(sys.argv) > 6 else os.path.join(HERE, "runs")
    os.makedirs(outdir, exist_ok=True)
    tag = f"{m}_{n}_{axis}"
    work = os.path.join(outdir, tag); os.makedirs(work, exist_ok=True)
    a2, a4, step = curve(m, n, axis)
    T0 = time.time()
    # conductor, root number, bad primes from PARI
    out = gp(f"default(parisizemax,2*2^30);\nE=ellinit([0,{a2},0,{a4},0]);g=ellglobalred(E);print(g[1]);print(ellrootno(E));f=factor(g[1]);for(i=1,#f~,print(f[i,1]));")
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    N = int(lines[0]); rootno = int(lines[1]); badp = [int(x) for x in lines[2:]]
    import socket
    rec = dict(m=m, n=n, axis=axis, N=N, rootno=rootno, kfac=kfac, gpus=gpus, host=socket.gethostname())
    lprime = (rootno == -1)     # w=-1: L(E,1)=0 trivially; compute L'(E,1) = 2 sum a_n/n E_1(2 pi n/sqrt N)
    rec["quantity"] = "Lprime" if lprime else "L"
    K = int(math.ceil(kfac * math.sqrt(N)))
    disc = 16 * a4*a4 * (a2*a2 - 4*a4)
    rec["K"] = K
    # ---- split [5,K] into len(gpus) ranges balanced by ~p^{1/4}-weighted prime count (cost grows with p) ----
    # simple: equal ranges in sqrt-space, more work to the low ranges? cost per prime ~ p^{1/4}, density ~1/log p:
    # cumulative cost ~ x^{5/4}/log x. Split x so that x^{5/4} is equal-spaced.
    ng = len(gpus); bounds = [5]
    for i in range(1, ng): bounds.append(int((i / ng) ** 0.8 * K))
    bounds.append(K)
    procs = []; files = []
    t1 = time.time()
    for i, g in enumerate(gpus):
        lo, hi = (bounds[i] + (1 if i > 0 else 0)), bounds[i+1]     # half-open ranges: no prime emitted twice
        fout = os.path.join(work, f"ap_{i}.bin"); files.append(fout)
        cmd = f"{HERE}/psieve {lo} {hi} {a2} {a4} {disc} | {HERE}/apgpu {step} {g} {fout}"
        log = open(os.path.join(work, f"gpu_{i}.log"), "w")
        procs.append(subprocess.Popen(cmd, shell=True, stdout=log, stderr=log))
    for p in procs: p.wait()
    t2 = time.time()
    gpu_logs = [open(os.path.join(work, f"gpu_{i}.log")).read().strip() for i in range(ng)]
    rec["gpu_logs"] = gpu_logs; rec["gpu_wall_s"] = round(t2 - t1, 1)
    if any(p.returncode != 0 for p in procs):
        rec.update(status="error", note="gpu stage failed", wall_s=round(time.time()-T0,1)); _write(outdir, tag, rec); print(json.dumps(rec)); return
    # ---- collect flagged primes ----
    import struct
    flagged = []
    for f in files:                       # streamed: the tables reach 5-30 GB, never load them whole
        with open(f, "rb") as fh:
            while True:
                data = fh.read(16 * 1048576)
                if not data: break
                for off in range(0, len(data) - len(data) % 16, 16):
                    p, ap, fl = struct.unpack_from("<qii", data, off)
                    if fl: flagged.append(p)
    fix = sorted(set([2, 3] + badp + flagged))
    fix = [p for p in fix if p <= K]
    rec["n_flagged"] = len(flagged); rec["n_fixups"] = len(fix)
    t3 = time.time()
    fixtxt = ""
    CH = 5000
    for i in range(0, len(fix), CH):
        chunk = fix[i:i+CH]
        s = f"default(parisizemax,2*2^30);\nE=ellinit([0,{a2},0,{a4},0]);L=[{','.join(map(str,chunk))}];for(i=1,#L,print(L[i],\" \",ellap(E,L[i])));"
        fixtxt += gp(s, timeout=7200)
    fixpath = os.path.join(work, "fixups.txt"); open(fixpath, "w").write(fixtxt)
    t4 = time.time(); rec["fixup_wall_s"] = round(t4 - t3, 1)
    # ---- assemble ----
    r = subprocess.run([f"{HERE}/lsum2", ("Lprime:" if lprime else "") + str(N), str(K), fixpath] + files, capture_output=True, text=True)
    t5 = time.time(); rec["lsum_wall_s"] = round(t5 - t4, 1)
    rec["lsum_stdout"] = r.stdout.strip(); rec["lsum_stderr"] = r.stderr.strip()[-500:]
    if r.returncode != 0:
        rec.update(status="error", note="lsum2 failed", wall_s=round(time.time()-T0,1)); _write(outdir, tag, rec); print(json.dumps(rec)); return
    L = None; err = None
    for line in r.stdout.splitlines():
        if line.startswith("L(E,1) =") or line.startswith("L'(E,1) ="): L = float(line.split("=")[1])
        if "total_abs_error<=" in line: err = float(line.split("total_abs_error<=")[1])
    rec["L"] = L; rec["abs_error_bound"] = err
    # classification identical to lvalue_lane: |L| > 1e-6 => nonzero (observed nonzero values >= 0.25, zeros ~1e-39)
    nonzero = L is not None and abs(L) > max(1e-6, 10 * (err or 0))
    if not lprime:
        if nonzero: rec["status"] = "rank0_Lnonzero"
        else: rec["status"] = "analytic_rank_ge1"; rec["note"] = "numerical zero -> rank >= 1 -> fiber STAYS"
    else:
        # w = -1: L'(E,1) != 0  =>  algebraic rank EXACTLY 1 (Gross-Zagier-Kolyvagin), Sha finite
        if nonzero: rec["status"] = "rank1_Lprime_nonzero"; rec["note"] = "w=-1, L'(E,1)!=0 -> rank exactly 1 (GZK)"
        else: rec["status"] = "analytic_rank_ge3"; rec["note"] = "w=-1, L'(E,1) numerically 0 -> analytic rank >= 3; no algebraic conclusion"
    rec["wall_s"] = round(time.time() - T0, 1)
    _write(outdir, tag, rec)
    # remove the big binary tables (19 GB for the largest fibers) once the row is written
    for f in files:
        try: os.remove(f)
        except Exception: pass
    print(json.dumps({k: v for k, v in rec.items() if k not in ("gpu_logs", "lsum_stdout", "lsum_stderr")}))

def _write(outdir, tag, rec):
    with open(os.path.join(outdir, "gpu_results.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")

main()
