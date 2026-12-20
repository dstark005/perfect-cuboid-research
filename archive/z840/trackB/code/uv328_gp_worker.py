#!/usr/bin/env python3
"""uv328_gp_worker.py <fibers.txt> <out.tsv> [workers]
Supervisor for the pure-PARI/GP Track-B child (code/uv328_gp_child.gp), the
Sage-free port of uv328_bigstack_child.py. Runs one isolated `gp` process per
fiber (an OOM/crash cannot take down the supervisor), resumable (skips any (m,n)
already present in out.tsv with nz != -1), appends 10-column TSV rows:
    m  n  nz  sem  h_count  n_affine  complete  eliminated  time  peakRSS
- nz: 1 = L(E,1)!=0 (rank exactly 0); 0 = L(E,1)==0 (rank>=1) or w==-1 (rank odd);
  -1 = computation failed (row preserved, NOT an elimination).
- sem: -1 (the conductor functions are unavailable in this GP build; sem is a
  diagnostic-only column and is unused by the elim criterion).
- h/na/comp/elim: -1 when nz!=1 (lift count only runs when nz==1, as in the Sage child).
- peakRSS: -1.00 (not measured here; the GP child is CPU-bound, RSS ~100MB).
Every fiber with elim==1 must be 2-verified with code/verify_lift_closedform.py.
"""
import sys, os, time, subprocess, re, multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
CHILD = os.path.join(HERE, "uv328_gp_child.gp")
GP_BIN = os.environ.get("GP_BIN", "gp")
GP_TIMEOUT = int(os.environ.get("GP_TIMEOUT", "10800"))  # 3h/fiber default.
# rank-0 fibers: ~1550s (ellL1, GMP-bound, same on WSL and Z840). rank>=1 (L=0,
# the vanishing case) is SLOWER and is the slow tail: at realprecision 50 three
# test fibers exceeded 3600s (timed out) while (65,24) rank-2 took 2575s; the
# child now runs at rp=30 (faster vanishing case), so 3h is a safe upper bound.
# Override per-run via the GP_TIMEOUT env var.
RES_RE = re.compile(r"^RES (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) ([\d.eE+-]+)\s*$", re.M)

def _done_map(tsv):
    """(m,n) -> nz for rows already written (nz as int, -1 = failed)."""
    done = {}
    if not os.path.exists(tsv):
        return done
    with open(tsv) as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3:
                try:
                    done[(int(p[0]), int(p[1]))] = int(p[2])
                except ValueError:
                    pass
    return done

def _one(args):
    idx, m, n, tsv = args
    tag = f"m={m} n={n}"
    out = f"/tmp/uv328gp_{m}_{n}.out"
    err = f"/tmp/uv328gp_{m}_{n}.err"
    for f in (out, err):
        try:
            os.remove(f)
        except OSError:
            pass
    # build the substituted GP script
    lval = f"/tmp/uv328gp_{m}_{n}.lval"
    for f in (lval,):
        try:
            os.remove(f)
        except OSError:
            pass
    with open(CHILD) as fh:
        body = fh.read()
    body = (body.replace("__M__", str(m)).replace("__N__", str(n))
                .replace("__OUT__", out).replace("__LVAL__", lval))
    script = f"/tmp/uv328gp_{m}_{n}.gp"
    with open(script, "w") as fh:
        fh.write(body)
    t0 = time.time()
    try:
        subprocess.run([GP_BIN, "-q", script], timeout=GP_TIMEOUT,
                       stdout=open(err, "w"), stderr=subprocess.STDOUT)
        rc = 0
    except subprocess.TimeoutExpired:
        rc = 124
    dt = int(time.time() - t0)
    # parse RES line
    nz = w = h = na = comp = elim = -1
    ok = False
    if os.path.exists(out):
        txt = open(out).read()
        mo = RES_RE.search(txt)
        if mo:
            nz, w, h, na, comp, elim = (int(mo.group(i)) for i in range(1, 7))
            ok = "DONE" in txt
    if not ok:
        nz = -1
    # 10-column TSV row (sem=-1 diagnostic, peakRSS=-1.00 unmeasured)
    row = f"{m}\t{n}\t{nz}\t-1\t{h}\t{na}\t{comp}\t{elim}\t{dt}\t-1.00\n"
    # append + fsync so a crash cannot lose the row
    with open(tsv, "a") as fh:
        fh.write(row)
        fh.flush()
        os.fsync(fh.fileno())
    status = "ELIM" if elim == 1 else ("NZ0" if nz == 0 else "NZ1-nolift" if nz == 1 else "FAIL")
    print(f"[done] {tag} nz={nz} w={w} h={h} na={na} comp={comp} elim={elim} t={dt}s [{status}]", flush=True)
    return tag, nz, elim

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    fibers_path, tsv = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    done = _done_map(tsv)
    jobs = []
    with open(fibers_path) as fh:
        for line in fh:
            line = line.split("#")[0].strip()
            if not line:
                continue
            a, b = line.split()
            m, n = int(a), int(b)
            if done.get((m, n), -1) != -1:
                continue          # already computed successfully
            jobs.append((m, n, tsv))
    print(f"[start] {len(jobs)} fibers to run, {workers} workers -> {tsv}", flush=True)
    if not jobs:
        return
    # index jobs so /tmp names are unique and logs are attributable
    jobs = [(i, m, n, tsv) for i, (m, n, tsv) in enumerate(jobs)]
    with mp.Pool(workers) as pool:
        for _ in pool.imap_unordered(_one, jobs):
            pass
    print("[finish] all fibers processed", flush=True)

if __name__ == "__main__":
    main()
