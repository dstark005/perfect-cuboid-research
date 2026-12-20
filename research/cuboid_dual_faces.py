"""Check the four signed direction factors on primitive Euler bricks.

No factorization of the body square is used. The input order is x < y < z.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import gcd, isqrt, prod
from fractions import Fraction

from cuboid_signed_face_descent import descent


def weight_obstructions(S):
    """The only inputs used for the tests are the six pairwise gcds."""
    g = {(i,j): gcd(S[i],S[j]) for i,j in combinations(range(4),2)}
    w = [prod(d for pair,d in g.items() if i in pair) for i in range(4)]
    K = {i: g[0,i]*g[tuple(j for j in (1,2,3) if j!=i)] for i in (1,2,3)}
    failed = set()
    for i in (1,2,3):
        j,k = [n for n in (1,2,3) if n!=i]
        for modulus,sign in [(g[0,i],-1),(g[j,k],1)]:
            # Test the full prime powers together by exact enumeration.
            # Only used in this small control sample.
            target = sign*K[j]*K[k] % modulus
            if not any(t*t % modulus == target for t in range(modulus)):
                failed.add(modulus)
    return sorted(failed), (w[0]-sum(w[1:]))%8 != 0


def unbounded_controls(t):
    """All four directions grow on the weighted equation without a brick."""
    assert t>=2 and t%11==2
    u,v = 4*t*t+1,16*t*t+1
    n = 2*u*v*(u*u+v*v)*(41**2-20**2)
    p,q = (41*n)**2+1,(20*n)**2+1
    g,rem = divmod(p*p-q*q,u*u+v*v)
    assert not rem and g%2==0
    assert all(gcd(a,b)==1 for a,b in combinations((p,q,u,v),2))
    s = [p*p,q*q,g*u*u,g*v*v]
    assert s[0] == sum(s[1:])
    assert [gcd(a,b) for a,b in combinations(s,2)] == [1,1,1,1,1,g]
    lengths = [s[0]*s[i]-prod(s[j] for j in (1,2,3) if j!=i) for i in (1,2,3)]
    assert min(lengths)>0 and [a%11 for a in lengths] == [6,6,9]
    assert all(a*a%11!=6 for a in range(11))
    return p,q,u,v


def bricks(limit):
    # All right triangles with both legs at most limit have primitive
    # hypotenuse m^2+n^2 at most sqrt(2)*limit.
    larger = defaultdict(set)
    for m in range(2,isqrt(2*limit)+1):
        for n in range(1,m):
            if (m+n)%2 == 0 or gcd(m,n)>1:
                continue
            a,b = sorted((m*m-n*n,2*m*n))
            for k in range(1,limit//b+1):
                larger[k*a].add(k*b)
    for x in sorted(larger):
        for y in sorted(larger[x]):
            for z in sorted(larger[x] & larger.get(y,set())):
                if gcd(x,y,z)==1:
                    yield x,y,z


def dual(x,y,z):
    a,b,c = faces = tuple(isqrt(i*i+j*j) for i,j in combinations((x,y,z),2))
    assert all(d*d==i*i+j*j for d,(i,j) in zip(faces,combinations((x,y,z),2)))
    H = gcd(x*y,x*z,y*z)
    assert H == gcd(x,y)*gcd(y,z)*gcd(x,z)
    assert z*a%H == y*b%H == x*c%H == 0
    A,B,C = z*a//H,y*b//H,x*c//H
    sums = A+B+C,A+B-C,A-B+C,-A+B+C
    assert all(s>0 and s%2==0 for s in sums)
    S = [s//2 for s in sums]
    g = {(i,j): gcd(S[i],S[j]) for i,j in combinations(range(4),2)}
    assert all(gcd(u,v)==1 for u,v in combinations(g.values(),2))
    weights = [prod(d for pair,d in g.items() if i in pair) for i in range(4)]
    assert all(t%d==0 for t,d in zip(S,weights))
    R = [t//d for t,d in zip(S,weights)]
    assert all(r%2 for r in R) and all(gcd(r,s)==1 for r,s in combinations(R,2))
    assert S[0] == sum(S[1:])
    for i,(u,v,w,f) in enumerate([(x,y,z,c),(y,x,z,b),(z,x,y,a)],1):
        t = u//(gcd(u,v)*gcd(u,w))
        pair = tuple(j for j in (1,2,3) if j!=i)
        assert g[0,i]*g[pair] == t*gcd(u,f)//gcd(t,2)
        assert S[0]*S[i]-prod(S[j] for j in pair) == (v*w//H)**2
    G = gcd(x,c)*gcd(y,b)*gcd(z,a)
    N = x*x+y*y+z*z
    assert G*G*prod(R)==N
    assert (isqrt(N)**2 == N) == all(isqrt(r)**2 == r for r in R)
    return faces,G,S,R


def check(limit=100000):
    hist, low, controls = Counter(), [], Counter()
    small = 0
    for edges in sorted(bricks(limit),key=lambda e:e[2]):
        faces,G,S,R = dual(*edges)
        failed, dyadic = weight_obstructions(S)
        controls[bool(failed),dyadic] += 1
        hist[sum(isqrt(r)**2!=r for r in R)] += 1
        if edges[-1]<=10000:
            small += 1
            for i,f in enumerate(faces):
                e,h = [v for j,v in enumerate(faces) if j!=i]
                for n in (e+h,abs(e-h)):
                    m = Fraction(n,f)
                    if descent(m.numerator,m.denominator)<2:
                        low.append((edges,str(m)))
        if edges in [(44,117,240),(1008,1100,1155),(140,480,693)]:
            print("edges",edges,"faces",faces,"G",G,"semiperimeters",S,"residuals",R)
    print("longest edge bound",limit,"primitive bricks",sum(hist.values()))
    print("number of nonsquare residuals and frequency",sorted(hist.items()))
    print("gcd-only failures (cross residue, modulo eight)",sorted(controls.items()))
    print("gcd-only exclusions",sum(hist.values())-controls[False,False])
    print("six signed descent tests through longest edge 10000, bricks",small)
    print("rank upper bounds below two",low)
    for j in range(100):
        unbounded_controls(2+11*j)
    print("100 weighted examples checked; reciprocal edge squares modulo 11 are 6,6,9")


if __name__ == "__main__":
    check()
