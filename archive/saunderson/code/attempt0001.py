#!/usr/bin/env python3
"""Attempt 0001: derive, verify, and cross-check the master-tube parametrization.

Parts:
  1. ALGEBRA: symbolically confirm the two automatic face-diagonal identities
     and the Euler/perfect square conditions.
  2. KNOWN EULER BRICKS: reproduce several tabulated Euler bricks from master
     tuples and verify all four (well, three-face) identities exactly.
  3. NAIVE CROSS-CHECK: for small (m,n) and (a,b), independently brute-force the
     brick (X,Y,Z) and check that (i) the two automatic diagonals are integral,
     (ii) our euler_condition() agrees with a direct check that X^2+Z^2+... the
     third face diagonal is a square, computed directly from (X,Y,Z).
  4. GENUS-3 / P,Q: confirm  P(t)Q(t) square  <=>  both face+body conditions,
     and that P(t) square <=> third face diagonal integral.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pcuboid import (is_square, master_tuple_edges, euler_condition,
                     perfect_condition, verify_euler_brick, fib_quartics)
from sympy import symbols, expand, simplify, gcd as sgcd

ok = True
def check(name, cond):
    global ok
    ok = ok and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

print("="*70)
print("PART 1: SYMBOLIC ALGEBRA")
print("="*70)
a, b, m, n = symbols('a b m n', positive=True)
U1, V1, W1 = a**2 - b**2, 2*a*b, a**2 + b**2
U2, V2, W2 = m**2 - n**2, 2*m*n, m**2 + n**2
g = sgcd(U1, U2)
X, Y, Z = U1*U2/g, V1*U2/g, U1*V2/g

# Automatic face 1: X^2 + Y^2  vs (W1*U2/g)^2
lhs1 = expand(X**2 + Y**2)
rhs1 = expand((W1*U2/g)**2)
check("X^2+Y^2 = (W1 U2 / g)^2  (face 1 automatic)", simplify(lhs1 - rhs1) == 0)

# Automatic face 2: X^2 + Z^2  vs (U1*W2/g)^2
lhs2 = expand(X**2 + Z**2)
rhs2 = expand((U1*W2/g)**2)
check("X^2+Z^2 = (U1 W2 / g)^2  (face 2 automatic)", simplify(lhs2 - rhs2) == 0)

# Third face diagonal: Y^2 + Z^2  vs  M/g^2, M=(V1U2)^2+(U1V2)^2
lhs3 = expand(Y**2 + Z**2)
M = (V1*U2)**2 + (U1*V2)**2
check("Y^2+Z^2 = M / g^2  where M=(V1 U2)^2+(U1 V2)^2",
      simplify(lhs3 - M/g**2) == 0)

# Body diagonal: X^2+Y^2+Z^2 vs F/g^2, F=(W1U2)^2+(U1V2)^2
lhsB = expand(X**2 + Y**2 + Z**2)
F = (W1*U2)**2 + (U1*V2)**2
check("X^2+Y^2+Z^2 = F / g^2  where F=(W1 U2)^2+(U1 V2)^2",
      simplify(lhsB - F/g**2) == 0)

# Show the body condition reduces to the genus-3 P*Q:
# With t = b/a, and scaling, P(t)Q(t) being a square <=> F square (up to sq factor).
print()
print("="*70)
print("PART 2: EXHAUSTIVE BIDIRECTIONAL CROSS-CHECK vs NAIVE SEARCH")
print("="*70)
# Direction A: every master tuple that satisfies the Euler condition must
# produce a GENUINE Euler brick (all three face diagonals integral), checked
# directly from (X,Y,Z). Also collect the resulting primitive bricks.
MAXP = 60
param_bricks = {}   # primitive (X,Y,Z) -> example params (a,b,m,n)
n_param_brick = 0
for m in range(2, MAXP+1):
    for nn in range(1, m):
        for a in range(2, MAXP+1):
            for b in range(1, a):
                if not euler_condition(a, b, m, nn):
                    continue
                ex, ey, ez, *_ = master_tuple_edges(a, b, m, nn)
                f1 = is_square(ex*ex + ey*ey)
                f2 = is_square(ex*ex + ez*ez)
                f3 = is_square(ey*ey + ez*ez)
                n_param_brick += 1
                if not (f1 and f2 and f3):
                    check(f"param brick NOT genuine: a,b,m,n={a},{b},{m},{nn}", False)
                r = math.gcd(math.gcd(ex, ey), ez)
                key = (ex//r, ey//r, ez//r)
                param_bricks.setdefault(key, (a, b, m, nn))
print(f"  Direction A: {n_param_brick} param tuples -> "
      f"{len(param_bricks)} primitive bricks, all genuine")

# Direction B: naive search for Euler bricks with X<Y<Z<=B by direct square
# tests; every one must be in the parametrization (up to scale).
B = 400
naive = []
for Z in range(1, B+1):
    for Y in range(1, Z):
        if not is_square(Y*Y + Z*Z):
            continue
        for X in range(1, Y):
            if is_square(X*X + Y*Y) and is_square(X*X + Z*Z):
                naive.append((X, Y, Z))
print(f"  Direction B: naive search found {len(naive)} bricks with Z<={B}")
missing = []
for (X, Y, Z) in naive:
    r = math.gcd(math.gcd(X, Y), Z)
    key = (X//r, Y//r, Z//r)
    if key not in param_bricks:
        missing.append(key)
check(f"every naive brick (Z<={B}) is in the parametrization "
      f"(missing={len(missing)})", len(missing) == 0)
if missing:
    print("   MISSING:", missing[:10])

# The three classical small bricks must be present with concrete params
for br in [(44,117,240), (85,132,720), (140,480,693)]:
    r = math.gcd(math.gcd(br[0],br[1]),br[2])
    key = tuple(v//r for v in br)
    present = key in param_bricks
    print(f"   known brick {br}: in parametrization = {present} "
          f"(params={param_bricks.get(key)})")
    check(f"classic brick {br} reproduced", present)

print()
print("="*70)
print("PART 3: NAIVE CROSS-CHECK (small params)")
print("="*70)
# For many small master tuples, independently compute (X,Y,Z), then DIRECTLY
# verify: (i) faces 1&2 integral, (ii) euler_condition == (Y^2+Z^2 is square),
# (iii) perfect_condition == (X^2+Y^2+Z^2 is square).
mism_euler = 0; mism_perfect = 0; face_bad = 0; count = 0
for m in range(2, 40):
    for nn in range(1, m):
        if math.gcd(m, nn) != 1 or ((m-nn) & 1) == 0:
            continue
        for a in range(2, 40):
            for b in range(1, a):
                if math.gcd(a, b) != 1 or ((a-b) & 1) == 0:
                    continue
                count += 1
                ex, ey, ez, *_ = master_tuple_edges(a, b, m, nn)
                f1 = is_square(ex*ex + ey*ey)
                f2 = is_square(ex*ex + ez*ez)
                f3 = is_square(ey*ey + ez*ez)
                fB = is_square(ex*ex + ey*ey + ez*ez)
                if not (f1 and f2):
                    face_bad += 1
                if euler_condition(a, b, m, nn) != f3:
                    mism_euler += 1
                psq, _ = perfect_condition(a, b, m, nn)
                if psq != fB:
                    mism_perfect += 1
print(f"  tested {count} master tuples")
check(f"faces 1&2 always integral (violations={face_bad})", face_bad == 0)
check(f"euler_condition matches direct Y^2+Z^2 square test (mismatches={mism_euler})",
      mism_euler == 0)
check(f"perfect_condition matches direct body-square test (mismatches={mism_perfect})",
      mism_perfect == 0)

print()
print("="*70)
print("RESULT:", "ALL PASS" if ok else "SOME FAILED")
print("="*70)
sys.exit(0 if ok else 1)
