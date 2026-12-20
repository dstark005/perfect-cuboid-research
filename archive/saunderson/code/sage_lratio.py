"""sage_lratio.py -- Compute exact L-ratios (modular symbols) for the gap fibers.

For each (m, n) in data/scan_independent/lratio_jobs.jsonl, build the specified
elliptic quotient (E_uV or E_3) of the genus-3 fiber, then:
  - compute L(E,1)/Omega_E via exact modular symbols (E.lseries().L_ratio()),
  - determine semistability (squarefree conductor),
  - emit: m n q Lratio_nonzero semistable

If Lratio != 0 and semistable, Kolyvagin forces rank 0 unconditionally.

Run:  /home/researcher/miniforge3/envs/sage/bin/sage code/sage_lratio.py <shardidx> <nshards>
"""
from sage.all import *
import sys, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.join(HERE, "..", "data", "scan_independent", "lratio_jobs.jsonl")
OUTD = os.path.join(HERE, "..", "data", "scan_independent")

def quartic_coeffs(m, n, q):
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    if q == "E_uV":
        A1 = V2*V2; B1 = 4*(U2*U2 - V2*V2); A2 = W2*W2; B2 = -4*V2*V2
        return [B1*B2, 0, A1*B2 + A2*B1, 0, A1*A2]
    else:  # E_3
        C1 = V2*V2; D1 = 4*U2*U2; C2 = W2*W2; D2 = 4*U2*U2
        return [D1*D2, 0, C1*D2 + C2*D1, 0, C1*C2]

def main():
    shard = int(sys.argv[1]); nshards = int(sys.argv[2])
    jobs = [json.loads(l) for l in open(JOBS)]
    my = jobs[shard::nshards]
    outp = os.path.join(OUTD, f"lratio_shard_{shard:02d}.tsv")
    # Resume: skip (m,n,q) already present in a previous (possibly partial) run,
    # but re-do any error rows (marked with -1).
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3 and p[3] != "-1":
                done.add((p[0], p[1], p[2]))
    my = [g for g in my if (str(g["m"]), str(g["n"]), g["q"]) not in done]
    out = open(outp, "a")
    for g in my:
        m, n, q = g["m"], g["n"], g["q"]
        c = quartic_coeffs(m, n, q)
        try:
            poly = f"({c[4]})*x^4 + ({c[3]})*x^3 + ({c[2]})*x^2 + ({c[1]})*x + ({c[0]})"
            coeffs = [ZZ(k) for k in pari(f"ellfromeqn(y^2 - ({poly}))")]
            E = EllipticCurve(coeffs)
            lr = E.lseries().L_ratio()
            nz = 0 if lr == 0 else 1
            cond = E.conductor()
            semistab = int(cond == cond.squarefree_part())
            out.write(f"{m}\t{n}\t{q}\t{nz}\t{semistab}\n")
            out.flush()
        except Exception as e:
            out.write(f"{m}\t{n}\t{q}\t-1\t-1\t{type(e).__name__}\n")
            out.flush()
    out.close()
    print(f"shard {shard}/{nshards} done: {len(my)} jobs")

if __name__ == "__main__":
    main()
