#!/usr/bin/env python3
"""padic_join_check.py packed.txt engine_out.json [--levels J]
Exact Python re-computation of the packed problem (materialising Omega, so only for |Omega| <= 1e6) and comparison with the engine's output:
per disc the frontier sizes must match exactly and the ball sets must be identical (mod p^J)."""
import sys, json, itertools
fn, outfn = sys.argv[1], sys.argv[2]; levels = int(sys.argv[sys.argv.index("--levels")+1]) if "--levels" in sys.argv else 0
tok = open(fn).read().split(); pos = 0
def nxt():
    global pos; pos += 1; return int(tok[pos-1])
p, L, nF = nxt(), nxt(), nxt(); F = []
for _ in range(nF): n = nxt(); F.append([nxt() for _ in range(n)])
nd = nxt(); discs = []
for _ in range(nd):
    idx, M, sv, so, J = nxt(), nxt(), nxt(), nxt(), nxt(); discs.append((idx, M, sv, so, J, [nxt() for _ in range(M)]))
size = 1
for l in F: size *= len(l)
assert size <= 10**6, "check script materialises Omega; too large"
mL = p**L; Om = {0}
for l in F: Om = {(a + w) % mL for a in Om for w in l}
eng = json.load(open(outfn)); ed = {d["idx"]: d for d in eng["discs"]}
bad = 0
for idx, M, sv, so, J, c in discs:
    if levels: J = min(J, levels)
    front = [0]; sizes = []
    for j in range(1, J+1):
        m = p**(j+sv); S = {(o % m) * p**so % m for o in Om}; nx = []
        for t in front:
            for d in range(p):
                tt = t + d * p**(j-1); r = 0
                for u in reversed(c): r = (r*tt + u) % m
                if (r * p**sv) % m in S: nx.append(tt)
        front = nx; sizes.append(len(front))
        if not front: break
    e = ed[idx]; ok = (e["frontier"] == sizes) and (e["n_balls"] == len(front)) and (sorted(e["balls"]) == sorted(front)[:len(e["balls"])])
    print(f"disc {idx}: ref frontier {sizes} balls {len(front)} | engine {e['frontier']} balls {e['n_balls']} -> {'OK' if ok else 'MISMATCH'}")
    bad += (not ok)
print("ALL OK" if not bad else f"{bad} MISMATCHES"); sys.exit(1 if bad else 0)
