#!/usr/bin/env python3
"""mw_enum.py m n N [--curve P|Q] [--out file] -- TRACK C1: generate Euler-brick t-values of fiber (m,n) from the Mordell-Weil group of
C_P: w^2 = P(t)  (or C_Q: w^2 = Q(t)) and test the OTHER square condition exactly.  Every perfect cuboid t of the fiber is the t-coordinate of
a rational point of C_P, so enumerating all points nP + T (|n| <= N, T torsion; rank-2: a box) covers ALL Euler bricks of the fiber up to
canonical height ~N^2 * hhat -- exponentially beyond any box search in t.
Maps (exact): P(t) = V^2 t^4 + c t^2 + V^2, c = 4U^2-2V^2:  u = w + V t^2, v^2 = (u^2 - V^2)(2 V u + c), t = v/(2 V u + c);  Weierstrass
scaling x = a u, y = a v with a = 2V:  y^2 = x^3 + c x^2 + a(-2V^3) x + a^2 (-V^2 c) ... (computed symbolically below).  Same for Q with (W, 2D).
Outputs a JSON row (points enumerated, max digits, hits) and lifts any hit with lift_verify.py."""
import sys, os, json, subprocess, math, time
sys.set_int_max_str_digits(0)
from fractions import Fraction as Fr
REPO = "/home/researcher/cuboid_ryzen"
m, n, N = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
which = next((sys.argv[i+1] for i, a in enumerate(sys.argv) if a == "--curve"), "P")
FIND = next((Fr(a.split("=",1)[1]) for a in sys.argv if a.startswith("--find=")), None)
OUT = next((a.split("=",1)[1] for a in sys.argv if a.startswith("--out=")), os.path.join(REPO, "data/trackC/mw_enum.jsonl"))
GP = os.environ.get("GP", "gp")
# FRONTIER GATE (constructive search on a fiber): canonical live list, fail closed
_lf = next((f for f in (os.path.join(REPO, "data/trackB/live_fibers.txt"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "live_fibers.txt")) if os.path.exists(f)), None)
if _lf is None: print("FRONTIER FILE MISSING -> refusing to search", file=sys.stderr); sys.exit(3)
if (m, n) not in {tuple(map(int, l.split())) for l in open(_lf) if l.strip() and not l.startswith("#")}: print(f"SKIP ({m},{n}): not live", file=sys.stderr); sys.exit(3)
U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
def P(t): return V*V*t**4 + (4*U*U-2*V*V)*t*t + V*V
def Q(t): return W*W*t**4 + 2*D*t*t + W*W
if which == "P": A, c, other, othername = V, 4*U*U-2*V*V, Q, "Q"
else:            A, c, other, othername = W, 2*D, P, "P"
# cubic: v^2 = (u^2 - A^2)(2 A u + c) = 2A u^3 + c u^2 - 2A^3 u - A^2 c ; scale x = a u, y = a v with a = 2A: y^2 = x^3 + c x^2 + a(-2A^3) x + a^2(-A^2 c)
a = 2*A; E = [0, c, 0, a*(-2*A**3), a*a*(-A*A*c)]
def gp(script, timeout=3600):
    r = subprocess.run([GP, "-q", "-s", "3000000000"], input=script + "\nquit;\n", capture_output=True, text=True, timeout=timeout)
    return r.stdout.replace("\x1b[0;31m", "").replace("\x1b[0m", "")
t0 = time.time()
o = gp(f"E=ellinit({E}); r=ellrank(E); if(#r[4] < r[1], r=ellrank(E,3)); if(#r[4] < r[1], r=ellrank(E,5)); T=elltors(E); print(#r[4]); print(r[2]); print(T[1]); print(T[3]); print(r[4]); print(ellglobalred(E)[1]);", timeout=1800)
L = [l for l in o.strip().splitlines() if l.strip()]
rlo, rhi, ntors, torsgens, gens, cond = int(L[0]), int(L[1]), int(L[2]), L[3], L[4], int(L[5])
def issq(q):
    if q < 0: return False
    return math.isqrt(q.numerator)**2 == q.numerator and math.isqrt(q.denominator)**2 == q.denominator
def t_of(x, y):
    if x is None: return None
    u, v = Fr(x, a), Fr(y, a); den = 2*A*u + c
    if den == 0: return None
    t = v/den
    # sanity: the point must map to a point of the quartic: (u - A t^2)^2 == P(t) (resp Q)
    w = u - A*t*t; f = P(t) if which == "P" else Q(t)
    assert w*w == f, "map check failed"
    return t
# generate points: PARI does the group law exactly; we stream nP+T for |n|<=N (rank 1) or a box (rank 2), printing x,y as rationals
npts = 0; maxdig = 0; hits = []; degenerate = set()
gens_list = gens.strip("[]"); ng = rlo
if ng == 0:
    row = dict(m=m, n=n, curve=which, rank=[rlo, rhi], cond=cond, note=("rank 0: finite point set" if rhi == 0 else "NO GENERATOR FOUND (ellrank effort 5): enumeration impossible"), points=0, max_digits=0, hits=[], time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    open(OUT, "a").write(json.dumps(row) + "\n"); print(json.dumps(row)); sys.exit(0)
script = f"""E=ellinit({E}); G={gens}; T=elltors(E); TG=T[3]; tors=[[0]]; for(i=1,#TG, nt=[]; for(k=0,T[2][i]-1, for(j=1,#tors, nt=concat(nt,[if(tors[j]==[0],ellmul(E,TG[i],k),elladd(E,tors[j],ellmul(E,TG[i],k)))]))); tors=nt);
emit(Pt)= if(Pt==[0], print("INF"), print(numerator(Pt[1])," ",denominator(Pt[1])," ",numerator(Pt[2])," ",denominator(Pt[2])));
"""
if ng == 1:
    script += f"for(k=-{N},{N}, Pk=ellmul(E,G[1],k); for(j=1,#tors, emit(elladd(E,Pk,tors[j]))));"
else:
    Nb = max(2, N // 6) if ng == 2 else max(2, N // 20)      # rank 2: box side N/6 (~4x fewer digits per point); rank >= 3: N/20
    if ng == 2: script += f"for(k1=-{Nb},{Nb}, for(k2=-{Nb},{Nb}, Pk=elladd(E,ellmul(E,G[1],k1),ellmul(E,G[2],k2)); for(j=1,#tors, emit(elladd(E,Pk,tors[j])))));"
    else:       script += f"for(k1=-{Nb},{Nb}, for(k2=-{Nb},{Nb}, for(k3=-{Nb},{Nb}, Pk=elladd(E,elladd(E,ellmul(E,G[1],k1),ellmul(E,G[2],k2)),ellmul(E,G[3],k3)); for(j=1,#tors, emit(elladd(E,Pk,tors[j]))))));"
o = gp(script, timeout=36000)
seen = set()
for line in o.splitlines():
    line = line.strip()
    if not line or line == "INF": continue
    try: xn, xd, yn, yd = map(int, line.split())
    except ValueError: continue
    # x = xn/xd, y = yn/yd ; u = x/a, v = y/a
    u, v = Fr(xn, xd)/a, Fr(yn, yd)/a; den = 2*A*u + c
    if den == 0: continue
    t = v/den
    if t in seen: continue
    seen.add(t); npts += 1
    if FIND is not None and (t == FIND or t == 1/FIND or t == -FIND or t == -1/FIND): print(f"FOUND control point t={t} as MW point (line: {line[:60]})", flush=True)
    w = u - A*t*t; f = P(t) if which == "P" else Q(t)
    assert w*w == f, f"map check failed at {t}"
    maxdig = max(maxdig, len(str(abs(t.numerator))), len(str(t.denominator)))
    if t in (0, 1, -1): degenerate.add(str(t)); continue
    if issq(other(t)):
        hits.append(str(t)); tt = t if abs(t) < 1 else 1/t; b_, a_ = tt.numerator, tt.denominator   # t = b/a convention
        lv = subprocess.run(["python3", os.path.join(REPO, "code/gpu/ratsieve/lift_verify.py"), str(m), str(n), str(abs(a_)), str(abs(b_))], capture_output=True, text=True).stdout.strip()[-300:]
        print(f"*** HIT fiber ({m},{n}) curve {which}: t={t} makes {othername}(t) a square: {lv}", flush=True)
row = dict(m=m, n=n, curve=which, rank=[rlo, rhi], cond=cond, tors=ntors, N=N, points=npts, max_digits=maxdig, degenerate_seen=sorted(degenerate), hits=hits, secs=round(time.time()-t0, 1), time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
open(OUT, "a").write(json.dumps(row) + "\n"); print(json.dumps(row))
