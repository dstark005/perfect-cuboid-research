"""finalize_uv328.py — aggregate the FULL 328-fiber E_uV attack (4GB + 6GB runs)
into a final classification and frontier count.

Reads (all TSV, cols: m n nz sem h n_affine complete eliminated time [peakRSS]):
  data/scan_independent/uv328_worker_00.tsv   (4GB run, worker 0)
  data/scan_independent/uv328_worker_01.tsv   (4GB run, worker 1)
  data/scan_independent/uv328_bigstack.tsv    (6GB run)
A fiber's status is the last non-(nz=-1) row across files, else nz=-1.

Writes data/uv328_final.json:
  eliminated: [(m,n)]            (nz=1)  -> frontier -= len
  dead:       [(m,n)]            (nz=0,  L=0 => rank 2)
  membound:   [(m,n)]            (nz=-1, stack overflow / OOM)
  counts + frontier before/after.
Pure Python, no sage — safe to run while the worker is active.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data", "scan_independent")
FILES = ["uv328_worker_00.tsv", "uv328_worker_01.tsv", "uv328_bigstack.tsv"]

def main():
    # (m,n) -> last nz (prefer nz != -1; among nz=-1 keep the last)
    status = {}
    order = []
    for fn in FILES:
        p = os.path.join(D, fn)
        if not os.path.exists(p):
            continue
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            if len(c) < 8:
                continue
            m, n = c[0], c[1]
            nz = int(c[2])
            key = (m, n)
            if key not in status:
                order.append(key)
            # a nz != -1 row is final; an nz=-1 row is provisional
            if nz != -1 or status.get(key) == -1:
                status[key] = nz
    elim = sorted([k for k, v in status.items() if v == 1])
    dead = sorted([k for k, v in status.items() if v == 0])
    memb = sorted([k for k, v in status.items() if v == -1])
    out = {
        "n_total": len(status),
        "n_eliminated": len(elim),
        "n_dead": len(dead),
        "n_membound": len(memb),
        "eliminated": [{"m": int(a), "n": int(b)} for a, b in elim],
        "dead": [{"m": int(a), "n": int(b)} for a, b in dead],
        "membound": [{"m": int(a), "n": int(b)} for a, b in memb],
        "frontier_before": 968,
        "frontier_after": 968 - len(elim),
    }
    with open(os.path.join(HERE, "..", "data", "uv328_final.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"total={out['n_total']}  eliminated={out['n_eliminated']}  "
          f"dead={out['n_dead']}  membound={out['n_membound']}")
    print(f"frontier: 968 -> {out['frontier_after']}")
    print(f"eliminated: {elim}")
    print(f"dead:       {dead}")
    print(f"membound:   {memb}")

if __name__ == "__main__":
    main()
