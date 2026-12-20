#!/usr/bin/env python3
"""mwsieve3.py m n [--curve P|Q] [--box N1 N2 N3] [--gpu g] [--primes 64] [--pmin 4096] [--control] [--out=file]
Track C MW sieve v3: periodic verdict tables over E(F_p) (no per-candidate group operations on the GPU).
Host: for each prime p (>= pmin, good reduction) enumerate E(F_p), compute the verdict of every point (complementary form square/0 or
pole or O), walk the cosets of <P1_bar> to get ord(P1_bar)-bit patterns, and for each lattice row (n2,n3,k) locate its start point
S = -N1*P1 + n2*P2 + n3*P3 + T_k -> (coset, offset).  GPU: rotated-pattern AND over primes (mwsieve3.cu).  Survivors are reconstructed
exactly with PARI and tested exactly; --control compares the survivor set with a full exact enumeration of the box (must agree).
Coverage is recorded ONLY for complete kernel runs (status field)."""
import sys, os, json, subprocess, struct, math, time
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]; m, n = int(args[0]), int(args[1])
def opt(name, default):
    if name in args: return args[args.index(name)+1]
    return default
which = opt("--curve", "P"); gpu = int(opt("--gpu", "0")); NP = int(opt("--primes", "64")); PMIN = int(opt("--pmin", "4096")); control = "--control" in args
OUT = next((a.split("=",1)[1] for a in args if a.startswith("--out=")), os.path.join(REPO, "data/trackC/mwsieve3.jsonl"))
box = [int(x) for x in (args[args.index("--box")+1:args.index("--box")+4] if "--box" in args else ["100"]) if x.lstrip("-").isdigit()]
GP = os.environ.get("GP", "gp"); EXE = os.environ.get("MWSIEVE3_EXE", os.path.join(HERE, "mwsieve3"))
BASIS = opt("--basis", os.environ.get("MW_BASIS"))
_lf = os.path.join(REPO, "data/trackB/live_fibers.txt")
if not os.path.exists(_lf): print("FRONTIER FILE MISSING", file=sys.stderr); sys.exit(3)
if (m, n) not in {tuple(map(int, l.split())) for l in open(_lf) if l.strip() and not l.startswith("#")}: print(f"SKIP ({m},{n}): not live", file=sys.stderr); sys.exit(3)
U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
def P(t): return V*V*t**4 + (4*U*U-2*V*V)*t*t + V*V
def Q(t): return W*W*t**4 + 2*D*t*t + W*W
if which == "P": A, c, other, F4, F2 = V, 4*U*U-2*V*V, Q, W*W, 2*D
else:            A, c, other, F4, F2 = W, 2*D, P, V*V, 4*U*U-2*V*V
a = 2*A; E = [0, c, 0, a*(-2*A**3), a*a*(-A*A*c)]; a2, a4, a6 = E[1], E[3], E[4]
def gp(script, timeout=3600):
    r = subprocess.run([GP, "-q", "-s", "3000000000"], input=script + "\nquit;\n", capture_output=True, text=True, timeout=timeout)
    return r.stdout.replace("\x1b[0;31m", "").replace("\x1b[0m", "")
t0 = time.time()
_gf = os.path.join(REPO, f"data/trackC/mw_gen_found_{m}_{n}_{which}.json"); _extra = ""
_cert = None
if BASIS and os.path.exists(BASIS):
    for _l in open(BASIS):
        try: _r = json.loads(_l)
        except Exception: continue
        if _r.get("m") == m and _r.get("n") == n and _r.get("curve") == which and _r.get("status") == "certified" and _r.get("model") == E: _cert = _r; break
if _cert is not None:
    _pts = ",".join(f"[{P[0]},{P[1]}]" for P in _cert["basis"])
    _extra = f"r=[{_cert['rank']},{_cert['rank']},0,[{_pts}]]; for(i=1,#r[4], if(!ellisoncurve(E,r[4][i]), error(\"certified basis point not on curve\"))); "
if os.path.exists(_gf):
    _g = json.load(open(_gf)); _extra = f"r[4]=concat(r[4],[[{_g['P'][0]},{_g['P'][1]}]]); if(!ellisoncurve(E,r[4][#r[4]]), error(\"external point not on curve\")); if(ellorder(E,r[4][#r[4]])!=0, error(\"external point is torsion\")); r[4]=ellsaturation(E,r[4],200); r[1]=max(r[1],#r[4]); "
o = gp((f"E=ellinit({E}); {_extra} T=elltors(E);" if _cert is not None else f"E=ellinit({E}); r=ellrank(E); if(#r[4]<r[1], r=ellrank(E,3)); {_extra} if(#r[4]<r[1] && #r[4]==0, r=ellrank(E,6)); T=elltors(E);") + " TG=T[3]; tors=[[0]]; for(i=1,#TG, nt=[]; for(k=0,T[2][i]-1, for(j=1,#tors, nt=concat(nt,[if(tors[j]==[0],ellmul(E,TG[i],k),elladd(E,tors[j],ellmul(E,TG[i],k)))]))); tors=nt); print(#r[4]); print(r[2]); print(r[4]); print(tors); print(ellglobalred(E)[1]); print(E.disc);", timeout=2400)
L = [l for l in o.strip().splitlines() if l.strip()]; ng, rhi, cond, disc = int(L[0]), int(L[1]), int(L[4]), int(L[5])
def parse_pts(s):
    s = s.strip()[1:-1]; pts = []
    for tok in s.replace("], [", "]|[").split("|"):
        tok = tok.strip().strip("[]")
        if tok == "0": pts.append(None); continue
        xs, ys = [Fr(v.strip()) for v in tok.split(",")]; pts.append((xs, ys))
    return pts
gens = parse_pts(L[2]) if ng > 0 else []; tors = parse_pts(L[3]); r = min(ng, 3); nt = len(tors)
if r == 0:
    row = dict(m=m, n=n, curve=which, rank=0, rank_hi=rhi, note="no generator", status="no_generator"); open(OUT, "a").write(json.dumps(row) + "\n"); print(json.dumps(row)); sys.exit(0)
if r == 1: N1, N2, N3 = box[0], 0, 0
elif r == 2: N1 = N2 = (box[1] if len(box) > 1 else box[0]); N3 = 0
else: N1 = N2 = N3 = (box[2] if len(box) > 2 else box[-1])
LEN = 2*N1 + 1
# ---------- per-prime precomputation ----------
def is_prime(q):
    if q < 2 or q % 2 == 0: return q == 2
    for w in range(3, int(q**0.5)+1, 2):
        if q % w == 0: return False
    return True
POOL = int(opt("--pool", str(2*NP))); SELFCHECK = "--selfcheck" in args
primes = []; q = PMIN | 1
while len(primes) < POOL:
    if is_prime(q) and (2*disc*A*W*D) % q != 0 and all((pt is None or (pt[0].denominator % q and pt[1].denominator % q)) for pt in gens + tors): primes.append(q)
    q += 2
def red(pt, p):
    if pt is None: return None
    x, y = pt; return (x.numerator * pow(x.denominator, -1, p) % p, y.numerator * pow(y.denominator, -1, p) % p)
def padd(Pp, Qp, p, A2, A4):
    if Pp is None: return Qp
    if Qp is None: return Pp
    x1, y1 = Pp; x2, y2 = Qp
    if x1 == x2:
        if (y1 + y2) % p == 0: return None
        lam = (3*x1*x1 + 2*A2*x1 + A4) * pow(2*y1, -1, p) % p
    else: lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam*lam - A2 - x1 - x2) % p; return (x3, (lam*(x1 - x3) - y1) % p)
def pmul(Pp, k, p, A2, A4):
    if k < 0: k = -k; Pp = None if Pp is None else (Pp[0], (-Pp[1]) % p)
    R = None
    while k:
        if k & 1: R = padd(R, Pp, p, A2, A4)
        Pp = padd(Pp, Pp, p, A2, A4); k >>= 1
    return R
per_prime = []; tpre = time.time(); densities = {}
nrows = nt * (2*N2+1 if r >= 2 else 1) * (2*N3+1 if r >= 3 else 1)
for p in primes:
    assert is_prime(p), p   # deterministic primality (trial division), not a Fermat test
    A2, A4, A6 = a2 % p, a4 % p, a6 % p; twoA = (2*A) % p; cc = c % p; f4, f2 = F4 % p, F2 % p
    sq = bytearray(p); 
    for x in range(p): sq[x*x % p] = 1
    # verdict per point, indexed by (x, y)
    verdict = {}
    for x in range(p):
        rhs = (x*x*x + A2*x*x + A4*x + A6) % p
        if rhs == 0: ys = [0]
        elif sq[rhs]: y0 = pow(rhs, (p+1)//4, p) if p % 4 == 3 else None
        else: continue
        if rhs != 0:
            if y0 is None or y0*y0 % p != rhs:   # generic sqrt (Tonelli) fallback for p = 1 mod 4
                # simple search via exponent for p%4==1: use Tonelli-Shanks
                qq, s = p-1, 0
                while qq % 2 == 0: qq //= 2; s += 1
                z = 2
                while sq[z]: z += 1
                Mx, cz, tz, Rz = s, pow(z, qq, p), pow(rhs, qq, p), pow(rhs, (qq+1)//2, p)
                while tz != 1:
                    i, t2 = 0, tz
                    while t2 != 1: t2 = t2*t2 % p; i += 1
                    b = pow(cz, 1 << (Mx-i-1), p); Mx = i; cz = b*b % p; tz = tz*cz % p; Rz = Rz*b % p
                y0 = Rz
            ys = [y0, (-y0) % p] if y0 != 0 else [0]
        den = twoA * (x + cc) % p
        for y in ys:
            if den == 0: verdict[(x, y)] = 1; continue
            t = y * pow(den, -1, p) % p; t2 = t*t % p; Fv = (f4*t2*t2 + f2*t2 + f4) % p
            verdict[(x, y)] = 1 if (Fv == 0 or sq[Fv]) else 0
    verdict[None] = 1
    G = [red(g, p) for g in gens[:r]]; Tk = [red(t, p) for t in tors]
    # order of P1_bar and coset walks
    P1 = G[0]; ordP1 = 1; R = P1
    while R is not None: R = padd(R, P1, p, A2, A4); ordP1 += 1
    pos = {}; patterns = []
    for start in list(verdict.keys()):
        if start in pos: continue
        cid = len(patterns); bits = 0; R = start
        for j in range(ordP1):
            pos[R] = (cid, j)
            if verdict[R]: bits |= (1 << j)
            R = padd(R, P1, p, A2, A4)
        patterns.append(bits)
    words = (ordP1 + 64 + 63)//64 + 1; Lb = words*64; packed = b""
    for bits in patterns:
        rep = 0; k = 0
        while k < Lb: rep |= bits << k; k += ordP1
        packed += (rep & ((1 << Lb) - 1)).to_bytes(words*8, "little")
    densities[p] = sum(verdict.values()) / len(verdict)
    if SELFCHECK:   # falsification item 1-2: every coset pattern bit must equal the direct verdict of the walked point, incl. wraparound
        for start, (cid, off) in pos.items():
            if off != 0: continue          # walk each coset once from its representative
            R = start
            for j in range(ordP1):
                assert ((patterns[cid] >> ((off + j) % ordP1)) & 1) == verdict[R], (p, start, j)
                R = padd(R, P1, p, A2, A4)
            assert R == start, (p, "period")
    # geometry for GPU row placement: base = -N1*P1, generators 2,3, torsion, and the position table over E(F_p)
    base = pmul(P1, -N1, p, A2, A4); P2 = G[1] if r >= 2 else None; P3 = G[2] if r >= 3 else None
    postab = [0]*(2*p+1)
    for pt, (cid, off) in pos.items():
        idx = 2*p if pt is None else 2*pt[0] + (1 if pt[1] > p - pt[1] else 0)
        postab[idx] = (cid << 16) | off
    def enc(pt): return (0, 0, 1) if pt is None else (pt[0], pt[1], 0)
    bx, by, bi = enc(base); g2 = enc(P2); g3 = enc(P3)
    tx = [0]*16; ty = [0]*16; ti = [0]*16
    for k in range(nt): tx[k], ty[k], ti[k] = enc(Tk[k])
    geo = struct.pack("<3Q", p, A2, A4) + struct.pack("<2QB7x", bx, by, bi) + struct.pack("<2QB7x", *g2) + struct.pack("<2QB7x", *g3) + struct.pack("<16Q16Q16B", *tx, *ty, *ti) + b"\x00"*8
    # struct PrimeGeo layout: p,a2,a4 (24) | bx,by (16) binf(1) pad(7) | g2x,g2y(16) g2inf(1) pad(7) | g3x,g3y(16) g3inf(1) pad(7) | tx[16] ty[16] (256) tinf[16] (16) pad[5] -> round to 8
    assert len(geo) == 376, len(geo)
    per_prime.append((ordP1, words, len(patterns), packed, geo, postab, p))
keep = sorted(range(len(per_prime)), key=lambda i: densities[per_prime[i][6]])[:NP]; keep.sort(); per_prime = [per_prime[i] for i in keep]; primes = [per_prime[i][6] for i in range(len(per_prime))]
blob = struct.pack("<IIQiiqq", len(primes), nrows, LEN, r, nt, N2, N3)
for ordP1, words, ncos, packed, geo, postab, pp in per_prime: blob += struct.pack("<III", ordP1, words, ncos) + packed + geo + struct.pack(f"<{2*pp+1}I", *postab)
datf = os.path.join(REPO, "data/trackC", f"mwsieve3_{m}_{n}_{which}.bin"); open(datf, "wb").write(blob)
tpre = time.time() - tpre
res = subprocess.run([EXE, datf, str(gpu)], capture_output=True, text=True)
print("[mwsieve3] precompute %.1fs; %s" % (tpre, res.stderr.strip()), file=sys.stderr)
complete = (res.returncode == 0) and ("screened" in res.stderr) and ("survivors" in res.stderr) and ("error" not in res.stderr.lower())
if not complete:
    row = dict(m=m, n=n, curve=which, rank=r, rank_hi=rhi, cond=cond, ntors=nt, box=[N1, N2, N3], primes=len(primes), pmin=PMIN, status="INCOMPLETE", survivors=None, kernel_rc=res.returncode, gpu_stats=res.stderr.strip()[-200:], secs=round(time.time()-t0, 1))
    open(OUT, "a").write(json.dumps(row) + "\n"); print(json.dumps(row)); sys.exit(4)
def row_to_vec(rowi, i):
    k = rowi % nt; q = rowi // nt; n2 = (q % (2*N2+1)) - N2 if r >= 2 else 0; q = q // (2*N2+1) if r >= 2 else q; n3 = q - N3 if r >= 3 else 0
    return (i - N1, n2, n3, k)
surv = sorted({row_to_vec(int(l.split()[0]), int(l.split()[1])) for l in res.stdout.splitlines() if l.strip()})
def issq(qq):
    if qq < 0: return False
    return math.isqrt(qq.numerator)**2 == qq.numerator and math.isqrt(qq.denominator)**2 == qq.denominator
def exact_t(vec):
    n1, n2, n3, k = vec
    scr = f"E=ellinit({E}); G={L[2]}; tors={L[3]}; R=[0]; R=elladd(E,R,ellmul(E,G[1],{n1})); " + (f"R=elladd(E,R,ellmul(E,G[2],{n2})); " if r>=2 else "") + (f"R=elladd(E,R,ellmul(E,G[3],{n3})); " if r>=3 else "") + f"R=elladd(E,R,tors[{k+1}]); if(R==[0], print(\"INF\"), print(numerator(R[1]),\" \",denominator(R[1]),\" \",numerator(R[2]),\" \",denominator(R[2])));"
    oo = gp(scr).strip().splitlines()[-1]
    if oo == "INF": return None
    xn, xd, yn, yd = map(int, oo.split()); x, y = Fr(xn, xd), Fr(yn, yd); den = 2*A*(x + c)
    return None if den == 0 else y/den
hits = []; deg = 0; false_surv = 0
for vec in surv:
    t = exact_t(vec)
    if t is None or t in (0, 1, -1): deg += 1; continue
    if issq(other(t)):
        tt = t if abs(t) < 1 else 1/t; b_, a_ = abs(tt.numerator), abs(tt.denominator)
        lv = subprocess.run(["python3", os.path.join(REPO, "code/gpu/ratsieve/lift_verify.py"), str(m), str(n), str(a_), str(b_)], capture_output=True, text=True).stdout.strip()[-200:]
        hits.append((vec, str(t)[:80], lv)); print(f"*** HIT ({m},{n}) {which}: vec {vec} t={str(t)[:60]}: {lv}", flush=True)
    else: false_surv += 1
row = dict(m=m, n=n, curve=which, rank=r, rank_hi=rhi, cond=cond, ntors=nt, box=[N1, N2, N3], primes=len(primes), pmin=PMIN, mean_pass_density=round(sum(densities[pp] for pp in primes)/len(primes), 4), status="complete", survivors=len(surv), degenerate=deg, false_survivors=false_surv, hits=hits, precompute_s=round(tpre, 1), secs=round(time.time()-t0, 1), gpu_stats=res.stderr.strip()[:120], time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
if control:
    scr = f"E=ellinit({E}); G={L[2]}; tors={L[3]};\n"
    loops = f"for(n1=-{N1},{N1}," + (f"for(n2=-{N2},{N2}," if r>=2 else "") + (f"for(n3=-{N3},{N3}," if r>=3 else "") + "for(k=1,#tors, R=[0]; R=elladd(E,R,ellmul(E,G[1],n1)); " + (f"R=elladd(E,R,ellmul(E,G[2],n2)); " if r>=2 else "") + (f"R=elladd(E,R,ellmul(E,G[3],n3)); " if r>=3 else "") + "R=elladd(E,R,tors[k]); if(R==[0], print(n1,\" \"," + ("n2" if r>=2 else "0") + ",\" \"," + ("n3" if r>=3 else "0") + ",\" \",k-1,\" INF\"), print(n1,\" \"," + ("n2" if r>=2 else "0") + ",\" \"," + ("n3" if r>=3 else "0") + ",\" \",k-1,\" \",numerator(R[1]),\" \",denominator(R[1]),\" \",numerator(R[2]),\" \",denominator(R[2]))))" + ")"*(1 + (r>=2) + (r>=3)) + ";"
    oo = gp(scr + loops, timeout=36000); exact_pass = set()
    for line in oo.splitlines():
        f = line.split()
        if len(f) < 5: continue
        vec = tuple(int(v) for v in f[:4])
        if f[4] == "INF": exact_pass.add(vec); continue
        x, y = Fr(int(f[4]), int(f[5])), Fr(int(f[6]), int(f[7])); den = 2*A*(x + c)
        if den == 0: exact_pass.add(vec); continue
        if issq(other(y/den)): exact_pass.add(vec)
    row["control_exact_pass"] = len(exact_pass); row["control_agree"] = (set(surv) == exact_pass)
    if not row["control_agree"]: row["control_diff"] = dict(gpu_only=sorted(set(surv)-exact_pass)[:10], exact_only=sorted(exact_pass-set(surv))[:10])
open(OUT, "a").write(json.dumps(row) + "\n"); print(json.dumps(row))
