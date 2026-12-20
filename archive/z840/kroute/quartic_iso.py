"""quartic_iso.py -- explicit BIRATIONAL ISOMORPHISM from a genus-1 quartic  y^2 = f(x) = a^2 x^4 + b x^3 + c x^2 + d x + e
(square leading coefficient, i.e. a rational point at infinity) to a Weierstrass cubic, plus its verification.

Why: Sage's Jacobian(C, morphism=True) returns the DEGREE-4 covering map (denominator z^3: the roots of f go to O),
so local heights of its images blow up along q-adic approach to the roots of f (F28). The isomorphism below sends
the point at infinity (1 : a : 0) to O and the roots of f to 2-torsion, so local heights stay bounded there.

Derivation (verified symbolically in verify()): with beta = b/(2a), gamma = c - beta^2, s = y - a x^2 - beta x,
   s (y + a x^2 + beta x) = gamma x^2 + d x + e   =>   x^2 (2 a s - gamma) + x (2 beta s - d) + (s^2 - e) = 0,
whose discriminant  w^2 = (2 beta s - d)^2 - 4 (2 a s - gamma)(s^2 - e)  is a cubic in s;  X = -8 a s,  Y = 8 a w  give
   E:  Y^2 = X^3 + 4c X^2 + (16 b d - 64 a^2 e) X + (64 a^2 d^2 - 256 a^2 c e + 64 b^2 e),
   X = -8a (y - a x^2 - beta x),   Y = 8a ( 2 x (2 a s - gamma) + 2 beta s - d ).
Inverse:  s = -X/(8a),  w = Y/(8a),  x = (w - 2 beta s + d) / (2 (2 a s - gamma)),  y = s + a x^2 + beta x.
"""
from sage.all import *

def quartic_iso(f):
    """f: univariate polynomial over QQ of degree 4 with square leading coefficient. Returns (E, fwd, inv):
    E an EllipticCurve over QQ; fwd(x, y) -> (X, Y) on E (or 'O'); inv(X, Y) -> (x, y)."""
    co = f.list() + [0]*5; e, d, c, b, a2 = [QQ(z) for z in co[:5]]
    a = a2.sqrt(); assert a in QQ and a**2 == a2, "leading coefficient must be a rational square"
    beta = b/(2*a); gamma = c - beta**2
    E = EllipticCurve(QQ, [0, 4*c, 0, 16*b*d - 64*a2*e, 64*a2*d**2 - 256*a2*c*e + 64*b**2*e])
    def fwd(x, y):
        s = y - a*x**2 - beta*x
        return (-8*a*s, 8*a*(2*x*(2*a*s - gamma) + 2*beta*s - d))
    def inv(X, Y):
        s = -X/(8*a); w = Y/(8*a); x = (w - 2*beta*s + d)/(2*(2*a*s - gamma)); return (x, s + a*x**2 + beta*x)
    return E, fwd, inv

def verify(f):
    """Symbolic check: fwd lands on E identically modulo y^2 = f(x); inv∘fwd = id; and j(E) = j(Sage's Jacobian)."""
    E, fwd, inv = quartic_iso(f)
    R = PolynomialRing(QQ, ['x', 'y']); x, y = R.gens(); fx = f(x)
    X, Y = fwd(x, y)
    a1, a2_, a3, a4, a6 = E.a_invariants()
    rel = R(Y**2 - (X**3 + a2_*X**2 + a4*X + a6))
    ok1 = rel.reduce([y**2 - fx]) == 0 if hasattr(rel, 'reduce') else None
    I = R.ideal([y**2 - fx]); ok1 = rel in I
    Fr = R.fraction_field(); xb, yb = inv(Fr(X), Fr(Y))
    ok2 = (xb - x).numerator() in I and (yb - y).numerator() in I
    jS = Jacobian(HyperellipticCurve(f), morphism=True).codomain().j_invariant(); ok3 = (E.j_invariant() == jS)
    return ok1, ok2, ok3, E

if __name__ == "__main__":
    import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
    from local_states import quartics
    for (m, n) in [(32, 7), (44, 17), (63, 8)]:
        U, V, W, D, Q = quartics(m, n)
        for ax, f in Q.items():
            ok1, ok2, ok3, E = verify(f)
            Emin = E.minimal_model()
            print(f"({m},{n}) {ax:4s} on-curve={ok1} inverse={ok2} j-match={ok3}  cond={Emin.conductor()}  tors={Emin.torsion_order()}")
