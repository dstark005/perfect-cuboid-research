#!/usr/bin/env python3
"""Parse the reference scan_full_M100.jsonl and independently reproduce the fiber enumeration."""
import json, math, os

SCAN = "papers/euler-brick-obstructions/paper3/data/scan_full_M100.jsonl"

# --- Parse reference scan ---
recs = []
with open(SCAN) as f:
    for line in f:
        line = line.strip()
        if line:
            recs.append(json.loads(line))

print(f"Reference scan records: {len(recs)}")
pairs = [(r["m"], r["n"]) for r in recs]
proven = [r for r in recs if r.get("proven")]
unproven = [r for r in recs if not r.get("proven")]
print(f"  proven = {len(proven)},  unproven = {len(unproven)}")

ms = [r["m"] for r in recs]; ns = [r["n"] for r in recs]
print(f"  m range: {min(ms)}..{max(ms)},  n range: {min(ns)}..{max(ns)}")
print(f"  all gcd(m,n)=1? {all(math.gcd(r['m'],r['n'])==1 for r in recs)}")
print(f"  all opposite parity? {all(((r['m']-r['n'])&1)==1 for r in recs)}")
print(f"  all n<m? {all(r['n']<r['m'] for r in recs)}")
print(f"  all max(m,n)<=100? {all(max(r['m'],r['n'])<=100 for r in recs)}")

# distribution of proven_via and method
from collections import Counter
via = Counter((r.get("proven_via"), r.get("proven_method")) for r in proven)
print("  proven_via/method breakdown:")
for k,v in sorted(via.items(), key=lambda x:-x[1]):
    print(f"    {k}: {v}")

# --- Independently enumerate: coprime, opposite-parity, 0<n<m<=100 ---
def coprime_odd(m,n):
    return math.gcd(m,n)==1 and ((m-n)&1)==1

indep = [(m,n) for m in range(2,101) for n in range(1,m) if coprime_odd(m,n)]
print(f"\nIndependent enumeration (gcd=1, opp parity, 0<n<m<=100): {len(indep)}")

indep_set = set(indep)
ref_set = set(pairs)
print(f"  intersection = {len(indep_set & ref_set)}")
print(f"  in reference but not independent: {len(ref_set - indep_set)}  (sample: {sorted(ref_set-indep_set)[:10]})")
print(f"  in independent but not reference: {len(indep_set - ref_set)}  (sample: {sorted(indep_set-ref_set)[:10]})")
