"""Split quintic 2-descent for the two signs of a cuboid face parameter.

All operations use exact integers. No third party dependencies.
"""
from itertools import combinations
from math import gcd, prod


def support(n):
    n = abs(n)
    assert n
    p = 2
    while p*p <= n:
        if n % p == 0:
            yield p
            while n % p == 0:
                n //= p
        p = 3 if p == 2 else p+2
    if n > 1:
        yield n


def insert(basis, n):
    while n:
        i = n.bit_length()-1
        if i not in basis:
            basis[i] = n
            return True
        n ^= basis[i]
    return False


def kernel(basis, dim):
    for i in range(dim):
        if i not in basis:
            row = 1 << i
            for j, b in sorted(basis.items()):
                if (row & b).bit_count() % 2:
                    row |= 1 << j
            yield row


def valuation_unit(n, p):
    assert n
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e, n


def squareclass(n, p):
    if p == 0:
        return int(n < 0)
    e, n = valuation_unit(n, p)
    if p == 2:
        return (e % 2) + 2*int(n % 4 == 3) + 4*int(n % 8 in (3, 5))
    return e % 2 + 2*int(pow(n, (p-1)//2, p) == p-1)


def torsion(roots, r):
    d = [r-a for a in roots]
    d[roots.index(r)] = prod(t for t in d if t)
    return d


def local_basis(roots, p):
    width = 1 if not p else 3 if p == 2 else 2
    target = 2*width
    basis, witnesses = {}, []

    def add(values, label):
        point = sum(squareclass(n, p) << (i*width) for i,n in enumerate(values[:4]))
        if insert(basis, point):
            witnesses.append(label)
        assert len(basis) <= target
        return len(basis) == target

    for r in roots:
        if add(torsion(roots, r), ("W",r)):
            return basis, witnesses
    if p == 0:
        raise AssertionError("real image incomplete")
    depth = max(valuation_unit(a-b,p)[0] for a,b in combinations(roots,2))
    for k in range(-2 if p == 2 else 0, depth + (6 if p == 2 else 3)):
        num, den = p**max(k,0), p**max(-k,0)
        for i in range(1, 17 if p == 2 else min(p, 36)):
            if i % p == 0:
                continue
            for r in roots:
                x = r*den + num*i
                d = [(x-a*den)*den for a in roots]
                if 0 not in d and squareclass(prod(d),p) == 0 and add(d, ("P",x,den)):
                    return basis, witnesses
    return basis, witnesses


def roots_for(p,q):
    A, B = p*p-q*q, p*p+q*q
    return (-q*q, -A, A, -B, B)


def descent(p,q,verbose=False):
    assert p>0 and q>0 and p!=q and gcd(p,q)==1
    roots = roots_for(p,q)
    bad = sorted({2}.union(*(support(r-s) for r,s in combinations(roots,2))))
    generators = [-1]+bad
    rows = {}
    for ell in [0]+bad:
        width = 1 if ell == 0 else 3 if ell == 2 else 2
        image, witnesses = local_basis(roots,ell)
        if verbose:
            print(ell, "dimension", len(image), "witnesses", witnesses)
        if len(image) != 2*width:
            continue  # Omitting a local condition only increases the bound.
        cols = [squareclass(s,ell) << (j*width) for j in range(4) for s in generators]
        for v in kernel(image,4*width):
            insert(rows, sum(((v & c).bit_count()%2)<<i for i,c in enumerate(cols)))
    dim = 4*len(generators)-len(rows)
    assert dim >= 4
    return dim-4


def pressure_test():
    """Exact checks for the good prime and the unbounded rank-two family."""
    from fractions import Fraction as F
    P = 19
    squares = {i*i % P for i in range(P)}
    allowed = [t for t in range(P)
               if {a % P for a in (1+t,1-t,33**2-256*t*t,65**2-256*t*t)} <= squares]
    assert allowed == [0] and len({a % P for a in roots_for(7,4)}) == 5
    print("7/4 admissible residues at 19", allowed)
    m, V = F(4,3), F(40,3)
    assert V**2 == 15*(5*m*m-8)*(3*m*m+8)
    x, y = 225*m*m, 225*m*V
    assert y*y == x*(x-360)*(x+600)
    slope = (3*x*x+480*x-216000)/(2*y)
    x2 = slope**2-240-2*x
    y2 = slope*(x-x2)-y
    x3 = ((y2-y)/(x2-x))**2-240-x-x2
    assert x3 == F(3022800400,3272481)
    roots = roots_for(4,3)
    points = [torsion(roots,r) for r in roots[:4]]
    for X,Y in [(0, 3*(4**4-3**4)),(-5, 3**5*m**3*V/32)]:
        values = [X-r for r in roots]
        assert prod(values) == Y**2
        points.append(values)
    basis = {}
    for point in points:
        coord = [squareclass(n,2) for n in point[:4]]
        assert insert(basis,sum(c << (3*i) for i,c in enumerate(coord)))
    print("quartic base m=4/3 x(3P)=",x3,"local Kummer dimension",len(basis))


def scan(receipt):
    from collections import Counter
    from fractions import Fraction
    old = {Fraction(s.split()[0].split("=")[1])
           for s in receipt.read_text().splitlines() if s.startswith("excluded_m=")}
    assert len(old) == 380
    bounds = {Fraction(p,q): descent(p,q)
              for q in range(1,41) for p in range(q+1,3*q)
              if gcd(p,q)==1 and p*p < 2*p*q + q*q}
    assert len(bounds) == 693 and old <= bounds.keys()
    new = {m for m,r in bounds.items() if r < 2} - old
    print("m=7/4, monic roots",roots_for(7,4))
    print("rank upper bound",descent(7,4,True))
    pressure_test()
    print("Histogram of rank upper bounds",sorted(Counter(bounds.values()).items()))
    print("tested",len(bounds),"old",len(old),"new",len(new),
          "union",len(old|new),"remaining",len(bounds)-len(old|new))
    for m in sorted(new,key=lambda m: (m.denominator,m.numerator)):
        print("additional",m,"rank_upper",bounds[m])
    for f,g,h in [(1492,1533,1595),(1533,1492,1595),(1595,1492,1533)]:
        for num in (g+h,abs(g-h)):
            m = Fraction(num,f)
            print("Euler_brick",m,"rank_upper",descent(m.numerator,m.denominator))


if __name__ == "__main__":
    import sys
    from pathlib import Path
    if len(sys.argv)==1:
        scan(Path(__file__).with_name("cuboid_face_ratio_ranks.txt"))
    else:
        p, q = map(int,sys.argv[1:3])
        print("rank upper bound",descent(p,q,True))
