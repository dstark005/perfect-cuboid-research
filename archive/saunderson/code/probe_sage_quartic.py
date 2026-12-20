"""Probe Sage's quartic<->Weierstrass isomorphism API for the (5,2) E_uV curve."""
from sage.all import *
import warnings; warnings.filterwarnings('ignore')
u = var('u')
F = (400*u**2 + 164)*(841*u**2 - 1600)   # = 336400u^4 - 502076u^2 - 262400
print("quartic F(u) =", F.expand())
# Method 1: EllipticCurve from the quartic directly?
try:
    E = EllipticCurve(F)
    print("Method1 EllipticCurve(F) OK:", E)
except Exception as e:
    print("Method1 fail:", type(e).__name__, str(e)[:80])
# Method 2: Weierstrass from ellfromeqn, then find isomorphism to quartic
x = var('x')
W = EllipticCurve([0, -502076, 0, 353085440000, -177275725373440000])
print("Weierstrass W =", W)
print("W.torsion_order() =", W.torsion_order(), " rank =", W.rank())
# Does W have a quartic model / isomorphism?
for meth in ['quartic_model','isomorphism_to_quartic','change_curve','quartic']:
    print(f"  W.{meth} exists:", hasattr(W, meth))
# The PARI side: does gp's ellfromeqn companion give the map? Check sage's pari
print("pari ellfromeqn keys:", [k for k in dir(pari) if 'fromeqn' in k.lower() or 'quartic' in k.lower()])
