"""Check the reciprocal frame, including the finite-field sharing criterion.
Run with Python 3.10+; does not look for a perfect starting box.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import gcd, isqrt, lcm, prod
from sys import argv

from cuboid_rotation_walk import Brick, I, seeds, square


def check(e):
    n = sum(x*x for x in e)
    f = tuple(isqrt(n-x*x) for x in e)
    brick = Brick(e, f)
    t = tuple(F(v if i == 0 else -v, n) for i, v in enumerate(brick.T))
    a, b, c, d = r = tuple(1/(2*v) for v in t)
    assert a > 0 > max(b, c, d)
    assert sum(1/v for v in r) == 0
    assert sum(r)**2 - 2*sum(v*v for v in r) == 1
    h = a+b-c-d, a-b+c-d, a-b-c+d
    assert h == tuple(F(y, x) for x, y in zip(e, f))
    assert -prod(h) == sum(r)
    assert prod(r) == -F(n**3, 64*prod(e)**2)
    assert (4*prod(r)+3-sum(r)**2)**2+16*sum(r)**2 == 16*prod(1+v*v for v in r)
    assert all((1+v*v) == v*v*(1+4*u*u) for v, u in zip(r, t))
    for i in I:
        assert (1+(sum(r)-2*r[i])**2)*r[i]**2 == -4*prod(r)
        center = r[i]
        ys = [2*(center+r[j])-sum(r) for j in I if j != i]
        assert sum(ys) == 4*center-sum(r) and prod(ys) == -sum(r)
        for j in I:
            if i == j:
                continue
            x = sum(r)-2*r[j]
            y = 2*(r[i]+r[j])-sum(r)
            assert (x+y)/2 == r[i]
            assert abs(y) in h and square(((1+x*x)/n).numerator) and square(((1+x*x)/n).denominator)
            z, w = [s for s in ys if s != y]
            den = 1+y*y-4*center*y
            assert den and sum(r) == -y-8*center**2*y/den
            v = 1+x*x
            aux = (4*center**2-1)*y*y+4*center*y-1
            assert v+aux == 4*center**2*(1+y*y)
            assert v*aux == (den*(z-w)/2)**2
            assert (1+z*z)*(1+w*w)*den**2 == 16*center**2*(1+y*y)*v
            assert (1+(2*center-z)**2)*(1+(2*center-w)**2)*den**2 == 16*center**4*(1+y*y)**2
            for first, second, third in [(y, z, w), (z, w, y), (w, y, z)]:
                L = 1+first**2-4*center*first
                M = L*(second-third)/2
                assert second == 2*center+(4*center**2*first+M)/L
                assert third == 2*center+(4*center**2*first-M)/L
            assert square((aux/n).numerator) and square((aux/n).denominator)
    numerators = [abs((4*v).numerator) for v in r]
    assert numerators == [n//h for h in brick.H]
    assert lcm(*numerators) == n
    assert all(lcm(*triple) == n for triple in combinations(numerators, 3))
    assert all(square(v) for v in numerators) == square(n)
    # Reconstruct from the four numerators with no need to know the lengths.
    H = [lcm(*numerators)//v for v in numerators]
    C = [isqrt(prod(gcd(H[i], H[j]) for j in I if j != i)) for i in I]
    assert [v//w for v, w in zip(H, C)] == brick.B
    return sum(map(square, numerators))


def predicted(p, root):
    """Types of shared zeros possible for body 1 over F_p."""
    if p-1 not in root:
        return set()
    i = root[p-1]
    types = set()
    if (1+i*pow(2, -1, p)) % p in root and (1-i*pow(2, -1, p)) % p in root:
        types.add("edge")
    if 3 in root and i*root[3] % p in root:
        types.add("opposite")
    if 2 in root:
        for s in (root[2], -root[2]):
            q = (1+s)*pow(2, -1, p) % p
            if (q-1) % p in root and (-8*q-1) % p in root:
                types.add("equal")
    return types


def exhaustive(p, root):
    # X,Y,Z are squared edges. Cuboid rows can be permuted, and
    # changing any row sign just permutes the four tests up to global sign.
    valid = sorted(x for x in root if (1-x) % p in root)
    product = {x: root[x*(1-x) % p] for x in valid}
    cases = set()
    total = shared = single = 0
    for index, x in enumerate(valid):
        u = product[x]
        for y in valid[index:]:
            z = (1-x-y) % p
            if z < y or z not in product:
                continue
            total += 1
            v, w = product[y], product[z]
            t = u+v+w, u-v-w, -u+v-w, -u-v+w
            hits = [s % p for s in t if (1+4*s*s) % p == 0]
            assert len(hits) <= 2
            single += len(hits) == 1
            if len(hits) != 2:
                continue
            shared += 1
            if x == 0:
                cases.add("edge")
                assert 5 % p in root
            elif hits[0] == hits[1]:
                cases.add("equal")
                assert 2 in root
            else:
                assert sum(hits) % p == 0 and 3 in root
                cases.add("opposite")
    return cases, total, shared, single


def main(bound, limit):
    counts = Counter(check(e) for e in seeds(bound))
    print("Primitive Euler controls through longest edge", bound, "by number of square numerators", dict(counts))
    totals = Counter()
    examples = {}
    for p in range(5, limit+1, 4):
        if any(p % q == 0 for q in range(3, isqrt(p)+1, 2)):
            continue
        root = {r*r % p: r for r in range(p//2+1)}
        types, rows, shared, single = exhaustive(p, root)
        assert types == predicted(p, root), (p, types, predicted(p, root))
        totals.update({"primes": 1, "unordered triples": rows, "double hits": shared,
                       "single hits": single, "no shared zero possible": int(not types)})
        totals.update(types)
        for kind in types:
            examples[kind] = examples.get(kind, []) + [p]
        if p % 120 in (53, 77):
            assert not types
            totals["53 or 77 mod 120"] += 1
            totals["such primes with a single hit"] += int(single > 0)
    print("Body 1 modulo primes congruent to 1 mod 4 through", limit)
    for label in sorted(totals):
        print(label, totals[label])
    for kind in sorted(examples):
        print(kind, "first examples", examples[kind][:8])
    print("All reciprocal identities and sharing predictions verified.")


if __name__ == "__main__":
    main(int(argv[1]) if len(argv) > 1 else 100000, int(argv[2]) if len(argv) > 2 else 2000)
