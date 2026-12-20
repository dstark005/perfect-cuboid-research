"""Exact audit of the four-coordinate rotation action. No factoring of N.
Run python cuboid_rotation_walk.py [longest-initial-edge [maximum-depth]].
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import gcd, isqrt, prod
from sys import argv

I = range(4)
counts = Counter()


def square(n):
    return isqrt(n)**2 == n


def seeds(bound):
    # Enumerate the primitive Euler bricks in the initial box, irrespective
    # of their bodies. A primitive triple with larger leg <= bound has
    # hypotenuse <= sqrt(2)*bound.
    graph = defaultdict(set)
    for m in range(2, isqrt(2*bound)+1):
        for n in range(1+(m % 2), m, 2):
            if gcd(m, n) != 1:
                continue
            a, b = sorted((m*m-n*n, 2*m*n))
            for j in range(1, bound//b+1):
                graph[a*j].add(b*j)
    for x in sorted(graph):
        for y in sorted(graph[x]):
            for z in sorted(graph[x].intersection(graph.get(y, set()))):
                if gcd(x,y,z) == 1:
                    yield (x,y,z)


def sign(i, j):
    # 0 means all positive. 1,2,3 flip x,y,z respectively.
    return -1 if i == j+1 else 1


class Brick:
    def __init__(self, E, F):
        self.E, self.F = E, F
        N = self.N = sum(x*x for x in E)
        assert N % 2 and gcd(*E) == 1
        assert all(x*x + f*f == N for x, f in zip(E,F))
        T = self.T = [sum(sign(i,j)*E[j]*F[j] for j in range(3)) for i in I]
        H = self.H = [gcd(N,t) for t in T]
        W = [prod(gcd(H[i],H[j]) for j in I if j!=i) for i in I]
        C = self.C = [isqrt(w) for w in W]
        assert all(C[i]**2 == W[i] and H[i] % W[i] == 0 for i in I)
        Q = self.Q = [H[i]//W[i] for i in I]
        B = self.B = [C[i]*Q[i] for i in I]
        self.rows = [gcd(x,f) for x,f in zip(E,F)]
        assert prod(B) == N == prod(self.rows)**2 * prod(Q)
        assert all(gcd(u,v) == 1 for u,v in combinations(Q,2))
        assert all(gcd(b,N//b)==c for b,c in zip(B,C))
        assert square(N) == all(map(square,Q))
        denominators = [square(N//h) for h in H]
        assert square(N) == (sum(denominators)>=2)
        assert all(denominators[i]==all(square(Q[j]) for j in I if i!=j) for i in I)
        if all(E):
            # Independent extraction from the four reciprocal semiperimeters.
            x,y,z = E
            k = 2*gcd(x*y, x*z, y*z)
            assert all(t and t%k == 0 for t in T)
            S = [abs(t)//k for t in T]
            for i in I:
                w = prod(gcd(S[i],S[j]) for j in I if j != i)
                assert S[i] == w*Q[i]
            counts['reciprocal agreement'] += 1


def move(A, i):
    E,F,n,t = A.E,A.F,A.N,A.T[i]
    r = n*n+4*t*t
    e = [n*x-2*sign(i,j)*t*f for j,(x,f) in enumerate(zip(E,F))]
    f = [n*f+2*sign(i,j)*t*x for j,(x,f) in enumerate(zip(E,F))]
    g = gcd(*e,*f)
    assert g == A.B[i]**2
    D = Brick(tuple(x//g for x in e), tuple(x//g for x in f))
    assert D.N*g*g == n*r and D.T[i]*g*g == -t*r
    assert A.rows == D.rows and A.C == D.C
    assert all(A.B[j]==D.B[j] and A.Q[j]==D.Q[j] and A.H[j]==D.H[j]
               for j in I if i != j)
    h = A.H[i]
    m,u = n//h,t//h
    assert gcd(m,u)==1 and m%2==1
    assert A.Q[i]*D.Q[i] == m*m+4*u*u
    assert r == h*h*A.Q[i]*D.Q[i]
    if not all(D.E):
        counts['degenerate endpoints'] += 1
    counts['steps'] += 1
    if square(r):
        counts['unchanged body square class'] += 1
    if D.N > n:
        counts['increasing steps'] += 1
    return D


def pair_check(A, D, i):
    # Orient i as +++. The second letter flips the singled-out row.
    # All quantities c, v, w, t below are numerators over N.
    n,t = A.N,A.T[i]
    e = [sign(i,j)*x for j,x in enumerate(A.E)]
    de = [sign(i,j)*x for j,x in enumerate(D.E)]
    for j in range(3):
        k,l = (j+1)%3,(j+2)%3
        y,z,g,h = e[k],e[l],A.F[k],A.F[l]
        c,v,w = g*h+y*z, g*h-y*z, y*h+z*g
        assert c*D.N == n*(D.F[k]*D.F[l]+de[k]*de[l])
        s = t-2*e[j]*A.F[j]
        next_s = D.T[i]-2*de[j]*D.F[j]
        assert t*s==c*c-n*e[j]**2
        assert (next_s*n-s*D.N)*(n*n+4*t*t)==2*t*(n*n-4*c*c)*D.N
        assert c*v == n*e[j]**2 and v*v+w*w == n*n
        assert c*c*(2*t*v-n*w)**2 == n*n*(c*c*n*n-(t*t-c*c)**2)
        assert 0 < abs(c) < n and 4*c*c != n*n
        # Reducing T/N strips C_i^2 Q_i. Its denominator differs
        # from the product of the other three coordinates by a square.
        other = prod(A.Q[k] for k in I if k!=i)
        assert n//A.H[i] == (prod(A.rows)//A.C[i])**2 * other
        counts['quartic checks'] += 1


def traverse(A, depth, prev=None, growing=True):
    if not depth:
        return
    bad = {i for i in I if not square(A.Q[i])}
    perfect = []
    for i in I:
        if i == prev:
            continue
        D = move(A,i)
        pair_check(A,D,i)
        if square(D.N):
            perfect.append(i)
            assert bad.issubset({i})
        if growing and prev is not None:
            assert D.N>A.N
        if all(D.E):
            traverse(D,depth-1,i,D.N>A.N)
    if bad:
        assert len(perfect) <= 1


def bound_check(A):
    # A lower bound for every increasing route to a perfect descendant.
    bad = {i for i in I if not square(A.Q[i])}
    def bound_for_order(order):
        value = A.N
        for i in order:
            value = max(value+1, value**3//A.B[i]**4+1)
        return value
    L = min(map(bound_for_order, permutations(bad)))
    if len(bad) == 4:
        assert L > A.N**9 * min(A.B)**8
    if len(bad) == 3:
        assert L > A.N**3 * prod(A.B[i]**4 for i in I if i not in bad)
    return isqrt(L-1)+1


def main(bound, depth):
    print("longest initial edge",bound,"reduced depth",depth)
    histogram = Counter()
    for E in seeds(bound):
        N = sum(x*x for x in E)
        A = Brick(E, tuple(isqrt(N-x*x) for x in E))
        histogram[sum(not square(t) for t in A.Q)] += 1
        lower = bound_check(A)
        if E in ((44,117,240),(1008,1100,1155),(140,480,693)):
            print("edges",E,"N",A.N,"B",A.B,"Q",A.Q,"D lower bound",lower)
        traverse(A,depth)
    print("initial primitive bricks",sum(histogram.values()),"number of nonsquare factors",sorted(histogram.items()))
    print(sorted(counts.items()),"unchanged class",counts["unchanged body square class"])
    if bound==100000:
        assert histogram == {1:7,2:5,3:39,4:14}


if __name__ == "__main__":
    main(int(argv[1]) if len(argv)>1 else 100000, int(argv[2]) if len(argv)>2 else 4)
