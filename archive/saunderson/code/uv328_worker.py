"""uv328_worker.py -- exact L-ratio + refined lift-count for the 328 E_uV [0,2]
tors-8 unresolved fibers.  Worker k of N processes jobs[k::N].

Output TSV (data/scan_independent/uv328_worker_kk.tsv):
  m  n  nz  semistab  h_count  n_affine  complete  eliminated
  nz: 1 = L-ratio != 0 (rank 0 by Kolyvagin), 0 = L-ratio == 0 (rank >= 2, dead),
      -1 = L-ratio failed (stack overflow/timeout) -- retry later
  eliminated: 1 iff nz==1 and refined lift-count == 8 with complete enumeration

Resumable: skips (m,n) rows already present with nz != -1.
Run: sage python code/uv328_worker.py <k> <N>
"""
from sage.all import *
import sys, json, os, time

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(HERE, "..", "data", "scan_independent", "uv328_jobs.jsonl")
COND = os.path.join(HERE, "..", "data", "scan_independent", "uv328_conductors.tsv")
OUTD = os.path.join(HERE, "..", "data", "scan_independent")
STACK_GB = int(os.environ.get("STACK_GB", "4"))
JOB_TIMEOUT = int(os.environ.get("JOB_TIMEOUT", "1500"))  # 25 min per L-ratio

def quartic_coeffs(m, n):
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    A1 = V2*V2; B1 = 4*(U2*U2 - V2*V2); A2 = W2*W2; B2 = -4*V2*V2
    return [B1*B2, 0, A1*B2 + A2*B1, 0, A1*A2]

def E_uV(m, n):
    c = quartic_coeffs(m, n)
    poly = f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
    coeffs = [ZZ(k) for k in pari(f"ellfromeqn(y^2 - ({poly}))")]
    return EllipticCurve(coeffs)

def lift_count(m, n):
    """Reference's count_H_preimages_via_E_uV, verbatim."""
    U2 = m*m - n*n; V2 = 2*m*n; W2 = m*m + n*n
    Ru = PolynomialRing(QQ, 'U'); U = Ru.gen()
    quartic = (V2**2*U**2 + 4*(U2**2 - V2**2)) * (W2**2*U**2 - 4*V2**2)
    raw = pari.hyperellratpoints(pari(quartic), 100000)
    affine = set((QQ(p[0]), QQ(p[1])) for p in raw)
    h = 0
    for (u0, V0) in affine:
        if u0 == 2 or u0 == -2:
            h += 1
        else:
            d = u0**2 - 4
            if d >= 0 and d.is_square():
                h += 2
    leading = quartic.list()[-1]
    lead_sq = bool(leading > 0 and leading.is_square())
    if lead_sq:
        h += 4
    return int(h), int(len(affine)), lead_sq

class JobTimeout(Exception):
    pass

def _alarm(sig, frame):
    raise JobTimeout()

def main():
    k = int(sys.argv[1]); N = int(sys.argv[2])
    pari.allocatemem(STACK_GB * 2**30)   # CRITICAL: default 1GB overflows ellan
    jobs = [json.loads(l) for l in open(JOBS)]
    # order by conductor ascending (easy first)
    cond = {}
    for line in open(COND):
        p = line.split()
        cond[(int(p[0]), int(p[1]))] = int(p[2])
    jobs.sort(key=lambda g: cond.get((g["m"], g["n"]), 10**30))
    my = jobs[k::N]
    outp = os.path.join(OUTD, f"uv328_worker_{k:02d}.tsv")
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 4 and p[2] != "-1":
                done.add((p[0], p[1]))
    todo = [g for g in my if (str(g["m"]), str(g["n"])) not in done]
    out = open(outp, "a")
    log = open(os.path.join(OUTD, f"uv328_worker_{k:02d}.log"), "a")
    log.write(f"=== worker {k}/{N} start, {len(todo)} todo ===\n"); log.flush()
    import signal
    for i, g in enumerate(todo):
        m, n = g["m"], g["n"]
        t0 = time.time()
        nz = -1; sem = -1; h = -1; na = -1; comp = -1; elim = 0
        try:
            signal.signal(signal.SIGALRM, _alarm)
            signal.alarm(JOB_TIMEOUT)
            E = E_uV(m, n)
            lr = E.lseries().L_ratio()
            nz = 0 if lr == 0 else 1
            condv = E.conductor()
            sem = int(condv == condv.squarefree_part())
            if nz == 1:
                h, na, lead_sq = lift_count(m, n)
                comp = int(na + (2 if lead_sq else 0) == 8)
                elim = int(h == 8 and comp)
        except JobTimeout:
            log.write(f"  ({m},{n}) TIMEOUT after {JOB_TIMEOUT}s\n"); log.flush()
        except Exception as e:
            log.write(f"  ({m},{n}) ERROR {type(e).__name__}: {str(e)[:80]}\n"); log.flush()
        finally:
            signal.alarm(0)
        dt = time.time() - t0
        out.write(f"{m}\t{n}\t{nz}\t{sem}\t{h}\t{na}\t{comp}\t{elim}\t{int(dt)}\n")
        out.flush()
        log.write(f"  [{i+1}/{len(todo)}] ({m},{n}) nz={nz} elim={elim} t={dt:.0f}s\n"); log.flush()
        if nz == 1 and elim == 1:
            log.write(f"  *** ELIMINATED ({m},{n}) ***\n"); log.flush()
    out.close(); log.close()
    print(f"worker {k}/{N} done")

if __name__ == "__main__":
    main()
