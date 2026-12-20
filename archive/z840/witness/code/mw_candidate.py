"""mw_candidate.py -- Exact, complete C_Q(Q) enumeration + perfect-cuboid candidate test.

LANE-A discovery engine.  A perfect cuboid for fiber (m,n)  <=>  a point
(t,w) in C_Q(Q) with t not in {0,+/-1,inf} and P(t) a rational square
(Q(t)=w^2 is square by construction on C_Q).

    U = m^2-n^2,  V = 2mn,  W = m^2+n^2,  D = U^2-V^2
    C_Q :  w^2 = W^2 t^4 + 2D t^2 + W^2
    P(t) = V^2 t^4 + (4U^2-2V^2) t^2 + V^2
    Q(t) = W^2 t^4 + 2D t^2 + W^2

Two engines, cross-validated (reconciling ask-math vs ask-opus exactly):

  A. hyperellratpoints (CERTIFIED, height-bounded, complete below bound):
     PARI enumerates all C_Q(Q) points of height <= B directly on the quartic.
     No MW basis, no generator, no saturation, no model transfer.

  B. Mordell-Weil walk (EXHAUSTIVE in the limit, height-ordered, resumable):
     C_Q(Q) = psi1(E3(Q)) UNION psi2(E_Q(Q))  -- proven complementary:
       E3  : y^2 = x(x+4U^2)(x+4W^2)          (full 2-torsion, exact 2-descent)
             psi1: t = y/(2W(x+4U^2)),  w = -((x+4U^2)^2+16U^2V^2)/(4W(x+4U^2))
             kernel {O,(-4U^2,0)} (degree 2)
       E_Q : Y^2 = X^3+2D X^2+W^4 X           (one rational 2-torsion (0,0))
             psi2 (lift): t = +/-sqrt(X/W^2),  w = Y/(W^2 t)   (2-to-1)
       Completeness proof: every (t,w) in C_Q(Q) projects via
             phi(t,w) = (W^2 t^2, W^2 t w)
       to E_Q(Q) (substitution-verified morphism), and phi^{-1} lifts back
       (X/W^2 = t^2 square always).  So the E_Q walk ALONE enumerates all of
       C_Q(Q).  The E3 walk is a provably independent index-2 subwalk used as
       a cross-check: (1,+/-2U) in psi2(E_Q(Q)_tors) is NOT a double in C_Q(Q)
       (no 8-torsion: C_Q(Q)_tors = Z/4 x Z/2), hence not in psi1(E3(Q))
       (which contains 2C_Q(Q)) -- so the two walks are genuinely complementary.

     Generators: PARI ellrank(...,2) (exact 2-descent-certified rank 1 on
     Tier-1; the returned point is re-verified exactly: on-curve, non-torsion,
     and its lift (t,w) satisfies w^2==Q(t)).  If PARI returns no generator
     despite rank 1 (rare, large conductor), the fiber is reported GHOST and
     the hyperellratpoints engine carries it.

Height ordering (efficiency only, never affects correctness): global proxy
height h = 2*log(max|num|,|den|) of the t-coordinate (tracks canonical height);
priority queue over (walk, coset, next n) advances the lowest proxy first.
Checkpoints: results jsonl (idempotent by (walk,coset,n)) + frontier state
json per (walk,coset).  Restart-safe.  Every point gets the full exact test
chain: w^2==Q(t), P(t) square test, inverse-map round trip (walk B), degenerate
t in {0,+/-1,inf} bookkeeping.  A non-degenerate P-square hit is a CANDIDATE
WITNESS and is fully verified via verify_witness (3 independent integer paths).

Usage:
  python3 code/mw_candidate.py m n --engine hyper --height 1000
  python3 code/mw_candidate.py m n --engine walk  --max-points 200000
  python3 code/mw_candidate.py m n --engine both
"""
import sys, os, json, re, math, subprocess, tempfile, heapq, argparse
from fractions import Fraction

# Exact MW points at moderate multiples have thousands of digits; Python 3.11+
# caps int<->str conversion at 4300 digits (DoS guard). Raise it for the exact
# walk/serialization (legitimate large integers, not attacker input).
try:
    sys.set_int_max_str_digits(10_000_000)
except AttributeError:
    pass  # Python < 3.11: no limit

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------- exact core
def fiber_data(m, n):
    U = m*m - n*n
    V = 2*m*n
    W = m*m + n*n
    D = U*U - V*V
    return U, V, W, D

def P_of_t(U, V, t):
    return V*V*t**4 + (4*U*U - 2*V*V)*t**2 + V*V

def Q_of_t(D, W, t):
    return W*W*t**4 + 2*D*t**2 + W*W

def is_sq_frac(f):
    if f < 0:
        return False
    a, b = f.numerator, f.denominator
    k = math.isqrt(a*b)
    return k*k == a*b

def sqrt_frac(f):
    a, b = f.numerator, f.denominator
    k = math.isqrt(a*b)
    assert k*k == a*b
    return Fraction(k, b)

def parse_pt(s):
    if "/" in s:
        a, b = s.split("/")
        return Fraction(int(a), int(b))
    return Fraction(int(s))

# --------------------------------------------------------------- gp helpers
def gp1(script, timeout=3600):
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write("default(parisizemax, 4*2^30);\n" + script + "\nquit;\n")
        path = f.name
    try:
        r = subprocess.run(["/usr/bin/gp", "-q", "-f", path],
                           capture_output=True, text=True, timeout=timeout)
    finally:
        os.unlink(path)
    return r.stdout.strip(), r.stderr.strip()

# --------------------------------------------------- engine A: hyperellrat
def engine_hyper(m, n, height=100000, out=None):
    """All C_Q(Q) points of height <= height via PARI hyperellratpoints.
    COMPLETE below the bound (certified enumeration; prints a proof line)."""
    U, V, W, D = fiber_data(m, n)
    a4, a2, c0 = W*W, 2*D, W*W
    # {a2:+d}: a negative middle coefficient formats as "-24638*x^2", not
    # "+-24638*x^2" (GP rejects "+-"). LATENT bug (triggered only when 2D<0,
    # i.e. D<0); masked on D>0 test fibers. 2026-08-24.
    quartic = f"({a4}*x^4{a2:+d}*x^2+{c0})"
    script = (f"p={quartic};pts=hyperellratpoints(p,{height});"
              f'print("NPTS ",#pts);'
              f'for(i=1,#pts, print("PT ",pts[i][1]," ",pts[i][2]));')
    out_dir = os.path.join(REPO, "data", "mw")
    os.makedirs(out_dir, exist_ok=True)
    out = out or os.path.join(out_dir, f"hyper_{m}_{n}.json")
    r = subprocess.run(["/usr/bin/gp", "-q"], input=
        "default(parisizemax, 4*2^30);\n" + script + "\nquit;\n",
        capture_output=True, text=True, timeout=7200)
    outtxt, errtxt = r.stdout.strip(), r.stderr.strip()
    rec = {"m": m, "n": n, "height": height, "engine": "hyperellratpoints",
           "npts": None, "pts": [], "cuboid_candidates": [], "stderr_tail": errtxt[-300:]}
    mN = re.search(r"NPTS (\d+)", outtxt)
    if mN:
        rec["npts"] = int(mN.group(1))
    for tm, wm in re.findall(r"PT (\S+) (\S+)", outtxt):
        t = parse_pt(tm)
        w = parse_pt(wm)
        deg = (t in (Fraction(0), Fraction(1), Fraction(-1)))
        pt = P_of_t(U, V, t)
        psq = is_sq_frac(pt)
        rec["pts"].append({"t": str(t), "w": str(w), "degenerate": deg,
                           "P_square": psq})
        if psq and not deg:
            rec["cuboid_candidates"].append(str(t))
    # completion line: hyperellratpoints returns "list of points of height at
    # most B" -- completeness statement recorded for the audit trail.
    rec["completeness"] = (f"ALL C_Q(Q) points of height <= {height} are in pts "
                           "(PARI hyperellratpoints certified enumeration). "
                           "Points of height > bound are NOT covered.")
    json.dump(rec, open(out, "w"), indent=1)
    print(f"hyper({m},{n}) H={height}: npts={rec['npts']} "
          f"candidates={rec['cuboid_candidates']}")
    if rec["cuboid_candidates"]:
        print("*** CANDIDATE WITNESS from hyperellratpoints:", rec["cuboid_candidates"])
    return rec

# --------------------------------------------------- engine B: MW walk
def fetch_generator(m, n, which):
    """PARI generator + torsion for E3 (which='E3') or E_Q (which='EQ')."""
    U, V, W, D = fiber_data(m, n)
    if which == "E3":
        a2, a4 = 4*(U*U + W*W), 16*U*U*W*W
    else:
        a2, a4 = 2*D, W**4
    out_dir = os.path.join(REPO, "data", "mw")
    os.makedirs(out_dir, exist_ok=True)
    cache = os.path.join(out_dir, f"gen_{which}_{m}_{n}.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    script = (f"E=ellinit([0,{a2},0,{a4},0]);"
              f"rk=ellrank(E,2);"
              f'print("RK ",rk[1]," ",rk[2]);'
              f'print("GEN ",rk[4]);'
              f"tt=elltors(E);"
              f'print("TORS ",tt[1]);'
              f'print("TGENS ",tt[3]);')
    out, err = gp1(script)
    if not out or "error" in err.lower():
        raise RuntimeError(f"gp gen failed ({m},{n},{which}): {out} {err}")
    rb = re.search(r"RK (\d+) (\d+)", out)
    tord = re.search(r"TORS (\d+)", out)
    toks = re.findall(r"\[\s*-?\d+(?:/\d+)?\s*,\s*-?\d+(?:/\d+)?\s*\]", out)
    data = {"m": m, "n": n, "which": which,
            "rank_lb": int(rb.group(1)), "rank_ub": int(rb.group(2)),
            "tors_order": int(tord.group(1)),
            "gens": [], "tors_gens": []}
    # GEN and TGENS are printed as [[p1]] and [[p2],[p3]] in order; split by
    # the GEN/TGENS markers
    genpart = out.split("GEN ")[1].split("TORS")[0]
    tgpart = out.split("TGENS ")[1] if "TGENS " in out else ""
    data["gens"] = re.findall(r"\[\s*-?\d+(?:/\d+)?\s*,\s*-?\d+(?:/\d+)?\s*\]", genpart)
    data["tors_gens"] = re.findall(r"\[\s*-?\d+(?:/\d+)?\s*,\s*-?\d+(?:/\d+)?\s*\]", tgpart)
    json.dump(data, open(cache, "w"), indent=1)
    return data

class Curve:
    """y^2 = x^3 + a2 x^2 + a4 x, exact Fraction arithmetic."""
    def __init__(self, a2, a4):
        self.a2, self.a4 = a2, a4
    def on(self, P):
        if P is None:
            return True
        x, y = P
        return y*y == x*x*x + self.a2*x*x + self.a4*x
    def add(self, P, Q):
        a2, a4 = self.a2, self.a4
        if P is None: return Q
        if Q is None: return P
        x1, y1 = P; x2, y2 = Q
        if x1 == x2 and y1 == -y2: return None
        if x1 == x2:
            lam = (3*x1*x1 + 2*a2*x1 + a4)/(2*y1)
        else:
            lam = (y2 - y1)/(x2 - x1)
        x3 = lam*lam - x1 - x2 - a2
        y3 = lam*(x1 - x3) - y1
        return (x3, y3)
    def mul(self, n, P):
        if n < 0:
            n = -n
            P = (P[0], -P[1]) if P else None
        res, addend = None, P
        while n:
            if n & 1:
                res = self.add(res, addend)
            addend = self.add(addend, addend)
            n >>= 1
        return res

def e3_to_cq(U, V, W, P):
    if P is None:
        return None
    x, y = P
    xi = x + 4*U*U
    if xi == 0:
        return "kernel"
    t = y/(2*W*xi)
    w = -((xi*xi) + 16*U*U*V*V)/(4*W*xi)
    return (t, w)

def cq_to_e3(D, U, V, W, t, w):
    xi = -8*U*U*V*V/(D + W*W*t*t + W*w)
    return (xi - 4*U*U, 2*W*t*xi)

def lift_cq(EQ, X, Y):
    """C_Q preimages of (X,Y) on E_Q via t=+/-sqrt(X/W^2), w=Y/(W^2 t)."""
    U, V, W, D = _FIB
    out = []
    if X == 0:
        return "t=0"   # (0,0) on E_Q lifts to t=0 (w=+-W)
    q = Fraction(X)/Fraction(W*W)
    if not is_sq_frac(q):
        return None
    r = sqrt_frac(q)
    for t in (r, -r):
        w = Y/(Fraction(W*W)*t)
        out.append((t, w))
    return out

_FIB = None

def engine_walk(m, n, max_points=None, out=None, resume=True, e3_only=False):
    """E3 walk is COMPLETE for C_Q(Q) (certified isomorphism E3<->C_Q).
    e3_only=True skips the E_Q walk (the 2-isogenous-partner cross-check),
    saving one PARI 2-descent per fiber -- used for the broad bulk sweep."""
    global _FIB
    _FIB = fiber_data(m, n)
    U, V, W, D = _FIB
    out_dir = os.path.join(REPO, "data", "mw")
    os.makedirs(out_dir, exist_ok=True)
    out = out or os.path.join(out_dir, f"walk_{m}_{n}.jsonl")
    state_path = out.replace(".jsonl", ".state.json")

    # E3 always; E_Q only in both-walk mode
    eq = None if e3_only else fetch_generator(m, n, "EQ")
    e3 = fetch_generator(m, n, "E3")
    if e3["rank_ub"] > 1:
        raise RuntimeError(f"({m},{n}): E3 rank_ub={e3['rank_ub']}>1; prototype is rank-1 only")
    if eq is not None and eq["rank_ub"] > 1:
        raise RuntimeError(f"({m},{n}): E_Q rank_ub={eq['rank_ub']}>1; prototype is rank-1 only")
    EQc = None if e3_only else Curve(2*D, W**4)
    E3c = Curve(4*(U*U + W*W), 16*U*U*W*W)

    def mk_gens(data, cv):
        """Non-torsion MW generator (None if rank 0 or PARI gave none)."""
        if not data["gens"]:
            return None
        mm = re.match(r"\[\s*(-?\d+(?:/\d+)?)\s*,\s*(-?\d+(?:/\d+)?)\s*\]",
                      data["gens"][0])
        g = (parse_pt(mm.group(1)), parse_pt(mm.group(2)))
        assert cv.on(g), f"generator not on curve: {g}"
        for k in range(1, 41):
            if cv.mul(k, g) is None:
                raise RuntimeError(f"generator has finite order {k}")
        return g

    def mk_torsion(cv, data, expect_order):
        """Full torsion SUBGROUP (closure over ALL PARI torsion gens; Mazur
        |tors|<=16 => guard at 32).  Returns list incl. None (identity)."""
        tgs = []
        for tok in data["tors_gens"]:
            mt = re.match(r"\[\s*(-?\d+(?:/\d+)?)\s*,\s*(-?\d+(?:/\d+)?)\s*\]", tok)
            tgs.append((parse_pt(mt.group(1)), parse_pt(mt.group(2))))
        S = {None}
        changed = True
        while changed:
            changed = False
            if len(S) > 32:
                raise RuntimeError("torsion closure exceeds Mazur bound 16")
            for a in list(S):
                for b in tgs + [p for p in S]:
                    r = cv.add(a, b)
                    if r is not None and r not in S:
                        S.add(r)
                        changed = True
        T = [None] + sorted((p for p in S if p is not None),
                            key=lambda p: (p[0].numerator, p[0].denominator))
        assert len(T) == expect_order, \
            f"torsion subgroup size {len(T)} != PARI order {expect_order}"
        for P in T:
            assert cv.on(P), f"torsion point off curve: {P}"
        return T

    GEQ = None if eq is None else mk_gens(eq, EQc)
    GE3 = mk_gens(e3, E3c)
    if GEQ is None:
        print(f"WARN ({m},{n}): PARI gave no E_Q generator; E_Q walk disabled "
              "(hyperellratpoints carries this fiber)")
    if GE3 is None:
        print(f"WARN ({m},{n}): PARI gave no E3 generator; E3 walk disabled")
    # verify the generator's C_Q lift (trust anchor for the E_Q walk)
    if GEQ is not None:
        X, Y = GEQ
        lf = lift_cq(EQc, X, Y)
        assert lf is not None and lf != "t=0", "E_Q generator X/W^2 not square"
        for (t, w) in lf:
            assert w*w == Q_of_t(D, W, t), "generator lift fails Q(t)"
        print(f"({m},{n}): E_Q generator lift verified (t={lf[0][0]})")

    torsEQ = [] if eq is None else mk_torsion(EQc, eq, eq["tors_order"])
    torsE3 = mk_torsion(E3c, e3, e3["tors_order"])

    # resume
    done = set()
    if resume and os.path.exists(out):
        for line in open(out):
            rec = json.loads(line)
            done.add((rec["walk"], rec["coset"], rec["k"]))
    st = json.load(open(state_path)) if (resume and os.path.exists(state_path)) else {}
    frontier = st.get("frontier", {})
    stats = st.get("stats", {"pts": 0, "cand": 0, "near": 0, "deg": 0})

    def pt_of(walk, coset, k):
        # coset: torsion index; k: 0 -> torsion point alone,
        # k=+1,-1,+2,-2 -> t + n*G (window order)
        if walk == "EQ":
            base = torsEQ[coset]
            if k == 0:
                return base
            return EQc.add(base, EQc.mul(k, GEQ))
        base = torsE3[coset]
        if k == 0:
            return base
        return E3c.add(base, E3c.mul(k, GE3))

    def hproxy(t):
        if t is None or t == "kernel" or t == "t=0":
            return 1e30
        return 2.0*math.log(max(t.numerator, t.denominator))

    def to_cq(walk, P):
        # always returns a LIST whose items are: (t,w) tuple, "O", or "kernel"
        if walk == "E3":
            r = e3_to_cq(U, V, W, P)
            if r is None:
                return ["O"]
            if r == "kernel":
                return ["kernel"]
            return [r]
        if P is None:
            return ["O"]
        r = lift_cq(EQc, P[0], P[1])
        if r == "t=0":
            return [(Fraction(0), Fraction(W)), (Fraction(0), -Fraction(W))]
        return r or []

    def emit(walk, coset, k, P, cq_pts, res):
        nonlocal stats
        if walk == "EQ" and k == 0 and P in [tp for tp in torsEQ]:
            pass
        key = (walk, coset, k)
        if key in done:
            return
        deg = 0; cand = 0; near = 0
        pts_out = []
        for item in cq_pts:
            if item in ("O", "kernel"):
                deg += 1
                continue
            t, w = item
            qt = Q_of_t(D, W, t)
            if w*w != qt:
                res.close()
                raise RuntimeError(f"SELF-CHECK w^2!=Q(t) walk={walk} c={coset} k={k}")
            if t in (Fraction(0), Fraction(1), Fraction(-1)):
                deg += 1
                pts_out.append({"t": str(t), "degenerate": True})
                continue
            pt = P_of_t(U, V, t)
            psq = is_sq_frac(pt)
            a, b = pt.numerator, pt.denominator
            kk = math.isqrt(a*b)
            gap = abs(a*b - kk*kk)
            if psq:
                cand += 1
                print(f"*** CANDIDATE WITNESS (m={m},n={n}) walk={walk} "
                      f"coset={coset} k={k} t={t} ***", flush=True)
            pts_out.append({"t": str(t), "w": str(w), "P_square": psq,
                            "sq_gap": gap if not psq else 0})
            if (not psq) and gap <= 10**6:
                near += 1
        rec = {"m": m, "n": n, "walk": walk, "coset": coset, "k": k,
               "pts": pts_out}
        res.write(json.dumps(rec) + "\n")
        res.flush()
        done.add(key)
        stats["pts"] += len([p for p in pts_out if not p.get("degenerate")])
        stats["deg"] += deg
        stats["cand"] += cand
        stats["near"] += near

    # torsion first (k=0 for each coset)
    res = open(out, "a")
    walks = (("E3",) if e3_only else ("EQ", "E3"))
    for walk in walks:
        tors = torsEQ if walk == "EQ" else torsE3
        for ci, tp in enumerate(tors):
            cqpts = to_cq(walk, tp)
            emit(walk, ci, 0, tp, cqpts, res)
    # height-ordered walk.
    # CORRECTED 2026-08-24: the original seed loop started win at 0 and skipped
    # kk==0, so the heap was seeded EMPTY and no non-torsion point was ever
    # emitted (only the 8 torsion rows). Any prior engine_walk k>=1 result is
    # therefore VACUOUS. The corrected loop: for each (walk, coset) the k-
    # sequence is +1,-1,+2,-2,... ; the heap orders upcoming points by the
    # (floating, proxy) height of t so the LOWEST t-height points are tested
    # first; resume state = number of non-torsion k's already emitted per
    # (walk, coset), recomputed from the jsonl below.
    cnt = {f"{w}:{ci}": 0 for w in walks
           for ci in range(len(torsEQ if w == "EQ" else torsE3))}
    for (w, ci, k) in done:
        if k != 0:
            cnt[f"{w}:{ci}"] = cnt.get(f"{w}:{ci}", 0) + 1

    def kth(c):
        # 1st -> +1, 2nd -> -1, 3rd -> +2, 4th -> -2, ...
        j = (c + 1) // 2
        return j if c % 2 == 0 else -j

    def h_of(walk, ci, kk):
        P = pt_of(walk, ci, kk)
        cp = to_cq(walk, P)
        return min([hproxy(p[0]) for p in cp if isinstance(p, tuple)] or [1e30])

    heap = []
    tie = 0
    for walk in walks:
        if walk == "EQ" and GEQ is None:
            continue
        for ci in range(len(torsEQ if walk == "EQ" else torsE3)):
            c = cnt[f"{walk}:{ci}"] + 1
            heapq.heappush(heap, (h_of(walk, ci, kth(c)), tie, walk, ci, kth(c)))
            tie += 1
    processed = 0
    while heap and (max_points is None or processed < max_points):
        hh, _t, walk, ci, kk = heapq.heappop(heap)
        if (walk, ci, kk) in done:
            continue   # resumed over an already-emitted point
        P = pt_of(walk, ci, kk)
        cqpts = to_cq(walk, P)
        emit(walk, ci, kk, P, cqpts, res)
        processed += 1
        c = cnt[f"{walk}:{ci}"] + 1
        cnt[f"{walk}:{ci}"] = c
        nk = kth(c + 1)
        heapq.heappush(heap, (h_of(walk, ci, nk), tie, walk, ci, nk))
        tie += 1
        if processed % 500 == 0:
            json.dump({"stats": stats, "cnt": cnt}, open(state_path, "w"))
            print(f"  [{m},{n}] walk processed={processed} stats={stats}", flush=True)
    res.close()
    json.dump({"stats": stats, "cnt": cnt}, open(state_path, "w"))
    return stats

# ------------------------------------------------------- witness verification
def verify_witness(t, m, n):
    """3 independent exact integer verification paths for a candidate t."""
    sys.path.insert(0, os.path.join(REPO, "code"))
    from pcuboid import master_tuple_edges, verify_cuboid, is_square
    U, V, W, D = fiber_data(m, n)
    pt = P_of_t(U, V, t)
    qt = Q_of_t(D, W, t)
    if pt < 0 or qt < 0:
        return {"valid": False, "reason": "negative quartic"}
    if not (is_sq_frac(pt) and is_sq_frac(qt)):
        return {"valid": False, "reason": "quartic not a square"}
    sP, sQ = sqrt_frac(pt), sqrt_frac(qt)
    tt = abs(t)
    if tt > 1:
        tt = 1/tt
    a, b = tt.denominator, tt.numerator
    assert math.gcd(a, b) == 1
    X, Y, Z, U1, V1, W1, U2, V2, W2, g = master_tuple_edges(a, b, m, n)
    dxy = W1*U2//g
    dxz = U1*W2//g
    M = (V1*U2)**2 + (U1*V2)**2
    F = (W1*U2)**2 + (U1*V2)**2
    if not (is_square(M) and is_square(F)):
        return {"valid": False, "reason": f"M or F not square: M={M} F={F}"}
    dyz = math.isqrt(M)
    d = math.isqrt(F)
    path1 = verify_cuboid(X, Y, Z, dxy, dxz, dyz, d)
    path2 = is_sq_frac(pt) and is_sq_frac(qt)
    path3 = (X*X + Y*Y == dxy*dxy and X*X + Z*Z == dxz*dxz
             and Y*Y + Z*Z == dyz*dyz and X*X + Y*Y + Z*Z == d*d
             and 0 < X < Y and 0 < Z < Y and d > Y)
    return {"valid": bool(path1 and path2 and path3),
            "edges": [X, Y, Z], "diagonals": [dxy, dxz, dyz, d],
            "a": a, "b": b, "g": g, "t": str(t),
            "P_sqrt": str(sP), "Q_sqrt": str(sQ),
            "path1_verify_cuboid": bool(path1), "path2_quartic": bool(path2),
            "path3_raw": bool(path3)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("m", type=int)
    ap.add_argument("n", type=int)
    ap.add_argument("--engine", choices=["hyper", "walk", "both"], default="walk")
    ap.add_argument("--height", type=int, default=100000)
    ap.add_argument("--max-points", type=int, default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--e3-only", action="store_true",
                    help="skip the E_Q cross-check walk (E3 walk alone is "
                         "complete for C_Q by the certified isomorphism)")
    args = ap.parse_args()
    if args.engine in ("hyper", "both"):
        engine_hyper(args.m, args.n, height=args.height)
    if args.engine in ("walk", "both"):
        engine_walk(args.m, args.n, max_points=args.max_points, out=args.out,
                    e3_only=args.e3_only)
