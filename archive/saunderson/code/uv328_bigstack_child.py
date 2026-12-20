"""uv328_bigstack_child.py <m> <n> <stack_gb>
Child process: compute the exact L-ratio of E_uV(m,n) at the given PARI stack,
then (if L-ratio != 0) the refined genus-3 lift count. Print ONE TSV row to stdout:
  m n nz sem h_count n_affine complete eliminated time
nz: 1=L-ratio!=0, 0=L-ratio==0, -1=failed. Exit 0 always (row carries status),
unless a hard crash (OOM/SIGKILL) which kills the child and the parent sees no row.
Isolation: run each child as a separate process so an OOM kill cannot take down
the supervising worker.
"""
from sage.all import *
import sys, time, resource
m, n = int(sys.argv[1]), int(sys.argv[2])
stack_gb = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
pari.allocatemem(int(stack_gb * 2**30))

def qc(m, n):
    U2 = m*m-n*n; V2 = 2*m*n; W2 = m*m+n*n
    A1 = V2*V2; B1 = 4*(U2*U2-V2*V2); A2 = W2*W2; B2 = -4*V2*V2
    return [B1*B2, 0, A1*B2+A2*B1, 0, A1*A2]

def lift(m, n):
    U2 = m*m-n*n; V2 = 2*m*n; W2 = m*m+n*n
    Ru = PolynomialRing(QQ, 'U'); U = Ru.gen()
    q = (V2**2*U**2 + 4*(U2**2-V2**2)) * (W2**2*U**2 - 4*V2**2)
    raw = pari.hyperellratpoints(pari(q), 100000)
    aff = set((QQ(p[0]), QQ(p[1])) for p in raw); h = 0
    for (u, V) in aff:
        if u == 2 or u == -2:
            h += 1
        else:
            d = u*u - 4
            if d >= 0 and d.is_square():
                h += 2
    lead = q.list()[-1]; lsq = bool(lead > 0 and lead.is_square())
    if lsq:
        h += 4
    return h, len(aff), lsq

t0 = time.time()
try:
    c = qc(m, n)
    poly = f"({c[4]})*x^4+({c[3]})*x^3+({c[2]})*x^2+({c[1]})*x+({c[0]})"
    E = EllipticCurve([ZZ(k) for k in pari(f'ellfromeqn(y^2 - ({poly}))')])
    cond = E.conductor(); sem = int(cond == cond.squarefree_part())
    lr = E.lseries().L_ratio()
    nz = 0 if lr == 0 else 1
    if nz == 1:
        h, na, lsq = lift(m, n)
        comp = int(na + (2 if lsq else 0) == 8)
        elim = int(h == 8 and comp)
    else:
        h = na = comp = elim = -1
except Exception as e:
    nz = sem = h = na = comp = elim = -1
    sys.stderr.write(f"CHILD ERROR ({m},{n}) {type(e).__name__}: {str(e)[:80]}\n")
dt = time.time() - t0
pk = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024
sys.stdout.write(f"{m}\t{n}\t{nz}\t{sem}\t{h}\t{na}\t{comp}\t{elim}\t{int(dt)}\t{pk:.2f}\n")
sys.stdout.flush()
