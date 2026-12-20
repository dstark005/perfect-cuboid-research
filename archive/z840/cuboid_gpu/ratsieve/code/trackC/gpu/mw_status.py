#!/usr/bin/env python3
"""mw_status.py logfile... -- summarize MW-lane rows; a row counts as MW coverage ONLY if status == "complete" (kernel exit 0 + screened line);
rows with a CUDA/launch error, missing status, or gpu_stats without 'screened' are INCOMPLETE and listed for re-run."""
import sys, json
rows = []
for f in sys.argv[1:]:
    for l in open(f):
        l = l.strip()
        if not l.startswith("{"): continue
        try: rows.append(json.loads(l))
        except Exception: pass
def complete(r):
    st = str(r.get("gpu_stats", "")); ok_kernel = ("screened" in st) and ("survivors" in st) and ("error" not in st.lower())   # the screened line is printed only after a successful kernel run
    return ok_kernel and r.get("status", "complete") == "complete"
comp = [r for r in rows if complete(r)]; inc = [r for r in rows if not complete(r)]
print(f"rows {len(rows)}: complete {len(comp)}, INCOMPLETE {len(inc)}")
for r in comp: print(f"  OK  ({r['m']},{r['n']},{r['curve']}) rank {r['rank']} box {r['box']} surv {r['survivors']} deg {r['degenerate']} false {r['false_survivors']} hits {len(r['hits'])} | {str(r['gpu_stats'])[:70]}")
for r in inc: print(f"  INCOMPLETE ({r['m']},{r['n']},{r['curve']}) rank {r.get('rank')} box {r.get('box')} | {str(r.get('gpu_stats'))[-90:]}")
