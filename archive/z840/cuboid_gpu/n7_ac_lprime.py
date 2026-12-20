#!/usr/bin/env python3
"""Fixed-curve GPU L'(E,1) run for the faithful n=7 AC rank gate.

This specializes the already validated ``gpu_lvalue.py`` machinery to a
2-isogenous full-2-torsion model of the unresolved elliptic factor.  The GPU
stage computes exact integer Frobenius traces (with every ambiguous trace
recomputed by PARI).  ``lsum2`` evaluates the sign -1 approximate functional
equation.  Its printed truncation and floating-roundoff bounds are retained,
but a theorem-grade promotion additionally requires an audit of the E1
special-function approximation, which the current C code does not include in
its printed error bound.

Run on the Z840 from its ``~/cuboid_gpu`` directory, where ``psieve``,
``apgpu`` and ``lsum2`` are installed::

    nice -n 10 python3 -u n7_ac_lprime.py 0,1,2 8 n7_ac_lprime
"""

import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time


A2 = -1117845040511472
A4 = 51183604635406409365117341696
STEP = 4
N = 1413121046013613755
ROOT_NUMBER = -1
DISC = 16 * A4 * A4 * (A2 * A2 - 4 * A4)


def gp(script, timeout=7200):
    fh = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False)
    fh.write(script + "\nquit;\n")
    fh.close()
    try:
        ans = subprocess.run(
            ["gp", "-q", "-f", fh.name], capture_output=True, text=True,
            timeout=timeout, check=False,
        )
    finally:
        os.unlink(fh.name)
    if ans.returncode:
        raise RuntimeError(ans.stderr[-1000:])
    return "\n".join(
        line for line in ans.stdout.splitlines() if "Warning" not in line
    )


def main():
    gpus = [int(v) for v in (sys.argv[1] if len(sys.argv) > 1 else "0,1,2").split(",")]
    kfac = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
    work = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else "n7_ac_lprime")
    os.makedirs(work, exist_ok=True)
    for exe in ("psieve", "apgpu", "lsum2"):
        if not os.path.isfile(os.path.join(os.getcwd(), exe)):
            raise RuntimeError(f"missing executable {exe} in {os.getcwd()}")

    metadata = gp(
        "default(parisizemax,2*2^30);\n"
        f"E=ellinit([0,{A2},0,{A4},0]);\n"
        'print(ellglobalred(E)[1]);\nprint(ellrootno(E));\nprint(elltors(E)[1]);'
    ).splitlines()
    assert [int(v.strip()) for v in metadata[:3]] == [N, ROOT_NUMBER, STEP]

    cutoff = int(math.ceil(kfac * math.sqrt(N)))
    ng = len(gpus)
    bounds = [5]
    bounds.extend(int((i / ng) ** 0.8 * cutoff) for i in range(1, ng))
    bounds.append(cutoff)
    tables = []
    processes = []
    log_handles = []
    t0 = time.time()
    for i, gpu in enumerate(gpus):
        lo = bounds[i] + (1 if i else 0)
        hi = bounds[i + 1]
        table = os.path.join(work, f"ap_{i}.bin")
        log_path = os.path.join(work, f"gpu_{i}.log")
        tables.append(table)
        log = open(log_path, "w")
        log_handles.append(log)
        command = (
            f"nice -n 10 ./psieve {lo} {hi} {A2} {A4} {DISC} | "
            f"nice -n 10 ./apgpu {STEP} {gpu} {table}"
        )
        processes.append(subprocess.Popen(command, shell=True, stdout=log, stderr=log))
    for process in processes:
        process.wait()
    for log in log_handles:
        log.close()
    if any(process.returncode for process in processes):
        raise RuntimeError("GPU stage failure; inspect gpu_*.log")
    gpu_wall = time.time() - t0

    flagged = []
    prime_counts = []
    for table in tables:
        count = 0
        with open(table, "rb") as handle:
            while True:
                block = handle.read(16 * 1048576)
                if not block:
                    break
                if len(block) % 16:
                    raise RuntimeError(f"truncated record in {table}")
                count += len(block) // 16
                for offset in range(0, len(block), 16):
                    p, ap, flag = struct.unpack_from("<qii", block, offset)
                    if flag:
                        flagged.append(p)
        prime_counts.append(count)

    bad_primes = [3, 5, 7, 13, 17, 71, 97, 4703]
    fix = sorted(set([2, 3] + bad_primes + flagged))
    fix = [p for p in fix if p <= cutoff]
    fix_lines = []
    for start in range(0, len(fix), 5000):
        chunk = fix[start:start + 5000]
        fix_lines.extend(gp(
            "default(parisizemax,2*2^30);\n"
            f"E=ellinit([0,{A2},0,{A4},0]);\nL=[{','.join(map(str, chunk))}];\n"
            'for(i=1,#L,print(L[i]," ",ellap(E,L[i])));'
        ).splitlines())
    fix_path = os.path.join(work, "fixups.txt")
    with open(fix_path, "w") as handle:
        handle.write("\n".join(fix_lines) + "\n")

    env = os.environ.copy()
    env.setdefault("OMP_NUM_THREADS", "40")
    command = ["nice", "-n", "19", "./lsum2", f"Lprime:{N}", str(cutoff), fix_path] + tables
    assembled = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
    if assembled.returncode:
        raise RuntimeError(assembled.stderr[-2000:])

    record = {
        "curve_ainvs": [0, A2, 0, A4, 0],
        "conductor": N,
        "root_number": ROOT_NUMBER,
        "torsion_step": STEP,
        "kfac": kfac,
        "cutoff": cutoff,
        "gpus": gpus,
        "gpu_wall_s": round(gpu_wall, 3),
        "prime_counts": prime_counts,
        "flagged_primes": flagged,
        "gpu_logs": [open(os.path.join(work, f"gpu_{i}.log")).read().strip() for i in range(ng)],
        "lsum_stdout": assembled.stdout.strip(),
        "lsum_stderr": assembled.stderr.strip(),
        "error_scope": (
            "lsum2 bounds truncation and FP summation, but not its expint1 "
            "approximation; theorem promotion requires a separate audit"
        ),
        "wall_s": round(time.time() - t0, 3),
    }
    result_path = os.path.join(work, "result.json")
    with open(result_path, "w") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps(record, sort_keys=True))

    if os.environ.get("KEEP_N7_AP_TABLES", "0") != "1":
        for table in tables:
            os.remove(table)


if __name__ == "__main__":
    main()
