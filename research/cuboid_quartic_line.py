"""Exact independent checks of the line section and fourth-division test.

Only toy fields and ordinary Pythagorean triples. No inference from a sample
to the rational cuboid problem. Requires Python 3.10 or later.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import gcd, isqrt, prod


def square(n):
    return n >= 0 and isqrt(n)**2 == n


def line_fields():
    stats, controls = Counter(), {}
    for p in range(3, 128, 2):
        if any(p % q == 0 for q in range(2, isqrt(p)+1)):
            continue
        squares = {i*i % p: i for i in range(p)}
        inv = lambda v: pow(v, -1, p)
        def point_x(N, x):
            return (x**3-N*N*x) % p in squares
        def dbl(N, x):
            if x is None or x*(x-N)*(x+N) % p == 0:
                return None
            return (x*x+N*N)**2*inv(4*x*(x*x-N*N)) % p
        cache = {}
        for f,g,h in combinations_with_replacement(range((p+1)//2), 3):
            if (f*f+g*g+h*h-2) % p:
                continue
            a,b,c = [(1-v*v) % p for v in (f,g,h)]
            if not a*b*c or a*b*c % p not in squares:
                continue
            N = 2*squares[a*b*c % p] % p
            B = 2*f*g*h % p
            roots = [(f+g+h)%p, (f-g-h)%p, (-f+g-h)%p, (-f-g+h)%p]
            P,Q1,R,S = roots
            assert sum(roots) % p == 0
            assert (P*Q1+P*R+P*S+Q1*R+Q1*S+R*S+4) % p == 0
            assert (P*Q1*R+P*Q1*S+P*R*S+Q1*R*S-4*B) % p == 0
            assert (prod(roots)+B*B+N*N) % p == 0
            assert ((R-S)**2 - 16+3*P*P+2*P*Q1+3*Q1*Q1) % p == 0
            if len(set(roots)) != 4:
                stats["multiple root"] += 1
            X = []
            for z in roots:
                Y = (2*z+B) % p
                assert (z**4 - Y*Y - N*N) % p == 0
                v = (z*z+Y) % p
                assert v
                X.append(v)
                U,V = 2*v % p, 4*z*v % p
                assert (V*V-U**3-4*N*N*U) % p == 0
                assert ((U*U+4*N*N)*inv(4*U)-z*z) % p == 0
                assert ((z*Y)**2-z**6+N*N*z*z) % p == 0
            assert (prod(X)-N**4) % p == 0
            for A,F,U in zip((a,b,c),(f,g,h),X[1:]):
                assert (A*X[0]*U-N*N*(1+F)**2) % p == 0
            for i in range(4):
                cls = [X[i]*X[j] % p in squares for j in range(4) if j != i]
                assert all(cls) == all(v in squares for v in (a,b,c))
                assert sum(cls) in (1,3)
            cls = [X[0]*X[j] % p in squares for j in (1,2)]
            stats[f"two tests {cls}"] += 1
            if not (all(cls) and 2*X[0] % p in squares):
                continue
            # On a unit field box with square W, all signed sums are doubles.
            # Test for fourth multiples directly by duplicating all points.
            if N not in cache:
                doubles = {dbl(N,x) for x in range(p) if point_x(N,x)}
                cache[N] = doubles, {dbl(N,x) for x in doubles}
            doubles, fourths = cache[N]
            values = [z*z % p for z in roots]
            assert all(x in doubles for x in values)
            if len(set(values)) != 4 or any(x*(x*x-N*N) % p == 0 for x in values):
                continue
            count = sum(x in fourths for x in values)
            stats[f"{count} fourths"] += 1
            controls.setdefault(count,(p,(f,g,h),[squares[v] for v in (a,b,c)],N,
                                       values, sorted(x for x in fourths if x is not None)))
    print("field line checks", dict(stats))
    print("first unit control without any fourth",controls.get(0))
    print("first unit control with all fourths",controls.get(4))
    assert all(stats[f"two tests {list(bits)}"] > 0 for bits in product((False,True),repeat=2))
    return controls


def duplicate(x, N):
    return (x*x+N*N)**2/(4*x*(x*x-N*N))


def triples(limit=1100):
    stats = Counter()
    # Use the unreduced twist N = mn(m+n)(m-n), in the same square class.
    for m in range(2,limit+1):
        for n in range(1+(m % 2),m,2):
            if gcd(m,n)>1:
                continue
            d,e,c = 2*m*n,m*m-n*n,m*m+n*n
            N = m*n*e
            assert d*d+e*e==c*c and 2*N==d*e
            # The four halves have abscissas related by rational 2-torsion.
            # Two are negative. Check both positive ones independently.
            x1 = N*(m+n)//(m-n)
            x2 = N*m//n
            assert (x1-N)*(x2-N)==2*N*N
            assert x1> N and x2>N
            test1 = all(square(x1+a) for a in (0,N,-N))
            test2 = all(square(x2+a) for a in (0,N,-N))
            direct = square(m) and square(m+n) and square(m-n)
            assert not test1 and test2 == direct
            stats["primitive triples"] += 1
            if m<120 or direct:
                target = Q(N*c*c,2*d*e)
                assert duplicate(Q(x1),N)==target==duplicate(Q(x2),N)
                stats["both half checks"] += 1
            if direct:
                q,A,B = map(isqrt,(m,m+n,m-n))
                assert q*q+n==A*A and q*q-n==B*B and n%8==0
                assert n<q*q and q<A*B and q**4<c and n**3<N
                u,v,w = map(isqrt,(x2,x2-N,x2+N))
                x,y = (u+v)*(u+w),(u+v)*(u+w)*(v+w)
                assert y*y==x*(x-N)*(x+N) and duplicate(duplicate(Q(x),N),N)==target
                stats["explicit fourths"] += 1
    assert stats["explicit fourths"]>0
    print("integer descent checks",dict(stats))


def oriented_packets():
    # Each odd prime has either one residual, or a shared minimum and an
    # optional excess, assigned signs independently. The even shifts share 2.
    stats = Counter()
    for a,b in ((2,4),(2,9),(4,7),(7,13)):
        for pairs in product(((1,0),(2,2),(2,3),(4,1)),repeat=3):
            # One odd prime per pair. No cross-prime independence needed.
            edges = [1,2**a,2**b]
            packets = [[],[],[]]
            for (i,j),p,(u,v) in zip(((0,1),(0,2),(1,2)),(3,5,7),pairs):
                for k,t in ((i,u),(j,v)):
                    edges[k] *= p**t
                    packets[k].append(p**t)
            C = prod(gcd(edges[i],edges[j]) for i,j in ((0,1),(0,2),(1,2)))
            R = prod(edges)//C**2
            for bits in product((0,1),repeat=6):
                legs = [[1,1] for _ in range(3)]
                legs[1][0] *= 2**(a-1)
                legs[2][1] *= 2**(b-1)
                for i in range(3):
                    for j in range(2):
                        legs[i][bits[2*i+j]] *= packets[i][j]
                gs = []
                for t,u in product((0,1),repeat=2):
                    d = 2*legs[0][0]*legs[1][t]*legs[2][u]
                    e = prod(edges)//d
                    L = gcd(d,e)
                    gs.append(L)
                    assert C % L == 0
                    assert d//L* (e//L)==R*(C//L)**2
                    stats["allocations"] += 1
                assert prod(gs)==4*C*C
                stats["four-gcd products"] += 1
    print("signed gcd checks",dict(stats))


if __name__ == "__main__":
    line_fields()
    triples()
    oriented_packets()
    print("all quartic-line checks passed")
