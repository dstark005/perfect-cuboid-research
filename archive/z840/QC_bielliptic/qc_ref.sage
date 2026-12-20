# Reference example from the QC_bielliptic docstring: must reproduce 7 rational
# points and 0 unresolved. Validates the patched library end-to-end.
import sys
load("/home/researcher/QC_bielliptic/qc_g2_bielliptic.sage")
R.<x> = PolynomialRing(Rationals())
f = x^6 + 22*x^4 - 19*x^2 + 4   # LMFDB 99856.b.99856.1
rat, other = quadratic_chabauty_bielliptic(f, 5, 20)
print("REF n_rational =", len(rat), " n_unresolved =", len(other))
print("REF points:", sorted([str(P) for P in rat]))
print("REF expected (p=5): 7 rational, 8 unresolved (per docstring)")
