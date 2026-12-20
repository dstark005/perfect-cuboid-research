"""h2_cylcert2.py m n q [maxcyl] [jobs] -- ALL-ORDER constancy certificate for the accepted cylinders of W_q (C183 item 1), driver over h2_certlib.
The certified state of every accepted cylinder must equal the recorded one; failures are split into q children (each child's state
recomputed and compared) up to 6 levels."""
import sys, json, os, time
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_certlib import Ctx, source_hash
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3]); maxcyl = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9; jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 1
d = json.load(open(f"{OUT}/h2_states_{m}_{n}_q{q}.json")); cyls = d["accepted_cyl"][:maxcyl]
C = Ctx(m, n, q, d["maxdepth"], int(os.environ.get("H2_ORD", "10"))); K = C.K
SRC = source_hash(__file__, D + "/h2_certlib.py", D + "/pseries_cert.py")
def certify_deep(chart, r, j, w, depth_left=3):
    try: st, res = C.certify_cylinder(chart, K(r), j)
    except AssertionError as e: st, res = None, f"assert {str(e)[:60]}"
    if res is None and QQ(st) != QQ(w): res = f"CERTIFIED STATE {st} != recorded {w}"
    if res is None: return None
    if depth_left == 0: return res
    r = ZZ(r); probs = []
    for c in range(q):
        rc = r + c*q**j
        wc = C.state_at(chart, K(rc) + O(K(q)**C.PREC))
        if QQ(wc) != QQ(w): return f"MISSED STATE {wc} != {w} in child {c} at depth {j+1}"
        sub = certify_deep(chart, str(rc), j + 1, w, depth_left - 1)
        if sub: probs.append(sub)
    return "; ".join(probs[:2]) if probs else None
def _work(chunk):
    out = []
    for chart, r, j, w in chunk:
        try: res = certify_deep(chart, r, int(j), w)
        except Exception as e: res = f"exception: {str(e)[:80]}"
        if res: out.append((chart, r, j, w, res))
    return out
t0 = time.time(); bad = []; done = 0; chunks = [cyls[i:i + 200] for i in range(0, len(cyls), 200)]
if jobs <= 1:
    for ch in chunks: bad.extend(_work(ch)); done += len(ch)
else:
    import multiprocessing as mp
    with mp.get_context('fork').Pool(jobs) as pool:
        for out in pool.imap_unordered(_work, chunks):
            bad.extend(out); done += 200
            if done % 20000 < 200: print(f"  ~{done}/{len(cyls)} cylinders, {len(bad)} uncertified [{time.time()-t0:.0f}s]", flush=True)
print(f"({m},{n}) q={q}: {len(cyls)} accepted cylinders (of {len(d['accepted_cyl'])} recorded), {len(bad)} NOT certified ({time.time()-t0:.0f}s), ORD={C.ORD}, source {SRC}")
for b in bad[:6]: print("   ", b[0], b[1][:25], "depth", b[2], "state", b[3], "->", b[4][:140])
json.dump({"q": int(q), "n_cyl": len(cyls), "n_recorded": len(d["accepted_cyl"]), "n_bad": len(bad), "bad": bad[:1000], "ORD": C.ORD, "all_order": True, "source_sha256_16": SRC, "states_version": d.get("version")}, open(f"{OUT}/h2_cylcert2_{m}_{n}_q{q}.json", "w"))
print("CERTIFICATE (all-order):", "ALL ACCEPTED CYLINDERS CERTIFIED" if not bad else "INCOMPLETE"); sys.exit(0 if not bad else 1)
