"""uv328_bigstack_worker.py <joblist.jsonl> <out.tsv> <stack_gb> <timeout_s>
Supervisor (pure Python, NO sage import => tiny RAM footprint, never the OOM
target). For each fiber not already completed in <out.tsv> (nz != -1), run
`code/uv328_bigstack_child.py m n stack_gb` as an ISOLATED subprocess.
  - child prints one TSV row  -> append it (success / L=0 / PARI error)
  - child killed (OOM/SIGKILL) or times out -> append an nz=-1 row, continue
This makes OOM kills per-fiber instead of fatal: the worker survives and moves
on. Resumable. Processed in the order the joblist gives them (feed it
conductor-sorted so the small/most-likely-to-succeed fibers finish first).
"""
import json, os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
PY = "/home/researcher/miniforge3/envs/sage/bin/python"
CHILD = os.path.join(HERE, "uv328_bigstack_child.py")

def main():
    joblist, outp, stack_gb = sys.argv[1], sys.argv[2], float(sys.argv[3])
    timeout_s = int(sys.argv[4]) if len(sys.argv) > 4 else 4500
    jobs = [json.loads(l) for l in open(joblist)]
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 4 and p[2] != "-1":
                done.add((p[0], p[1]))
    todo = [g for g in jobs if (str(g["m"]), str(g["n"])) not in done]
    log = open(outp + ".log", "a")
    out = open(outp, "a")
    log.write(f"=== bigstack worker start: {len(todo)}/{len(jobs)} todo, stack={stack_gb}GB, timeout={timeout_s}s ===\n")
    log.flush()
    for i, g in enumerate(todo):
        m, n = g["m"], g["n"]
        t0 = time.time()
        row = None
        try:
            r = subprocess.run(
                [PY, CHILD, str(m), str(n), str(stack_gb)],
                capture_output=True, text=True, timeout=timeout_s)
            # child row is the last stdout line with our tab format
            for ln in reversed(r.stdout.splitlines()):
                if ln.count("\t") >= 8:
                    row = ln.strip()
                    break
            if row is None:
                rc = r.returncode
                log.write(f"  ({m},{n}) NO-ROW rc={rc} stderr={r.stderr.strip()[:120]} -> record nz=-1\n")
                row = f"{m}\t{n}\t-1\t-1\t-1\t-1\t-1\t0\t{int(time.time()-t0)}\t0.00"
        except subprocess.TimeoutExpired:
            log.write(f"  ({m},{n}) TIMEOUT {timeout_s}s -> record nz=-1\n")
            row = f"{m}\t{n}\t-1\t-1\t-1\t-1\t-1\t0\t{timeout_s}\t0.00"
        except Exception as e:
            log.write(f"  ({m},{n}) EXC {type(e).__name__}: {str(e)[:80]} -> record nz=-1\n")
            row = f"{m}\t{n}\t-1\t-1\t-1\t-1\t-1\t0\t{int(time.time()-t0)}\t0.00"
        out.write(row + "\n"); out.flush()
        nz = row.split("\t")[2]
        elim = row.split("\t")[7]
        pk = row.split("\t")[9] if len(row.split("\t")) > 9 else "?"
        log.write(f"  [{i+1}/{len(todo)}] ({m},{n}) nz={nz} elim={elim} peakRSS={pk}GB t={time.time()-t0:.0f}s\n")
        if nz == "1" and elim == "1":
            log.write(f"  *** ELIMINATED ({m},{n}) ***\n")
        log.flush()
    out.close(); log.close()
    print(f"bigstack worker done: {len(todo)} processed")

if __name__ == "__main__":
    main()
