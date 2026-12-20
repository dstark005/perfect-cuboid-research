"""fiber_exact_search.py — Track D: exact integer search for a perfect cuboid
on ONE fiber (m,n) via the master parametrization (claims C1/C2).

A perfect cuboid on fiber (m,n) has t = b/a (coprime opp-parity integers a,b)
such that BOTH
    P(t) = V2^2 t^4 + (4U2^2 - 2V2^2) t^2 + V2^2
    Q(t) = W2^2 t^4 + 2(U2^2 - V2^2) t^2 + W2^2
are rational squares, where U2=m^2-n^2, V2=2mn, W2=m^2+n^2.

For t=b/a (gcd(a,b)=1), P(t) = N_P / a^4 with
    N_P = V2^2 b^4 + (4U2^2-2V2^2) b^2 a^2 + V2^2 a^4
an integer; since a^4 is a square, P(t) is a rational square iff N_P is an
integer square. Same for N_Q. So the search is pure exact integer arithmetic:
    for coprime opp-parity (a,b), a,b in [1,B]:
        is N_P a perfect square AND is N_Q a perfect square?
No floating point (square test: r=isqrt(N), r*r==N). A hit gives explicit
(a,b) and hence an explicit perfect cuboid (X,Y,Z) via C1.

This is the honest brute-force boundary (OQ6) applied to a SPECIFIC hard fiber
(the named stress-test (5,2)), and it directly attacks it: a hit below B is a
perfect cuboid; no hit means no perfect cuboid on the fiber with parameters
< B (cuboid edges ~ O(a^4 m^2)).

Usage: python3 code/fiber_exact_search.py m n B
Safe (pure Python, tiny memory) — run alongside the 6GB worker.
"""
import sys, math

def is_square(N):
    r = math.isqrt(N)
    return r * r == N, r

def main():
    m, n, B = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    cP2 = 4*U2*U2 - 2*V2*V2      # coeff of b^2 a^2 in N_P
    cQ2 = 2*(U2*U2 - V2*V2)      # coeff of b^2 a^2 in N_Q
    hits = []
    checked = 0
    for a in range(1, B+1):
        a2 = a*a; a4 = a2*a2
        for b in range(1, B+1):
            if math.gcd(a, b) != 1:
                continue
            if (a & 1) == (b & 1):      # need opposite parity
                continue
            checked += 1
            b2 = b*b; b4 = b2*b2
            N_P = V2*V2*b4 + cP2*b2*a2 + V2*V2*a4
            sP, rP = is_square(N_P)
            if not sP:
                continue
            N_Q = W2*W2*b4 + cQ2*b2*a2 + W2*W2*a4
            sQ, rQ = is_square(N_Q)
            if sQ:
                hits.append((a, b, rP, rQ))
    print(f"fiber (m,n)=({m},{n})  U2={U2} V2={V2} W2={W2}  B={B}  "
          f"coprime-opp-parity pairs checked={checked}")
    if hits:
        print(f"*** PERFECT CUBOID FOUND: {len(hits)} hit(s) ***")
        for a, b, rP, rQ in hits:
            # reconstruct via C1
            a2=a*a; b2=b*b
            U1=a2-b2; V1=2*a*b; W1=a2+b2
            g=math.gcd(U1,U2)
            X=U1*U2//g; Y=V1*U2//g; Z=U1*V2//g
            print(f"  a={a} b={b}  -> X={X} Y={Y} Z={Z}")
            print(f"     check faces: {X*X+Y*Y}={int(math.isqrt(X*X+Y*Y))}^2? "
                  f"{is_square(X*X+Y*Y)[0]},  "
                  f"{X*X+Z*Z} {is_square(X*X+Z*Z)[0]},  "
                  f"{Y*Y+Z*Z} {is_square(Y*Y+Z*Z)[0]},  "
                  f"space {X*X+Y*Y+Z*Z} {is_square(X*X+Y*Y+Z*Z)[0]}")
    else:
        print("  no perfect cuboid on this fiber with parameters <= B "
              f"(=> no cuboid with edges <~ O(B^4 * m^2))")

if __name__ == "__main__":
    main()
