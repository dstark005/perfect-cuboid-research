#!/usr/bin/env python3
"""ugsieve_run.py -- production driver for the ultimate odd-edge perfect-cuboid GPU sieve.

Runs `ugsieve` over [X0,X1) in resumable chunks.  EVERY GPU probe hit is verified twice,
independently and exactly, before anything is announced:
  (1) Python arbitrary-precision integers (math.isqrt),
  (2) the separate C++ __int128 program `verify_cuboid` (no shared code with the sieve).
A candidate is FOUND only if both agree.  Coverage is fail-closed: a chunk is recorded as
covered only when the kernel exits 0, every flagged x has been finished exactly on the CPU,
and no output overflowed.

usage: ugsieve_run.py X0 X1 --gpu G [--chunk N] [--tag T] [--exe PATH] [--repo PATH]
"""
import sys, os, json, subprocess, math, time, hashlib, tempfile, socket

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # ultimate_gpu_sieve/
REPO = os.path.dirname(ROOT)                      # perfect_cuboid_1000/

a = sys.argv[1:]
def opt(n, d=None):
    return a[a.index(n)+1] if n in a else d
X0, X1 = int(float(a[0])), int(float(a[1]))
gpu   = int(opt("--gpu", "0"))
CH    = int(float(opt("--chunk", "2e9")))
tag   = opt("--tag", "run")
EXE   = opt("--exe", os.path.join(HERE, "ugsieve"))
VER   = os.path.join(HERE, "verify_cuboid")
REPO  = opt("--repo", REPO)
EXTRA = opt("--extra", "").split() if opt("--extra") else None
ROOT  = os.path.join(REPO, "ultimate_gpu_sieve")
for d in ("checkpoints", "data", "logs"):
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)
CKPT  = os.path.join(ROOT, "checkpoints", f"{tag}.json")
LED   = os.path.join(ROOT, "data", f"coverage_{tag}.jsonl")
SURV  = os.path.join(ROOT, "data", "interesting_survivors.jsonl")
FOUND = os.path.join(REPO, "FOUND_CUBOID")
FJSON = os.path.join(REPO, "FOUND_CUBOID.json")

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

CFG = dict(exe_sha=sha(EXE), src_sha=sha(os.path.join(HERE, "ugsieve.cu")),
           ver_sha=sha(VER), mode=0, extra=EXTRA)
CFG_HASH = hashlib.sha256(json.dumps(CFG, sort_keys=True).encode()).hexdigest()[:16]

def issq(v):
    if v < 0: return False
    r = math.isqrt(v); return r*r == v

def verify_python(x, y, z):
    """exact, arbitrary precision, from the definition"""
    if min(x, y, z) <= 0: return None
    if len({x, y, z}) != 3: return None
    s = [x*x+y*y, x*x+z*z, y*y+z*z, x*x+y*y+z*z]
    if not all(issq(v) for v in s): return None
    return [math.isqrt(v) for v in s]

def verify_cpp(x, y, z):
    r = subprocess.run([VER, str(x), str(y), str(z)], capture_output=True, text=True)
    return (r.returncode == 0 and r.stdout.startswith("VERIFIED "), r.stdout.strip())

def factor(x):
    fs = {}; d = 3
    while d*d <= x:
        while x % d == 0: fs[d] = fs.get(d, 0)+1; x //= d
        d += 2
    if x > 1: fs[x] = fs.get(x, 0)+1
    return fs

def S_all(x):
    fs = factor(x); ps = list(fs.items()); legs = []
    def rec(i, u):
        if i == len(ps):
            v = x*x//u
            if u < v: legs.append((v-u)//2)
            return
        p, e = ps[i]; pw = 1
        for f in range(2*e+1): rec(i+1, u*pw); pw *= p
    rec(0, 1); return legs

def cpu_full_x(x):
    """exact, filter-free processing of one x (the reference semantics)"""
    S = S_all(x); sq = {c*c: c for c in S}; hits = []
    for i in range(len(S)):
        yi = S[i]*S[i]
        for j in range(i+1, len(S)):
            t = yi + S[j]*S[j]
            if t in sq: hits.append((S[i], S[j], sq[t]))
    return hits

def announce(x, y, z, pyd, cppout, ctx):
    if os.path.exists(FOUND):                      # NEVER overwrite an existing artifact
        alt = FOUND + time.strftime(".%Y%m%dT%H%M%SZ", time.gmtime())
    else:
        alt = FOUND
    rec = dict(a=x, b=y, c=z, d1=pyd[0], d2=pyd[1], d3=pyd[2], D=pyd[3],
               python_verified=True, cpp_verifier_output=cppout, config=CFG,
               config_hash=CFG_HASH, host=socket.gethostname(), gpu=gpu, tag=tag,
               timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), context=ctx)
    with open(alt, "w") as f:
        f.write(f"VERIFIED PERFECT CUBOID\nx={x}\ny={y}\nz={z}\n"
                f"d_xy={pyd[0]}\nd_xz={pyd[1]}\nd_yz={pyd[2]}\nD={pyd[3]}\n")
    jp = FJSON if alt == FOUND else alt + ".json"
    with open(jp, "w") as f: json.dump(rec, f, indent=1)
    bar = "!"*56
    for _ in range(5):
        print("\a" + bar); print("!!!!!!!!!!!! VERIFIED PERFECT CUBOID FOUND !!!!!!!!!!!!"); print(bar, flush=True)
    print(json.dumps(rec, indent=1), flush=True)

def load_ckpt():
    if not os.path.exists(CKPT): return None
    d = json.load(open(CKPT))
    if d.get("config_hash") != CFG_HASH:
        sys.exit(f"REFUSING TO RESUME: checkpoint {CKPT} was written under config "
                 f"{d.get('config_hash')} but this build is {CFG_HASH}. "
                 f"The elimination rules or binary changed; start a new tag.")
    return d

def save_ckpt(d):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(CKPT))
    with os.fdopen(fd, "w") as f: json.dump(d, f, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, CKPT)

ck = load_ckpt()
x0 = ck["next"] if ck and ck["X0"] == X0 and ck["X1"] == X1 else (X0 | 1)
totals = ck.get("totals", dict(x=0, probes=0, cuboids=0, secs=0.0)) if ck else dict(x=0, probes=0, cuboids=0, secs=0.0)
print(f"# ugsieve_run tag={tag} cfg={CFG_HASH} host={socket.gethostname()} gpu={gpu} "
      f"range=[{X0},{X1}) resume_at={x0} chunk={CH}", flush=True)

while x0 < X1:
    x1 = min(X1, x0 + CH); t0 = time.time()
    cmd = [EXE, str(x0), str(x1), str(gpu)] + (EXTRA if EXTRA else ["--mode", "0"])
    r = subprocess.run(cmd, capture_output=True, text=True)
    complete = (r.returncode == 0) and ("searched" in r.stderr) and \
               ("overflow" not in r.stderr.lower()) and ("error" not in r.stderr.lower())
    probes = 0; cuboids = []; flagged = []
    for line in r.stdout.splitlines():
        f = line.split()
        if not f: continue
        if f[0] == "P":
            probes += 1
            x = int(f[1]); y = int(f[2]) + (int(f[3]) << 64)
            z = int(f[4]) + (int(f[5]) << 64); c = int(f[6]) + (int(f[7]) << 64)
            pyd = verify_python(x, y, z)
            rec = dict(kind="probe_hit", x=x, y=y, z=z, c_from_hash=c,
                       exact_pass=pyd is not None, tag=tag,
                       time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            open(SURV, "a").write(json.dumps(rec) + "\n")
            if pyd is not None: cuboids.append((x, y, z, pyd, "gpu_probe"))
        elif f[0] == "F":
            if f[1] == "OVERFLOW": complete = False
            else: flagged.append(int(f[1]))
    for x in flagged:                       # exact, filter-free CPU completion
        tau = 1
        for e in factor(x).values(): tau *= 2*e+1
        if (tau-1)//2 > 40000:
            complete = False
            print(f"# flagged x={x} too large for CPU (|S_x|={(tau-1)//2}) -> chunk INCOMPLETE", flush=True)
            continue
        for (y, z, c) in cpu_full_x(x):
            pyd = verify_python(x, y, z)
            if pyd is not None: cuboids.append((x, y, z, pyd, "cpu_flagged"))
    for (x, y, z, pyd, ctx) in cuboids:
        ok, out = verify_cpp(x, y, z)       # independent second verifier
        if ok:
            announce(x, y, z, pyd, out, ctx)
            save_ckpt(dict(X0=X0, X1=X1, next=x0, config_hash=CFG_HASH, config=CFG,
                           totals=totals, halted_on_candidate=True))
            sys.exit(0)                     # stop the search safely
        else:
            open(SURV, "a").write(json.dumps(dict(kind="verifier_disagreement", x=x, y=y, z=z,
                 python=[str(v) for v in pyd], cpp=out, tag=tag)) + "\n")
            print(f"!! VERIFIER DISAGREEMENT on ({x},{y},{z}) -- python says cuboid, C++ says: {out}", flush=True)
    dt = time.time()-t0; nx = (x1-x0+1)//2
    row = dict(X0=x0, X1=x1, status="complete" if complete else "INCOMPLETE", probes=probes,
               flagged=len(flagged), cuboids=len(cuboids), secs=round(dt, 2),
               rate=round(nx/dt) if dt else 0, host=socket.gethostname(), gpu=gpu, tag=tag,
               cfg=CFG_HASH, gpu_stats=r.stderr.strip()[-260:],
               time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    open(LED, "a").write(json.dumps(row) + "\n")
    print(json.dumps({k: v for k, v in row.items() if k != "gpu_stats"}), flush=True)
    if not complete:
        print("# chunk INCOMPLETE -- not advancing the checkpoint; investigate before continuing", flush=True)
        sys.exit(3)
    totals["x"] += nx; totals["probes"] += probes; totals["cuboids"] += len(cuboids); totals["secs"] += dt
    x0 = x1
    save_ckpt(dict(X0=X0, X1=X1, next=x0, config_hash=CFG_HASH, config=CFG, totals=totals,
                   updated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
print(f"# RANGE COMPLETE [{X0},{X1})  totals={json.dumps(totals)}", flush=True)
