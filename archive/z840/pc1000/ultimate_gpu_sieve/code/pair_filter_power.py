#!/usr/bin/env python3
"""pair_filter_power.py -- measure the ACTUAL pruning power of each residue modulus on the
odd-edge search, on real x in the production range.

In the odd-edge search x is odd and y,z run over S_x = { (v-u)/2 : uv = x^2, u<v }, so
x^2+y^2 and x^2+z^2 are ALREADY perfect squares in Z.  The only residue information left is

    B_M(x) = { (ry,rz) : ry^2+rz^2 in QR(M)  AND  x^2+ry^2+rz^2 in QR(M) }

which is exactly the restriction of A_M to the slice, and is an exact necessary condition.
This measures, per modulus, the fraction of the ~|S_x|^2/2 pairs that survive -- individually
and cumulatively -- so filters can be ordered by (power / cost).
"""
import sys, os, json, random, math
from collections import Counter

def factor(x):
    fs = {}; d = 3
    while d*d <= x:
        while x % d == 0: fs[d] = fs.get(d,0)+1; x //= d
        d += 2
    if x > 1: fs[x] = fs.get(x,0)+1
    return fs

def S_all(x, fs):
    ps = list(fs.items()); legs = []
    def rec(i, u):
        if i == len(ps):
            v = x*x//u
            if u < v: legs.append((v-u)//2)
            return
        p,e = ps[i]; pw = 1
        for f in range(2*e+1): rec(i+1, u*pw); pw *= p
    rec(0,1); return sorted(legs)

def qr(M): return set((t*t) % M for t in range(M))

MODULI = [3,4,5,7,8,9,11,13,16,17,19,23,25,27,29,31,32,37,41,43,47,49,53,59,61,64,81,121,128,169,256]
QR = {M: qr(M) for M in MODULI}

def pair_ok(M, x2m, ry, rz):
    Q = QR[M]
    s = (ry*ry + rz*rz) % M
    if s not in Q: return False
    if (x2m + s) % M not in Q: return False
    return True

if __name__ == "__main__":
    X0 = int(float(sys.argv[1])); N = int(sys.argv[2]) if len(sys.argv)>2 else 40
    random.seed(12345)
    xs = sorted({random.randrange(X0|1, X0+2*10**9, 2) for _ in range(N)})
    tot_pairs = 0
    surv_single = Counter(); legs_tot = 0; nx = 0
    # cumulative pipeline in a chosen order
    order = None
    per_x = []
    for x in xs:
        fs = factor(x); S = S_all(x, fs); ns = len(S)
        if ns < 2: continue
        nx += 1; legs_tot += ns
        r = {M: [s % M for s in S] for M in MODULI}
        x2 = {M: (x*x) % M for M in MODULI}
        P = ns*(ns-1)//2; tot_pairs += P
        for M in MODULI:
            c = 0; rr = r[M]; xm = x2[M]; Q = QR[M]
            for i in range(ns):
                a = rr[i]
                for j in range(i+1, ns):
                    s = (a*a + rr[j]*rr[j]) % M
                    if s in Q and (xm+s) % M in Q: c += 1
            surv_single[M] += c
        per_x.append((x, ns))
    print(f"# x sampled: {nx}   mean |S_x| = {legs_tot/nx:.1f}   total pairs = {tot_pairs}")
    print(f"{'M':>5} {'survive':>12} {'frac':>8}  {'1/frac':>8}")
    rows=[]
    for M in MODULI:
        f = surv_single[M]/tot_pairs
        rows.append((M,f))
        print(f"{M:>5} {surv_single[M]:>12} {f:>8.5f}  {1/f if f>0 else float('inf'):>8.2f}")
    json.dump(dict(nx=nx, mean_legs=legs_tot/nx, tot_pairs=tot_pairs,
                   single={str(M): surv_single[M]/tot_pairs for M in MODULI}),
              open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "tables","pair_filter_power.json"),"w"), indent=1)
