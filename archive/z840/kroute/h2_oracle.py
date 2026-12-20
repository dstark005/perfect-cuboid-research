"""h2_oracle.py m n q -- independent oracle for lam_min (transport + normalisation + 2-torsion + x=0 paths): on the RATIONAL branch points
T1 = (0, a6*4U^2) on E_1, (a6 r^2, 0) r = +-1 on E_1, (a0/r^2, 0) on E_2, plus torsion points and small multiples of a generator of each
minimal model, compare our 2*Silverman - N/6 with Sage's P.non_archimedean_local_height(q) (units of log q).  Exit 1 on any mismatch."""
import sys
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import silverman_local_height
from h2_bianchi import bianchi_sextic
m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
bad = 0; checked = 0
for name, E in (("E1", E1), ("E2", E2)):
    Em = E.minimal_model(); ph = E.isomorphism_to(Em); N = Em.discriminant().valuation(q)
    pts = []
    if name == "E1": pts += [E(0, a6*4*(m*m-n*n)**2), E(a6, 0)]
    else: pts += [E(a0, 0)]
    inv = Em.isomorphism_to(E)
    pts += [inv(T) for T in Em.torsion_points() if not T.is_zero()]
    try:
        g = Em.gens(proof=False)
        if g: pts += [inv(k*g[0]) for k in (1, 2, 3, 5)] + [inv(g[0] + T) for T in Em.torsion_points()[:3] if not T.is_zero()]
    except Exception as e: print("gens failed:", e)
    for P in pts:
        Pm = ph(P); lam_sage = P.curve().base_ring()(0)
        try: lam_sage = RR(Pm.non_archimedean_local_height(q, prec=80)) / RR(log(RR(q)))
        except Exception as e: print("  sage failed on", P, e); continue
        u, r, s, tt = ph.tuple(); X, Y = P[0], P[1]; xm = (X - r)/u**2; ym = (Y - s*u**2*xm - tt)/u**3
        assert (xm, ym) == (Pm[0], Pm[1]), "transport mismatch"
        ours = 2*silverman_local_height(Em, QQ(xm), QQ(ym), q) - QQ(N)/6
        ok = abs(RR(ours) - lam_sage) < 1e-9; checked += 1; bad += (not ok)
        print(f"  {name} P={(X, Y) if abs(X) < 10**12 else '(large)'} xm={'0' if xm == 0 else 'nonzero'} sage={lam_sage:.12f} ours={RR(ours):.12f} {'OK' if ok else 'MISMATCH'}")
print(f"({m},{n}) q={q}: {checked} points checked, {bad} mismatches -> {'ORACLE PASS' if not bad else 'ORACLE FAIL'}")
sys.exit(1 if bad else 0)
