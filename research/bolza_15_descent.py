"""Explicit local 2-descent for y² = x⁵ - 30⁴ x, the smallest surviving twist.

Run with Sage's Python. All divisor coordinates used as witnesses are exact.
The p-adic operations only test square classes at certified relative precision.
"""

import argparse

from sage.all import GF, QQ, Qp, QuadraticField, PolynomialRing, VectorSpace, matrix, prod, vector


F2 = GF(2)
GAUSSIAN = QuadraticField(-1, "i")
I = GAUSSIAN.gen()
D = 30
ROOTS = (0, D, -D, D * I, -D * I)
RATIONAL_UNITS = (-1, 2, 3, 5)
GAUSSIAN_UNITS = (I, 1 + I, 3, 2 + I, 2 - I)


def square(z):
    if z.precision_relative() < 8:
        raise ArithmeticError("square class at insufficient precision")
    return z.is_square()


class SquareClasses:
    def __init__(self, field, pool, dimension):
        self.representatives = [(field.one(), ())]
        for value in pool:
            if any(square(value / old) for old, _ in self.representatives):
                continue
            self.representatives = [(old, bits + (0,)) for old, bits in self.representatives] + [
                (value * old, bits + (1,)) for old, bits in self.representatives
            ]
            if len(self.representatives) == 2 ** dimension:
                return
        raise ArithmeticError("square-class basis did not reach its exact dimension")

    def coordinates(self, value):
        for candidate, bits in self.representatives:
            if square(value / candidate):
                return bits
        raise ArithmeticError("square class was absent from the basis")


def torsion_tuple(index, roots=ROOTS):
    root = roots[index]
    differences = [root - e for e in roots]
    derivative = 1
    for j, difference in enumerate(differences):
        if j != index:
            derivative *= difference
    differences[index] = derivative
    return differences


class LocalDescent:
    def __init__(self, prime, precision, *, roots=ROOTS,
                 rational_units=RATIONAL_UNITS, gaussian_units=GAUSSIAN_UNITS):
        self.prime = prime
        self.roots = roots
        self.rational_units = rational_units
        self.gaussian_units = gaussian_units
        self.base = Qp(prime, prec=precision)
        self.dimension = {2: 5, 3: 3, 5: 4}[prime]
        pool = [self.base(j) for j in (-1, prime, 2, 3, 5, 7) if j]
        self.rational_classes = SquareClasses(self.base, pool, 3 if prime == 2 else 2)
        if prime == 5:
            self.gaussian = self.base
            self.i = self.base(-1).sqrt()
            self.gaussian_classes = self.rational_classes
            self.ambient = VectorSpace(F2, 10)
        else:
            X = PolynomialRing(self.base, "T").gen()
            polynomial = X**2 - 2 * X + 2 if prime == 2 else X**2 + 1
            self.gaussian = self.base.extension(polynomial, names="j")
            self.i = self.gaussian.gen() - (1 if prime == 2 else 0)
            pool = [self.embed(value) for value in (*gaussian_units, *rational_units)]
            self.gaussian_classes = SquareClasses(self.gaussian, pool, 4 if prime == 2 else 2)
            self.ambient = VectorSpace(F2, 13 if prime == 2 else 8)

    def embed(self, value):
        a, b = GAUSSIAN(value).list()
        return self.gaussian(a) + self.gaussian(b) * self.i

    def coordinates(self, values):
        if self.prime == 5:
            return self.ambient(sum((self.rational_classes.coordinates(self.embed(v))
                                     for v in values), ()))
        rational = sum((self.rational_classes.coordinates(self.base(QQ(v)))
                        for v in values[:3]), ())
        return self.ambient(rational + self.gaussian_classes.coordinates(self.embed(values[3])))

    def global_images(self):
        images = []
        for index in range(3):
            for unit in self.rational_units:
                values = [1] * 5
                values[index] = unit
                images.append(self.coordinates(values))
        for unit in self.gaussian_units:
            images.append(self.coordinates([1, 1, 1, unit, GAUSSIAN(unit).conjugate()]))
        return images

    def local_image(self, points=None):
        basis, witnesses = [], []

        def add(label, values):
            point = self.coordinates(values)
            if point not in self.ambient.span(basis):
                basis.append(point)
                witnesses.append(label)
            return len(basis) == self.dimension

        for index in range(5 if self.prime == 5 else 3):
            if add(("torsion", index), torsion_tuple(index, self.roots)):
                return self.ambient.span(basis), witnesses

        if points is None:
            points = (QQ(a) / denominator for denominator in (1, self.prime, self.prime**2)
                      for a in range(-120, 121))
        for x in points:
            values = [x - e for e in self.roots]
            fx = QQ(prod(values))
            if fx and square(self.base(fx)):
                if add(("point", x), values):
                    return self.ambient.span(basis), witnesses

        raise ArithmeticError(f"only found local dimension {len(basis)} at {self.prime}")


def global_norm_rows():
    rows = []
    for bit in range(len(RATIONAL_UNITS)):
        # The five Gaussian generators have norms 1, 2, 9, 5, and 5.
        norm = [0, int(bit == 1), 0, int(bit == 3), int(bit == 3)]
        rows.append(vector(F2, [int(j == bit) for _ in range(3)
                                for j in range(len(RATIONAL_UNITS))] + norm))
    return rows


def descent(precision):
    rows = global_norm_rows()
    for p in (2, 3, 5):
        test = LocalDescent(p, precision)
        local, witnesses = test.local_image()
        print(p, "local dimension", local.dimension(), "witnesses", witnesses, flush=True)
        images = test.global_images()
        rows.extend(vector(F2, [a.dot_product(rel) for a in images])
                    for rel in local.basis_matrix().right_kernel().basis())
    result = matrix(F2, rows).right_kernel()
    print("global dimension before the real condition", result.dimension())
    print("candidate basis", result.basis())
    print("rank upper bound", result.dimension() - 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--precision", type=int, default=60)
    descent(parser.parse_args().precision)
