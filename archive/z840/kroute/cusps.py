"""cusps.py -- the 16 boundary points of K (over t = 0, inf, 1, -1, signs of z_P, z_Q): their images on the five
minimal Weierstrass models (via quartic_iso), the ORDER of each image (torsion?), and the pole order of the
x-coordinate there (= 2 x the growth rate of the local height near that cusp, in units of the q-adic depth).
Usage: python cusps.py m n"""
import sys
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import quartics
from quartic_iso import quartic_iso
m, n = int(sys.argv[1]), int(sys.argv[2])
U, V, W, D, Q = quartics(m, n)
R = LaurentSeriesRing(QQ, 'e', default_prec=12); e = R.gen()      # local parameter at the cusp
maps = {}
for ax, f in Q.items():
    E, fwd, inv = quartic_iso(f); Emin = E.minimal_model(); iso = E.isomorphism_to(Emin)
    maps[ax] = (f, fwd, E, Emin, iso)
P_t, Q_t = Q["cp"], Q["cq"]
def sqrt_series(F, sign):
    """square root of a Laurent series F (even valuation, square leading coeff) with the chosen sign."""
    v = F.valuation(); c = F[v]; c0 = QQ(c).sqrt()
    G = F / (c * e**v); g = G.sqrt() if hasattr(G,'sqrt') else None
    if g is None or g**2 != G:   # fallback: Newton iteration
        g = R(1)
        for _ in range(8): g = (g + G/g)/2
    return sign * c0 * e**(v//2) * g
def images(t, sP, sQ):
    zP = sqrt_series(P_t(t), sP); zQ = sqrt_series(Q_t(t), sQ)
    out = {}
    for ax, (f, fwd, E, Emin, iso) in maps.items():
        if ax == "cp":  x, y = t, zP
        elif ax == "cq": x, y = t, zQ
        elif ax == "euv": x, y = t + 1/t, zP*zQ/t**2
        elif ax == "e2":  x, y = t - 1/t, zP*zQ/t**2
        else:             x, y = t**2, zP*zQ
        X, Y = fwd(x, y)
        u, r, s, tt = iso.tuple()
        xm = (X - r)/u**2; ym = (Y - s*u**2*xm - tt)/u**3
        vx = xm.valuation()
        if vx < 0:
            out[ax] = ("O", -vx)            # pole order of x  (growth rate = pole order / 2 per unit depth)
        else:
            x0, y0 = xm[0], ym[0]
            Pt = Emin(x0, y0); out[ax] = (Pt.order() if Pt.has_finite_order() else "inf", 0)
    return out
for name, t in [("t=0", e), ("t=inf", 1/e), ("t=1", 1 + e), ("t=-1", -1 + e)]:
    for sP in (1, -1):
        for sQ in (1, -1):
            im = images(t, sP, sQ)
            print(f"({m},{n}) cusp {name:6s} zP{'+' if sP>0 else '-'} zQ{'+' if sQ>0 else '-'}: " + "  ".join(f"{ax}:{im[ax][0]}{'(pole '+str(im[ax][1])+')' if im[ax][1] else ''}" for ax in maps))
