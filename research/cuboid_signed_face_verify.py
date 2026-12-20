"""Second calculation of the low-rank claims with Sage and PARI.

Only local witness labels are reused. Reconstruct their descent coordinates
in all five factors, test their local existence, and assemble one large
matrix with global variables and independent witness weights at each place.
Run with Sage's Python from the same directory as the primary script.
"""
from fractions import Fraction

from sage.all import GF, QQ, ZZ, matrix, prod, hilbert_symbol
from cuboid_signed_face_descent import local_basis, descent


def verify(p, q):
    roots = [-q*q, q*q-p*p, p*p-q*q, -p*p-q*q, p*p+q*q]
    disc = prod(ZZ(r-s)**2 for i,r in enumerate(roots) for s in roots[:i])
    assert disc != 0
    primes = sorted(set(disc.prime_divisors()) | {ZZ(2)})
    gens = [-1] + primes
    m = len(gens)
    n = 5*m
    rows = [[int(i % m == j) for i in range(n)] for j in range(m)]
    for v in [0]+primes:
        if v == 0:
            tests = [-1]
        elif v == 2:
            tests = [-1,2,5]
        else:
            tests = [v, GF(v).multiplicative_generator().lift()]
        # Nondegeneracy of the local Hilbert pairing identifies squareclasses.
        def vec(a):
            return [int(hilbert_symbol(QQ(a),QQ(b),v or -1) == -1) for b in tests]
        _, labels = local_basis(roots,int(v))
        columns = []
        for label in labels:
            if label[0] == "W":
                values = [label[1]-r for r in roots]
                values[values.index(0)] = prod(a for a in values if a)
            else:
                values = [QQ(label[1])/label[2]-r for r in roots]
            assert all(values) and not any(vec(prod(values)))
            columns.append(sum([vec(a) for a in values],[]))
        dim = len(tests)*2
        if len(columns) != dim:
            continue
        assert matrix(GF(2),columns).rank() == dim
        G = matrix(GF(2),[vec(g) for g in gens])
        for row in rows:
            row.extend([0]*dim)
        for i in range(5):
            for k in range(len(tests)):
                row = [0]*n
                row[i*m:(i+1)*m] = list(G.column(k))
                rows.append(row + [col[i*len(tests)+k] for col in columns])
        n += dim
    return n - matrix(GF(2), rows).rank() - 4


if __name__ == "__main__":
    ratios = [(p,q) for q in range(1,41) for p in range(q+1,3*q)
              if ZZ(p).gcd(q)==1 and p*p < 2*p*q+q*q and descent(p,q)<2]
    assert len(ratios) == 144
    for p,q in ratios:
        result = verify(p,q)
        assert result == 1, (p,q,result)
        if (p,q)==(7,4):
            print("Verified",Fraction(p,q),"rank upper bound",result,flush=True)
    print("Sage/PARI verified all",len(ratios),"rank upper bounds of one.")
