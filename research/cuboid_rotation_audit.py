"""Independent small-input audit of the rotation scan. No Gaussian factoring.

Python integers, direct circles and direct dot products, unscaled equations.
The command line optionally takes the path of the compiled C++ program.
"""
from functools import cache
from itertools import combinations
from math import gcd, isqrt
import subprocess
import sys

bricks = set()


@cache
def circle(n):
    pts = []
    for x in range(1, n+1, 2):
        y = isqrt(n*n-x*x)
        if x*x+y*y == n*n:
            pts.append((x, y))
            if y:
                pts.append((x, -y))
    return pts


def turn(t):
    x, y = t
    return -y, x


def mul(t, w):
    a, b = t
    x, y = w
    return a*x-b*y, a*y+b*x


def sq(t):
    return t >= 0 and isqrt(t)**2 == t


def rotate(edges, faces, j):
    # Index 3 means all signs positive. Keep signed coordinates to fix the
    # generator names after a rotation, without any relabelling.
    n = sum(x*x for x in edges)
    signs = [-1 if i == j else 1 for i in range(3)]
    t = sum(e*f*s for e, f, s in zip(edges, faces, signs))
    return ([n*e-2*t*s*f for e, f, s in zip(edges, faces, signs)],
            [n*f+2*t*s*e for e, f, s in zip(edges, faces, signs)])


def check_local_paths():
    p = 991
    E, F = [158, 330, 336], [163, 280, 216]
    assert sum(x*x for x in E) % p == 1
    assert all((x*x+y*y) % p == 1 for x, y in zip(E, F))
    for j in range(4):
        e, f = rotate(E, F, j)
        n = sum(x*x for x in e) % p
        assert pow(n, (p-1)//2, p) == p-1
        out = []
        for k in range(4):
            u, v = rotate(e, f, k)
            if j == k:
                assert u[0] % p
                assert all((u[i]*E[0]-E[i]*u[0]) % p == 0 and (v[i]*E[0]-F[i]*u[0]) % p == 0
                           for i in range(3))
                continue
            m = sum(x*x for x in u) % p
            assert pow(m, (p-1)//2, p) == p-1
            out.append(m)
        print("mod 991, first generator", j, "squared body", n, "second steps", out)


def reconstruct(rows, radius, stats):
    a = sum(y*y for x, y in rows)-radius**2
    b = sum(x*y for x, y in rows)
    d = sum(x*x for x, y in rows)-radius**2
    assert a+d == radius**2
    discr = b*b-a*d
    if not sq(discr):
        return
    stats["square discriminants"] += 1
    # Use a instead of d as the primary pivot, opposite to the C++ scan.
    for k in {isqrt(discr), -isqrt(discr)}:
        u, v = (k-b, a) if a else (d, k-b)
        g = gcd(u, v)
        u, v = u//g, v//g
        edges = [abs(u*y+v*x) for x, y in rows]
        faces = [abs(u*x-v*y) for x, y in rows]
        total = sum(t*t for t in edges)
        assert total == (u*u+v*v)*radius**2
        assert all(e*e+f*f == total for e, f in zip(edges, faces))
        if min(edges):
            stats["nonzero-edge roots"] += 1
            stats["perfect witnesses"] += int(sq(total))
            scale = gcd(*edges)
            bricks.add(tuple(sorted(e//scale for e in edges)))


def check_companions():
    """Test the content product on primitive Euler bricks, with any body sum."""
    degenerate = descending = 0
    for edges in bricks:
        n = sum(e*e for e in edges)
        faces = [isqrt(n-e*e) for e in edges]
        assert all(f*f+e*e == n for f, e in zip(faces, edges))
        product = 1
        small = 0
        for index in range(-1, 3):
            signed = [-e if j == index else e for j, e in enumerate(edges)]
            t = sum(e*f for e, f in zip(signed, faces))
            assert t
            other = [n*e-2*t*f for e, f in zip(signed, faces)]
            partners = [n*f+2*t*e for e, f in zip(signed, faces)]
            total = n*(n*n+4*t*t)
            assert sum(h*h for h in other) == total
            assert all(h*h+k*k == total for h, k in zip(other, partners))
            scale = gcd(*other, *partners)
            assert scale == gcd(*other) and sq(scale)
            product *= scale
            small += int(total <= n*scale*scale)
            degenerate += int(0 in other)
        assert product == n*n and small <= 1
        descending += small
    print("distinct primitive Euler bricks", len(bricks), "companion maps", len(bricks)*4,
          "degenerate images", degenerate, "nonincreasing images", descending)


@cache
def gaps(k, m):
    # q squared must divide the dot product. Check every possible q.
    return [q for q in range(5, isqrt(k)+1, 4)
            if k % (q*q) == 0 and gcd(q, m) == 1]


def run(N):
    stats = dict.fromkeys(("admissible cofactors", "label pairs", "zero-gap triples",
        "positive-gap pair rotations", "multisplit pair rotations", "largest gap tested",
        "positive-gap triples", "square discriminants", "nonzero-edge roots", "perfect witnesses"), 0)
    # Each number with a primitive sum-of-squares representation is admissible.
    good = {1}
    for i in range(1, isqrt(N)+1, 2):
        for j in range(2, isqrt(N-i*i)+1, 2):
            if gcd(i, j) == 1:
                good.add(i*i+j*j)
    for m in sorted(good):
        pts = circle(m)
        stats["admissible cofactors"] += 1
        for x, y in combinations(pts, 2):
            stats["label pairs"] += 1
            for z in pts:
                if z in (x, y):
                    continue
                stats["zero-gap triples"] += 1
                reconstruct([x, y, turn(z)], m, stats)
            for a, b, special in ((x, y, True), (turn(x), y, False), (x, turn(y), False)):
                k = abs(a[0]*b[0]+a[1]*b[1])
                assert k
                for q in gaps(k, m):
                    phases = [p for p in circle(q) if gcd(*p) == 1]
                    for w in phases:
                        stats["positive-gap pair rotations"] += 1
                        stats["multisplit pair rotations"] += int(len(phases) > 2)
                        stats["largest gap tested"] = max(stats["largest gap tested"], q)
                        for z in pts:
                            r, s = turn(z) if special else z
                            stats["positive-gap triples"] += 1
                            reconstruct([mul(w, a), mul(w, b), (q*r, q*s)], m*q, stats)
    return stats


if __name__ == "__main__":
    for N in (5, 1280, 10000):
        stats = run(N)
        print(N, stats, flush=True)
        if len(sys.argv) > 1:
            answer = subprocess.check_output([sys.argv[1], str(N)], text=True)
            for key, value in stats.items():
                if f"{key} {value}" not in answer.splitlines():
                    raise ValueError((key, value, answer))
            print("All counts agree with the C++ scan.", flush=True)
    check_companions()
    check_local_paths()
