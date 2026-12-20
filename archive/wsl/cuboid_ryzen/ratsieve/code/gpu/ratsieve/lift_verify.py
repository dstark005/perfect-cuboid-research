#!/usr/bin/env python3
"""lift_verify.py m n a b -- lift a Track B hit t=b/a on fiber (m,n) to exact cuboid edges via C1 and verify all four square conditions exactly.
exit 0 + prints PERFECT CUBOID only if X^2+Y^2, X^2+Z^2, Y^2+Z^2 and X^2+Y^2+Z^2 are all perfect squares (pure integer arithmetic)."""
import sys, math
m, n, a, b = map(int, sys.argv[1:5])
U1, V1, W1 = a*a-b*b, 2*a*b, a*a+b*b; U2, V2, W2 = m*m-n*n, 2*m*n, m*m+n*n
g = math.gcd(U1, U2); X, Y, Z = U1*U2//g, V1*U2//g, U1*V2//g
def sq(v): r = math.isqrt(v); return r*r == v
checks = {"X2+Y2": sq(X*X+Y*Y), "X2+Z2": sq(X*X+Z*Z), "Y2+Z2": sq(Y*Y+Z*Z), "X2+Y2+Z2": sq(X*X+Y*Y+Z*Z)}
NP = V2*V2*b**4 + (4*U2*U2-2*V2*V2)*a*a*b*b + V2*V2*a**4; NQ = W2*W2*b**4 + 2*(U2*U2-V2*V2)*a*a*b*b + W2*W2*a**4
print(f"fiber ({m},{n}) t={b}/{a}: N_P square {sq(NP)}, N_Q square {sq(NQ)}; edges X={X} Y={Y} Z={Z}; checks {checks}")
ok = all(checks.values()) and X*Y*Z != 0
print("PERFECT CUBOID (exact)" if ok else "NOT a perfect cuboid (degenerate or failed check)"); sys.exit(0 if ok else 1)
