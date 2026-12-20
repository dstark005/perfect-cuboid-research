#!/usr/bin/env python3
"""al_mu4h.py -- JOINT (M, h) order-4 layer of the covering Selmer set of the K_full-cover of C_u over a shadow class.
M = 2u(alpha nu - k lam)^2/lam (mu_4 coordinate, al_mu4.py) and the Delta-cover function of 7o.206
      h = A * B,   A = (alpha - a0)/(alpha + a0),  B = (nu + a0 lam)/(nu - a0 lam),   a0 = a - b  (a0^2 = 1 - 2u),
div h = 4 Delta, h = lam mod squares.  Sheets (s_alpha, s_nu): h = A^{s_alpha} B^{s_nu}, M-sheet = s_alpha s_nu.
Each of M, A, B is a two-sheet quadratic quantity Q_+- = (S_Q +- rho_Q)/2 with rational S_Q, rho_Q^2 = R_Q rational and
Q_+ Q_- a FOURTH POWER (M_+M_- = (2u(lam-1))^4, A_+A_- = B_+B_- = 1):
   S_M = 4u[(lam+2u)(1+2u lam) + k^2 lam],  rho_M = -8uk alpha nu
   S_A = 2(1+u(lam-1))/(u(lam+1)),         rho_A = -2 a0 alpha/(u(lam+1))
   S_B = 2((1-u)lam+u)/(u(lam+1)),         rho_B =  2 a0 nu/(u(lam+1))
Global candidates over a shadow (c1,c2):  M = c2 w^2,  h = c2 (2u) w'^2  (mod 4th powers), w, w' positive squarefree S-units.
Local joint images are computed exactly (ball subdivision, Hensel roots, dominance margins; F_p enumeration + branch discs
at good p = 1 mod 4 up to the Weil bound 4*65^2 = 16900 of the joint twist (genus 65)).
usage: al_mu4h.py t [t ...]  |  al_mu4h.py --control t
"""
import sys, math
from fractions import Fraction as F
sys.path.insert(0, __import__('os').path.dirname(__file__))
from al_shadow import (vp, unit_part, legendre, unit_mod, is_square_p, cls_p, RF, pshift, peval, leading,
                       curve_functions, bad_primes, sqfree_class, run as shadow_run)
from al_mu4 import (cls4, cls4_unit, c4mul, c4inv, c4pow, square_classes4, sqrt_mod_p, padic_sqrt, lead_eps, primes)

PMAX_GOOD = 16900

# ---------------------------------------------------------------- p-adic numbers as (val, unit mod p^N)
class Pad:
    __slots__ = ('v', 'u', 'p', 'N')
    def __init__(self, v, u, p, N): self.v = v; self.u = u % (p ** N); self.p = p; self.N = N
    @staticmethod
    def of(x, p, N):
        x = F(x)
        if x == 0: return Pad(10 ** 9, 0, p, N)
        return Pad(vp(x, p), unit_mod(unit_part(x, p), p ** N), p, N)
    def mul(self, o): return Pad(self.v + o.v, self.u * o.u, self.p, self.N)
    def inv(self): return Pad(-self.v, pow(self.u, -1, self.p ** self.N), self.p, self.N)
    def neg(self): return Pad(self.v, -self.u, self.p, self.N)
    def add(self, o):
        p, N, M = self.p, self.N, self.p ** self.N
        if self.v >= 10 ** 8: return o
        if o.v >= 10 ** 8: return self
        e = min(self.v, o.v)
        s = (self.u * pow(p, self.v - e, M) + o.u * pow(p, o.v - e, M)) % M
        if s == 0: return Pad(10 ** 9, 0, p, N)
        vv = 0
        while s % p == 0: s //= p; vv += 1
        return Pad(e + vv, s, p, N)
    def cls(self):
        p = self.p
        return (self.v % 4, cls4_unit(self.u % (16 if p == 2 else p), p))
    def eq(self, o, prec):
        d = self.add(o.neg()); return d.v >= min(self.v, o.v) + prec

def psqrt(x, p, N):
    """Pad square root of a nonzero square Fraction (one of the two roots)"""
    a, s = padic_sqrt(F(x), p, N); return Pad(a, s, p, N)

# ---------------------------------------------------------------- S and R of the three quadratic quantities, both charts
def quad_functions(u, chart):
    u = F(u); k = 1 + 2 * u; a02 = 1 - 2 * u
    if chart == 'A':
        SM = RF([8 * u * u, 4 * u * (1 + 4 * u * u + k * k), 8 * u * u], [1])
        RM = RF([0, 128 * u ** 3 * k * k, 64 * u * u * k * k * (1 + 4 * u * u), 128 * u ** 3 * k * k], [1])
        SA = RF([2 * (1 - u), 2 * u], [u, u]);            RA = RF([4 * a02, 8 * a02 * u], [u * u, 2 * u * u, u * u])
        SB = RF([2 * u, 2 * (1 - u)], [u, u]);            RB = RF([0, 8 * a02 * u, 4 * a02], [u * u, 2 * u * u, u * u])
    else:   # w = 1/lam
        SM = RF([8 * u * u, 4 * u * (1 + 4 * u * u + k * k), 8 * u * u], [0, 0, 1])
        RM = RF([128 * u ** 3 * k * k, 64 * u * u * k * k * (1 + 4 * u * u), 128 * u ** 3 * k * k], [0, 0, 0, 1])
        SA = RF([2 * u, 2 * (1 - u)], [u, u]);            RA = RF([0, 8 * a02 * u, 4 * a02], [u * u, 2 * u * u, u * u])
        SB = RF([2 * (1 - u), 2 * u], [u, u]);            RB = RF([4 * a02, 8 * a02 * u], [u * u, 2 * u * u, u * u])
    return {'M': (SM, RM), 'A': (SA, RA), 'B': (SB, RB)}

def sheet_roots(u, chart, c, p, N):
    """alpha_c, nu_c (Pad) at the centre c (finite nonzero required by the caller), same sheet convention in both charts."""
    u = F(u)
    if chart == 'A':
        lam = F(c); al = psqrt(1 + 2 * u * lam, p, N); nu = psqrt(lam * (lam + 2 * u), p, N)
    else:
        w = F(c); al = psqrt((w + 2 * u) / w, p, N); nut = psqrt(1 + 2 * u * w, p, N); nu = nut.mul(Pad.of(1 / w, p, N))
    return al, nu

def rho_plus(name, u, chart, c, al, nu, p, N):
    """rho_Q on the (+alpha,+nu) sheet as a Pad at the centre"""
    u = F(u); k = 1 + 2 * u; a0 = None
    lam = F(c) if chart == 'A' else 1 / F(c)
    if name == 'M': return Pad.of(-8 * u * k, p, N).mul(al).mul(nu)
    # a0 = a - b: a rational (given via u? no: needs a, b) -> supplied through closure in the driver
    raise RuntimeError

# ---------------------------------------------------------------- per-ball joint classes
def ball_joint(u, a0, p, chart, c, n, info, branch_name):
    """returns a set of (clsM_plus, clsA_plus, clsB_plus, flags) on the resolved ball, or None to subdivide.
    flags: for each Q whether the two sheets have the SAME class (S-dominated balls) -> sheet exponent irrelevant."""
    u = F(u); a0 = F(a0); h = F(p) ** n
    eps4 = 4 if p == 2 else 1; epsR = 5 if p == 2 else 1; v2 = 1 if p == 2 else 0
    Q = quad_functions(u, chart)
    lead = {}
    for name, (S, R) in Q.items():
        LSN = lead_eps(S.N, c, h, p, eps4); LSD = lead_eps(S.D, c, h, p, eps4)
        LRN = lead_eps(R.N, c, h, p, epsR); LRD = lead_eps(R.D, c, h, p, epsR)
        if None in (LSN, LSD, LRN, LRD): return None
        lead[name] = dict(mS=LSN[0] - LSD[0], aS=LSN[1] / LSD[1], relS=min(LSN[3], LSD[3]), domS=LSN[2] and LSD[2],
                          relSD=LSD[3], mR=LRN[0] - LRD[0], aR=LRN[1] / LRD[1], relR=min(LRN[3], LRD[3]),
                          domR=LRN[2] and LRD[2], relRD=LRD[3])
    N = 48 + 4 * n
    # sheet roots at the centre (needed for type-C quantities and for cancellation signs)
    needroots = any(lead[q]['mS'] == 0 and lead[q]['mR'] == 0 for q in ('M', 'A')) or \
                (lead['B']['mS'] == 0 and lead['B']['mR'] == 0)
    al = nu = None
    if needroots:
        lam = F(c) if chart == 'A' else (1 / F(c) if c != 0 else None)
        try:
            if chart == 'A':
                f2 = 1 + 2 * u * lam; f3 = lam * (lam + 2 * u)
                al = psqrt(f2, p, N) if f2 != 0 and vp(f2, p) % 2 == 0 else None
                nu = psqrt(f3, p, N) if f3 != 0 and vp(f3, p) % 2 == 0 else None
            else:
                w = F(c)
                f2 = (w + 2 * u) / w if w != 0 else None
                al = psqrt(f2, p, N) if f2 not in (None, 0) and vp(f2, p) % 2 == 0 else None
                g3 = 1 + 2 * u * w
                nut = psqrt(g3, p, N) if g3 != 0 and vp(g3, p) % 2 == 0 else None
                nu = nut.mul(Pad.of(1 / w, p, N)) if (nut is not None and w != 0) else None
        except AssertionError:
            return None
    lam = F(c) if chart == 'A' else None
    k = 1 + 2 * u
    def rho_of(name):
        """rho_Q,+ at the centre as Pad (finite, nonzero), or None if not computable at this centre"""
        if name == 'M':
            if al is None or nu is None: return None
            return Pad.of(-8 * u * k, p, N).mul(al).mul(nu)
        if name == 'A':
            if al is None: return None
            fac = -2 * a0 / (u * (lam + 1)) if chart == 'A' else -2 * a0 * F(c) / (u * (1 + F(c)))
            return Pad.of(fac, p, N).mul(al)
        if name == 'B':
            if chart == 'A':
                if nu is None: return None
                return Pad.of(2 * a0 / (u * (lam + 1)), p, N).mul(nu)
            # chart B: rho_B = 2 a0 nu_tilde/(u(1+w)),  nu_tilde = sqrt(1+2uw) = w nu  (same sheet convention as nu)
            g3 = 1 + 2 * u * F(c)
            if g3 == 0 or vp(g3, p) % 2: return None
            try: nt = psqrt(g3, p, N)
            except AssertionError: return None
            return Pad.of(2 * a0 / (u * (1 + F(c))), p, N).mul(nt)
    out = {}; same = {}; hT_dep = {}
    for name in ('M', 'A', 'B'):
        L = lead[name]
        if L['mS'] == 0 and L['mR'] == 0:
            if L['relSD'] < 1 or L['relRD'] < 1: return None
            if vp(L['aR'], p) % 2: return None
            rho = rho_of(name)
            if rho is None: return None
            Sc = Pad.of(L['aS'], p, N)
            Qp = Sc.add(rho).mul(Pad.of(F(1, 2), p, N)); Qm = Sc.add(rho.neg()).mul(Pad.of(F(1, 2), p, N))
            big, plus_is_big = (Qp, True) if Qp.v <= Qm.v else (Qm, False)
            if big.v >= N - 8: return None     # precision (both sheets cancel deeper than N: impossible, but be safe)
            vS = vp(L['aS'], p); a = vp(L['aR'], p) // 2
            vrho = a + L['relR'] - v2 if L['relR'] >= epsR else a + (min(L['relR'], 0) // 2)
            vvar = min(vS + L['relS'], vrho) - v2
            if vvar < big.v + eps4: return None
            cb = big.cls(); out[name] = cb if plus_is_big else c4inv(cb, p); same[name] = False; hT_dep[name] = 0
        else:
            if not (L['domS'] and L['domR']): return None
            vaS = vp(L['aS'], p); vaR = vp(L['aR'], p); mS = L['mS']; mR = L['mR']
            D = lambda j: F(vaR + mR * j, 2) - vaS - mS * j
            slope = F(mR, 2) - mS
            if slope >= 0 and D(n) >= eps4 + v2:
                # S dominates: both sheets = (aS/2)(hT)^mS (1+O)
                out[name] = cls4(L['aS'] / 2, p); same[name] = True; hT_dep[name] = mS
            elif mR == 2 * mS and L['aR'] == L['aS'] ** 2:
                # exact cancellation of leading terms on one sheet: big sheet = aS (hT)^mS (1+O); which sheet is +?
                # rho_+ leading coefficient = (prefactor) * (root value at centre); compare with aS
                if name == 'M': return None      # never happens for M at re-centred balls
                if chart != 'A': return None
                # at lam = -1: alpha_c = +-a0, nu_c = +-a0 exactly
                lamc = F(c); assert lamc == -1, (name, c)
                r = psqrt(1 + 2 * u * lamc, p, N) if name == 'A' else psqrt(lamc * (lamc + 2 * u), p, N)
                pref = (-2 * a0 / u) if name == 'A' else (2 * a0 / u)      # rho lead = pref * root / hT
                rl = Pad.of(pref / h, p, N).mul(r); aSp = Pad.of(L['aS'], p, N)      # both leading coefficients carry 1/hT
                plus_cancels = rl.add(aSp).v > aSp.v + 3
                minus_cancels = rl.add(aSp.neg()).v > aSp.v + 3
                if not (plus_cancels ^ minus_cancels): return None
                base = cls4(L['aS'], p)
                out[name] = ('lead', base, mS, not plus_cancels)   # (class of aS, hT exponent, plus_is_big)
                same[name] = False; hT_dep[name] = mS
            else:
                return None
    # assemble: enumerate hT classes if any hT dependence
    if branch_name is None and any(hT_dep[q] != 0 for q in hT_dep): return None
    if branch_name is not None and any(hT_dep[q] != 0 for q in hT_dep):
        mi, ci = info[branch_name]; assert mi % 2 == 1
        hTs = {c4mul(c4pow(cls4(ci, p), -mi, p), sq, p) for sq in square_classes4(p)}
    else:
        hTs = {(0, 1)}
    res = set()
    for hT in hTs:
        trip = []
        for name in ('M', 'A', 'B'):
            o = out[name]
            if isinstance(o, tuple) and o and o[0] == 'lead':
                _, base, m, plus_big = o
                cb = c4mul(base, c4pow(hT, m, p), p); trip.append(cb if plus_big else c4inv(cb, p))
            else:
                trip.append(c4mul(o, c4pow(hT, hT_dep[name], p), p) if hT_dep[name] else o)
        res.add((tuple(trip), (same['M'], same['A'], same['B'])))
    return res

def joint_pairs(trip_same, p):
    """(M-class, h-class) pairs over the four sheets from (clsM+, clsA+, clsB+) and the 'same' flags"""
    (cM, cA, cB), (sM, sA, sB) = trip_same
    pairs = set()
    for sa in (1, -1):
        for sn in (1, -1):
            m = cM if (sM or sa * sn == 1) else c4inv(cM, p)
            a = cA if (sA or sa == 1) else c4inv(cA, p)
            b = cB if (sB or sn == 1) else c4inv(cB, p)
            pairs.add((m, c4mul(a, b, p)))
    return pairs

def local_joint_image_p(u, a0, p, seeds=None, maxdepth=140):
    u = F(u); out = {}; stats = {'balls': 0}
    charts = seeds if seeds is not None else [('A', [(F(c), 0) for c in range(p)]), ('B', [(F(0), 1)])]
    for chart, start in charts:
        fs, roots = curve_functions(u, chart)
        in_chart_roots = [r for r in roots if (r == 0) or ((vp(r, p) >= 0) if chart == 'A' else (vp(r, p) >= 1))]
        stack = list(start)
        while stack:
            c, n = stack.pop(); h = F(p) ** n; stats['balls'] += 1
            if n > maxdepth: raise RuntimeError(f"depth exceeded at p={p} chart {chart} c={c} n={n}")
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
            J = ball_joint(u, a0, p, chart, c, n, info, bname)
            if J is None: subdivide(); continue
            s = out.setdefault(key, set())
            for ts in J: s.update(joint_pairs(ts, p))
    return out, stats

def good_prime_joint_image(u, a0, p):
    u = F(u); a0 = F(a0); um = unit_mod(u, p); a0m = unit_mod(a0, p); k = (1 + 2 * um) % p; out = {}
    inv = lambda x: pow(x, -1, p)
    eta = (-inv((2 * um) % p)) % p; m2u = (-2 * um) % p
    special = {1, p - 1, eta, 0, m2u}; e4 = (p - 1) // 4
    for lam in range(p):
        if lam in special: continue
        f1 = (lam * lam - 1) % p; f2 = (1 + 2 * um * lam) % p; f3 = (lam * (lam + 2 * um)) % p
        if legendre(f1, p) != 1 or legendre(f2, p) != 1 or legendre(f3, p) != 1: continue
        key = ((0, legendre(lam * (lam + 1) % p, p)), (0, legendre(2 * um * lam % p, p)))
        al = sqrt_mod_p(f2, p); nu = sqrt_mod_p(f3, p)
        S = 4 * um * ((lam + 2 * um) * (1 + 2 * um * lam) + k * k * lam) % p
        s = out.setdefault(key, set())
        for sa in (1, -1):
            for sn in (1, -1):
                A = (sa * al - a0m) * inv((sa * al + a0m) % p) % p
                B = (sn * nu + a0m * lam) * inv((sn * nu - a0m * lam) % p) % p
                Mv = (S - 8 * um * k * sa * al * sn * nu) * inv(2) % p
                assert Mv and A and B
                s.add(((0, pow(Mv, e4, p)), (0, pow(A * B % p, e4, p))))
    seeds = [('A', [(F(x), 1) for x in (F(1), F(-1), F(-1) / (2 * u), F(0), -2 * u)]), ('B', [(F(0), 1)])]
    img, _ = local_joint_image_p(u, a0, p, seeds=seeds)
    for key, sset in img.items(): out.setdefault(key, set()).update(sset)
    return out

def joint_sieve(t, extra=None, verbose=True):
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b; a0 = a - b
    S = bad_primes(u)
    if extra is None: cand, extra = shadow_run(t)
    print(f"\n##### JOINT (M,h) layer at t = {t}, u = {u}, a0 = {a0}, S = {S}, shadows: {extra}")
    W = []
    for mask in range(1 << len(S)):
        w = 1
        for i, q in enumerate(S):
            if mask >> i & 1: w *= q
        W.append(w)
    bad_img = {}
    for p in S:
        bad_img[p], st = local_joint_image_p(u, a0, p)
        if verbose: print(f"  p={p}: {st['balls']} balls; keys {len(bad_img[p])}")
    results = {}
    for (c1, c2) in extra:
        surv = [(w, w2) for w in W for w2 in W]; log = []
        for p in S:
            key = (cls_p(c1, p), cls_p(c2, p)); adm = bad_img[p].get(key, set())
            before = len(surv)
            surv = [(w, w2) for (w, w2) in surv if (cls4(F(c2) * w * w, p), cls4(F(c2) * 2 * u * w2 * w2, p)) in adm]
            log.append((p, before, len(surv)))
            if verbose: print(f"    {(c1,c2)} p={p}: |Adm|={len(adm)} ; pairs {before} -> {len(surv)}")
        killers = []
        if surv:
            for p in primes(PMAX_GOOD):
                if p in S or p % 4 != 1: continue
                img = good_prime_joint_image(u, a0, p)
                key = ((0, legendre(c1 % p, p)), (0, legendre(c2 % p, p))); adm = img.get(key, set())
                before = len(surv)
                surv = [(w, w2) for (w, w2) in surv if (cls4(F(c2) * w * w, p), cls4(F(c2) * 2 * u * w2 * w2, p)) in adm]
                if len(surv) < before:
                    killers.append((p, before, len(surv)))
                    if verbose: print(f"    {(c1,c2)} good p={p}: |Adm|={len(adm)} ; pairs {before} -> {len(surv)}: {surv if len(surv) <= 12 else '...'}")
                if not surv: break
        results[(c1, c2)] = (surv, log, killers)
        print(f"  JOINT RESULT t={t} shadow {(c1,c2)}: survivors (w_M, w_h) = {surv if len(surv) <= 40 else str(len(surv)) + ' pairs'}  (bad chain {log}; good killers {killers})")
    return results

def boundary_control(t):
    """exact (M,h) values at the boundary points lam = 1 and lam = eta must survive the joint sieve of their shadows"""
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b; a0 = a - b; k = 1 + 2 * u
    S = bad_primes(u)
    def wof(m, c):
        q = F(m) / c; assert q > 0; w = 1
        for p in S:
            e = vp(q, p) % 4
            if e == 2: w *= p
            elif e in (1, 3): raise AssertionError((m, c, p))
        assert sqfree_class(q / (w * w)) == 1, (m, c, w)
        return w
    pts = {}
    # lam = 1: alpha = s_a (a+b), nu = s_n (a+b); sheets with rho = -k: M = 8u k^2; support sheets (rho = +k, M = 0): the class of
    # M is the INVERSE of the 8uk^2 class (M(rho)M(-rho) = (2u(lam-1))^4), i.e. M_supp = 2u^3/k^2 * (4th power); h = 1 there.
    for sa in (1, -1):
        for sn in (1, -1):
            al = sa * (a + b); nu = sn * (a + b); lam = F(1)
            rho = al * nu; Mv = 2 * u * (rho - k * lam) ** 2 / lam
            A = (al - a0) / (al + a0); B = (nu + a0 * lam) / (nu - a0 * lam); hv = A * B
            if Mv == 0: Mv = 2 * u ** 3 / (k * k)
            pts.setdefault((sqfree_class(2), sqfree_class(2 * u)), []).append((Mv, hv))
    # lam = eta: alpha = 0, nu = +- (a^2-b^2)/(2u)
    eta = -1 / (2 * u)
    for sn in (1, -1):
        al = F(0); nu = sn * (a * a - b * b) / (2 * u); lam = eta
        assert nu * nu == lam * (lam + 2 * u)
        Mv = 2 * u * (al * nu - k * lam) ** 2 / lam; A = (al - a0) / (al + a0); B = (nu + a0 * lam) / (nu - a0 * lam)
        pts.setdefault((1, -1), []).append((Mv, A * B))
    expect = {key: sorted({(wof(m, key[1]), wof(hv, key[1] * 2 * u)) for (m, hv) in v}) for key, v in pts.items()}
    print(f"  JOINT CONTROL t={t}: expected boundary (w_M, w_h): {expect}")
    res = joint_sieve(t, extra=list(pts.keys()), verbose=False)
    ok = True
    for key, (surv, log, killers) in res.items():
        for pr in expect[key]:
            if pr not in surv: ok = False; print(f"  JOINT CONTROL FAILURE {key}: {pr} not in survivors {surv}")
    print(f"  JOINT CONTROL t={t}: {'PASSED' if ok else 'FAILED'}")
    return ok

def boundary_sweep(t):
    """joint (M,h) sieve over the four BOUNDARY shadows; a boundary shadow with more than its boundary pairs is flagged"""
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b
    bnd = [(1, 1), (1, -1), (sqfree_class(2), sqfree_class(2 * u)), (sqfree_class(2), sqfree_class(-2 * u))]
    res = joint_sieve(t, extra=bnd, verbose=False)
    for key, (surv, log, killers) in res.items():
        flag = "FLAG" if len(surv) > 2 else "ok"
        print(f"  BOUNDARY t={t} shadow {key}: {len(surv)} joint survivors {surv if len(surv) <= 8 else '...'} {flag}")

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "--boundary":
    for t in sys.argv[2:]: boundary_sweep(F(t))
    sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--control":
        for t in sys.argv[2:]: boundary_control(F(t))
    else:
        for t in sys.argv[1:] or ["3/16"]: joint_sieve(F(t))
