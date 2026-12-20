#!/usr/bin/env python3
"""oddedge.py X0 X1 [--gpu g] [--mode 0|1] [--chunk 2e9] [--tag t] -- host driver for the odd-edge GPU search.
Runs oddedge over [X0,X1) in chunks; every 'P' line (perfect-cuboid probe hit) and 'B' line (control-mode Euler-brick hit) is verified
EXACTLY with Python integers; every flagged x ('F') is processed exactly on the CPU (full S_x enumeration + pair test) before the chunk is
recorded as covered.  Coverage ledger: data/oddedge/coverage.jsonl (rows only for complete chunks).  A verified perfect cuboid triggers the
CANDIDATE file data/oddedge/CANDIDATES.txt and lift/verification output."""
import sys, os, json, subprocess, math, time
sys.set_int_max_str_digits(0)
REPO = "/home/researcher/cuboid_ryzen/oddedge"; HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]; X0, X1 = int(float(args[0])), int(float(args[1]))
def opt(n, d): return args[args.index(n)+1] if n in args else d
gpu = int(opt("--gpu", "0")); mode = int(opt("--mode", "0")); CH = int(float(opt("--chunk", "2e9"))); tag = opt("--tag", "run")
EXE = os.environ.get("ODDEDGE_EXE", os.path.join(HERE, "oddedge2")); LED = os.path.join(REPO, "data/oddedge/coverage.jsonl")
def issq(v): r = math.isqrt(v); return r*r == v
def factor(x):
    fs = {}; d = 3
    while d*d <= x:
        while x % d == 0: fs[d] = fs.get(d, 0) + 1; x //= d
        d += 2
    if x > 1: fs[x] = fs.get(x, 0) + 1
    return fs
def S_even(x):   # even members of S_x, exact
    fs = factor(x); ps = list(fs.items()); legs = []
    def rec(i, u):
        if i == len(ps):
            v = x*x // u
            if u < v and (u % 4) == (v % 4): legs.append((v - u)//2)
            return
        p, e = ps[i]; pw = 1
        for f in range(2*e + 1): rec(i+1, u*pw); pw *= p
    rec(0, 1); return sorted(legs)
def cpu_check_x(x):
    S = S_even(x); Ssq = {c*c: c for c in S}; found = []
    for i in range(len(S)):
        for j in range(i+1, len(S)):
            s = S[i]**2 + S[j]**2
            if s in Ssq: found.append((S[i], S[j], Ssq[s]))
    return found
def verify_cuboid(x, y, z):
    ok = issq(x*x+y*y) and issq(x*x+z*z) and issq(y*y+z*z) and issq(x*x+y*y+z*z)
    return ok
x0 = X0 | 1; t00 = time.time()
while x0 < X1:
    x1 = min(X1, x0 + CH); t0 = time.time()
    res = subprocess.run([EXE, str(x0), str(x1), str(gpu), "0", "0", "0", str(mode)], capture_output=True, text=True)
    complete = (res.returncode == 0) and ("searched" in res.stderr) and ("error" not in res.stderr.lower())
    probes = 0; bricks = []; cuboids = []; flagged = []; bad_probe = 0
    for line in res.stdout.splitlines():
        f = line.split()
        if not f: continue
        if f[0] in ("P", "B"):
            x = int(f[1]); y = int(f[2]) + (int(f[3]) << 64); z = int(f[4]) + (int(f[5]) << 64); c = int(f[6]) + (int(f[7]) << 64); probes += 1
            if f[0] == "B":
                if issq(y*y + z*z):
                    bricks.append((x, y, z))
                    if verify_cuboid(x, y, z): cuboids.append((x, y, z))
            else:
                if y*y + z*z == c*c and verify_cuboid(x, y, z): cuboids.append((x, y, z))
                else: bad_probe += 1
        elif f[0] == "F":
            if f[1] == "OVERFLOW": complete = False
            else: flagged.append(int(f[1]))
    for x in flagged:   # exact CPU processing of flagged x only when small enough; otherwise the chunk is INCOMPLETE (never grind for hours)
        fs = factor(x); nlegs_est = math.prod(2*e+1 for e in fs.values())
        if nlegs_est > 60000: complete = False; print(f"flagged x={x} too large for CPU (tau(x^2)={nlegs_est}) -> chunk INCOMPLETE", flush=True); continue
        for (y, z, c) in cpu_check_x(x):
            if verify_cuboid(x, y, z): cuboids.append((x, y, z))
    for (x, y, z) in cuboids:
        msg = f"*** PERFECT CUBOID CANDIDATE (exact): x={x} y={y} z={z} a={math.isqrt(x*x+y*y)} b={math.isqrt(x*x+z*z)} c={math.isqrt(y*y+z*z)} d={math.isqrt(x*x+y*y+z*z)} chunk [{x0},{x1}) tag {tag}"
        print(msg, flush=True); open(os.path.join(REPO, "data/oddedge/CANDIDATES.txt"), "a").write(msg + "\n")
    row = dict(X0=x0, X1=x1, mode=mode, status=("complete" if complete else "INCOMPLETE"), probes=probes, bad_probes=bad_probe, flagged=len(flagged), bricks=len(bricks), cuboids=len(cuboids), secs=round(time.time()-t0, 1), gpu_stats=res.stderr.strip()[-220:], host=os.uname().nodename, gpu=gpu, tag=tag, time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    if mode == 1: row["brick_list"] = sorted(set(bricks))[:200]
    open(LED if mode == 0 else os.path.join(REPO, "data/oddedge/control_runs.jsonl"), "a").write(json.dumps(row) + "\n"); print(json.dumps({k: v for k, v in row.items() if k != "brick_list"}), flush=True)
    x0 = x1
