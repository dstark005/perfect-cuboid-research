#!/usr/bin/env python
"""local_states.py -- the FIRST falsification test of the K-route (genus-5 quadratic Chabauty).

QUESTION. For a bad prime q, how many distinct "local states" does K(Q_q) actually occupy, where
the state of a point is the 5-tuple of NON-ARCHIMEDEAN LOCAL HEIGHTS (in units of log q) of its
images on the five elliptic factors J(C_P), J(C_Q), E_uV, E2, E_PQ?  Bianchi-style QC needs the
set of possible correction values at q; the naive bound is the product over the five curves of
the number of distinct local-height values (~ product of Tamagawa numbers: 524,288 at q=5 on
fiber (32,7)).  The true set S_q is the image of the 1-dimensional q-adic curve K(Q_q), which
should be far smaller because the five images come from the SAME t.  This script measures it
exactly to a given q-adic depth.

METHOD.  Enumerate t in Z_q mod q^k (and t = 1/s, s = 0 mod q); keep t with P(t), Q(t) both
squares in Q_q; take z_P, z_Q (a sign choice does not change local heights); map the K-point
to each quartic model, then through the explicit Sage morphism (Jacobian(..., morphism=True),
Sage 10.6) to the Weierstrass model and its minimal model; compute lambda_q(P)/log q by
Silverman's algorithm (1988) for the multiplicative case (all bad primes >= 3 of fiber (32,7)
are multiplicative; q = 2 has I_n* on two curves and is handled by the additive branch).
VALIDATION: the local-height routine is checked against Sage's E.local_height on Q-rational
points (torsion, generators, multiples) before any q-adic point is trusted.

Usage (Sage 10.6):  python local_states.py m n q k
"""
import sys
from sage.all import *

def quartics(m, n):
    m, n = Integer(m), Integer(n)
    U = m*m-n*n; V = Integer(2)*m*n; W = m*m+n*n; D = U*U-V*V
    R = PolynomialRing(QQ, 'x'); x = R.gen()
    Q = {}
    Q["cp"]  = V**2*x**4 + (4*U**2-2*V**2)*x**2 + V**2                      # in t
    Q["cq"]  = W**2*x**4 + 2*D*x**2 + W**2                                  # in t
    Q["euv"] = (V**2*x**2 + 4*U**2 - 4*V**2)*(W**2*x**2 - 4*V**2)           # in u = t + 1/t
    Q["e2"]  = (V**2*x**2 + 4*U**2)*(W**2*x**2 + 4*U**2)                    # in w = t - 1/t  (C56 w-quotient)
    Q["epq"] = (V**2*x**2 + (4*U**2-2*V**2)*x + V**2)*(W**2*x**2 + 2*D*x + W**2)  # in S = t^2
    return U, V, W, D, Q

def silverman_local_height(Emin, x, y, q):
    """lambda_q(P)/log q for P=(x,y) on the MINIMAL model Emin, q-adic coordinates.
    Silverman, 'Computing heights on elliptic curves', Math. Comp. 1988, Thm 5.2 (non-arch part),
    normalised so that lambda includes the +(1/12) v(Delta) log q term (Sage's convention)."""
    a1, a2, a3, a4, a6 = Emin.a_invariants()
    b2, b4, b6, b8 = Emin.b_invariants()
    Dl = Emin.discriminant(); N = Dl.valuation(q)
    def v(z): return z.valuation() if hasattr(z, 'valuation') and not hasattr(z, 'denominator') else QQ(z).valuation(q)
    vx = v(x)
    # x = 0 exactly is an integral point: fall through to the general branch (F29c: the old early return skipped the singular-reduction test)
    if vx < 0:                                   # reduces to O: lambda = (1/2) max(0,-v(x)) + N/12
        return QQ(-vx)/2 + QQ(N)/12
    A = 3*x**2 + 2*a2*x + a4 - a1*y             # partial derivatives at P
    B = 2*y + a1*x + a3
    if v(A) <= 0 or v(B) <= 0:                   # nonsingular reduction, integral point
        return QQ(N)/12
    typ = Emin.local_data(q).kodaira_symbol()
    if N > 0 and Emin.has_multiplicative_reduction(q):
        vb = v(B)
        alpha = QQ(1)/2 if (vb == Infinity or vb >= N/2) else QQ(vb)/N   # Silverman: alpha = min(v(2y+a1x+a3)/N, 1/2); B = 0 exactly (2-torsion on the node) -> 1/2
        return -alpha*(1-alpha)*N/2 + QQ(N)/12     # component i = alpha*N of I_N (i(N-i)/(2N))
    # additive reduction (only q = 2 here): Silverman's cases
    c4 = Emin.c4()
    if v(3*x**4 + b2*x**3 + 3*b4*x**2 + 3*b6*x + b8) >= 3*v(B):
        return -QQ(v(B))/3 + QQ(N)/12            # type IV / IV* branch
    return -QQ(v(3*x**4 + b2*x**3 + 3*b4*x**2 + 3*b6*x + b8))/8 + QQ(N)/12   # type III / III* / I_n* branch

def main():
    m, n, q, k = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3]), int(sys.argv[4])
    U, V, W, D, Q = quartics(m, n)
    K = Qp(q, k + 20)
    # ---- build the five (quartic -> minimal Weierstrass) maps ----
    maps = {}
    from quartic_iso import quartic_iso            # F28: explicit isomorphism, NOT Sage's degree-4 covering map
    for ax, f in Q.items():
        E, fwd, inv = quartic_iso(f)
        Emin = E.minimal_model(); iso = E.isomorphism_to(Emin)
        maps[ax] = (f, fwd, E, Emin, iso)
    # ---- validate the local-height routine on Q-points of each curve ----
    print(f"fiber ({m},{n}) q={q}: validating Silverman local heights vs Sage on rational points")
    for ax, (f, fwd, E, Emin, iso) in maps.items():
        pts = [P for P in Emin.torsion_points() if not P.is_zero()]
        try:
            g = Emin.gens(proof=False)
            pts += [g[0], 2*g[0], 3*g[0], g[0] + pts[0]] if g else []
        except Exception: pass
        # Sage's P.non_archimedean_local_height(q) and Silverman's formula may differ by a per-curve
        # additive constant (normalisation of the (1/12)v(Delta) term); for state COUNTING only the
        # differences between points matter, so validate "equal up to a constant".
        diffs = []
        for P in pts:
            try:
                lam_sage = RR(P.non_archimedean_local_height(q, prec=60)) / RR(log(RR(q)))
            except Exception as e:
                diffs.append(None); continue
            lam_here = RR(silverman_local_height(Emin, QQ(P[0]), QQ(P[1]), q))
            diffs.append(lam_sage - lam_here)
        good = [d for d in diffs if d is not None]
        spread = (max(good) - min(good)) if good else None
        print(f"  {ax:4s} Kodaira {Emin.local_data(q).kodaira_symbol()} c_q={Emin.tamagawa_number(q)}  {len(good)} rational points: Sage-minus-Silverman constant? spread={spread}  (offset {good[0] if good else None})")
    # ---- enumerate K(Q_q) to depth q^k and collect the 5-tuples ----
    P_t = Q["cp"]; Q_t = Q["cq"]
    states = set(); count = 0; per_curve = {ax: set() for ax in maps}
    def push(tval):
        nonlocal count
        Pv = P_t(tval); Qv = Q_t(tval)
        if Pv == 0 or Qv == 0: return
        if not Pv.is_square() or not Qv.is_square(): return
        zP = Pv.sqrt(); zQ = Qv.sqrt()
        count += 1
        tup = []
        for ax, (f, fwd, E, Emin, iso) in maps.items():
            if ax == "cp":  xq, yq = tval, zP
            elif ax == "cq": xq, yq = tval, zQ
            elif ax == "euv":
                if tval == 0: return
                xq, yq = tval + 1/tval, zP*zQ/tval**2
            elif ax == "e2":
                if tval == 0: return
                xq, yq = tval - 1/tval, zP*zQ/tval**2
            else:            xq, yq = tval**2, zP*zQ
            try:
                Xw, Yw = fwd(xq, yq)                             # isomorphism quartic -> Weierstrass (F28)
                u, r, s, tt = iso.tuple()
                xm = (Xw - r)/u**2; ym = (Yw - s*u**2*xm - tt)/u**3       # apply the Weierstrass isomorphism
                lam = silverman_local_height(Emin, xm, ym, q)
            except Exception as e:
                lam = "ERR:" + type(e).__name__
            tup.append(lam); per_curve[ax].add(lam)
        states.add(tuple(tup))
    # t in Z_q: residues mod q^k; t = 1/s with s = 0 mod q handled via the reciprocal chart on the same quartics (t -> 1/t symmetry of P, Q)
    for r in range(q**k):
        push(K(r))                                   # t in Z_q, residue classes mod q^k
    for r in range(q, q**k, q):                      # t = 1/s with s = 0 mod q, s != 0: the chart at infinity
        push(1/K(r))
    print(f"  admissible t classes mod {q}^{k}: {count}")
    print(f"  distinct per-curve local-height values: " + ", ".join(f"{ax}:{len(s)}" for ax, s in per_curve.items()))
    naive = 1
    for ax, (f, fwd, E, Emin, iso) in maps.items(): naive *= Emin.tamagawa_number(q)
    print(f"  |S_q| (distinct 5-tuples) = {len(states)}   vs naive product of Tamagawa numbers = {naive}")
    for s in sorted(states, key=str)[:12]: print("     ", s)

if __name__ == "__main__": main()
