#!/usr/bin/env python3
"""cnfam.py -- same-area FAMILY finder.

The parameter scan is unproductive: same-area coincidences between INDEPENDENT triangles are
vanishingly rare (candidates grow ~M^0.24).  Families are where candidates are dense: every multiple
kP of a point on E_A has the SAME area by construction.

For each angle-double triangle T (m^2-n^2, 2mn, m^2+n^2), area A = mn(m^2-n^2):
    seed P = (A(a+c)/b, 2A^2(a+c)/b^2) on E_A : y^2 = x^3 - A^2 x
    walk kP, convert back to a triangle (a_k,b_k,c_k), and test SPC/(C2):
        (c_1 * c_k)^2 - 16 A^2   is a rational square
k=1 is the diagonal and passes identically -- the built-in control.

Prior project work seeded from primitive (m,n) with m <= 400 (678-700 areas, ~187k-427k pairs).
This seeds from m > 400, which is uncharted.
"""
import sys, time
from fractions import Fraction as F
from math import gcd, isqrt

def sq_rat(q):
    if q < 0: return False
    return isqrt(q.numerator)**2 == q.numerator and isqrt(q.denominator)**2 == q.denominator

def dbl(P, A):
    x, y = P
    if y == 0: return None
    l = (3*x*x - A*A) / (2*y)
    x3 = l*l - 2*x
    return (x3, l*(x - x3) - y)

def add(P, Q, A):
    if P is None: return Q
    if Q is None: return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2:
        return dbl(P, A) if y1 == y2 and y1 != 0 else None
    l = (y2 - y1) / (x2 - x1)
    x3 = l*l - x1 - x2
    return (x3, l*(x1 - x3) - y1)

def to_triangle(P, A):
    x, y = P
    if y == 0: return None
    return ((x*x - A*A)/y, 2*A*x/y, (x*x + A*A)/y)

def digits(P):
    x, y = P
    return max(len(str(x.numerator)), len(str(x.denominator)),
               len(str(y.numerator)), len(str(y.denominator)))

SHARD = (0, 1)
_av = [a for a in sys.argv[1:] if not a.startswith('--')]
for _a in sys.argv[1:]:
    if _a.startswith('--shard='):
        _i, _n = _a.split('=')[1].split('/'); SHARD = (int(_i), int(_n))
sys.argv = [sys.argv[0]] + _av
MLO   = int(sys.argv[1]) if len(sys.argv) > 1 else 401      # seed lower bound (>400 = uncharted)
MHI   = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
DCAP  = int(sys.argv[3]) if len(sys.argv) > 3 else 900      # stop a family when coords exceed this
KCAP  = int(sys.argv[4]) if len(sys.argv) > 4 else 64

def seeds():
    """Angle-doubles by nested Euclid {m,n}={k^2-l^2,2kl}, STREAMED (never materialised) so a run
    to m=1e8 stays memory-flat. Sharded on k, so shards are disjoint and need no coordination."""
    k = 2; idx = 0
    while k*k <= 2*MHI:
        if k % SHARD[1] == SHARD[0]:
            for l in range(1, k):
                if (k-l) % 2 == 0 or gcd(k, l) != 1: continue
                p, q = k*k-l*l, 2*k*l
                m, n = max(p, q), min(p, q)
                if MLO <= m <= MHI:
                    idx += 1
                    yield (m, n)
        k += 1
print(f"streaming angle-double seeds {MLO} <= m <= {MHI}, shard {SHARD[0]}/{SHARD[1]} "
      f"(project prior art: m <= 400, ~700 areas)", flush=True)

t0 = time.time(); pairs = 0; ctrl_ok = 0; hits = 0; fam_sizes = []; nseed = 0
for (m, n) in seeds():
    nseed += 1
    if nseed % 20000 == 0:
        print(f"  {nseed} seeds, {pairs} pairs, {pairs/(time.time()-t0):.0f}/s", flush=True)
    a, b, c = m*m-n*n, 2*m*n, m*m+n*n
    A = F(a*b, 2)
    P1 = (A*(a+c)/b, 2*A*A*(a+c)/(b*b))
    T1 = to_triangle(P1, A)
    assert T1 and abs(T1[0]*T1[1]/2) == A
    if sq_rat((T1[2]*T1[2])**2 - 16*A*A):        # diagonal k=1: must pass identically
        ctrl_ok += 1
    P = P1; ksz = 0
    for kk in range(2, KCAP+1):
        P = add(P, P1, A)
        if P is None: break
        if digits(P) > DCAP: break
        T = to_triangle(P, A)
        if T is None: break
        ksz += 1; pairs += 1
        if sq_rat((T1[2]*T[2])**2 - 16*A*A):
            hits += 1
            print(f"*** SPC HIT seed=({m},{n}) k={kk}")
            with open("FOUND_CUBOID_CN", "a") as f:
                f.write(f"SPC FAMILY HIT seed=({m},{n}) k={kk} A={A}\n")
    fam_sizes.append(ksz)
el = time.time() - t0
print(f"DIAGONAL CONTROL: {ctrl_ok}/{nseed} " + ("OK" if ctrl_ok == nseed else "*** FAILURE ***"))
print(f"family members walked: mean {sum(fam_sizes)/max(1,len(fam_sizes)):.1f}, max {max(fam_sizes or [0])}")
print(f"same-area pairs tested: {pairs}  in {el:.1f}s  ({pairs/max(el,1e-9):.0f}/s)  SPC hits {hits}")
import json
with open(f"cnfam_ledger_{MLO}_{MHI}_{SHARD[0]}of{SHARD[1]}.json","w") as f:
    json.dump({"mlo":MLO,"mhi":MHI,"shard":list(SHARD),"seeds":nseed,"pairs":pairs,
               "control_ok":ctrl_ok,"control_total":nseed,"cuboids":hits,"sec":el}, f)
