"""h2_findgen2.py m n name [jobs] -- second generator search: mwrank second descent with large bounds (-b 20/30/40) on every curve of the
isogeny class of E_name (rank 1 proven; generator of large height).  Writes h2_gen_found_{m}_{n}_{name}.json on success."""
import sys, json, os, time, re, multiprocessing as mp
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, name = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 8
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]) if name == "E1" else EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
Em = E.minimal_model(); curves = list(Em.isogeny_class().curves)
tasks = [(i, b) for b in (20, 30, 40) for i in range(len(curves))]
def work(task):
    i, b = task; C = curves[i]; t0 = time.time()
    try:
        out = C.mwrank(options=f"-v0 -b {b} -p 200")
        pts = re.findall(r"Generator (\d+) is \[([^\]]+)\]", out) or re.findall(r"\[(-?\d+):(-?\d+):(-?\d+)\]", out)
        for g in re.findall(r"\[(-?\d+):(-?\d+):(-?\d+)\]", out):
            x, y, z = [ZZ(t) for t in g]
            if z == 0: continue
            P = C(x/z, y/z**2) if False else None
            try: P = C(QQ(x)/QQ(z), QQ(y)/QQ(z)**1)
            except Exception:
                try: P = C(QQ(x)/QQ(z), QQ(y)/(QQ(z)**3 if False else QQ(z)))
                except Exception: continue
            if P.order() == oo: return (task, [str(P[0]), str(P[1])], time.time() - t0, out[-200:])
        return (task, None, time.time() - t0, out[-200:])
    except Exception as e: return (task, f"err {str(e)[:60]}", time.time() - t0, "")
t0 = time.time(); found = None
with mp.get_context('fork').Pool(jobs) as pool:
    for task, res, dt, tail in pool.imap_unordered(work, tasks):
        print(f"  curve {task[0]} -b {task[1]}: {'POINT' if isinstance(res, list) else res} [{dt:.0f}s] {tail.replace(chr(10), ' ')[-120:]}", flush=True)
        if isinstance(res, list):
            found = {"curve": [str(c) for c in curves[task[0]].ainvs()], "P": res, "method": ["mwrank", task[0], task[1]], "name": name}
            json.dump(found, open(f"{OUT}/h2_gen_found_{m}_{n}_{name}.json", "w")); print("FOUND:", found, flush=True); pool.terminate(); break
print("DONE" if found else "NO POINT FOUND", f"[{time.time()-t0:.0f}s]")
