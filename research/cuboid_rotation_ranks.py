"""Exact tests for the linked twists and the inverse denominator formula.

Uses SymPy for the small squarefree labels of the initial control bricks.
All rational point certificates below are verified by exact arithmetic.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import gcd, isqrt, prod
from cuboid_rotation_walk import I, Brick, move, seeds, sign, square
from cuboid_rotation_forcing import sf, values


def check_square(q):
    return q >= 0 and square(q.numerator) and square(q.denominator)


def root(q):
    assert check_square(q)
    return F(isqrt(q.numerator), isqrt(q.denominator))


def centered(a, m):
    b = a % m
    return b if 2*b < m else b-m


def inverse(q, P, S):
    """Positive or negative sine gives the same reconstructed N.
    Only three denominators and the numerator pair of one point are used.
    """
    g = gcd(*q)
    K = prod(a//g for a in q)
    assert K >= 25 and K**5 < g**3 and g > 8*K
    assert gcd(P,g) == 1
    z = centered(-K*S*pow(P, -1, g), g)
    assert z % 2 == 0 and 0 < z*z <= 8*K*K
    B, rem = divmod(K*K+z*z, g)
    assert rem == 0 and B**3 <= K
    return B*K, B*z//2


def circle(E, F0, j, opposite):
    y,z = E[j-2],E[j-1]
    g,h = F0[j-2],F0[j-1]
    P,S = (g*h-y*z,y*h+z*g) if opposite else (g*h+y*z,y*h-z*g)
    d = gcd(P,S)
    assert P > 0 and S != 0
    return P//d,S//d,sum(x*x for x in E)//d


def test_step(A, i, counts):
    D = move(A, i)
    if not all(D.E):
        counts['degenerate targets skipped'] += 1
        return
    counts['nondegenerate steps'] += 1
    B, g = A.B[i], D.B[i]
    K, L = A.N//B, A.T[i]//B
    assert B*g == K*K+4*L*L and D.N == g*K
    assert K*B == A.N and B*L == A.T[i]
    E = [sign(i,j)*x for j,x in enumerate(A.E)]
    E1 = [sign(i,j)*x for j,x in enumerate(D.E)]
    old = [circle(E,A.F,j,True) for j in range(3)]
    new = [circle(E1,D.F,j,True) for j in range(3)]
    retained = [circle(E,A.F,j,False) for j in range(3)]
    J = values(E,A.F)
    m = [F(a,q) for a,s,q in retained]
    assert 2*prod(m) == F(A.T[i],A.N)**2
    q = [z[2] for z in new]
    assert gcd(*q) == g and prod(w//g for w in q) == K
    if B <= K:
        assert g>K and g*B <= 9*K*K
        counts['growing by content'] += 1
    for j,((P,S,q0),(U,V,q1)) in enumerate(zip(old,new)):
        other = i ^ (j+1)
        assert q0 == B*A.B[other] and q1 == g*A.B[other]
        assert retained[j][2]*q0 == A.N
        assert circle(E1,D.F,j,False) == retained[j]
        assert B*B*U == (K*K-4*L*L)*P+4*K*L*S
        assert B*B*V == (K*K-4*L*L)*S-4*K*L*P
        assert (K*V+2*L*U) % g == 0
        v,w = F(U,q1), F(V,q1)
        assert v*v+w*w == 1 and 0<v<1
        # For a general Euler source choose m as the retained coordinate
        # and twist by the target squared body. For a perfect source
        # this twist has the square class of the rotation radicand.
        twist = m[j]*D.N
        a = root(twist*v)
        X,Y = -twist*v, twist*a*w
        assert Y and Y*Y == X**3-twist**2*X
        assert check_square((twist+X)*J[j])
        assert check_square((twist-X)*J[j])
        counts['linked twist points'] += 1
        if B == min(A.B):
            assert inverse(q,U,V) == (A.N,A.T[i])
            assert inverse(q,U,-V) == (A.N,-A.T[i])
            counts['single-point inverse checks'] += 1
    for a,b in combinations(new,2):
        P,S,p = a
        U,V,u = b
        assert (P*U+S*V) % (g*g) == (P*V-S*U) % (g*g) == 0
        counts['squared common divisor checks'] += 1
    if B == min(A.B):
        counts['minimum directions'] += 1
        counts['perfect sources recovered'] += int(square(A.N))


# Each entry gives delta, t numerator, sqrt(reduced denominator), and
# the three positive numbers -X (PARI point search). No elliptic rank
# heuristic is needed to verify them.
controls = [
    (193,5418,97, ('72225290780597956/1418183485135729','73977201/29929','20736/25')),
    (265,264,29, ('1158313156/1413721','1625625/841','576')),
    (505,6,53, ('99382562500/442723681','39397883121/27133681','404496/15625')),
    (2929,24,5, ('484','13689','14400')),
]


def controls_test():
    # The base points on the three curves have the specified row classes.
    M = (5,15,6)
    J = (1,6,6)
    ds = [d for d,_,_,_ in controls]
    assert all(not square(prod(sub)) for k in range(1,5)
               for sub in combinations(ds,k))
    assert all(gcd(*sub)==1 for sub in combinations(ds,3))
    for d,a,b,Xabs in [(1,0,1,('4','9','144/25'))]+controls:
        assert sf(d) == d and sf(b**4+4*a*a) == d
        assert (not a or gcd(a,b) == 1) and a*a <= 2*b**4
        q,points = [],[]
        for m,j,u in zip(M,J,Xabs):
            x = -F(u)
            n = m*d
            c = -x/n
            y = root(x**3-n*n*x)
            assert y and 0<c<1 and check_square(-x)
            assert check_square(j*(n+x)) and check_square(j*(n-x))
            w = root(1-c*c)
            assert c.denominator % w.denominator == 0
            q.append(c.denominator)
            points.append((c.numerator, int(w*c.denominator)))
        g = gcd(*q)
        B = [z//g for z in q]
        K = prod(B)
        print('class',d,'denominators',q,'common',g,'remaining',B,'product',K)
        if d == 1:
            continue
        if g <= K:
            assert d in (193,265,505)
            print('  excluded at the growing-direction inequality')
        else:
            assert d == 2929 and B == [5,5,1] and g*gcd(g,K) <= 9*K*K
            assert 9*K*K//g == 1
            assert all(inverse(q,P,S)[0]==25 for P,S in points)
            print('  inverse squared body 25, B=1, two starting factors 1, degenerate')
    print('independent nonsquare classes',len(ds),'simultaneous twist points',3*len(ds))


def main():
    counts = Counter()
    for E in seeds(100000):
        N = sum(a*a for a in E)
        A = Brick(E,tuple(isqrt(N-a*a) for a in E))
        counts['sources'] += 1
        for i in I:
            test_step(A,i,counts)
    print(sorted(counts.items()))
    controls_test()


if __name__ == '__main__':
    main()
