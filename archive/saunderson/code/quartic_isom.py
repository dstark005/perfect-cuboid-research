"""Reusable: explicit isomorphism W(Weierstrass) -> C_uV(quartic) for an E_uV fiber.

Derivation (attempt 0022, (5,2) worked example):
  1. C: v^2 = F(u) = (V2^2 u^2+4(U2^2-V2^2))(W2^2 u^2-4V2^2),  c4=V2^4 a square.
     2-torsion of C = {O, P_inf^-} (infinity pts); affine roots +-2V2/W2 are a [+-1] pair.
  2. W: Y^2 = X^3 + a2 X^2 + a4 X + a6 via PARI ellfromeqn.  E[2](Q) = {O, T2} with
     T2 = (d,0), d = the single rational root of the cubic.
  3. u has simple poles at O and T2 (poles at both C-infinity pts) => u in L(O+T2)=span{1, Y/(X-d)}.
     Odd under [−1] (u(−P)=−u(P) on C) => u = B·Y/(X-d)  (A=0).
  4. Calibrate B: read an order-4 torsion point G4 on W (PARI elltors), and its quartic
     u-value u4 = -2V2/W2 (the v=0 point; sign from the ratio).  B = u4 / (Y(G4)/(X(G4)-d)).
  5. u(P) = B·Y(P)/(X(P)-d).  v(P) = S(X(P))/( (1/B)² (X-d)² ) where S(X)^2 = (1/B^4)(X-d)^4 F(u(B Y/(X-d))) reduced mod Y^2=cubic.
     S is a degree-3 polynomial; S^2 == M(X) in Q[X] (certificate).
"""
from fractions import Fraction as F
import math

def quartic_coeffs(m, n):
    U2=m*m-n*n; V2=2*m*n; W2=m*m+n*n
    # F(u) = (V2^2 u^2 + 4(U2^2-V2^2))(W2^2 u^2 - 4V2^2) = c4 u^4 + c2 u^2 + c0
    c4 = V2**2 * W2**2                # = (V2*W2)^2, ALWAYS a square => 2 pts at infinity
    c2 = 4*(U2*U2-V2*V2)*W2*W2 - 4*V2**4
    c0 = 16*(U2*U2-V2*V2)*(-V2**2)    # = 4(U2^2-V2^2)*(-4V2^2)
    return c4,c2,c0

def weierstrass_coeffs(m,n):
    # a2 = quartic c2; a4,a6 from PARI ellfromeqn (verified = quartic transform)
    c4,c2,c0 = quartic_coeffs(m,n)
    # ellfromeqn gives a2 = c2, a4 = -4*c2*c0... we get a4,a6 by calling pari; but for the
    # isomorphism we only need d (the rational 2-torsion x) and B. d = -a2 (since cubic =
    # X^3 + a2 X^2 + a4 X + a6 and d is the root; for our family the root is -a2 = -c2? check).
    return c4,c2,c0

def derive(m, n, d, G4, u4):
    """d: x-coord of the order-2 point T2; G4=(X4,Y4) order-4 point; u4 its quartic u-value."""
    X4,Y4 = G4
    ratio = Y4/(X4-d)
    B = u4/ratio
    return B

if __name__ == "__main__":
    m,n = 5,2
    c4,c2,c0 = quartic_coeffs(m,n)
    print(f"(m,n)=({m},{n})  quartic F(u)= {c4} u^4 + ({c2}) u^2 + ({c0})")
    print(f"  c4={c4}={math.isqrt(c4)}^2  (square => 2 pts at infinity)")
    d = 502076                 # = -c2 (the single rational cubic root); verify c2:
    print(f"  c2={c2}, -c2={-c2} == d? {-c2==d}")
    G4 = (F(1280000), F(-1244678400))   # order-4 point from PARI elltors
    u4 = F(-40,29)                          # quartic u-value of the v=0 point (sign matched)
    B = derive(m,n,d,G4,u4)
    print(f"  B = {B}")
    print(f"  ISOMORPHISM:  u(X,Y) = Y / ({1//B.numerator if B.denominator==1 else B.denominator}*(X-{d}))" if B.numerator==1 else f"  B={B}")
    print(f"  => u(X,Y) = Y/({B.denominator}*(X-{d}))" if B.numerator==1 else f"  => u(X,Y) = {B.numerator}*Y/({B.denominator}*(X-{d}))")
