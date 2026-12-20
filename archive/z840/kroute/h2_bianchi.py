"""h2_bianchi.py -- H_2 of a master fiber in Bianchi's even-sextic form.
H_2: Y^2 = X p(X) q(X), X = t^2, involution X -> 1/X.  With X = (1+x)/(1-x) (so X -> 1/X is x -> -x):
  y^2 = f(x) = (1 - x^2) * p~(x) * q~(x),  p~(x) = 2V^2(1+x^2) + (4U^2-2V^2)(1-x^2),  q~(x) = 2W^2(1+x^2) + 2D(1-x^2),
  y = Y (1-x)^3.  f is an even sextic with integer coefficients (p, q reciprocal).
Bianchi's E_1: y^2 = x^3 + a4 x^2 + a2 a6 x + a0 a6^2 (via f_1 = (a6 x^2, a6 y)), E_2: y^2 = x^3 + a2 x^2 + a0 a4 x + a0^2 a6 (via f_2 = (a0/x^2, a0 y/x^3)).
Usage: python h2_bianchi.py m n   -> prints f, checks genus 2, identifies E_1, E_2 with E_uV / E2 by j-invariant, bad primes, good ordinary p."""
import sys
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import quartics
from quartic_iso import quartic_iso

def bianchi_sextic(m, n):
    U, V, W, D, Q = quartics(m, n)
    R = PolynomialRing(QQ, 'x'); x = R.gen()
    pt = 2*V**2*(1+x**2) + (4*U**2-2*V**2)*(1-x**2)
    qt = 2*W**2*(1+x**2) + 2*D*(1-x**2)
    f = (1 - x**2)*pt*qt
    g = gcd([ZZ(c) for c in f.list()]);  # keep integral; divide by square content only
    return f, Q

if __name__ == "__main__":
    m, n = int(sys.argv[1]), int(sys.argv[2])
    f, Q = bianchi_sextic(m, n)
    print("f =", f); print("even:", all(f[i] == 0 for i in (1,3,5)), " genus:", HyperellipticCurve(f).genus())
    a0, a2, a4, a6 = [ZZ(f[i]) for i in (0,2,4,6)]
    E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
    ours = {ax: quartic_iso(Q[ax])[0].minimal_model() for ax in ("euv", "e2")}
    for name, E in (("E1", E1), ("E2", E2)):
        Em = E.minimal_model()
        match = [ax for ax, Eo in ours.items() if Eo.j_invariant() == Em.j_invariant()]
        iso = [ax for ax in match if Em.is_isomorphic(ours[ax])]
        print(f"{name}: cond {Em.conductor()} tors {Em.torsion_order()} j-match {match} isomorphic-to-ours {iso}")
    disc = f.discriminant(); bad = sorted(set(p for p, _ in factor(disc)) | set(p for p, _ in factor(a0*a6)))
    print("bad primes of f (disc, a0, a6):", bad)
    good = [p for p in primes(5, 200) if p not in bad and E1.ap(p) % p != 0 and E2.ap(p) % p != 0 and not E1.has_bad_reduction(p) and not E2.has_bad_reduction(p)]
    print("odd good ordinary p for both:", good[:12])
    print("a0 =", a0, " a6 =", a6, " |a4|,|a2| ~", a4.nbits(), a2.nbits(), "bits")
