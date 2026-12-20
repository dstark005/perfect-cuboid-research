"""validate_heights.py -- global consistency test of silverman_local_height: for rational points P on the five
minimal models of a fiber,  h_hat(P) (PARI, independent)  must equal  lambda_inf(P) + sum_q lambda_q(P) log q,
with lambda_q from OUR routine at every prime q dividing Delta_min or the denominator of x(P). Also prints Sage's
own non-archimedean local heights for comparison. Usage: python validate_heights.py m n"""
import sys
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import quartics, silverman_local_height
from quartic_iso import quartic_iso
m, n = int(sys.argv[1]), int(sys.argv[2])
U, V, W, D, Q = quartics(m, n)
for ax, f in Q.items():
    E, fwd, inv = quartic_iso(f); Emin = E.minimal_model()
    pts = [P for P in Emin.torsion_points() if not P.is_zero()][:3]
    try:
        g = Emin.gens(proof=False)
        if g: pts += [g[0], 2*g[0], 3*g[0], g[0] + [T for T in Emin.torsion_points() if not T.is_zero()][0]]
    except Exception as e: print("  gens failed", ax, e)
    bad = [p for p, _ in factor(Emin.discriminant())]
    print(f"({m},{n}) {ax}: Delta primes {bad}, {[str(Emin.local_data(p).kodaira_symbol()) for p in bad]}")
    for P in pts:
        if P.is_zero(): continue
        hh = RR(P.height(precision=80)); lam_inf = RR(P.archimedean_local_height(prec=80))
        qs = sorted(set(bad) | set(p for p, _ in factor(QQ(P[0]).denominator())))
        mine = sum(RR(silverman_local_height(Emin, QQ(P[0]), QQ(P[1]), q)) * RR(log(RR(q))) for q in qs)
        sage_na = sum(RR(P.non_archimedean_local_height(q, prec=80)) for q in qs)
        tors = P.has_finite_order()
        print(f"   P={'tors' if tors else 'inf '} x-den primes {[p for p,_ in factor(QQ(P[0]).denominator())][:4]}: h={hh:.10f}  inf+mine={lam_inf+mine:.10f}  resid_mine={hh-lam_inf-mine:+.3e}   resid_sage={hh-lam_inf-sage_na:+.3e}")
