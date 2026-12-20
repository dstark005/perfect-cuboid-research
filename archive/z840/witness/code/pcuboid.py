"""pcuboid.py -- Exact integer core for the Perfect Cuboid project.

Everything here uses Python arbitrary-precision ints (no floats) and an
integer square root for square tests.

Definitions
-----------
A (perfect) cuboid is positive integers X, Y, Z (edges) with face diagonals
    D_XY, D_XZ, D_YZ, D
satisfying
    X^2 + Y^2     = D_XY^2
    X^2 + Z^2     = D_XZ^2
    Y^2 + Z^2     = D_YZ^2
    X^2 + Y^2 + Z^2 = D^2

An Euler brick is the same but WITHOUT the body-diagonal condition (only the
three face diagonals are integral).

Master-tuple formulation
------------------------
For coprime (a,b) with a>b and opposite parity, and coprime (m,n) with m>n
and opposite parity, set
    U1 = a^2 - b^2,  V1 = 2ab,     W1 = a^2 + b^2     (Pythagorean triple)
    U2 = m^2 - n^2,  V2 = 2mn,     W2 = m^2 + n^2
    g  = gcd(U1, U2)
and
    X = U1*U2 // g,  Y = V1*U2 // g,  Z = U1*V2 // g.

Then (X, Y, Z) is a brick with two integral face diagonals:
    X^2 + Y^2 = (W1*U2/g)^2      [automatic]
    X^2 + Z^2 = (U1*W2/g)^2      [automatic]
The third face diagonal is integral iff  M = (V1*U2)^2 + (U1*V2)^2  is a square.
The body diagonal is integral iff     F = (W1*U2)^2 + (U1*V2)^2  is a square.

Equivalently, with t = b/a (0<t<1, in lowest terms with a,b opp parity):
    P(t) = V2^2 t^4 + (4U2^2 - 2V2^2) t^2 + V2^2
    Q(t) = W2^2 t^4 + 2(U2^2 - V2^2) t^2 + W2^2
Euler   <=>  P(t) is a (rational) square.
Perfect <=>  P(t) and Q(t) are both (rational) squares.
The genus-3 fiber curve is  H: y^2 = P(t) Q(t).
"""
from __future__ import annotations
import math

__all__ = [
    "is_square", "master_tuple_edges", "euler_condition", "perfect_condition",
    "verify_cuboid", "verify_euler_brick", "fib_quartics",
]


def is_square(n: int) -> bool:
    """True iff n is a perfect square of an integer (n >= 0). Exact."""
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def master_tuple_edges(a: int, b: int, m: int, n: int):
    """Return (X, Y, Z, U1, V1, W1, U2, V2, W2, g) for a master tuple.

    Assumes the caller has checked coprime + opposite-parity (or not; the
    formulas still produce integers when g divides the products, which it does
    because g | U1 and g | U2).
    """
    U1 = a * a - b * b
    V1 = 2 * a * b
    W1 = a * a + b * b
    U2 = m * m - n * n
    V2 = 2 * m * n
    W2 = m * m + n * n
    g = math.gcd(U1, U2)
    X = U1 * U2 // g
    Y = V1 * U2 // g
    Z = U1 * V2 // g
    return X, Y, Z, U1, V1, W1, U2, V2, W2, g


def euler_condition(a: int, b: int, m: int, n: int) -> bool:
    """Third face diagonal integral <=> M = (V1 U2)^2 + (U1 V2)^2 is a square."""
    _, _, _, U1, V1, _, U2, V2, _, _ = master_tuple_edges(a, b, m, n)
    M = (V1 * U2) ** 2 + (U1 * V2) ** 2
    return is_square(M)


def perfect_condition(a: int, b: int, m: int, n: int):
    """Body diagonal integral <=> F = (W1 U2)^2 + (U1 V2)^2 is a square.

    Returns (F_is_square, F).
    """
    _, _, _, U1, V1, W1, U2, V2, _, _ = master_tuple_edges(a, b, m, n)
    F = (W1 * U2) ** 2 + (U1 * V2) ** 2
    return is_square(F), F


def verify_cuboid(X, Y, Z, D_XY, D_XZ, D_YZ, D) -> bool:
    """Direct exact check that (X,Y,Z,D_XY,D_XZ,D_YZ,D) is a perfect cuboid."""
    if not all(isinstance(v, int) and v > 0 for v in
               (X, Y, Z, D_XY, D_XZ, D_YZ, D)):
        return False
    return (X * X + Y * Y == D_XY * D_XY
            and X * X + Z * Z == D_XZ * D_XZ
            and Y * Y + Z * Z == D_YZ * D_YZ
            and X * X + Y * Y + Z * Z == D * D)


def verify_euler_brick(X, Y, Z, D_XY, D_XZ, D_YZ) -> bool:
    if not all(isinstance(v, int) and v > 0 for v in (X, Y, Z, D_XY, D_XZ, D_YZ)):
        return False
    return (X * X + Y * Y == D_XY * D_XY
            and X * X + Z * Z == D_XZ * D_XZ
            and Y * Y + Z * Z == D_YZ * D_YZ)


def fib_quartics(m: int, n: int):
    """Return the two quartic coefficient lists for fiber (m,n), in t:
       P(t) and Q(t) as [c0,c1,c2,c3,c4] (increasing degree).
       H: y^2 = P(t) Q(t)."""
    U2 = m * m - n * n
    V2 = 2 * m * n
    W2 = m * m + n * n
    P = [V2 * V2, 0, 4 * U2 * U2 - 2 * V2 * V2, 0, V2 * V2]
    Q = [W2 * W2, 0, 2 * (U2 * U2 - V2 * V2), 0, W2 * W2]
    return P, Q
