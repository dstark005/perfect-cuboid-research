#!/usr/bin/env python3
"""twistcover.py m n [--verbose] -- Idea A: covering-collection elimination via the Q-factorisation Q(t) = q1(t) q2(t),
   q1 = W t^2 - 2 V t + W,  q2 = W t^2 + 2 V t + W   (Res(q1,q2) = 16 V^2 W^2; P(t) = (V(t^2-1))^2 + (2 U t)^2 > 0, q1 > 0 on R).
A cuboid t = b/a (coprime) has q1~(a,b) = delta s^2 with delta squarefree, delta | 2 V W, delta > 0.  Hence
   C(Q) subset of  U_delta  t( G_delta(Q) ),   G_delta : delta u^2 = P(t) q1(t)   (genus 2, bielliptic via t -> 1/t).
With x = t + 1/t:  J(G_delta) ~ E'^(delta) x E''^(delta),  E' : Y^2 = (x+2)(Wx-2V)(V^2 x^2 + 4D),  E'' : Y^2 = (x-2)(Wx-2V)(V^2 x^2 + 4D)
(quadratic twists by delta).  If, for every locally solvable class delta, one of the two twists has PROVEN rank 0, then every G_delta(Q)
is the finite preimage of a finite torsion group and the fiber's cuboid t-values are among an explicit finite set, checked exactly.
Outputs one JSON row: data/twistcover/rows.jsonl."""
import sys, os, json, subprocess, math, time, itertools
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m, n = int(sys.argv[1]), int(sys.argv[2]); verbose = "--verbose" in sys.argv
OUT = next((a.split("=",1)[1] for a in sys.argv if a.startswith("--out=")), os.path.join(REPO, "data/twistcover/rows.jsonl"))
GP = os.environ.get("GP", "gp")
U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
def gp(script, timeout=1800):
    r = subprocess.run([GP, "-q", "-s", "2000000000"], input=script + "\nquit;\n", capture_output=True, text=True, timeout=timeout)
    return r.stdout.replace("\x1b[0;31m", "").replace("\x1b[0m", "")
def P(t): return V*V*t**4 + (4*U*U-2*V*V)*t*t + V*V
def q1(t): return W*t*t - 2*V*t + W
def factor(nn):
    fs = []; x = abs(nn); p = 2
    while p*p <= x:
        while x % p == 0: fs.append(p); x //= p
        p += 1
    if x > 1: fs.append(x)
    return sorted(set(fs))
# --- the two new elliptic curves E', E'' (Weierstrass models from the quartics) and a point-count regression test against G_1
out = gp(f"""E1=ellinit(ellfromeqn(y^2-((x+2)*({W}*x-{2*V})*({V*V}*x^2+{4*D})))); E2=ellinit(ellfromeqn(y^2-((x-2)*({W}*x-{2*V})*({V*V}*x^2+{4*D}))));
M1=ellminimalmodel(E1); M2=ellminimalmodel(E2); print(vector(5,i,component(M1,i))); print(vector(5,i,component(M2,i)));
print(ellglobalred(M1)[1]); print(ellglobalred(M2)[1]); print(ellrootno(M1)); print(ellrootno(M2));
f(t)=({V*V}*t^4+({4*U*U-2*V*V})*t^2+{V*V})*({W}*t^2-{2*V}*t+{W});
ok=1; lc={V*V*W}; forprime(p=5,200, if(({2*U*V*W*D}) % p == 0, next); c=0; for(t=0,p-1, v=f(t)%p; if(v==0, c++, if(kronecker(v,p)==1, c+=2))); c+=if(lc%p==0,1,if(kronecker(lc,p)==1,2,0)); ap1=ellap(M1,p); ap2=ellap(M2,p); if(c != p+1-ap1-ap2, ok=0; print("MISMATCH p=",p," count=",c," expected=",p+1-ap1-ap2)));
print("regression ",ok);""")
L = [l for l in out.splitlines() if l.strip()]
E1m, E2m, N1, N2, w1, w2 = L[0], L[1], int(L[2]), int(L[3]), int(L[4]), int(L[5]); reg = L[-1]
assert reg.strip() == "regression 1", "point-count regression failed: " + out[-500:]
# --- classes delta: squarefree positive divisors of 2VW
primes = factor(2*V*W); deltas = [math.prod(c) for k in range(len(primes)+1) for c in itertools.combinations(primes, k)]
# --- local solvability of Z_delta: exists t in Q_p with P(t) a square and q1(t)/delta a square (allowing zeros), at p | 2VW (delta>0 handles R)
def is_sq_mod(v, p, k):   # v in Z_p known mod p^k (as integer): decide square / nonsquare / undecided
    if v % p**k == 0: return None
    e = 0; x = v
    while x % p == 0: x //= p; e += 1
    if e >= k: return None
    if e % 2: return False
    if p == 2:
        if k - e < 3: return None
        return x % 8 == 1
    return pow(x % p, (p - 1) // 2, p) == 1
def local_ok(delta, p, depth=24):
    # search t = t0 + p^k * Z_p (affine chart) and t = 1/s, s in p Z_p; both P(t), q1(t)/delta must be squares (or zero -> then a square anyway)
    def chart_ok(val_fns, t0, k):
        if k > depth: return True   # undecided at depth -> keep (conservative: assume solvable)
        res = []
        for fn in val_fns:
            v = fn(t0); s = is_sq_mod(v, p, k)     # f(t0 + p^k Z_p) is known only modulo p^k (ask-math review 2026-08-29)
            res.append(s)
        if any(r is False for r in res): return False
        if all(r is True for r in res): return True
        return any(chart_ok(val_fns, t0 + j * p**k, k + 1) for j in range(p))
    # affine chart: t in Z_p
    fnsA = [lambda t: P(t), lambda t: q1(t) * delta]        # q1/delta square <=> q1*delta square
    if any(chart_ok(fnsA, t0, 1) for t0 in range(p)): return True
    # chart at infinity: t = 1/s, s in pZ_p: P(1/s) s^4 = V^2 + (4U^2-2V^2)s^2 + V^2 s^4, q1(1/s) s^2 = W - 2Vs + Ws^2
    fnsB = [lambda s: V*V + (4*U*U-2*V*V)*s*s + V*V*s**4, lambda s: (W - 2*V*s + W*s*s) * delta]
    return any(chart_ok(fnsB, p*j, 2) for j in range(p)) or chart_ok(fnsB, 0, 2)
t0 = time.time(); surv = []
for d in deltas:
    if all(local_ok(d, p) for p in primes): surv.append(d)
if verbose: print(f"classes {len(deltas)} -> locally solvable {len(surv)}: {surv}  [{time.time()-t0:.1f}s]", flush=True)
# --- rank bounds of the twists for surviving classes (PARI ellrank, 2-descent; upper bound 0 == proven rank 0)
def ranks(delta):
    """Root numbers first (a twist with w=-1 has odd rank, never 0); 2-descent (ellrank, capped) only on w=+1 twists; if the bound is
    [0, >0], fall back to L(E,1) via ellL1 when the conductor is small enough (else leave for the GPU L-value pipeline)."""
    Dd = delta if delta % 4 == 1 else 4*delta
    o = gp(f"E1=ellinit({E1m}); E2=ellinit({E2m}); T1=elltwist(E1,{Dd}); T2=elltwist(E2,{Dd}); print(ellrootno(T1),\" \",ellrootno(T2),\" \",elltors(T1)[1],\" \",elltors(T2)[1],\" \",ellglobalred(T1)[1],\" \",ellglobalred(T2)[1]);", timeout=600)
    try: w1, w2, t1, t2, N1, N2 = [int(x) for x in o.strip().splitlines()[-1].split()]
    except Exception: return dict(error="rootno: " + o[-200:])
    r = dict(w1=w1, w2=w2, tors1=t1, tors2=t2, N1=N1, N2=N2, r1=None, r2=None)
    for k, T, w, N in (("r1", "T1", w1, N1), ("r2", "T2", w2, N2)):
        if w != 1: continue
        try:
            o = gp(f"E1=ellinit({E1m}); E2=ellinit({E2m}); T1=elltwist(E1,{Dd}); T2=elltwist(E2,{Dd}); r=ellrank({T}); print(r[1],\" \",r[2]); if(r[1]==0 && r[2]>0 && ellglobalred({T})[1] < 10^12, print(ellL1({T},0)), print(-1));", timeout=1500)
            L = [l for l in o.strip().splitlines() if l.strip()]; lo, hi = [int(x) for x in L[-2].split()]; r[k] = [lo, hi]
            try: v = float(L[-1].replace(" E", "E"))
            except Exception: v = -1.0
            if lo == 0 and hi > 0 and v > 1e-6: r[k+"_Lnum"] = f"numeric L(E,1)={v:.4g} (EVIDENCE ONLY: certify via bounded GPU L-value or exact modular symbols)"
        except subprocess.TimeoutExpired: r[k] = "timeout"
        except Exception as e: r[k] = "error"
    r["rank0_factor"] = ("E'" if (r["r1"] not in (None,"timeout","error") and r["r1"][1] == 0) else "E''" if (r["r2"] not in (None,"timeout","error") and r["r2"][1] == 0) else None)   # certified only (2-descent upper bound 0)
    return r
res = {}; elim_possible = True
for d in surv:
    r = ranks(d); res[d] = r
    zero = r.get("rank0_factor") is not None
    if verbose: print(f"  delta={d}: E'^d rank {r.get('r1')} w={r.get('w1')} L={str(r.get('L1'))[:10]}  E''^d rank {r.get('r2')} w={r.get('w2')} L={str(r.get('L2'))[:10]}  -> rank-0 factor: {r.get('rank0_factor') if 'r1' in r else r.get('error','')[:80]}", flush=True)
    if not zero: elim_possible = False
def sf(x):
    y = 1
    for q in factor(x):
        e = 0
        while x % q == 0: x //= q; e += 1
        if e % 2: y *= q
    return y
row = dict(m=m, n=n, U=U, V=V, W=W, D=D, delta_W=sf(W), E1=E1m, E2=E2m, N1=N1, N2=N2, w1=w1, w2=w2, classes=len(deltas), locally_solvable=surv, ranks={str(k): v for k, v in res.items()}, criterion_all_classes_have_rank0_factor=elim_possible, secs=round(time.time()-t0, 1))
open(OUT, "a").write(json.dumps(row) + "\n")
print(f"({m},{n}) E'={E1m[:40]}.. N'={N1:.3e} w'={w1}; E''.. N''={N2:.3e} w''={w2}; classes {len(deltas)} -> {len(surv)} solvable {surv}; criterion: {elim_possible}")
