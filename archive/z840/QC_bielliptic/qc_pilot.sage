# QC pilot on the perfect-cuboid genus-2 bielliptic quotient D_ABC.
#   D_ABC : v^2 = (r^2+4)(V^2 r^2+4U^2)(W^2 r^2+4U^2)   [CLAIMS C42]
# = a6 r^6 + a4 r^4 + a2 r^2 + a0, exactly the form QC_bielliptic wants.
# If QC returns rational points ONLY at r=0 (and infinity), the fiber is
# ELIMINATED (CLAIMS C44): every C5(Q) point then has t = +-1 or t in {0,inf}.
import sys, json, time
load("/home/researcher/QC_bielliptic/qc_g2_bielliptic.sage")
R.<x> = PolynomialRing(Rationals())

def dabc(m, n):
    U = m*m - n*n; V = 2*m*n; W = m*m + n*n
    return (x^2 + 4) * (V^2*x^2 + 4*U^2) * (W^2*x^2 + 4*U^2)

def content_reduce(f):
    """QC wants integral coefficients; scale by squares to keep the curve
    isomorphic (y^2 = f  ->  (y/c)^2 = f/c^2 needs c^2 | f)."""
    cs = [c for c in f.coefficients(sparse=False)]
    from sage.arith.all import gcd
    g = gcd([ZZ(c) for c in cs])
    sq = 1
    for p, e in ZZ(g).factor():
        sq *= p^(2*(e//2))
    return f/sq if sq > 1 else f

m, n = int(sys.argv[1]), int(sys.argv[2])
p     = int(sys.argv[3]) if len(sys.argv) > 3 else 3
prec  = int(sys.argv[4]) if len(sys.argv) > 4 else 15
f = content_reduce(dabc(m, n))
print("fiber (%d,%d)" % (m, n))
print("f =", f)
a6, a4, a2, a0 = f[6], f[4], f[2], f[0]
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6^2])
E2 = EllipticCurve([0, a2, 0, a0*a4, a0^2*a6])
def prove_rank1(E):
    """Sage's .rank() can refuse ('rank not provably correct'). Fall back to
    rank_bounds() and to PARI's unconditional 2-descent (ellrank), which is what
    the project's own lanes use. Returns (rank_or_None, how)."""
    try:
        return int(E.rank()), "sage.rank"
    except Exception:
        pass
    try:
        lo, hi = E.rank_bounds()
        if lo == hi:
            return int(lo), "sage.rank_bounds"
    except Exception:
        pass
    try:
        r = pari(E).ellrank()
        lo, hi = int(r[0]), int(r[1])
        if lo == hi:
            return lo, "pari.ellrank"
    except Exception:
        pass
    return None, "unproven"

r1, how1 = prove_rank1(E1)
r2, how2 = prove_rank1(E2)
print("E1 rank:", r1, "(%s)" % how1, " E2 rank:", r2, "(%s)" % how2)
if r1 != 1 or r2 != 1:
    print("RESULT", json.dumps({"m":int(m),"n":int(n),"status":"rank_hypothesis_fails",
          "e1":(int(r1) if r1 is not None else None),"e2":(int(r2) if r2 is not None else None),"how1":how1,"how2":how2}))
    sys.exit(0)
# The prime must be one of good ORDINARY reduction for BOTH elliptic quotients
# AND for the genus-2 model itself (QC_bielliptic asserts the latter).
H = HyperellipticCurve(f)
disc = ZZ(f.discriminant())
good_p = None
for q in primes(3, 200):
    if disc % q == 0:
        continue
    try:
        if not (E1.has_good_reduction(q) and E2.has_good_reduction(q)):
            continue
        if not (E1.is_ordinary(q) and E2.is_ordinary(q)):
            continue
    except Exception:
        continue
    good_p = q
    break
if good_p is None:
    print("RESULT", json.dumps({"m":int(m),"n":int(n),"status":"no_good_ordinary_prime"}))
    sys.exit(0)
p = good_p
print("using p =", p, " prec =", prec)
t0 = time.time()
try:
    rat, other = quadratic_chabauty_bielliptic(f, p, prec)
    out = {"m":int(m),"n":int(n),"p":int(p),"prec":int(prec),
           "n_rational":int(len(rat)),"n_unresolved":int(len(other)),
           "rational":[str(P) for P in rat],
           "status":"QC_COMPLETE" if len(other)==0 else "QC_PARTIAL",
           "wall_s":float(round(time.time()-t0,1))}
except Exception as e:
    out = {"m":int(m),"n":int(n),"p":int(p),"status":"error",
           "note":"%s: %s" % (type(e).__name__, str(e)[:300]),
           "wall_s":float(round(time.time()-t0,1))}
print("RESULT", json.dumps(out, default=str))
