"""Independent checks for the ordered triple curve and its maps."""
from collections import Counter
from itertools import product
import sympy as sp


def algebra():
    a, Y, S, k, t = sp.symbols("a Y S k t")
    U, V, L = 1+Y**2, 1+(2*a-Y)**2, 1+Y**2-4*a*Y
    W = sp.expand(4*a*a*U-V)
    P = (S+Y)*L+8*a*a*Y
    D = 1+(S-2*a)**2
    for f, value in [(U,16*a**2*D), (V,16*a**4*D), (L,64*a**4)]:
        assert sp.expand(sp.resultant(P, f, Y)-value) == 0
    assert sp.expand(sp.discriminant(W,Y)-4*(8*a*a-1)) == 0
    for f in [U,V]:
        assert sp.factor(sp.resultant(f,W,Y).subs(a**2,sp.Rational(1,8))) != 0
    for sign in [-1,1]:
        i = sign*sp.I
        assert sp.expand(P.subs(S,2*a-i)-(Y-i)**2*(Y-2*a+i)) == 0
    # The two quotients of the genus-two curve after sending its
    # auxiliary involution to t -> -t.
    A, B = (k-1/k)/2, (k+1/k)/2
    y = A+B*(1+t)/(1-t)
    R = [-k**2,-1/k**2,k**4*(k**2-2)/(2*k**2-1)]
    for f,r in zip([U,V,W],R):
        poly = sp.cancel(f.subs({a:A,Y:y})*(1-t)**2)
        assert sp.cancel(poly-sp.expand(poly).coeff(t,2)*(t*t-r)) == 0
    for e, expected in [(1,k**4/(2*k**2-1)),(-1,-1/(k**2*(k**2-2)))]:
        r,s,u = [x**e for x in R]
        assert sp.cancel((u-r)/(s-r)-expected)==0
        assert expected.subs(k,sp.I)==-sp.Rational(1,3)
    # The two types of nontrivial characters and the unique unramified class.
    branch = [(0,1,1),(1,0,1),(1,1,0)]
    genus = {}
    for mask in product(range(2),repeat=3):
        ram = 2*sum(sum(i*j for i,j in zip(b,mask))%2 for b in branch)
        genus[mask] = 1+ram//2
    assert Counter(genus.values()) == {1:2,3:6}
    assert 1+sum(g-1 for g in genus.values()) == 13
    print("Resultants, branch triples, degree-eight cover and split cross ratios verified.")


def finite(p):
    root = {x*x%p:x for x in range((p+1)//2)}
    count = Counter()
    def inv(n):
        return pow(n,-1,p)
    for a in range(1,p):
        if ((1+a*a)*(8*a*a-1)*(4*a*a-1))%p == 0:
            continue
        def U(y):
            return (1+y*y)%p
        def V(y):
            return U(2*a-y)
        def L(y):
            return (U(y)-4*a*y)%p
        fibers = {}
        for y in range(p):
            if L(y) and U(y) and U(y) in root:
                S = (-y-8*a*a*y*inv(L(y)))%p
                fibers.setdefault(S,[]).append(y)
        for S,rows in fibers.items():
            if len(rows)!=3 or any(not V(y) for y in rows):
                continue
            d = (1+inv(a*a))%p
            for j in range(4):
                b = [(-1 if j>>i&1 else 1)*root[U(y)] for i,y in enumerate(rows)]
                prod_x1 = prod_z = 1
                for i,y in enumerate(rows):
                    z = L(y)*b[i-1]*b[i-2]*inv(4*a)%p
                    assert z*z%p == U(y)*V(y)%p
                    x = (z+(y-a)**2+1+a*a)*inv(2*a*a)%p
                    v = (y-a)*inv(a)*(x-1)%p
                    assert (v*v-x*(x-1)*(x-d))%p == 0 and x in root
                    prod_x1 = prod_x1*(x-1)%p
                    prod_z = prod_z*z%p
                assert prod_z == 16*a**3*U(S-2*a)%p
                assert prod_x1 != 0 and (prod_x1 in root)==(2*a%p in root)
                count[(2*a%p in root,d in root)] += 1
    return count


if __name__ == "__main__":
    algebra()
    primes = list(sp.primerange(97,300))
    c = sum((finite(p) for p in primes),Counter())
    assert len(c)==4
    print(len(primes),"finite fields,",sum(c.values()),"signed triple checks.")
    print("Sum has half, target has half (local tests)",sorted(c.items()))
    print("Finite-field controls only. No rational cuboid inferred.")
