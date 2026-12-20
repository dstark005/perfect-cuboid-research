#!/usr/bin/env python3
"""al_mu4.py -- the mu_4 LAYER of the covering Selmer set of the K_full-cover of C_u, on top of the (Z/2)^2 shadow
(al_shadow.py).  For a shadow class (c1,c2) the mu_4-coordinate is the 4-isogeny descent function of E_23
        M = (Y - (1+2u)X)^2 / X   on  E_23: Y^2 = X(X+1)(X+4u^2),  X = 2u lam, Y = 2u alpha nu,
i.e.    M = 2u (alpha nu - k lam)^2 / lam,   k = 1+2u,   div M = 4(T') - 4(O),   [M] = [2u lam] = [g23]  mod squares.
With rho = alpha nu the two sheets over a given lam have
        M(+-rho) = (S -+ sqrt(R))/2,   S = 4u[(lam+2u)(1+2u lam) + k^2 lam],   R = 64 u^2 k^2 f2 f3,
        M(rho) M(-rho) = (2u(lam-1))^4   (a FOURTH POWER: the two sheet classes are mutually inverse).
A rational point P of C_u with shadow (c1,c2) has M(P) = c2 w^2 * (4th power) with w a positive squarefree S-unit
(S = bad primes; v_p(M(P)) = 0 mod 4 at good p since div M = 4D).  The mu_4 layer of the covering Selmer set is
        Adm(c1,c2) = { w : for every place v there is P in C_u(Q_v) with shadow (c1,c2) and M(P) = c2 w^2 in Q_v^*/Q_v^*4 }.
Local images are computed EXACTLY: at bad primes by ball subdivision on P^1(Q_p) (as in al_shadow.py) with the M-classes
obtained from p-adic square roots (Hensel) and explicit dominance criteria; at good primes p = 1 mod 4 (the only ones
where Q_p^*/Q_p^*4 sees more than the shadow) by F_p enumeration for the ordinary residues plus the six branch discs
(exact ball engine seeded at the branch points).  Good primes p > 4*33^2 = 4356 have points on every twist by Weil
(the mu_4-cover restricted to a shadow is a genus-33 curve).  Everything is exact integer/Fraction arithmetic.
usage: al_mu4.py t [t ...]           (e.g. 4/9)
"""
import sys, math
from fractions import Fraction as F
sys.path.insert(0, __import__('os').path.dirname(__file__))
from al_shadow import (vp, unit_part, legendre, unit_mod, is_square_p, cls_p, RF, pshift, peval, leading,
                       curve_functions, bad_primes, sqfree_class, run as shadow_run)

PMAX_GOOD = 4356          # Weil bound 4 g^2, g = 33

# ---------------------------------------------------------------- 4th-power classes  (label, multiply, invert)
def g4(p): return 1 if p == 2 else math.gcd(4, p - 1)
def cls4_unit(unit_int, p):
    """label of a p-adic UNIT given as an integer residue (mod p for odd p, mod 16 for p = 2)"""
    if p == 2: return unit_int % 16
    return pow(unit_int % p, (p - 1) // g4(p), p)
def cls4(x, p):
    x = F(x); assert x != 0
    v = vp(x, p); w = unit_part(x, p)
    return (v % 4, cls4_unit(unit_mod(w, 16 if p == 2 else p), p))
def c4mul(a, b, p):
    return ((a[0] + b[0]) % 4, (a[1] * b[1]) % (16 if p == 2 else p))
def c4inv(a, p):
    m = 16 if p == 2 else p
    return ((-a[0]) % 4, pow(a[1], -1, m))
def c4pow(a, e, p):
    r = (0, 1)
    if e < 0: a = c4inv(a, p); e = -e
    for _ in range(e): r = c4mul(r, a, p)
    return r
def square_classes4(p):
    """the set of 4th-power classes of nonzero squares of Q_p"""
    if p == 2: reps = [F(2) ** j * r for j in (0, 1) for r in (1, 3, 5, 7, 9, 11, 13, 15)]
    else:
        g = 2
        while pow(g, (p - 1) // 2, p) == 1: g += 1
        reps = [F(p) ** j * F(g) ** i for j in (0, 1) for i in range(4)]
    return {cls4(s * s, p) for s in reps}

# ---------------------------------------------------------------- p-adic square roots to precision p^N
def sqrt_mod_p(r, p):
    """Tonelli-Shanks: x with x^2 = r (mod p), r a nonzero residue"""
    r %= p
    if p % 4 == 3: return pow(r, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1: z += 1
    m, c, t, x = s, pow(z, q, p), pow(r, q, p), pow(r, (q + 1) // 2, p)
    while t != 1:
        i, tt = 0, t
        while tt != 1: tt = tt * tt % p; i += 1
        b = pow(c, 1 << (m - i - 1), p); m, c, t, x = i, b * b % p, t * b * b % p, x * b % p
    return x
def padic_sqrt(r, p, N):
    """r: Fraction, a nonzero SQUARE in Q_p.  returns (a, s): sqrt(r) = p^a * s with s an integer mod p^N (a unit)"""
    v = vp(r, p); assert v % 2 == 0
    w = unit_part(r, p); M = p ** N; wm = unit_mod(w, M)
    if p == 2:
        assert wm % 8 == 1
        x = 1
        for k in range(3, N):          # x^2 = wm (mod 2^(k+1))
            if (x * x - wm) % (1 << (k + 1)): x += 1 << (k - 1)
        return v // 2, x % M
    x = sqrt_mod_p(wm, p)
    assert x * x % p == wm % p
    while True:                          # Newton lift
        x = (x - (x * x - wm) * pow(2 * x, -1, M)) % M
        if (x * x - wm) % M == 0: return v // 2, x

# ---------------------------------------------------------------- the M-data (S, R) in each chart
def M_functions(u, chart):
    """S and R as RF in the chart variable.  chart A (x = lam): S = 4u[(lam+2u)(1+2u lam) + k^2 lam],
    R = 64 u^2 k^2 (1+2u lam) lam (lam+2u).  chart B (x = w = 1/lam): S = 4u[(1+2u w)(w+2u) + k^2 w]/w^2,
    R = 64 u^2 k^2 (w+2u)(1+2u w)/w^3."""
    u = F(u); k = 1 + 2 * u
    if chart == 'A':
        SN = [4 * u * 2 * u, 4 * u * (1 + 4 * u * u + k * k), 4 * u * 2 * u]         # 4u[2u + (1+4u^2+k^2)lam + 2u lam^2]
        RN = [F(0), 64 * u * u * k * k * 2 * u, 64 * u * u * k * k * (1 + 4 * u * u), 64 * u * u * k * k * 2 * u]
        return RF(SN, [1]), RF(RN, [1])
    SN = [4 * u * 2 * u, 4 * u * (1 + 4 * u * u + k * k), 4 * u * 2 * u]
    RN = [64 * u * u * k * k * 2 * u, 64 * u * u * k * k * (1 + 4 * u * u), 64 * u * u * k * k * 2 * u]
    return RF(SN, [0, 0, 1]), RF(RN, [0, 0, 0, 1])

def lead_eps(poly, c, h, p, eps):
    """(m, a_m, dominant with margin eps, relative variation valuation) for poly(c + hT)"""
    co = pshift(poly, c, h)
    m = 0
    while m < len(co) and co[m] == 0: m += 1
    if m == len(co): return None
    am = co[m]; vm = vp(am, p)
    rel = min([vp(co[k], p) - vm for k in range(m + 1, len(co)) if co[k] != 0], default=10 ** 9)
    return m, am, rel >= eps, rel

def ball_M_classes(u, p, chart, c, n, fs, roots, info, branch_name, N0=None):
    """M-classes (labels in Q_p^*/Q_p^*4) attained on the resolved ball (c, p^n) [curve points assumed to exist there].
    returns a set of labels, or None if the ball must be subdivided."""
    h = F(p) ** n; eps4 = 4 if p == 2 else 1; epsR = 5 if p == 2 else 1; v2 = 1 if p == 2 else 0
    SF, RFn = M_functions(u, chart)
    LSN = lead_eps(SF.N, c, h, p, eps4); LSD = lead_eps(SF.D, c, h, p, eps4)
    LRN = lead_eps(RFn.N, c, h, p, epsR); LRD = lead_eps(RFn.D, c, h, p, epsR)
    if None in (LSN, LSD, LRN, LRD): return None
    mS = LSN[0] - LSD[0]; aS = LSN[1] / LSD[1]; relS = min(LSN[3], LSD[3])
    mR = LRN[0] - LRD[0]; aR = LRN[1] / LRD[1]; relR = min(LRN[3], LRD[3])
    if mS == 0 and mR == 0:
        # centre-based analysis (no dominance needed, only the variation bounds):  S = S_c + dS, R = R_c + dR with
        # v(dS) >= v(S_c) + relS, v(dR) >= v(R_c) + relR;  denominators must be nearly constant (chart B: w^2, w^3)
        if LSD[3] < 1 or LRD[3] < 1: return None
        vS = vp(aS, p); vR = vp(aR, p)
        if vR % 2: return None                       # cannot be a square on this ball -> no points; caller checks existence
        N = (N0 or 40) + 4 * n
        while True:
            Mmod = p ** N
            a, s = padic_sqrt(aR, p, N)               # rho_c = p^a s
            e = min(vS, a)
            Sm = unit_mod(aS / F(p) ** e, Mmod); rm = (pow(p, a - e, Mmod) * s) % Mmod
            best = None
            for sign in (1, -1):
                B = (Sm + sign * rm) % Mmod
                vB = 0
                while vB < N and B % (p ** (vB + 1)) == 0: vB += 1
                if best is None or vB < best[0]: best = (vB, B, sign)
            vB, B, sign = best
            if vB >= N - 8: N *= 2; continue           # precision insufficient
            break
        vbig = vB + e - v2                                # v(M_big(c)) = v((S_c +- rho_c)/2)
        # variation on the ball: v(S - S_c) >= vS + relS ;  rho(lam) = rho_c sqrt(1 + dR/R_c):
        #   relR >= epsR  ->  v(rho - rho_c) >= a + relR - v2 ;  otherwise only |rho(lam)| <= |R_c p^-min(relR,0)|^(1/2)
        if relR >= epsR: vrho = a + relR - v2
        else: vrho = a + (min(relR, 0) // 2)
        vvar = min(vS + relS, vrho) - v2
        if vvar < vbig + eps4: return None
        unit = (B // p ** vB) % (16 if p == 2 else p)
        if p == 2: unit = (unit * pow(1, -1, 16)) % 16     # division by 2 only shifts the valuation
        else: unit = unit * pow(2, -1, p) % p
        cl = ((vbig) % 4, cls4_unit(unit, p))
        return {cl, c4inv(cl, p)}
    # leading-term analysis at a root/pole of S or R (needs eps-dominance of the leading terms)
    if not (LSN[2] and LSD[2] and LRN[2] and LRD[2]): return None
    vaS = vp(aS, p); vaR = vp(aR, p)
    # D(j) = v(rho) - v(S) = (vaR + mR j)/2 - vaS - mS j  for j = v(hT) >= n
    D = lambda j: F(vaR + mR * j, 2) - vaS - mS * j
    slope = F(mR, 2) - mS
    if slope >= 0 and D(n) >= eps4 + (1 if p == 2 else 0):
        # S dominates on the whole ball: both sheets have M = (S/2)(1 + O(p^eps4))
        base = cls4(aS / 2, p)
        if mS == 0: return {base}
        # class of (hT)^mS over the admissible hT: branch-centred ball -> hT in a_i^{-m_i} * squares
        assert branch_name is not None, (chart, c, n, mS, mR)
        mi, ai = info[branch_name]; assert mi % 2 == 1
        out = set()
        for sq in square_classes4(p):
            hT = c4mul(c4pow(cls4(ai, p), -mi, p), sq, p)
            out.add(c4mul(base, c4pow(hT, mS, p), p))
        return out
    if slope <= 0 and -D(n) >= eps4 + (1 if p == 2 else 0) and mR % 2 == 0 and mR == 0:
        # rho dominates: M_big = +- sqrt(aR)/2 (1+O)
        if vaR % 2: return None
        a, s = padic_sqrt(aR, p, 12)
        unit = s % (16 if p == 2 else p)
        if p != 2: unit = unit * pow(2, -1, p) % p
        cl = ((a - v2) % 4, cls4_unit(unit, p))
        return {cl, c4inv(cl, p)}
    return None

def local_M_image_p(u, p, seeds=None, maxdepth=80):
    """dict shadow_key -> set of M-classes over C_u(Q_p) (exhaustive over P^1(Q_p), or over the seed balls only)."""
    u = F(u); out = {}; stats = {'balls': 0}
    charts = seeds if seeds is not None else [('A', [(F(c), 0) for c in range(p)]), ('B', [(F(0), 1)])]
    for chart, start in charts:
        fs, roots = curve_functions(u, chart)
        in_chart_roots = [r for r in roots if (r == 0) or ((vp(r, p) >= 0) if chart == 'A' else (vp(r, p) >= 1))]
        stack = list(start)
        while stack:
            c, n = stack.pop(); h = F(p) ** n; stats['balls'] += 1
            if n > maxdepth: raise RuntimeError(f"depth exceeded at p={p} chart {chart} c={c}")
            inside = [r for r in in_chart_roots if r == c or vp(r - c, p) >= n]
            def subdivide():
                for j in range(p):
                    cj = c + j * h
                    rr = [r for r in in_chart_roots if r == cj or vp(r - cj, p) >= n + 1]
                    stack.append((rr[0] if rr else cj, n + 1))
            if len(inside) > 1 or (len(inside) == 1 and inside[0] != c): subdivide(); continue
            info = {}; ok = True
            for name, rf in fs.items():
                LN = leading(rf.N, c, h, p); LD = leading(rf.D, c, h, p)
                if LN is None or LD is None or not (LN[2] and LD[2]): ok = False; break
                info[name] = (LN[0] - LD[0], LN[1] / LD[1])
            if not ok: subdivide(); continue
            if inside:
                fi = roots[c]; mi, ci = info[fi]; assert mi % 2 == 1
                def clsF(name):
                    m, cF = info[name]; return cls_p(cF * ci ** (m % 2), p) if m % 2 else cls_p(cF, p)
                exists = all(is_square_p(info[nm][1] * (ci ** (info[nm][0] % 2)), p) for nm in ('f1', 'f2', 'f3') if nm != fi)
                if not exists: continue
                key = (clsF('g13'), clsF('g23')); bname = fi
            else:
                assert all(info[nm][0] == 0 for nm in info)
                if not all(is_square_p(info[nm][1], p) for nm in ('f1', 'f2', 'f3')): continue
                key = (cls_p(info['g13'][1], p), cls_p(info['g23'][1], p)); bname = None
            Mc = ball_M_classes(u, p, chart, c, n, fs, roots, info, bname)
            if Mc is None: subdivide(); continue
            out.setdefault(key, set()).update(Mc)
    return out, stats

def good_prime_M_image(u, p):
    """p good, p = 1 mod 4: dict shadow pattern (chi13, chi23) -> set of M-classes; ordinary residues by F_p
    enumeration, the six branch discs by the exact ball engine.  Shadow keys use the cls_p convention (0, chi)."""
    u = F(u); um = unit_mod(u, p); k = (1 + 2 * um) % p; out = {}
    inv = lambda x: pow(x, -1, p)
    eta = (-inv((2 * um) % p)) % p; m2u = (-2 * um) % p
    special = {1, p - 1, eta, 0, m2u}
    e4 = (p - 1) // 4
    for lam in range(p):
        if lam in special: continue
        f1 = (lam * lam - 1) % p; f2 = (1 + 2 * um * lam) % p; f3 = (lam * (lam + 2 * um)) % p
        if legendre(f1, p) != 1 or legendre(f2, p) != 1 or legendre(f3, p) != 1: continue
        key = ((0, legendre(lam * (lam + 1) % p, p)), (0, legendre(2 * um * lam % p, p)))
        S = 4 * um * ((lam + 2 * um) * (1 + 2 * um * lam) + k * k * lam) % p
        R = 64 * um * um * k * k * f2 * f3 % p
        r = sqrt_mod_p(R, p)
        for sgn in (1, -1):
            Mv = (S + sgn * r) * inv(2) % p
            assert Mv != 0
            out.setdefault(key, set()).add((0, pow(Mv, e4, p)))
    # branch discs
    seeds = [('A', [(F(x), 1) for x in (F(1), F(-1), F(-1) / (2 * u), F(0), -2 * u)]), ('B', [(F(0), 1)])]
    img, _ = local_M_image_p(u, p, seeds=seeds)
    for key, s in img.items(): out.setdefault(key, set()).update(s)
    return out

def primes(N):
    s = bytearray([1]) * (N + 1); s[0] = s[1] = 0
    for i in range(2, int(N ** 0.5) + 1):
        if s[i]: s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(N + 1) if s[i]]

def mu4_sieve(t, extra=None, verbose=True):
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b
    S = bad_primes(u)
    if extra is None:
        cand, extra = shadow_run(t)
    print(f"\n##### mu_4 layer at t = {t}, u = {u}, S = {S}, shadow classes to test: {extra}")
    # positive squarefree S-units
    W = []
    for mask in range(1 << len(S)):
        w = 1
        for i, q in enumerate(S):
            if mask >> i & 1: w *= q
        W.append(w)
    results = {}
    # local images at bad primes (once per prime)
    bad_img = {}
    for p in S:
        bad_img[p], st = local_M_image_p(u, p)
        if verbose: print(f"  p={p}: {st['balls']} balls; shadow keys with M-classes: {len(bad_img[p])}")
    for (c1, c2) in extra:
        surv = list(W); log = []
        for p in S:
            key = (cls_p(c1, p), cls_p(c2, p)); adm = bad_img[p].get(key, set())
            before = len(surv)
            surv = [w for w in surv if cls4(F(c2) * w * w, p) in adm]
            log.append((p, before, len(surv)))
            if verbose: print(f"    class {(c1,c2)} p={p}: Adm_p = {sorted(adm)} ; w survivors {before} -> {len(surv)}: {surv if len(surv) <= 8 else '...'}")
        killers = []
        if surv:
            for p in primes(PMAX_GOOD):
                if p in S or p % 4 != 1: continue
                img = good_prime_M_image(u, p)
                key = ((0, legendre(c1 % p, p)), (0, legendre(c2 % p, p)))
                adm = img.get(key, set())
                before = len(surv)
                surv = [w for w in surv if cls4(F(c2) * w * w, p) in adm]
                if len(surv) < before:
                    killers.append((p, before, len(surv), sorted(adm)))
                    if verbose: print(f"    class {(c1,c2)} good p={p}: Adm_p = {sorted(adm)} ; w survivors {before} -> {len(surv)}: {surv if len(surv) <= 8 else '...'}")
                if not surv: break
        results[(c1, c2)] = (surv, log, killers)
        print(f"  RESULT t={t} shadow {(c1,c2)}: mu_4-layer survivors w = {surv}  (bad-prime chain {log}; good-prime killers {[(k[0],k[1],k[2]) for k in killers]})")
    return results

# ---------------------------------------------------------------- end-to-end CONTROL: the boundary points must survive
def boundary_control(t, verbose=True):
    """Run the mu_4 sieve on the four BOUNDARY shadows and check that the explicit M-classes of the 16 boundary points
    survive at every place.  Exact M-values: lam=-1 (rho = +-(1-2u)): M = -8u, -32u^3 ; lam=eta (alpha=0): M = -k^2 ;
    lam=1: sheet -k gives 8uk^2, sheet +k is in the support and has the inverse class ; lam=inf: trivial class."""
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b; k = 1 + 2 * u
    S = bad_primes(u)
    def wof(m, c2):
        """the positive squarefree S-unit w with m = c2 w^2 * 4th power (m rational)"""
        q = F(m) / c2; assert q > 0
        w = 1
        for p in S:
            if vp(q, p) % 4 in (2,): w *= p
            elif vp(q, p) % 4 in (1, 3): raise AssertionError((m, c2, p))
        # unit part must be a square times 4th power: check rational square-class of q / w^2
        assert sqfree_class(q / (w * w)) == 1, (m, c2, w, sqfree_class(q / (w * w)))
        return w
    bnd = {(sqfree_class(2), sqfree_class(-2 * u)): [-8 * u, -32 * u ** 3],
           (1, -1): [-k * k],
           (sqfree_class(2), sqfree_class(2 * u)): [8 * u * k * k],
           (1, 1): [F(1)]}
    expect = {key: sorted({wof(m, key[1]) for m in ms}) for key, ms in bnd.items()}
    if verbose: print(f"  CONTROL t={t}: expected boundary w's: {expect}")
    res = mu4_sieve(t, extra=list(bnd.keys()), verbose=False)
    ok = True
    for key, (surv, log, killers) in res.items():
        for w in expect[key]:
            if w not in surv: ok = False; print(f"  CONTROL FAILURE t={t} shadow {key}: boundary w={w} not among survivors {surv}")
        # the +k sheet at lam=1 has the inverse class: w is the same (m and 1/m have the same w up to 4th powers? no:
        # 1/(c2 w^2) = c2 w^2 / (c2 w^2)^2 -> same w).  So nothing extra to check.
    print(f"  CONTROL t={t}: {'PASSED' if ok else 'FAILED'}; survivors {{shadow: w}} = {{k: v[0] for k, v in res.items()}}")
    return ok

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "--control":
    for t in sys.argv[2:]: boundary_control(F(t))
    sys.exit(0)

if __name__ == "__main__":
    for t in sys.argv[1:] or ["4/9"]:
        mu4_sieve(F(t))
