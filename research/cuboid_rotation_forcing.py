"""Independent exact checks of the shared classes and local countermodels.

Run with Python 3 and SymPy. No GPU and no body-height scan.
"""
from collections import Counter
from fractions import Fraction as Q
from math import isqrt, prod
from sympy import factorint, isprime
from cuboid_rotation_walk import Brick, I, move, seeds, sign, square


def sf(n):
    assert n > 0
    return prod(p for p, a in factorint(n).items() if a % 2)


def values(E, F):
    x, y, z = E
    f, g, h = F
    return (2*(g+z)*(h+y), 2*(h+x)*(f+z), 2*(f+y)*(g+x))


def check_bricks(limit):
    checks = Counter()
    for E in seeds(limit):
        n = sum(x*x for x in E)
        F = tuple(isqrt(n-x*x) for x in E)
        A = Brick(E, F)
        base = tuple(map(sf, values(E, F)))
        assert square(prod(base))
        assert any(u % 2 == 0 for u in base)
        checks['bricks'] += 1
        checks['two independent classes' if 1 not in base else 'one independent class'] += 1
        for i, t in enumerate(A.T):
            e = [sign(i, j)*x for j, x in enumerate(E)]
            J = values(e, F)
            assert tuple(map(sf, J)) == base
            R = n*n+4*t*t
            for p in factorint(R*n):
                assert p % 4 == 1
                assert all(pow(j, (p-1)//2, p) == 1 for j in base)
                checks['prime incidences, including old body'] += 1
            D = move(A, i)
            Dsigned = tuple(sign(i, j)*x for j, x in enumerate(D.E))
            Jnew = values(Dsigned, D.F)
            d = Q(R, n*n)
            for j, x in enumerate(e):
                k, l = (j+1) % 3, (j+2) % 3
                C = F[k]*F[l]+e[k]*e[l]
                U = Q((t+C)**2, n*x*x)
                W = Q(t*t-C*C, n*x*x)
                V = Q((t-C)**2, n*x*x)
                assert U-1 == Q(t*J[j], n*x*x)
                assert U-d == (U-1)*V
                assert W**2*(U-1)**2 == U*(U-1)*(U-d)
                assert J[j]*Jnew[j]*A.B[i]**4 == (n*J[j]-4*t*x*x)**2
                checks['cubic points & transport equations'] += 1
            if all(D.E):
                assert tuple(map(sf, Jnew)) == base
                checks['nondegenerate rotations'] += 1
            else:
                checks['degenerate rotations'] += 1
    return checks


# Each base point has normalized body 1 modulo p. Negate one edge for
# the last three rows to assign the four different vanishing tests.
samples = (
    (5197, (423, 2558, 4727), (3615, 1957, 3127)),
    (6373, (423, 131, 2916), (3100, 1404, 70)),
    (6397, (1459, 4366, 2853), (6358, 828, 354)),
    (7237, (1984, 4674, 2564), (2184, 4328, 6388)),
)


def hensel(a, target, p):
    assert (target-a*a) % p == 0 and a % p
    return a + (((target-a*a)//p)*pow(2*a, -1, p) % p)*p


def local_checks():
    for i, (p, E, F) in enumerate(samples):
        assert isprime(p) and p % 4 == 1
        x = tuple(sign(i, j)*a for j, a in enumerate(E))
        n = sum(a*a for a in x)
        d = hensel(1, n, p)
        f = tuple(hensel(a, n-b*b, p) for a, b in zip(F, x))
        assert (d*d-n) % (p*p) == 0
        assert all((a*a+b*b-n) % (p*p) == 0 for a, b in zip(x, f))
        T = tuple(sum(sign(k,j)*a*b for j,(a,b) in enumerate(zip(x,f))) for k in I)
        J = values(x,f)
        R = tuple((n*n+4*t*t) % (p*p) for t in T)
        # The optional three face labels are included to expose the
        # separate global square-area obstruction described in the note.
        labels = (35,5,3,13,3,5,13,30,10,3,30,30,455,455)
        data = x+f+(d,)+J+T
        assert len(data) == len(labels)
        assert all(pow(a*b,(p-1)//2,p) == 1 for a,b in zip(data,labels))
        assert 0 < R[i] and R[i] % p == 0
        assert all(pow(R[k], (p-1)//2, p) == p-1 for k in I if k != i)
        print('p',p,'edges',x,'faces',f,'D',d,'R mod p^2',R,'marked quotient',R[i]//p)


def controls():
    # For the classes of the three edge pairs, the three opposite pairs
    # and the four prospective areas D² T. Repetitions omitted.
    triangles = {14:(63,16,65), 210:(21,20,29), 30:(5,12,13),
                 910:(1089,7280,7361), 455:(4095,128,4097)}
    expected = {sf(2*a*b) for a,b in
                [(35,5),(35,3),(5,3),(35,13),(5,3),(3,5)]} | {30,455}
    assert expected == set(triangles)
    for k,(a,b,c) in triangles.items():
        assert a*a+b*b == c*c and sf(a*b//2) == k
    print('individual area classes with explicit triangles', sorted(expected))
    # Nontrivial positive and negative controls for the cubic criterion.
    # Neither parameter is asserted to come from a perfect box.
    for t,u,h in [(Q(15,16),Q(4),Q(17,32)), (Q(12,25),Q(7,5),None)]:
        d = 1+4*t*t
        v2 = (u*u-d)/(u*u-1)
        assert square(v2.numerator) and square(v2.denominator)
        assert not square((u*u-1).numerator*(u*u-1).denominator)
        assert square(d.numerator*d.denominator) == (h is not None)
        if h is not None:
            assert h*h-2*d*h+d == 0
            assert not square(h.numerator*h.denominator)
            r = h*(h-1)*(h-d)
            assert r > 0 and square(r.numerator*r.denominator)
        print('control t',t,'d',d,'row X',u*u,'rational half abscissa',h)


if __name__ == '__main__':
    print(sorted(check_bricks(100000).items()))
    local_checks()
    controls()
