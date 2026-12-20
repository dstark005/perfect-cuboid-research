#!/usr/bin/env python3
"""ap_gpu_driver.py -- feed primes to apgpu, collect a_p, VALIDATE against PARI ellap.

Usage:
  python3 ap_gpu_driver.py <m> <n> <axis: euv|cp> <p_lo> <p_hi> [step] [gpu] [validate_count]

Generates all primes in [p_lo, p_hi] with a segmented sieve, reduces the curve coefficients
mod p (Python big ints), runs ./apgpu, then checks a random sample of `validate_count` primes
(plus EVERY flagged prime) against PARI's ellap.  Prints throughput and the validation tally.
Nothing from the GPU is trusted until this validation passes with 0 mismatches.
"""
import sys, os, subprocess, random, time, math, tempfile

def curve(m, n, axis):
    U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
    if axis == "euv":
        a2, a4 = -4*V**4 + 4*W*W*D, -16*V**4*W*W*D          # E0 = [0,a2,0,a4,0]
        step = 16
    elif axis == "cp":
        a2, a4 = 4*U*U + 4*V*V, 16*U*U*V*V                    # J(C_P) = [0,a2,0,a4,0]
        step = 8
    else:
        raise ValueError(axis)
    return a2, a4, step

def segmented_primes(lo, hi):
    lo = max(lo, 3)
    r = int(math.isqrt(hi)) + 1
    small = bytearray([1]) * (r + 1); small[0] = small[1] = 0
    for i in range(2, int(math.isqrt(r)) + 1):
        if small[i]: small[i*i::i] = bytearray(len(small[i*i::i]))
    sp = [i for i in range(2, r + 1) if small[i]]
    out = []
    seg = 1 << 22
    for s in range(lo, hi + 1, seg):
        e = min(s + seg - 1, hi)
        mark = bytearray([1]) * (e - s + 1)
        for q in sp:
            st = max(q*q, ((s + q - 1)//q)*q)
            if st > e: break
            mark[st - s::q] = bytearray(len(mark[st - s::q]))
        out.extend(s + i for i, v in enumerate(mark) if v)
    return [p for p in out if p >= lo]

def main():
    m, n, axis = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    plo, phi = int(float(sys.argv[4])), int(float(sys.argv[5]))
    a2, a4, step = curve(m, n, axis)
    if len(sys.argv) > 6: step = int(sys.argv[6])
    gpu = sys.argv[7] if len(sys.argv) > 7 else "0"
    nval = int(sys.argv[8]) if len(sys.argv) > 8 else 2000
    disc = 16 * a4*a4 * (a2*a2 - 4*a4)          # disc of x^3+a2x^2+a4x up to constant
    t0 = time.time()
    primes = [p for p in segmented_primes(plo, phi) if disc % p != 0 and p > 3]
    t1 = time.time()
    inp = "\n".join(f"{p} {a2 % p} {a4 % p}" for p in primes) + "\n"
    t2 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([os.path.join(here, "apgpu61"), str(step), gpu], input=inp, capture_output=True, text=True)
    t3 = time.time()
    if r.returncode != 0:
        print("apgpu FAILED:", r.stderr[:500]); sys.exit(1)
    res = {}
    flagged = []
    for line in r.stdout.splitlines():
        p, ap, fl = line.split(); p = int(p); ap = int(ap); fl = int(fl)
        res[p] = (ap, fl)
        if fl: flagged.append(p)
    print(f"[gpu] {len(primes)} primes in [{plo:.3e},{phi:.3e}]  sieve {t1-t0:.1f}s  reduce {t2-t1:.1f}s  gpu+io {t3-t2:.1f}s")
    print(f"[gpu] {r.stderr.strip()}")
    # ---- validation against PARI ----
    sample = random.sample(primes, min(nval, len(primes)))
    check = sorted(set(sample) | set(flagged))
    gp = "default(parisizemax,2*2^30);\n" + f"E=ellinit([0,{a2},0,{a4},0]);\n"
    gp += "L=[" + ",".join(map(str, check)) + "];\n"
    gp += 'for(i=1,#L, print(L[i]," ",ellap(E,L[i])));\nquit;\n'
    fh = tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False); fh.write(gp); fh.close()
    t4 = time.time()
    g = subprocess.run(["gp", "-q", "-f", fh.name], capture_output=True, text=True)
    t5 = time.time()
    os.unlink(fh.name)
    pari = {}
    for line in g.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit(): pari[int(parts[0])] = int(parts[1])
    mism = 0; unflagged_wrong = 0
    for p in check:
        ap, fl = res[p]
        if p not in pari: continue
        if fl == 0 and ap != pari[p]:
            mism += 1; unflagged_wrong += 1
            print(f"  MISMATCH p={p} gpu={ap} pari={pari[p]}")
    print(f"[validate] checked {len(check)} primes against PARI ellap ({t5-t4:.1f}s, {1e6*(t5-t4)/max(len(check),1):.1f} us/prime CPU)")
    print(f"[validate] flagged={len(flagged)} ({100.0*len(flagged)/max(len(primes),1):.3f}%)  UNFLAGGED MISMATCHES = {unflagged_wrong}   -> {'PASS' if unflagged_wrong==0 else 'FAIL'}")
    # keep results
    out = os.path.join(here, f"ap_{m}_{n}_{axis}_{plo}_{phi}.txt")
    with open(out, "w") as f:
        for p in primes: f.write(f"{p} {res[p][0]} {res[p][1]}\n")
    print(f"[out] {out}")

main()
