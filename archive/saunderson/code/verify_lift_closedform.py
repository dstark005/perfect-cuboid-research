"""INDEPENDENT closed-form verifier of the E_uV lift count (attempt 0008).

Re-derivation (independent of the reference implementation):
  Master tuple: X=U1U2/g, Y=V1U2/g, Z=U1V2/g, U1=a^2-b^2, V1=2ab, W1=a^2+b^2,
  U2=m^2-n^2, V2=2mn, W2=m^2+n^2.  With t=a/b:
    M=(Y^2+Z^2)g^2 = b^4 P(t),  P(t)=V2^2 (t^2-1)^2 + 4 U2^2 t^2
    F=D^2 g^2       = b^4 Q(t),  Q(t)=U2^2 (t^2+1)^2 + V2^2 (t^2-1)^2
  Perfect cuboid  <=>  M,F both squares  <=>  y^2 = P(t)Q(t)  (P,Q coprime up to
  a known factor)  =  genus-3 curve H.
  Involution alpha:(t,y)->(1/t, y/t^4);  u=t+1/t,  v=y/t^2  are alpha-invariant and
  v^2 = (P/t^2)(Q/t^2) = (V2^2 u^2+4(U2^2-V2^2))(W2^2 u^2-4V2^2)  [= E_uV quartic].
  (check: (t^2+1)^2/t^2=(t+1/t)^2=u^2 ; (t^2-1)^2/t^2=(t-1/t)^2=u^2-4 ;
   Q/t^2 = U2^2 u^2+V2^2(u^2-4) = W2^2 u^2-4V2^2, since W2^2=U2^2+V2^2.)

  Map phi:H->E_uV, (t,y)->(t+1/t, y/t^2), degree 2.  Fibers:
    u=+-2 (ramified, t=+-1)          -> exactly 1 preimage per (u,v)
    u not +-2: preimages (t,vt^2),(1/t,v), t=(u+/-sqrt(u^2-4))/2
               rational  <=>  u^2-4 is a square in Q  -> 2 preimages, else 0
    points at infinity: 2 of them on the quartic (leading coeff V2^2W2^2=(V2W2)^2
               is a square); each lifts to {t=0, t=inf} -> 2 preimages each.
  Affine rational points of the E_uV quartic (closed form, no point search):
    u=+-2            : f(+-2)=16 U2^4, V=+-4 U2^2           (always, 4 pts)
    u=+-2V2/W2       : roots of (W2^2u^2-4V2^2), V=0        (always, 2 pts)
    u=+-2 r/V2       : roots of (V2^2u^2+4(U2^2-V2^2)), V=0,
                       rational iff V2^2>U2^2 and r^2=V2^2-U2^2 square (else none)
  For the 328 attack fibers: rank 0 (worker's exact L-ratio + Kolyvagin) and
  |tors|=8 (my independent PARI elltors scan, 100% reference agreement).  Hence
  |E_uV(Q)|=8, so 6 affine + 2 at infinity = ALL rational points: the enumeration
  is complete BY COUNTING (no grid search needed for rigor).
  Preimage sum for such a fiber: 4*1 (u=+-2) + 2*[u^2-4 in Q^2 for the V=0 pts]
  (always 0: u^2-4 = -4U2^2/W2^2 < 0) + 4 (infinity) = 8 + 2k, k=#(u^2-4 square).
  Eliminated <=> k=0, i.e. |H(Q)|=8 = the 8 trivial points (t=0,+-1,inf).
"""
from math import isqrt, gcd
from fractions import Fraction

def sq(n):
    if n < 0: return None
    r = isqrt(n)
    return r if r*r == n else None

def affine_points(m, n):
    """Closed-form affine rational points of V^2=f(u). Returns (list, factor1_rational)."""
    U2 = m*m - n*n; V2 = 2*m*n; W2 = m*m + n*n
    pts = []
    for su in (1, -1):
        for sv in (1, -1):
            pts.append((Fraction(su*2), Fraction(sv*4*U2*U2)))
        g = gcd(2*V2, W2)
        pts.append((Fraction(su*2*V2//g, W2//g), Fraction(0)))
    f1rat = False
    if V2*V2 > U2*U2:
        r = sq(V2*V2 - U2*U2)
        if r is not None:
            f1rat = True
            for su in (1, -1):
                g = gcd(2*r, V2)
                pts.append((Fraction(su*2*r//g, V2//g), Fraction(0)))
    pts = list(set(pts))
    return pts, f1rat

def preimage_count(pts):
    h = 0
    extra = 0
    for (u, v) in pts:
        if u == 2 or u == -2:
            h += 1
        else:
            d = u*u - 4
            if d > 0 and sq(d.numerator) is not None and sq(d.denominator) is not None:
                h += 2; extra += 1
    return h + 4, extra   # +4 for the two rational points at infinity

def h_grid(m, n, B):
    """Naive direct enumeration of H: y^2=P(t)Q(t), t=p/q, |p|,|q|<=B, gcd=1.
    Returns list of (t, y) as Fractions. Sanity check only (no height bound proof)."""
    U2 = m*m - n*n; V2 = 2*m*n; W2 = m*m + n*n
    found = []
    for q in range(1, B+1):
        for p in range(-B, B+1):
            if gcd(p, q) != 1: continue
            P = V2*V2*(p*p - q*q)**2 + 4*U2*U2*p*p*q*q
            Q = U2*U2*(p*p + q*q)**2 + V2*V2*(p*p - q*q)**2
            N = P*Q
            r = sq(N)
            if r is not None:
                found.append((Fraction(p, q), Fraction(r, q**4)))
    return found

def verify(m, n, tors, Bgrid=1500):
    pts, f1rat = affine_points(m, n)
    h, extra = preimage_count(pts)
    complete = (len(pts) + 2) == tors   # affine + 2 at infinity == |E_uV(Q)|
    grid = h_grid(m, n, Bgrid)
    grid_ts = set(t for (t, y) in grid)
    cf_us = set(u for (u, v) in pts)
    # cf points that MUST lift to H(Q): u=+-2 (ramified) or u^2-4 a positive square
    cf_lifted = set()
    for (u, v) in pts:
        if u == 2 or u == -2:
            cf_lifted.add(u)
        else:
            d = u*u - 4
            if d > 0 and sq(d.numerator) is not None and sq(d.denominator) is not None:
                cf_lifted.add(u)
    # grid u-values (t=0 -> u=inf, skip; t=+-1 -> u=+-2)
    grid_us = set()
    for t in grid_ts:
        if t != 0:
            grid_us.add(t + 1/t)
    grid_covers = cf_lifted.issubset(grid_us)
    return dict(m=m, n=n, n_affine=len(pts), tors=tors, complete=complete,
                factor1_rational=f1rat, h_count=h, extra_u2minus4=extra,
                u_values=[str(u) for u in sorted(cf_us, key=lambda x: (x.numerator, x.denominator))],
                n_Hgrid=len(grid), grid_covers_cf=grid_covers,
                VERDICT=(h == 8 and complete and not f1rat))

if __name__ == "__main__":
    import sys, json
    for arg in sys.argv[1:]:
        parts = arg.split(",")
        m, n = int(parts[0]), int(parts[1])
        tors = int(parts[2]) if len(parts) > 2 else 8
        B = int(parts[3]) if len(parts) > 3 else 1500
        print(f"({m},{n}):", json.dumps(verify(m, n, tors, B)))
