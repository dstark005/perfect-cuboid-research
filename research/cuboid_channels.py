"""Independent, small finite field controls, and exact threshold arithmetic."""
from itertools import product
from math import comb
from sage.all import GF, matrix, identity_matrix, QQ


def kernel(h, u):
    return sum((-1)**(u-j)*comb(u, j) for j in range(min(u, h)+1))


def coeff(h, word):
    u, v = word.count(1), word.count(2)
    c = int(u == v == 0) - kernel(h, u)*kernel(h, v)
    if c:
        assert (not u or u > h) and (not v or v > h) and max(u, v) > h
    return c


def markers():
    # Use a noncommutative product as well as the scalar check in Lean.
    total = live = both = 0
    for p in [2, 3, 7, 97]:
        F = GF(p)
        for n in [2, 4, 6, 8]:
            def block(j, k):
                return matrix(F, 2, 2, [1+j*k, 3+j+k, j+2*k, 3*j+k+1])
            raw = [[block(j, k) for k in range(3)] for j in range(n)]
            exp = [[a-c-v, c, v] for a, c, v in raw]
            for h in range(n//2+1):
                x = identity_matrix(F, 2)
                for a, c, v in raw:
                    x *= a
                seen = set()
                for w in product(range(3), repeat=n):
                    val = coeff(h, w)
                    total += 1
                    if val:
                        live += 1
                        both += int(1 in w and 2 in w)
                        y = identity_matrix(F, 2)
                        for j, k in enumerate(w):
                            y *= raw[j][k]
                        x -= val*y
                    if max(w.count(1), w.count(2)) <= h:
                        y = identity_matrix(F, 2)
                        for j, k in enumerate(w):
                            y *= exp[j][k]
                        x -= y
                    seen.add((w.count(1), w.count(2)))
                assert x.is_zero() and len(seen) == comb(n+2, 2)
    # A single total quota leaves terms with exactly one final error.
    assert sum((-1)**(4-i)*comb(4, i) for i in range(3)) == 3
    assert coeff(1, (1, 1, 1, 2)) == 0
    print(f"marker occurrences={total} live over integers={live} mixed live={both}")
    print("word (3 common,1 final): total quota 2 error=-3; separate quotas 1,1 error=0")


def rows(F, D, v, shift):
    # A packet is spanned by (1,x,...,x^(v-1)). Ordinary interpolation.
    return matrix(F, D, v, lambda i, j: (F(shift+i))**j)


def data(F, D, v, shift):
    m = rows(F, D, v, shift)
    return matrix(F, D*v, D, lambda i, j: m[j, i % v] if i//v == j else 0)


def stress(p, D, v):
    F = GF(p)
    eye = identity_matrix(F, v)
    def up(P):
        return P.tensor_product(eye)
    def move(a, b):
        return rows(F, D, D, b)*rows(F, D, D, a).inverse()
    def section(x):
        return data(F, D, v, x)
    def vertical(g):
        return matrix(F, D*D, v, lambda i, j: g[(i//D)*v+j, i % D])
    P1, P2 = move(0, 11), move(11, 19)
    P = P2*P1
    d1 = up(P1)*section(0)-section(11)*P1
    d2 = up(P2)*section(11)-section(19)*P2
    assert d1.rank() == d2.rank() == v-1
    assert section(0).rank() == D
    common, final = [], []
    for x in [23, 37, 41]:
        Q = move(19, x)
        # Perturb one output row in the final stage only.
        Q.add_multiple_of_row(x % D, (x+1) % D, F(5))
        A = up(Q*P)*section(0)
        B = section(x)*Q*P
        c1 = up(Q*P2)*d1
        c2 = up(Q)*d2*P1
        J = (up(Q)*section(19)-section(x)*Q)*P
        assert A == B+c1+c2+J
        for e in [c1, c2, J]:
            assert e[::v,:].is_zero()
        # On an untouched channel we use QP tensor identity and apply
        # F at the input later. The packet slices then span one line.
        wire = up(Q*P)
        assert wire*section(0) == A
        rv = matrix(F, D*D, v*v, lambda i, j:
                    wire[(i//D)*v+j//v,(i%D)*v+j%v]).rank()
        assert rv == 1 and vertical(A).rank() > 1
        common.append((c1, c2))
        final.append(J)
    def stack(seq):
        ans = seq[0]
        for item in seq[1:]:
            ans = ans.stack(item)
        return ans
    c, d = zip(*common)
    rk = stack(c).rank(), stack(d).rank(), stack(final).rank()
    assert rk[:2] == (v-1, v-1)
    # Both horizontal and vertical cuts of a product, one common and
    # one final channel. Compare with the stack before the last shift.
    hc = stack([x.tensor_product(y) for x,y in common]).rank()
    hi = stack([x.tensor_product(y) for x,y in zip(c, final)]).rank()
    vc = stack([vertical(x).tensor_product(vertical(y)) for x,y in common]).rank()
    vi = stack([vertical(x).tensor_product(vertical(y)) for x,y in zip(c,final)]).rank()
    assert hc <= (v-1)**2 and hi <= sum(x.rank()*y.rank() for x,y in zip(c,final))
    assert vc <= (v-1)**2 and vi <= (v-1)**2
    assert hi > max(x.rank()*y.rank() for x,y in zip(c,final))
    print(f"p={p} D={D} v={v} stack ranks={rk} common cuts={hc,vc} mixed cuts={hi,vi} idle vertical 1 vs {vertical(A).rank()}")


def costs():
    for s in [11, 12]:
        w = comb(s+2, 3)
        lam = QQ(1)/(128*s*w)
        assert 1/lam <= 2**20
        assert 160000*2*4*s*s <= 2**28
        assert 2**28 * 10000 / lam <= 2**62
        assert 4*10000*2**28 / lam <= 2**65
        assert 4/lam <= 2**22
        assert (1+QQ(1)/(8*s))*(1+QQ(1)/10000) < 4
        assert 24*s*(65+2**55) < 2**65
        assert 2**24*800 < 2**64
        assert 50*2**62 < 2**127
    for b,n,offset in [(108000000,4926,0), (575000000,881,0), (10500000,2000003000,0),
                       (1024,10,0), (10500000,2286,47), (1950000,12308,47)]:
        a = b*(n+210)
        assert a <= 2**55 and 364*b*(n+222) < 2**64
        tau = 64+a//2
        assert a+127 <= 2*tau <= a+128
        R = a+256  # log in base two
        assert 2*R > 100*b and R > a+140 and a+65+2*R <= 3*R
        assert 3*R >= b+60
        print(f"b={b} n0={n} log2(1/t)={tau}, previous={6*R+9+offset}, proposed={3*R+9+offset}, offset={offset}")
    # Lower limit A^3/2 on the target exponent for the retained tests.
    assert 85*64*364 < 2*10**6


if __name__ == "__main__":
    markers()
    for prime in (101, 131, 193):
        stress(prime, 5, 2)
        stress(prime, 6, 3)
    costs()
    print("all channel checks passed")
