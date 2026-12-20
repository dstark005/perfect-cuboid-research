#!/usr/bin/env python3
"""ratsieve.py -- host driver for the GPU rational-point sieve.
usage: ratsieve.py --forms F1 [F2 ...] --B B [--bmin 1] [--amin -B] [--primes NP] [--gpu 0] [--sym even] [--out file]
  Fk = comma-separated integer coefficients c_d,...,c_0 of a homogeneous form F(a,b) = sum c_i a^i b^(d-i) (degree d = len-1); a rational
  point a/b (coprime) is reported when EVERY F_k(a,b) is a perfect square (exact big-integer check on the host after the GPU sieve).
  --sym even: forms are even in a and in b (only a >= 0, b >= 1 enumerated).  Sieve primes: the first NP odd primes >= 3 (default 28).
Patterns: for each prime p and b-residue r, bit a is set iff all F_k(a, r) mod p are squares mod p (0 counts as a square)."""
import sys, argparse, struct, subprocess, math, os, time
ap = argparse.ArgumentParser(); ap.add_argument("--forms", nargs="+", required=True); ap.add_argument("--B", type=int, required=True); ap.add_argument("--bmin", type=int, default=1)
ap.add_argument("--amin", type=int, default=None); ap.add_argument("--primes", type=int, default=28); ap.add_argument("--gpu", type=int, default=0); ap.add_argument("--sym", default="none"); ap.add_argument("--out", default=None); ap.add_argument("--c69", nargs=2, type=int, default=None, help="m n: also impose the C69 projective congruence l | a b (b^2-a^2) at the fiber's applicable primes"); ap.add_argument("--exe", default=None)
A = ap.parse_args()
if A.exe is None and os.environ.get("RATSIEVE_EXE"): A.exe = os.environ["RATSIEVE_EXE"]   # per-lane binary override (e.g. the sm_61 P600 build)
if A.exe is None:
    _d = os.path.dirname(os.path.abspath(__file__)); A.exe = next((os.path.join(_d, e) for e in ("ratsieve4", "ratsieve2", "ratsieve") if os.path.exists(os.path.join(_d, e))), os.path.join(_d, "ratsieve"))
forms = [[int(c) for c in f.split(",")] for f in A.forms]
def sieve_primes(n):
    ps = []; p = 3
    while len(ps) < n:
        if all(p % q for q in range(2, int(p**0.5) + 1)): ps.append(p)
        p += 2
    return ps
primes = sieve_primes(A.primes)
c69 = {}
if A.c69:
    # FRONTIER GATE (user rule 2026-08-29): a Track B fiber is searched only if it is in the canonical live list synced from the ledger; fail closed.
    _repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    _lf = os.path.join(_repo, "data/trackB/live_fibers.txt")
    if not os.path.exists(_lf):
        print(f"[ratsieve] FRONTIER FILE MISSING ({_lf}) -> refusing to search fiber {tuple(A.c69)} (run code/trackB/frontier_sync.sh)", file=sys.stderr); sys.exit(3)
    _live = {tuple(map(int, l.split())) for l in open(_lf) if l.strip() and not l.startswith("#")}
    _hdr = open(_lf).readline().strip()
    if tuple(A.c69) not in _live:
        print(f"[ratsieve] SKIPPED fiber {tuple(A.c69)}: not in the canonical live list ({_hdr})", file=sys.stderr)
        if A.out: open(A.out, "w").write("")
        sys.exit(3)
    print(f"[ratsieve] frontier gate OK for fiber {tuple(A.c69)} ({_hdr})", file=sys.stderr)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); from congruence_filter import applicable_primes
    c69 = {int(l): True for l in applicable_primes(*A.c69)}
    for l in c69:
        if l not in primes and l > 2: primes.append(l)
    primes.sort()
def Fval(F, a, b): d = len(F) - 1; return sum(c * a**i * b**(d - i) for i, c in enumerate(reversed(F)))   # F = [c_d, ..., c_0] -> c_i a^i b^(d-i)
# patterns
t0 = time.time(); blob = struct.pack("<I", len(primes))
for p in primes:
    sq = [False]*p
    for x in range(p): sq[(x*x) % p] = True
    words = (p + 64 + 63)//64 + 1; pat = bytearray(); L = words*64
    for r in range(p):
        base = 0
        for a in range(p):
            if all(sq[Fval(F, a, r) % p] for F in forms) and (p not in c69 or a == 0 or r == 0 or (a*a - r*r) % p == 0): base |= (1 << a)
        bits = 0; k = 0
        while k < L: bits |= base << k; k += p          # replicate with period p to fill all L bits (>= s+64 for any s < p)
        bits &= (1 << L) - 1
        pat += bits.to_bytes(words*8, "little")
    blob += struct.pack("<II", p, words) + bytes(pat)
patf = f"/home/researcher/cuboid_gpu/ratsieve/data/trackB/ratsieve_pat_{os.getpid()}.bin"; open(patf, "wb").write(blob)
amin = 0 if A.sym == "even" else (A.amin if A.amin is not None else -A.B)
print(f"[ratsieve] c69 primes {sorted(c69)}" if c69 else "[ratsieve] no c69", file=sys.stderr); print(f"[ratsieve] {len(forms)} form(s) of degrees {[len(F)-1 for F in forms]}, {len(primes)} primes (max {primes[-1]}), patterns {len(blob)/1e6:.1f} MB in {time.time()-t0:.1f}s; box b in [{A.bmin},{A.B}], a in [{amin},{A.B}]", file=sys.stderr, flush=True)
r = subprocess.run([A.exe, patf, str(A.bmin), str(A.B), str(amin), str(A.B), str(A.gpu), str(1<<24), "1" if A.sym == "even" else "0"], capture_output=True, text=True); os.remove(patf)
print("[ratsieve] " + r.stderr.strip(), file=sys.stderr, flush=True)
found = []; t1 = time.time(); nsurv = 0
for line in r.stdout.split("\n"):
    if not line.strip(): continue
    a, b = map(int, line.split()); nsurv += 1
    if math.gcd(a, b) != 1: continue
    if all(math.isqrt(abs(v)) ** 2 == v and v >= 0 for v in (Fval(F, a, b) for F in forms)): found.append((a, b))
print(f"[ratsieve] {nsurv} survivors checked exactly in {time.time()-t1:.1f}s -> {len(found)} rational points (a,b): {found[:20]}", file=sys.stderr, flush=True)
if A.out: open(A.out, "w").write("".join(f"{a} {b}\n" for a, b in found))
for a, b in found: print(a, b)
