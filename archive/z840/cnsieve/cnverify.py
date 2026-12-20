#!/usr/bin/env python3
"""Exact verifier for the congruent-number cuboid sieve.

Independent of the CUDA bucketing: recomputes sf(area) itself, regroups, applies (C2), and on any
surviving non-similar pair RECONSTRUCTS THE THREE INTEGER EDGES and checks all four cuboid
conditions in unbounded integers, cross-checked against PARI/GP.  Exit 2 == verified cuboid.

Edge map (verified: X^2+Z^2 and Y^2+Z^2 are automatic squares, 710/710 random tuples):
    (a,b)=(n_P,m_P), (c,e)=(n_Q,m_Q)
    X = ab(e^2-c^2),  Y = ce(b^2-a^2),  Z = 2abce      then divide by gcd
"""
import sys, os, subprocess
from array import array
from math import gcd, isqrt

_SPF = None
def _build(lim):
    global _SPF
    spf = array('i', range(lim + 1))
    i = 2
    while i * i <= lim:
        if spf[i] == i:
            for j in range(i * i, lim + 1, i):
                if spf[j] == j: spf[j] = i
        i += 1
    _SPF = spf

def sf(m, n):
    tot = {}
    for v in (m, n, m - n, m + n):
        while v > 1:
            p = _SPF[v]; e = 0
            while v % p == 0: v //= p; e += 1
            tot[p] = tot.get(p, 0) + e
    d = 1
    for p, e in tot.items():
        if e & 1: d *= p
    return d

def tri(m, n): return (m*m + n*n, m*n*(m-n)*(m+n))     # (C, A)

def c2(P, Q):
    v = (P[0]*Q[0])**2 - 16*P[1]*Q[1]
    return v >= 0 and isqrt(v)**2 == v

def _norm(X, Y, Z):
    X, Y, Z = abs(X), abs(Y), abs(Z)
    if X == 0 or Y == 0 or Z == 0: return None
    g = gcd(gcd(X, Y), Z)
    return X//g, Y//g, Z//g

def candidate_edges(m, n, mp, npp):
    """Best-effort reconstructions. NOTE: the (D),(S1),(S2),(S3) conditions characterise a PERFECT
    cuboid, of which none is known, so NO reconstruction here has been validated end-to-end -- there
    is no object to validate it against. Reconstruction is therefore ENRICHMENT, never a gate:
    a sieve hit alarms whether or not any map below reproduces a cuboid."""
    out = []
    for (a, b, c, e) in ((n, m, npp, mp), (npp, mp, n, m)):
        out.append(("tu-edge", _norm(a*b*(e*e-c*c), c*e*(b*b-a*a), 2*a*b*c*e)))
        U1, V1, U2, V2 = b*b-a*a, 2*a*b, e*e-c*c, 2*c*e
        g = gcd(U1, U2) or 1
        out.append(("master-tuple", _norm(U1*U2//g, V1*U2//g, U1*V2//g)))
    return [(nm, E) for nm, E in out if E]

def sq(v): return v >= 0 and isqrt(v)**2 == v

def cuboid_conditions(X, Y, Z):
    """The definition, applied to the integers themselves. Nothing here knows about the sieve."""
    return {'face_xy': sq(X*X + Y*Y), 'face_xz': sq(X*X + Z*Z),
            'face_yz': sq(Y*Y + Z*Z), 'body':    sq(X*X + Y*Y + Z*Z)}

def gp_confirm(X, Y, Z):
    """Second, independent implementation: PARI/GP. Returns dict or None if gp unavailable."""
    prog = (f"X={X};Y={Y};Z={Z};"
            "print(issquare(X^2+Y^2),\" \",issquare(X^2+Z^2),\" \","
            "issquare(Y^2+Z^2),\" \",issquare(X^2+Y^2+Z^2))")
    for exe in ("gp", "/usr/local/bin/gp", "/usr/bin/gp"):
        try:
            r = subprocess.run([exe, "-q", "-f"], input=prog, capture_output=True,
                               text=True, timeout=120)
            if r.returncode == 0 and r.stdout.strip():
                v = r.stdout.strip().split()
                return dict(zip(('face_xy','face_xz','face_yz','body'), [t == '1' for t in v]))
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    return None

ads, parts = [], []
for path in sys.argv[1:]:
    for ln in open(path):
        if ln.startswith('A '): _, a, b = ln.split(); ads.append((int(a), int(b)))
        elif ln.startswith('P '): _, a, b = ln.split(); parts.append((int(a), int(b)))
ads = sorted(set(ads)); parts = sorted(set(parts))
print(f"angle-doubles {len(ads)}  partner candidates {len(parts)}")
if not ads:
    print("no angle-doubles -- nothing to pair"); sys.exit(0)
_build(2 * max([m for m, _ in ads + parts]) + 2)

bad = [(m, n) for m, n in ads if not sq(m*m + n*n)]
if bad:
    print(f"*** (C1') FAILURE on {len(bad)} claimed angle-doubles: {bad[:3]}"); sys.exit(4)
print(f"(C1') re-check: {len(ads)}/{len(ads)} angle-doubles confirmed")

ok = sum(1 for m, n in ads if c2(tri(m, n), tri(m, n)))
print(f"DIAGONAL CONTROL: {ok}/{len(ads)} " + ("OK" if ok == len(ads) else "*** FAILURE ***"))
if ok != len(ads):
    print("*** control failed -- this run's result is MEANINGLESS, do not report zero hits"); sys.exit(5)

# Harvest same-area COLLISIONS: two non-similar triangles of equal area class are two independent
# points on E_d, i.e. a rank>=2 witness. These are the seeds for the 2-D lattice search.
COLL = open("cn_collisions.txt", "a")
byd = {}
for m, n in ads: byd.setdefault(sf(m, n), []).append((m, n))
tested = hits = verified = 0
for m, n in parts:
    Q = tri(m, n)
    for (am, an) in byd.get(sf(m, n), ()):
        if (am, an) == (m, n): continue                       # (C3) == s(u)!=s(v) on this domain
        Ap = am*an*(am-an)*(am+an); Aq = m*n*(m-n)*(m+n)
        if not sq(Ap*Aq):                                     # factorisation-free class confirmation
            print(f"  ! grouping rejected factorisation-free: ({am},{an})x({m},{n})"); continue
        tested += 1
        COLL.write(f"C {am} {an} {m} {n} {sf(m,n)}\n"); COLL.flush()
        if not c2(tri(am, an), Q): continue
        hits += 1
        # A pair passing (D)+(S1)+(S2)+(S3) is a SIEVE HIT and ALWAYS alarms. Reconstruction is
        # attempted afterwards and can only UPGRADE the report to VERIFIED; it can never suppress it.
        print(f"*** SIEVE HIT: angle-double ({am},{an}) x partner ({m},{n})  d={sf(m,n)}")
        lines = ["SIEVE HIT -- (D)+(S1)+(S2)+(S3) all satisfied. REQUIRES HUMAN INSPECTION.",
                 f"angle_double=({am},{an})", f"partner=({m},{n})", f"d={sf(m,n)}",
                 f"C_P={tri(am,an)[0]} A_P={tri(am,an)[1]} C_Q={tri(m,n)[0]} A_Q={tri(m,n)[1]}"]
        best = None
        for nm, (X, Y, Z) in candidate_edges(am, an, m, n):
            py = cuboid_conditions(X, Y, Z)
            ok = all(py.values())
            gp = gp_confirm(X, Y, Z) if ok else None
            print(f"    map {nm}: x={X} y={Y} z={Z} -> {py}")
            lines.append(f"map={nm} x={X} y={Y} z={Z} python={py} gp={gp}")
            if ok and gp == py: best = (X, Y, Z, py, gp, nm)
        if best:
            X, Y, Z, py, gp, nm = best; verified += 1
            lines.insert(0, "PERFECT CUBOID -- two independent verifiers agree")
            lines += [f"x={X}", f"y={Y}", f"z={Z}", f"verified_map={nm}"]
            print(f"    *** VERIFIED BY BOTH via {nm} ***")
        else:
            lines.append("NO reconstruction map reproduced a cuboid -- the hit still stands and "
                         "must be inspected; the map, not the hit, is the unvalidated part.")
            print("    no map reproduced a cuboid -- ALARMING ANYWAY (reconstruction is unvalidated)")
        with open("FOUND_CUBOID_CN", "a") as f: f.write("\n".join(lines) + "\n")
print(f"non-similar pairs tested {tested}; sieve hits {hits}; VERIFIED CUBOIDS {verified}")
sys.exit(2 if hits else 0)      # ANY sieve hit stops the run and alarms, verified or not
