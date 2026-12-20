#!/usr/bin/env python3
"""trackF_batch.py — run the per-fiber GP setup + coset sieve over a fiber list.

For each "m n" line: substitute into code/trackF_fiber_setup.gp, run `gp -q`,
extract the SETUP..END block, feed it to code/trackF_sieve.py, and append one
JSON result line to the output file (resumable — skips (m,n) already present).
Parallel across cores.

Usage:
  trackF_batch.py <fibers.txt> <out.jsonl> [workers] [nprimes]
"""
import sys, os, re, json, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "trackF_fiber_setup.gp")
SIEVE = os.path.join(HERE, "trackF_sieve.py")
GP_TIMEOUT = 900     # s; ellrank on a ~19-digit-conductor curve can be slow
SIEVE_TIMEOUT = 600  # s
_NPRIMES = 40        # module-level so the Pool can pickle a top-level worker

def _worker(line):
    return process(line, _NPRIMES)

def setup_block(text):
    m = re.search(r"SETUP\n(.*?)\nEND", text, re.S)
    return m.group(1) if m else None

def process(line, nprimes):
    parts = line.split()
    if len(parts) < 2:
        return None
    m, n = int(parts[0]), int(parts[1])
    try:
        body = open(TEMPLATE).read().replace("__M__", str(m)).replace("__N__", str(n))
        gproc = subprocess.run(["gp", "-q"], input=body.encode(),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=GP_TIMEOUT)
        blk = setup_block(gproc.stdout.decode(errors="replace"))
        if blk is None:
            return {"m": m, "n": n, "status": "GP_FAIL",
                    "stderr_tail": gproc.stderr.decode(errors="replace")[-400:]}
        sproc = subprocess.run([sys.executable, SIEVE, str(nprimes)],
                               input=(blk + "\n").encode(),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=SIEVE_TIMEOUT)
        if sproc.returncode != 0:
            return {"m": m, "n": n, "status": "SIEVE_FAIL",
                    "stderr_tail": sproc.stderr.decode(errors="replace")[-400:]}
        res = json.loads(sproc.stdout.decode())
        res["m"] = m; res["n"] = n; res["status"] = "OK"
        return res
    except subprocess.TimeoutExpired:
        return {"m": m, "n": n, "status": "TIMEOUT"}
    except Exception as e:
        return {"m": m, "n": n, "status": "ERROR", "err": str(e)[:200]}

def main():
    fibers = [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    out = sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    nprimes = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    global _NPRIMES
    _NPRIMES = nprimes
    # resume: skip (m,n) already recorded with status OK
    done = set()
    if os.path.exists(out):
        for line in open(out):
            line = line.strip()
            if line:
                try:
                    r = json.loads(line)
                    if r.get("status") == "OK":
                        done.add((r["m"], r["n"]))
                except Exception:
                    pass
    todo = [l for l in fibers if (int(l.split()[0]), int(l.split()[1])) not in done]
    print(f"{len(fibers)} fibers, {len(done)} already done, {len(todo)} to run "
          f"(workers={workers}, nprimes={nprimes})", flush=True)
    if not todo:
        return
    with Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(_worker, todo)):
            if r is None:
                continue
            with open(out, "a") as f:
                f.write(json.dumps(r) + "\n")
            if (i+1) % 25 == 0 or (i+1) == len(todo):
                print(f"  {i+1}/{len(todo)} done", flush=True)
    print(f"done -> {out}")

if __name__ == "__main__":
    main()
