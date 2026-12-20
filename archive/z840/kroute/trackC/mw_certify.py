# Sage script (run with `sage -python`): certified Mordell-Weil bases for the C_P / C_Q models used by mwsieve3.
# For each 'm n' line: E.gens(proof=True) (rank proven by mwrank 2-descent), E.saturation(gens, max_prime=0) (index bound from the
# canonical-height lower bound; saturates at all primes up to it), torsion, regulator.  Rows -> out.jsonl.  A row with status
# 'certified' gives a proven basis; anything else is recorded as such (never assumed).
import sys, json, time, signal, os
from sage.all import EllipticCurve, QQ
lst, outp = sys.argv[1], sys.argv[2]
done = set()
if os.path.exists(outp):
    for l in open(outp):
        try: r = json.loads(l); done.add((r["m"], r["n"], r["curve"]))
        except Exception: pass
class TO(Exception): pass
def handler(sig, frm): raise TO()
signal.signal(signal.SIGALRM, handler)
for line in open(lst):
    if not line.strip(): continue
    m, n = map(int, line.split()[:2])
    for c in ("P", "Q"):
        if (m, n, c) in done: continue
        U = m*m-n*n; V = 2*m*n; W = m*m+n*n; D = U*U-V*V
        A, cc = (V, 4*U*U-2*V*V) if c == "P" else (W, 2*D); a = 2*A; E = EllipticCurve([0, cc, 0, a*(-2*A**3), a*a*(-A*A*cc)])
        t0 = time.time(); row = dict(m=m, n=n, curve=c, model=[0, cc, 0, a*(-2*A**3), a*a*(-A*A*cc)])
        try:
            signal.alarm(1800)
            r = E.rank(proof=True); G = E.gens(proof=True)
            sat, idx, reg = E.saturation(G, max_prime=0)
            T = E.torsion_subgroup()
            row.update(status=("certified" if len(sat) == r else "rank_gens_mismatch"), rank=int(r), index_of_input=int(idx), regulator=float(reg),
                       basis=[[str(P[0]), str(P[1])] for P in sat], heights=[float(P.height()) for P in sat], torsion=[int(x) for x in T.invariants()], conductor=int(E.conductor()), secs=round(time.time()-t0, 1))
            signal.alarm(0)
        except TO: row.update(status="timeout", secs=1800)
        except Exception as e: signal.alarm(0); row.update(status="error", err=str(e)[:160], secs=round(time.time()-t0, 1))
        open(outp, "a").write(json.dumps(row) + "\n"); print(json.dumps({k: row[k] for k in row if k in ("m","n","curve","status","rank","index_of_input","secs")}), flush=True)
