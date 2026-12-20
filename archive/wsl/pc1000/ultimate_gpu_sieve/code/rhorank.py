#!/usr/bin/env python3
"""rhorank.py -- FIBRE ELIMINATOR for the exhaustive (t,u) model of the perfect cuboid.

MATHEMATICS (all re-derived and verified independently in this repo, see rho_lemma_verify.py):

The frontier's exhaustive model (GLOBAL_FRONTIER.md "CURRENT SCOPE OVERRIDE 2026-09-04") is
    A = 1+t^2u^2,  B = t^2+u^2,  F = AB = square,  G = AB-4t^2u^2 = square,  0<t,u<1,
    edges = ( t(1-u^2), u(1-t^2), 2tu ),
and it is EXHAUSTIVE with an inverse from every positive cuboid.  Homogenising t=a/b, u=c/e:
    X = ab(e^2-c^2),  Y = ce(b^2-a^2),  Z = 2abce
gives  X^2+Z^2 = (ab)^2(c^2+e^2)^2  and  Y^2+Z^2 = (ce)^2(a^2+b^2)^2  IDENTICALLY (verified), so two
of the four conditions are automatic; the other two are F and G.  The model is symmetric in t<->u.

In the split coordinates (a,rho) with R=rho^2 a cuboid gives a rational point (U,S),
U=(Y-Z)/a, S=2U(a^2-R)/a, on the genus-one quartic
    S^2 = (U^2-4)(U^2-4R^2)                                   [verified: residual 0]
with U outside the eight evident rational points -- because U in {0,+-2,+-2R} forces a=rho
(verified: the eliminants factor as a^2(a-rho)^2(a+rho)^2, and U=0 gives 16a^4rho^4 != 0).
Via x=U^2, y=SU the quartic double-covers the elliptic curve, whose integral model at rho=c/e is

    E_rho :  Y^2 = X (X - c^4) (X - e^4)                       [derived and verified here]

The eight evident quartic points map 2:1 onto the 4 torsion points of E_rho.  Hence

    rank E_rho(Q) = 0  AND  |E_rho(Q)_tors| = 4   ==>   NO perfect cuboid has parameter rho,

for EITHER of its two parameters.  That is an INFINITE elimination: the entire other-parameter line.

FAIL-CLOSED.  A fibre is recorded ELIMINATED only when the rank upper bound is 0 (or the analytic
rank is 0, which gives algebraic rank 0 unconditionally by Gross-Zagier-Kolyvagin + modularity)
AND the torsion order is exactly 4.  Anything else is kept.

usage: rhorank.py E0 E1 [--shard i/n] [--out FILE] [--stack GB] [--escalate]
"""
import subprocess, sys, os, json, time
from math import gcd

a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n)+1] if n in a else d
E0, E1 = int(a[0]), int(a[1])
shard = opt("--shard", "0/1"); si, sn = (int(x) for x in shard.split("/"))
OUT = opt("--out", None)
STACK = int(float(opt("--stack", "2"))) * 10**9
ESC = "--escalate" in a
BATCH = int(opt("--batch", "400"))

fib = [(c, e) for e in range(E0, E1+1) for c in range(1, e) if gcd(c, e) == 1]
fib = [f for i, f in enumerate(fib) if i % sn == si]
print(f"# rhorank shard {si}/{sn}: {len(fib)} fibres rho=c/e with {E0}<=e<={E1}", flush=True)

def gp_run(script, stack):
    r = subprocess.run(["gp", "-q", "-s", str(stack)], input=script,
                       capture_output=True, text=True, timeout=7200)
    return r.stdout

rows = []; t0 = time.time()
for i in range(0, len(fib), BATCH):
    chunk = fib[i:i+BATCH]
    lines = []
    for (c, e) in chunk:
        c4, e4 = c**4, e**4
        lines.append(f'E=ellinit([0,-({c4}+{e4}),0,{c4}*{e4},0]);'
                     f'v=ellrank(E);t=elltors(E);print("{c} {e} ",v[1]," ",v[2]," ",t[1]);')
    out = gp_run("\n".join(lines), STACK)
    und = []
    for line in out.splitlines():
        f = line.split()
        if len(f) < 5: continue
        c, e, lo, hi, tor = (int(x) for x in f[:5])
        if tor != 4:
            rows.append(dict(c=c, e=e, verdict="KEEP", why=f"torsion={tor}!=4")); continue
        if hi == 0:
            rows.append(dict(c=c, e=e, verdict="ELIMINATED", method="ellrank", rank=0, tors=tor))
        elif lo >= 1:
            rows.append(dict(c=c, e=e, verdict="POSITIVE", rank_lb=lo, rank_ub=hi, tors=tor))
        else:
            und.append((c, e, lo, hi))
    if und and ESC:                      # escalate: analytic rank 0 => algebraic rank 0 (GZK)
        el = []
        for (c, e, lo, hi) in und:
            c4, e4 = c**4, e**4
            el.append(f'E=ellinit([0,-({c4}+{e4}),0,{c4}*{e4},0]);ar=ellanalyticrank(E);'
                      f'print("{c} {e} ",ar[1]);')
        out2 = gp_run("\n".join(el), STACK*3)
        got = {}
        for line in out2.splitlines():
            f = line.split()
            if len(f) >= 3: got[(int(f[0]), int(f[1]))] = int(f[2])
        for (c, e, lo, hi) in und:
            ar = got.get((c, e))
            if ar == 0:
                rows.append(dict(c=c, e=e, verdict="ELIMINATED", method="analytic_rank_0_GZK",
                                 rank=0, tors=4))
            elif ar is not None and ar >= 1:
                rows.append(dict(c=c, e=e, verdict="POSITIVE", rank_lb=ar, analytic=ar, tors=4))
            else:
                rows.append(dict(c=c, e=e, verdict="KEEP", why="undetermined", lb=lo, ub=hi))
    else:
        for (c, e, lo, hi) in und:
            rows.append(dict(c=c, e=e, verdict="KEEP", why="undetermined", lb=lo, ub=hi))
    done = len(rows); el_ = sum(1 for r in rows if r["verdict"] == "ELIMINATED")
    print(f"  {done}/{len(fib)} done, {el_} eliminated [{time.time()-t0:.0f}s]", flush=True)

el_ = [r for r in rows if r["verdict"] == "ELIMINATED"]
po = [r for r in rows if r["verdict"] == "POSITIVE"]
ke = [r for r in rows if r["verdict"] == "KEEP"]
print(f"\n# shard {si}/{sn} complete in {time.time()-t0:.0f}s")
print(f"  ELIMINATED : {len(el_)}  ({100*len(el_)/max(len(rows),1):.1f}%)  <- each an INFINITE elimination")
print(f"  POSITIVE   : {len(po)}")
print(f"  KEPT       : {len(ke)}")
if OUT:
    with open(OUT, "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    print(f"  written {OUT}")
