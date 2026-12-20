#!/usr/bin/env python3
"""Attempt 0023 (preview): Mordell-Weil sieve on the (5,2) E_uV generator orbit.

Lift criterion (attempt 0022): P=(X,Y) in E_uV(Q) lifts to H(5,2)(Q)
  <==>  R(X) in Q^2,  R(X) = (X-d)(X-e)(X-ep)
d=502076, e=4737440, ep=644960.

E_uV(Q) = Z/8 (gen T8) + Z (gen G, rank 1).
H(5,2)(Q) = { tau + nG : tau in tors, n in Z, R(X(tau+nG)) in Q^2 }.
Eliminating (5,2) = showing no (tau, n!=0) lifts.

Preview: for each good prime p, the surviving residue classes of n (mod order of
G mod p) per torsion coset. If the running CRT intersection is empty, the sieve
closes. Pure Python, exact, light.
"""
import math
from fractions import Fraction as F

d, e, ep = 502076, 4737440, 644960
A2, A4, A6 = -502076, 353085440000, -177275725373440000   # E_uV: y^2 = x^3+A2x^2+A4x+A6
R1, R2, R3 = -(d+e+ep), (d*e + d*ep + e*ep), -d*e*ep      # R = x^3+R1x^2+R2x+R3
GX, GY = F(13452805, 9), F(43271170145, 27)
T8 = (F(644960), F(331490880))

def is_sq(v, p):
    v %= p
    return v == 0 or pow(v, (p-1)//2, p) == 1

def Rmod(x, p):
    return (((x + R1) * x + R2) * x + R3) % p

def isprime(q):
    if q < 2: return False
    if q % 2 == 0: return q == 2
    c = 3
    while c*c <= q:
        if q % c == 0: return False
        c += 2
    return True

def disc_mod(p):
    # disc of y^2 = x^3 + a2 x^2 + a4 x + a6  (b-invariant formula)
    a2, a4, a6 = A2 % p, A4 % p, A6 % p
    b2, b4, b6, b8 = a2, 2*a4, 4*a6, 4*a6 - a4*a4
    return (-b2*b2*b8 - 8*b4*b4*b4 - 27*b6*b6 + 9*b2*b4*b6) % p

# ---- mod-p group law on E_uV ----
def pt(x, y, O=False):
    return (x, y, O)

def padd(P, Q, p):
    x1, y1, O1 = P; x2, y2, O2 = Q
    if O1: return Q
    if O2: return P
    if x1 == x2:
        if (y1 + y2) % p == 0: return pt(0, 0, True)
        lam = (3*x1*x1 + 2*A2*x1 + A4) * pow(2*y1, p-2, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, p-2, p) % p
    x3 = (lam*lam - A2 - x1 - x2) % p
    y3 = (lam*(x1 - x3) - y1) % p
    return pt(x3, y3, False)

def pmul(n, P, p):
    R = pt(0, 0, True); A = P
    while n:
        if n & 1: R = padd(R, A, p)
        A = padd(A, A, p); n >>= 1
    return R

def ecount(p):
    # #E(F_p) = 1 + sum_x (1 + legendre(rhs_x))  ;  legendre via Euler (p-1)//2
    N = 1
    for x in range(p):
        rhs = (x*x*x + A2*x*x + A4*x + A6) % p
        if rhs == 0:
            N += 1
        elif pow(rhs, (p-1)//2, p) == 1:
            N += 2
    return N

def order_of(Gp, p):
    N = ecount(p)
    # factor N, test divisors
    def divs(n):
        out = set([1]); c = 2
        while c*c <= n:
            if n % c == 0:
                n //= c
                out |= {d*c for d in list(out)}
            c += 1
        if n > 1: out |= {d*n for d in list(out)}
        return sorted(out)
    for m in divs(N):
        if pmul(m, Gp, p)[2]:
            return m
    return N

def main():
    # torsion cosets T8..7T8 in Q (exact)
    def qadd(P, Q):
        if P is None: return Q
        if Q is None: return P
        x1, y1 = P; x2, y2 = Q
        if x1 == x2:
            if y1 + y2 == 0: return None
            lam = (3*x1*x1 + 2*A2*x1 + A4) / (2*y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = lam*lam - A2 - x1 - x2
        return (x3, lam*(x1 - x3) - y1)
    tors = [None]
    cur = T8
    for _ in range(7):
        tors.append(cur); cur = qadd(cur, T8)
    print("torsion cosets (O, T8, 2T8, ..., 7T8):")
    for i, P_ in enumerate(tors):
        print(f"  {i}: " + ("O" if P_ is None else f"x={P_[0]}"))
    assert tors[4][0] == d and tors[4][1] == 0, "4*T8 should be the 2-torsion (d,0)"

    # good primes: odd, not 5, 29, 41 (bad of E_uV); R may share roots mod p (fine, handled)
    skip = {2, 3, 5, 29, 41}
    primes = []
    p = 43
    while len(primes) < 12:
        if p not in skip and isprime(p) and disc_mod(p) != 0:
            primes.append(p)
        p += 1
    print("good primes:", primes)

    state = {i: (1, {0}) for i in range(8)}   # per coset: (M, surviving residues mod M)
    for p in primes:
        Gp = pt(GX.numerator * pow(GX.denominator, p-2, p) % p,
                GY.numerator * pow(GY.denominator, p-2, p) % p, False)
        mp = order_of(Gp, p)
        line = f"p={p:3d}  order(G)={mp:3d}"
        for i in range(8):
            t = tors[i]
            tauP = pt(0, 0, True) if t is None else pt(
                t[0].numerator * pow(t[0].denominator, p-2, p) % p,
                t[1].numerator * pow(t[1].denominator, p-2, p) % p, False)
            Sp = set()
            cur = tauP
            for n in range(mp):
                if cur[2]:
                    Sp.add(n)          # O (point at infinity, u=0 branch) always survives locally
                elif is_sq(Rmod(cur[0], p), p):
                    Sp.add(n)
                cur = padd(cur, Gp, p)
            M, S = state[i]
            M2 = M * mp // math.gcd(M, mp)
            S2 = set()
            for a in S:
                step = M // math.gcd(M, mp)     # n = a + k*M  (k = 0..M2/M - 1)
                for k in range(M2 // M):
                    n = a + k*M
                    if n % mp in Sp:
                        S2.add(n)
            state[i] = (M2, S2)
            line += f"  t{i}:{len(Sp):{len(str(mp))}d}/{mp}"
        print(line)

    print("\n=== final CRT state (per torsion coset) ===")
    for i in range(8):
        M, S = state[i]
        tag = "EMPTY -> coset eliminated" if not S else ""
        print(f"  t{i}: M={M}  |S|={len(S)}  {tag}")
        if S and len(S) <= 20:
            print(f"       survivors mod M: {sorted(S)}")
        elif S:
            print(f"       first survivors: {sorted(S)[:12]} ...")

if __name__ == "__main__":
    main()
