#!/usr/bin/env python3
"""al_shadow.py -- the (Z/2)^2-SHADOW of the covering Selmer SET of the K_full-cover of C_u (test of (AL), 7o.204 §6).

C_u : mu^2 = f1 = lam^2-1,  alpha^2 = f2 = 1+2u lam,  nu^2 = f3 = lam(lam+2u),   u = ab, a^2+b^2 = 1.
The 2K_full-quotient of the K_full-torsor is the (Z/2)^2 etale cover
        D_{c1,c2} :  c1 y1^2 = g13 := lam(lam+1),   c2 y2^2 = g23 := 2u lam        (over C_u),
so the shadow of the covering Selmer set is
   Sel_sh = { (c1,c2) in (Q^*/Q^*2)^2 : for every place v,  (c1,c2) in Im_v },
   Im_v   = { ([g13(P)], [g23(P)]) : P in C_u(Q_v) }   (classes taken with leading coefficients at zeros/poles;
             the divisors of g13, g23 on C_u are EVEN, so the class is well defined at every point).
This is the covering Selmer SET (curve-local conditions), NOT the isogeny Selmer GROUP.
Everything is exact (Fractions); p-adic images are computed by ball subdivision on P^1(Q_p) with the branch points
(all rational) centred and handled by leading coefficients; good primes p <= PMAX are checked by F_p enumeration
(patterns attained by smooth points; a pattern missing at a good prime is a genuine local condition).  For p > 4g^2
= 1156 (g = 17 for the (Z/2)^2-cover) every unramified twist has Q_p-points by Weil, so PMAX = 1200 suffices.
usage: al_shadow.py [t as p/q ...]   (default 1/2)
"""
import sys, itertools
from fractions import Fraction as F

# ---------------------------------------------------------------- basic p-adic tools
def vp(x, p):
    """p-adic valuation of a nonzero Fraction"""
    x = F(x); assert x != 0
    n, d = x.numerator, x.denominator; v = 0
    while n % p == 0: n //= p; v += 1
    while d % p == 0: d //= p; v -= 1
    return v
def unit_part(x, p):
    x = F(x); v = vp(x, p); return x / F(p) ** v
def legendre(a, p):
    a %= p
    if a == 0: return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1
def unit_mod(w, m):
    """integer residue of a p-adic unit Fraction w modulo m (m a power of p)"""
    return (w.numerator * pow(w.denominator, -1, m)) % m
def is_square_p(x, p):
    """is the nonzero rational x a square in Q_p?"""
    x = F(x)
    if x == 0: return True
    v = vp(x, p)
    if v % 2: return False
    w = unit_part(x, p)
    if p == 2: return unit_mod(w, 8) == 1
    return legendre(unit_mod(w, p), p) == 1
def cls_p(x, p):
    """square class of nonzero x in Q_p^*/Q_p^*2, as a hashable label"""
    x = F(x); v = vp(x, p) % 2; w = unit_part(x, p)
    if p == 2: return (v, unit_mod(w, 8))
    return (v, legendre(unit_mod(w, p), p))
def cls_real(x): return 1 if x > 0 else -1

# ---------------------------------------------------------------- polynomials over Q as coefficient lists (low -> high)
def padd(a, b):
    n = max(len(a), len(b)); return [ (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def pmul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i + j] += x * y
    return r
def pshift(poly, c, h):
    """coefficients of poly(c + h*T) in T"""
    # Horner in (c + h T)
    res = [F(0)]
    base = [F(c), F(h)]
    for coef in reversed(poly):
        res = padd(pmul(res, base), [F(coef)])
    while len(res) > 1 and res[-1] == 0: res.pop()
    return res
def peval(poly, x):
    r = F(0)
    for coef in reversed(poly): r = r * x + coef
    return r

class RF:
    """rational function N/D with polynomial coefficient lists"""
    def __init__(self, N, D): self.N = [F(c) for c in N]; self.D = [F(c) for c in D]
    def val(self, x): return peval(self.N, x) / peval(self.D, x)

def leading(poly, c, h, p):
    """for poly(c + h T): (order m, lowest coefficient a_m, dominant?)  where dominant means every higher term
    has p-adic valuation >= v(a_m) + eps (eps = 1 for odd p, 3 for p = 2) -> poly = a_m (hT)^m * (1 + p Z_p) on the ball."""
    co = pshift(poly, c, h)
    m = 0
    while m < len(co) and co[m] == 0: m += 1
    if m == len(co): return None
    am = co[m]; vm = vp(am, p); eps = 3 if p == 2 else 1
    dom = all(co[k] == 0 or vp(co[k], p) >= vm + eps for k in range(m + 1, len(co)))
    return m, am, dom

# ---------------------------------------------------------------- the curve data for a given u
def curve_functions(u, chart):
    """functions as RF in the chart variable x: chart 'A': x = lam; chart 'B': x = w = 1/lam.
    returns dict name -> RF, with the list of (finite) roots/poles in this chart."""
    u = F(u)
    if chart == 'A':
        fs = {'f1': RF([-1, 0, 1], [1]), 'f2': RF([1, 2 * u], [1]), 'f3': RF([0, 2 * u, 1], [1]),
              'g13': RF([0, 1, 1], [1]), 'g23': RF([0, 2 * u], [1])}
        roots = {F(1): 'f1', F(-1): 'f1', F(-1) / (2 * u): 'f2', F(0): 'f3', -2 * u: 'f3'}
    else:  # x = w = 1/lam:  f1 = (1-w^2)/w^2, f2 = (w+2u)/w, f3 = (1+2u w)/w^2, g13 = (1+w)/w^2, g23 = 2u/w
        fs = {'f1': RF([1, 0, -1], [0, 0, 1]), 'f2': RF([2 * u, 1], [0, 1]), 'f3': RF([1, 2 * u], [0, 0, 1]),
              'g13': RF([1, 1], [0, 0, 1]), 'g23': RF([2 * u], [0, 1])}
        roots = {F(0): 'f2'}   # infinity: alpha has a pole, uniformizer 1/alpha (branch of f2)
        for lam0, fi in {F(1): 'f1', F(-1): 'f1', F(-1) / (2 * u): 'f2', -2 * u: 'f3'}.items():
            roots[1 / lam0] = fi
    return fs, roots

def local_image_p(u, p, maxdepth=60):
    """Im_p subset (Q_p^*/Q_p^*2)^2 as a set of (cls(g13), cls(g23)); exhaustive over P^1(Q_p) via two charts."""
    u = F(u); image = set(); stats = {'balls': 0, 'resolved': 0}; witness = {}
    for chart, start in (('A', [(F(c), 0) for c in range(p)]), ('B', [(F(0), 1)])):
        fs, roots = curve_functions(u, chart)
        in_chart_roots = [r for r in roots if (r == 0) or ((vp(r, p) >= 0) if chart == 'A' else (vp(r, p) >= 1))]
        stack = list(start)
        while stack:
            c, n = stack.pop(); h = F(p) ** n; stats['balls'] += 1
            if n > maxdepth: raise RuntimeError(f"depth exceeded at p={p} chart {chart} c={c}")
            inside = [r for r in in_chart_roots if r == c or vp(r - c, p) >= n]
            if len(inside) > 1 or (len(inside) == 1 and inside[0] != c):
                # subdivide, re-centring children that contain a root at that root
                for j in range(p):
                    cj = c + j * h
                    rr = [r for r in in_chart_roots if r == cj or vp(r - cj, p) >= n + 1]
                    stack.append((rr[0] if rr else cj, n + 1))
                continue
            info = {}
            ok = True
            for name, rf in fs.items():
                LN = leading(rf.N, c, h, p); LD = leading(rf.D, c, h, p)
                if LN is None or LD is None: ok = False; break
                mN, aN, dN = LN; mD, aD, dD = LD
                if not (dN and dD): ok = False; break
                info[name] = (mN - mD, aN / aD)          # order at the centre and lowest coefficient (in (hT)^m units)
            if not ok:
                for j in range(p):
                    cj = c + j * h
                    rr = [r for r in in_chart_roots if r == cj or vp(r - cj, p) >= n + 1]
                    stack.append((rr[0] if rr else cj, n + 1))
                continue
            stats['resolved'] += 1
            if inside:      # centre is a branch point; branching function fi has odd order (+-1), others even
                fi = roots[c]
                mi, ci = info[fi]; assert mi % 2 == 1, (chart, c, fi, info)
                # x - c lies in the class [ci]^{-m_i} = [ci]  on curve points; class of F = [c_F] * [ci]^{m_F}
                def clsF(name):
                    m, cF = info[name]; return cls_p(cF * ci ** (m % 2), p) if m % 2 else cls_p(cF, p)
                # existence: the two non-branching f's must be squares (the branching one is s^2 automatically)
                exists = all(is_square_p(info[nm][1] * (ci ** (info[nm][0] % 2)), p) for nm in ('f1', 'f2', 'f3') if nm != fi)
                if exists:
                    key=(clsF('g13'), clsF('g23')); image.add(key); witness.setdefault(key,(chart,c,n))
            else:
                # root-free resolved ball: all orders must be 0
                assert all(info[nm][0] == 0 for nm in info), (chart, c, n, info)
                if all(is_square_p(info[nm][1], p) for nm in ('f1', 'f2', 'f3')):
                    key=(cls_p(info['g13'][1], p), cls_p(info['g23'][1], p)); image.add(key); witness.setdefault(key,(chart,c,n))
    stats['witness']=witness
    return image, stats

def local_image_real(u):
    # real locus lies over [eta,-1] U [1,inf): g13 >= 0 there, g23 = 2u lam has the sign of lam
    return {(1, -1), (1, 1)}

def patterns_good_prime(u, p):
    """set of (chi(g13), chi(g23)) patterns attained by F_p-points of C_u (good reduction assumed): Legendre symbols
    at ordinary lam, leading-coefficient classes at the reductions of the branch points."""
    u = F(u); um = unit_mod(u, p); pats = set()
    inv = lambda x: pow(x, -1, p)
    lam_special = {}
    # branch points mod p: 1, -1, eta=-1/(2u), 0, -2u, inf
    eta = (-inv((2 * um) % p)) % p; m2u = (-2 * um) % p
    special = {1: 'f1', (p - 1): 'f1', eta: 'f2', 0: 'f3', m2u: 'f3'}
    for lam in range(p):
        f1 = (lam * lam - 1) % p; f2 = (1 + 2 * um * lam) % p; f3 = (lam * (lam + 2 * um)) % p
        if lam in special:
            fi = special[lam]
            vals = {'f1': f1, 'f2': f2, 'f3': f3}
            # derivative of the branching function at lam (for leading coefficient): f1' = 2lam, f2' = 2u, f3' = 2lam+2u
            dfi = {'f1': (2 * lam) % p, 'f2': (2 * um) % p, 'f3': (2 * lam + 2 * um) % p}[fi]
            assert vals[fi] == 0 and dfi != 0
            others = [nm for nm in vals if nm != fi]
            if all(legendre(vals[nm], p) == 1 for nm in others):
                # classes: [x - lam0] = [1/dfi] = [dfi]; g with simple zero -> [g'(lam0)]*[dfi]; else [g(lam0)]
                g13 = (lam * (lam + 1)) % p; g23 = (2 * um * lam) % p
                c13 = legendre(g13, p) if g13 else legendre(((2 * lam + 1) * dfi) % p, p)
                c23 = legendre(g23, p) if g23 else legendre((2 * um * dfi) % p, p)
                pats.add((c13, c23))
        else:
            if legendre(f1, p) == 1 and legendre(f2, p) == 1 and legendre(f3, p) == 1:
                pats.add((legendre((lam * (lam + 1)) % p, p), legendre((2 * um * lam) % p, p)))
    # infinity: leading coefficients are squares for f1, f3 (1/(4u^2)); g13, g23 -> [1]
    pats.add((1, 1))
    return pats

def bad_primes(u):
    """primes where two branch points collide or the model degenerates: primes dividing numerators/denominators of
    u, 2u-1, 2u+1 (=(a-b)^2, (a+b)^2 ... i.e. 1-4u^2) and 2."""
    u = F(u); S = {2}
    for q in (u, 1 - 2 * u, 1 + 2 * u):
        for n in (q.numerator, q.denominator):
            n = abs(n); d = 2
            while d * d <= n:
                while n % d == 0: S.add(d); n //= d
                d += 1
            if n > 1: S.add(n)
    return sorted(S)

def sqfree_class(x):
    """squarefree integer representative of the class of a nonzero rational"""
    x = F(x); n = x.numerator * x.denominator; s = -1 if n < 0 else 1; n = abs(n); r = 1; d = 2
    while d * d <= n:
        e = 0
        while n % d == 0: n //= d; e += 1
        if e % 2: r *= d
        d += 1
    if n > 1: r *= n
    return s * r

def run(t):
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b
    S = bad_primes(u)
    print(f"\n===== t = {t}:  (a,b) = ({a},{b}),  u = {u},  2u = {2*u},  eta = {-1/(2*u)},  bad primes S = {S}")
    # boundary shadows (absolute classes): fibres lam = 1, -1, eta, inf
    bnd = {'lam=1': (sqfree_class(2), sqfree_class(2 * u)), 'lam=-1': (sqfree_class(2), sqfree_class(-2 * u)),
           'lam=eta': (1, -1), 'lam=inf': (1, 1)}
    print("  boundary shadows (c1,c2) as squarefree integers:", bnd)
    # candidate global classes: Q(S,2)^2
    gens = [-1] + S
    Q = []
    for mask in range(1 << len(gens)):
        v = 1
        for i, g in enumerate(gens):
            if mask >> i & 1: v *= g
        Q.append(v)
    cand = [(c1, c2) for c1 in Q for c2 in Q]
    print(f"  |Q(S,2)| = {len(Q)}, candidate pairs = {len(cand)}")
    # real place
    Ir = local_image_real(u)
    cand = [(c1, c2) for (c1, c2) in cand if (cls_real(c1), cls_real(c2)) in Ir]
    print(f"  after R: {len(cand)}")
    # bad primes
    for p in S:
        img, st = local_image_p(u, p)
        print(f"  p={p}: Im_p has {len(img)} classes ({st['balls']} balls, {st['resolved']} resolved): {sorted(img)}")
        # sanity: boundary shadows must be in the image
        for k, (c1, c2) in bnd.items():
            assert (cls_p(c1, p), cls_p(c2, p)) in img, (p, k, c1, c2)
        cand = [(c1, c2) for (c1, c2) in cand if (cls_p(c1, p), cls_p(c2, p)) in img]
        print(f"      survivors: {len(cand)}")
    # good primes up to 1200
    def primes(N):
        s = bytearray([1]) * (N + 1); s[0] = s[1] = 0
        for i in range(2, int(N ** 0.5) + 1):
            if s[i]: s[i * i::i] = bytearray(len(s[i * i::i]))
        return [i for i in range(N + 1) if s[i]]
    for p in primes(1200):
        if p in S: continue
        pats = patterns_good_prime(u, p)
        if len(pats) < 4:
            for k, (c1, c2) in bnd.items(): assert (legendre(c1 % p, p), legendre(c2 % p, p)) in pats, (p, k)
            before = len(cand)
            cand = [(c1, c2) for (c1, c2) in cand if (legendre(c1 % p, p), legendre(c2 % p, p)) in pats]
            print(f"  good p={p}: attained patterns {sorted(pats)} -> survivors {before} -> {len(cand)}")
    print(f"  SHADOW SELMER SET at t={t}: {len(cand)} classes: {sorted(cand)}")
    extra = [c for c in cand if c not in bnd.values()]
    print(f"  boundary shadows present: {[k for k,v in bnd.items() if v in cand]} ; EXTRA (non-boundary) shadow classes: {extra}")
    return cand, extra

if __name__ == "__main__":
    ts = sys.argv[1:] or ["1/2"]
    for t in ts: run(F(t))
