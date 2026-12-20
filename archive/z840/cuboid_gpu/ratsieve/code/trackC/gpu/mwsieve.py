#!/usr/bin/env python3
"""mwsieve.py m n [--curve P|Q] [--box N1 [N2 N3]] [--gpu g] [--primes 64] [--control] -- Track C GPU pipeline:
MW structure (PARI: generators + torsion of E_P or E_Q) -> GPU modular sieve over coefficient vectors (mwsieve.cu) -> exact CPU
reconstruction of survivors (PARI ellmul/elladd, exact Q(t) or P(t) square test, C1 lifting).  --control: also enumerate the same box
exactly (like mw_enum) and assert the survivor set equals the exact set of vectors whose complementary form is a square."""
import sys, os, json, subprocess, struct, math, time, random
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]; m, n = int(args[0]), int(args[1])
def opt(name, default):
    if name in args: i = args.index(name); return args[i+1]
    return default
which = opt("--curve", "P"); gpu = int(opt("--gpu", "0")); NP = int(opt("--primes", "64")); control = "--control" in args
box = [int(x) for x in (args[args.index("--box")+1:args.index("--box")+4] if "--box" in args else ["100"]) if x.lstrip("-").isdigit()]
GP = os.environ.get("GP", "gp"); EXE = os.environ.get("MWSIEVE_EXE", next((os.path.join(HERE, e) for e in ("mwsieve2", "mwsieve") if os.path.exists(os.path.join(HERE, e))), os.path.join(HERE, "mwsieve")))
# frontier gate
_lf = os.path.join(REPO, "data/trackB/live_fibers.txt")
if not os.path.exists(_lf): print("FRONTIER FILE MISSING", file=sys.stderr); sys.exit(3)
if (m, n) not in {tuple(map(int, l.split())) for l in open(_lf) if l.strip() and not l.startswith("#")}: print(f"SKIP ({m},{n}): not live", file=sys.stderr); sys.exit(3)
U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
def P(t): return V*V*t**4 + (4*U*U-2*V*V)*t*t + V*V
def Q(t): return W*W*t**4 + 2*D*t*t + W*W
if which == "P": A, c, other, F4, F2 = V, 4*U*U-2*V*V, Q, W*W, 2*D          # sieve on C_P, test Q(t) = W^2 t^4 + 2D t^2 + W^2
else:            A, c, other, F4, F2 = W, 2*D, P, V*V, 4*U*U-2*V*V   # sieve on C_Q, test P(t) = V^2 t^4 + (4U^2-2V^2) t^2 + V^2
a = 2*A; E = [0, c, 0, a*(-2*A**3), a*a*(-A*A*c)]   # y^2 = x^3 + c x^2 + a4 x + a6 ; t = y/(2A(x+c))
a2, a4, a6 = E[1], E[3], E[4]
def gp(script, timeout=3600):
    r = subprocess.run([GP, "-q", "-s", "3000000000"], input=script + "\nquit;\n", capture_output=True, text=True, timeout=timeout)
    return r.stdout.replace("\x1b[0;31m", "").replace("\x1b[0m", "")
t0 = time.time()
o = gp(f"E=ellinit({E}); r=ellrank(E); if(#r[4]<r[1], r=ellrank(E,3)); T=elltors(E); TG=T[3]; tors=[[0]]; for(i=1,#TG, nt=[]; for(k=0,T[2][i]-1, for(j=1,#tors, nt=concat(nt,[if(tors[j]==[0],ellmul(E,TG[i],k),elladd(E,tors[j],ellmul(E,TG[i],k)))]))); tors=nt); print(#r[4]); print(r[2]); print(r[4]); print(tors); print(ellglobalred(E)[1]); print(E.disc);")
L = [l for l in o.strip().splitlines() if l.strip()]
ng, rhi, cond, disc = int(L[0]), int(L[1]), int(L[4]), int(L[5])
def parse_pts(s):
    s = s.strip()[1:-1]; pts = []
    for tok in s.replace("], [", "]|[").split("|"):
        tok = tok.strip().strip("[]")
        if tok == "0": pts.append(None); continue
        xs, ys = [Fr(v.strip()) for v in tok.split(",")]; pts.append((xs, ys))
    return pts
gens = parse_pts(L[2]) if ng > 0 else []; tors = parse_pts(L[3])
r = min(ng, 3)
if r == 0: print(json.dumps(dict(m=m, n=n, curve=which, note="no generator", rank_hi=rhi))); sys.exit(0)
# good primes ~ 2^30 not dividing 2*disc*A*W*D and denominators
primes = []; p = (1 << 30) + 1
while len(primes) < NP:
    p += 2
    if pow(2, p-1, p) != 1 or any(p % q == 0 for q in (3,5,7,11,13)): continue
    if (2*disc*A*W*D) % p == 0: continue
    primes.append(p)
def red(pt, p):
    if pt is None: return (0, 0, 1)
    x, y = pt
    if x.denominator % p == 0 or y.denominator % p == 0: return (0, 0, 1)
    return (x.numerator * pow(x.denominator, -1, p) % p, y.numerator * pow(y.denominator, -1, p) % p, 0)
blob = struct.pack("<Iii", len(primes), r, len(tors))
for p in primes:
    gx = [0]*3; gy = [0]*3; gi = [0]*3
    for i in range(r): gx[i], gy[i], gi[i] = red(gens[i], p)
    tx = [0]*16; ty = [0]*16; ti = [0]*16
    for k in range(len(tors)): tx[k], ty[k], ti[k] = red(tors[k], p)
    blob += struct.pack("<8Q", p, a2 % p, a4 % p, a6 % p, (2*A) % p, c % p, F4 % p, F2 % p)   # complementary form coefficients
    blob += struct.pack("<3Q3Q3B5x", *gx, *gy, *gi) + struct.pack("<16Q16Q16B", *tx, *ty, *ti)
datf = os.path.join(REPO, "data/trackC", f"mwsieve_{m}_{n}_{which}.bin"); open(datf, "wb").write(blob)
# --box b1 b2 b3 = per-rank bounds: rank 1 -> n1 <= b1 ; rank 2 -> |n1|,|n2| <= b2 ; rank 3 -> |ni| <= b3
if r == 1: N1, N2, N3 = box[0], 0, 0
elif r == 2: N1 = N2 = (box[1] if len(box) > 1 else box[0]); N3 = 0
else: N1 = N2 = N3 = (box[2] if len(box) > 2 else box[-1])
res = subprocess.run([EXE, datf, str(-N1), str(N1), str(-N2), str(N2), str(-N3), str(N3), str(gpu)], capture_output=True, text=True)
print("[mwsieve] " + res.stderr.strip(), file=sys.stderr)
complete = (res.returncode == 0) and ("screened" in res.stderr) and ("survivors" in res.stderr) and ("error" not in res.stderr.lower())
if not complete:
    # NEVER record zero survivors or coverage for a failed/partial kernel run (user rule 2026-08-29)
    row = dict(m=m, n=n, curve=which, rank=r, rank_hi=rhi, cond=cond, ntors=len(tors), box=[N1, N2, N3], primes=len(primes), status="INCOMPLETE", survivors=None, degenerate=None, false_survivors=None, hits=[], kernel_rc=res.returncode, gpu_stats=res.stderr.strip()[-200:], secs=round(time.time()-t0, 1))
    open(os.path.join(REPO, "data/trackC/mwsieve.jsonl"), "a").write(json.dumps(row) + "\n"); print(json.dumps(row)); sys.exit(4)
surv = [tuple(map(int, l.split())) for l in res.stdout.splitlines() if l.strip()]
# exact reconstruction of survivors
def exact_t(vec):
    n1, n2, n3, k = vec
    scr = f"E=ellinit({E}); G={L[2]}; tors={L[3]}; R=[0]; " + (f"R=elladd(E,R,ellmul(E,G[1],{n1})); " if r>=1 else "") + (f"R=elladd(E,R,ellmul(E,G[2],{n2})); " if r>=2 else "") + (f"R=elladd(E,R,ellmul(E,G[3],{n3})); " if r>=3 else "") + f"R=elladd(E,R,tors[{k+1}]); if(R==[0], print(\"INF\"), print(numerator(R[1]),\" \",denominator(R[1]),\" \",numerator(R[2]),\" \",denominator(R[2])));"
    o = gp(scr).strip().splitlines()[-1]
    if o == "INF": return None
    xn, xd, yn, yd = map(int, o.split()); x, y = Fr(xn, xd), Fr(yn, yd); den = 2*A*(x + c)
    return None if den == 0 else y/den
def issq(q):
    if q < 0: return False
    return math.isqrt(q.numerator)**2 == q.numerator and math.isqrt(q.denominator)**2 == q.denominator
hits = []; deg = []
for vec in surv:
    t = exact_t(vec)
    if t is None: deg.append((vec, "pole/inf")); continue
    if t in (0, 1, -1): deg.append((vec, str(t))); continue
    ok = issq(other(t))
    if ok:
        tt = t if abs(t) < 1 else 1/t; b_, a_ = abs(tt.numerator), abs(tt.denominator)
        lv = subprocess.run(["python3", os.path.join(REPO, "code/gpu/ratsieve/lift_verify.py"), str(m), str(n), str(a_), str(b_)], capture_output=True, text=True).stdout.strip()[-200:]
        hits.append((vec, str(t)[:80], lv)); print(f"*** HIT ({m},{n}) {which}: vec {vec} t={str(t)[:60]}: {lv}", flush=True)
    else: deg.append((vec, "FALSE-SURVIVOR: exact test failed"))
false_surv = [d for d in deg if d[1].startswith("FALSE")]
row = dict(m=m, n=n, curve=which, rank=r, rank_hi=rhi, cond=cond, ntors=len(tors), box=[N1, N2, N3], primes=len(primes), status="complete", survivors=len(surv), degenerate=len(deg)-len(false_surv), false_survivors=len(false_surv), hits=hits, secs=round(time.time()-t0, 1), gpu_stats=res.stderr.strip()[:120])
if control:
    # exact enumeration of the whole box and comparison (only feasible for small boxes)
    scr = f"E=ellinit({E}); G={L[2]}; tors={L[3]};\n"
    loops = f"for(n1=-{N1},{N1}," + (f"for(n2=-{N2},{N2}," if r>=2 else "") + (f"for(n3=-{N3},{N3}," if r>=3 else "") + "for(k=1,#tors, R=[0]; " + (f"R=elladd(E,R,ellmul(E,G[1],n1)); " if r>=1 else "") + (f"R=elladd(E,R,ellmul(E,G[2],n2)); " if r>=2 else "") + (f"R=elladd(E,R,ellmul(E,G[3],n3)); " if r>=3 else "") + "R=elladd(E,R,tors[k]); if(R==[0], print(n1,\" \",0,\" \",0,\" \",k-1,\" INF\"), print(n1,\" \"," + ("n2" if r>=2 else "0") + ",\" \"," + ("n3" if r>=3 else "0") + ",\" \",k-1,\" \",numerator(R[1]),\" \",denominator(R[1]),\" \",numerator(R[2]),\" \",denominator(R[2]))))" + ")"*(1 + (r>=2) + (r>=3)) + ";"
    o = gp(scr + loops, timeout=36000); exact_pass = set()
    for line in o.splitlines():
        f = line.split()
        if len(f) < 5: continue
        vec = tuple(int(v) for v in f[:4])
        if f[4] == "INF": exact_pass.add(vec); continue
        x, y = Fr(int(f[4]), int(f[5])), Fr(int(f[6]), int(f[7])); den = 2*A*(x + c)
        if den == 0: exact_pass.add(vec); continue
        t = y/den
        if issq(other(t)): exact_pass.add(vec)
    row["control_exact_pass"] = len(exact_pass); row["control_agree"] = (set(surv) == exact_pass)
    if not row["control_agree"]: row["control_diff"] = dict(gpu_only=sorted(set(surv)-exact_pass)[:10], exact_only=sorted(exact_pass-set(surv))[:10])
open(os.path.join(REPO, "data/trackC/mwsieve.jsonl"), "a").write(json.dumps(row) + "\n"); print(json.dumps(row))
