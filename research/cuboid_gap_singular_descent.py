"""Certify the Jacobian used to exclude 16*Delta = d^4 at every height.

Run with Sage's Python. The finite bad primes are 2 and 5. The global
unit groups use the class-number-one rings Z and Z[i].
"""

from math import gcd

from sage.all import QQ, PolynomialRing, matrix, pari, vector

from bolza_15_descent import F2, I, LocalDescent


ROOTS = (0, 2, 4, 2 * I, -2 * I)
RATIONAL_UNITS = (-1, 2, 5)
GAUSSIAN_UNITS = (I, 1 + I, 2 + I, 2 - I)


def check_descent(precision):
    norm_columns = ((0, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 1))
    rows = [vector(F2, [int(j == bit) for _ in range(3) for j in range(3)]
                   + [col[bit] for col in norm_columns]) for bit in range(3)]
    for prime, points in ((2, (-117, -102)), (5, (-117,))):
        descent = LocalDescent(prime, precision, roots=ROOTS,
                               rational_units=RATIONAL_UNITS, gaussian_units=GAUSSIAN_UNITS)
        local, witnesses = descent.local_image(points)
        print(f"p={prime} dimension={local.dimension()} witnesses={witnesses}")
        images = descent.global_images()
        rows.extend(vector(F2, [image.dot_product(relation) for image in images])
                    for relation in local.basis_matrix().right_kernel().basis())

    # For a real point of the curve, X lies in [0,2] or [4,infinity).
    # The first rational coordinate of every real descent class is positive.
    rows.append(vector(F2, [1] + [0] * 12))
    dimension = matrix(F2, rows).right_kernel().dimension()
    assert dimension == 3
    print(f"global dimension={dimension}; rational two-torsion dimension=3; rank=0")


def check_torsion():
    x = PolynomialRing(QQ, "x").gen()
    polynomial = x * (x - 2) * (x - 4) * (x**2 + 4)
    assert polynomial.discriminant() == -(2**26) * 5**2
    good_groups = []
    for prime in (3, 7, 11):
        charpoly = (pari(polynomial) * pari(1).Mod(prime)).hyperellcharpoly()
        good_groups.append(int(charpoly.subst("x", 1)))
    assert good_groups == [8, 64, 104]
    assert gcd(*good_groups) == 8
    print(f"good reduction Jacobian orders={good_groups}; rational torsion order=8")


if __name__ == "__main__":
    check_descent(60)
    check_torsion()
