#!/usr/bin/env python3
"""e23_sel2.py -- exact 2-Selmer group of E_23: Y^2 = X(X+1)(X+4u^2) by local 2-descent (ball subdivision, same machinery as
al_shadow.py).  Coordinates (d1, d2) = ([X], [X+1]) in (Q(S,2))^2; the local image at p is {([X],[X+1]) : (X,Y) in E(Q_p)}
with leading coefficients at the branch points 0, -1, -4u^2, infinity.  Also returns the refined set of w_M multipliers
{ |sqfree(d1)| : (d1,d2) in Sel2 } for the Sel^4(E_23) M-image (M(iota(eta)) = d1(eta)^2 mod fourth powers).
usage: e23_sel2.py t
"""
import sys
from fractions import Fraction as F
sys.path.insert(0, __import__('os').path.dirname(__file__))
from al_shadow import vp, legendre, unit_mod, is_square_p, cls_p, cls_real, RF, leading, bad_primes, sqfree_class, unit_part

def local_image_p_gen(e1, e2, p, maxdepth=60):
    """image of the 2-descent map on E(Q_p), E: y^2 = x(x-e1)(x-e2), as a set of (cls_p(x), cls_p(x-e1))"""
    e1 = F(e1); e2 = F(e2); image = set()
    for chart in ('A', 'B'):
        if chart == 'A':   # X finite
            f = RF([0, e1 * e2, -(e1 + e2), 1], [1]); g1 = RF([0, 1], [1]); g2 = RF([-e1, 1], [1])
            roots = {F(0): 'f', e1: 'f', e2: 'f'}
            fs = {'f': f, 'g1': g1, 'g2': g2}
            in_roots = [r for r in roots if r == 0 or vp(r, p) >= 0]
            start = [(F(c), 0) for c in range(p)]
        else:              # x = 1/w:  f = (1-e1 w)(1-e2 w)/w^3,  x = 1/w,  x-e1 = (1-e1 w)/w
            f = RF([1, -(e1 + e2), e1 * e2], [0, 0, 0, 1]); g1 = RF([1], [0, 1]); g2 = RF([1, -e1], [0, 1])
            roots = {F(0): 'f'}
            for r in (e1, e2):
                if vp(1 / r, p) >= 1: roots[1 / r] = 'f'
            fs = {'f': f, 'g1': g1, 'g2': g2}
            in_roots = list(roots.keys())
            start = [(F(0), 1)]
        stack = list(start)
        while stack:
            c, n = stack.pop(); h = F(p) ** n
            if n > maxdepth: raise RuntimeError("depth")
            inside = [r for r in in_roots if r == c or vp(r - c, p) >= n]
            def subdivide():
                for j in range(p):
                    cj = c + j * h
                    rr = [r for r in in_roots if r == cj or vp(r - cj, p) >= n + 1]
                    stack.append((rr[0] if rr else cj, n + 1))
            if len(inside) > 1 or (len(inside) == 1 and inside[0] != c): subdivide(); continue
            info = {}; ok = True
            for name, rf in fs.items():
                LN = leading(rf.N, c, h, p); LD = leading(rf.D, c, h, p)
                if LN is None or LD is None or not (LN[2] and LD[2]): ok = False; break
                info[name] = (LN[0] - LD[0], LN[1] / LD[1])
            if not ok: subdivide(); continue
            if inside:
                mf, cf = info['f']; assert mf % 2 == 1
                # points exist on the ball (f = cf (hT)^mf (1+O), the branch function: hT in cf^{-mf} squares) -> always
                def clsg(name):
                    m, cg = info[name]; return cls_p(cg * cf ** (m % 2), p) if m % 2 else cls_p(cg, p)
                image.add((clsg('g1'), clsg('g2')))
            else:
                assert all(info[nm][0] == 0 for nm in info)
                if is_square_p(info['f'][1], p):
                    image.add((cls_p(info['g1'][1], p), cls_p(info['g2'][1], p)))
    return image

def local_image_p(u, p, maxdepth=60):
    u = F(u); return local_image_p_gen(F(-1), -4 * u * u, p, maxdepth)

def sel2_gen(e1, e2, S, real_image, verbose=True, label=''):
    e1 = F(e1); e2 = F(e2)
    gens = [-1] + S; Q = []
    for mask in range(1 << len(gens)):
        v = 1
        for i, g in enumerate(gens):
            if mask >> i & 1: v *= g
        Q.append(v)
    cand = [(d1, d2) for d1 in Q for d2 in Q]
    cand = [(d1, d2) for (d1, d2) in cand if (cls_real(d1), cls_real(d2)) in real_image]
    for p in S:
        img = local_image_p_gen(e1, e2, p)
        cand = [(d1, d2) for (d1, d2) in cand if (cls_p(d1, p), cls_p(d2, p)) in img]
        if verbose: print(f"  p={p}: |Im|={len(img)} survivors {len(cand)}")
    if verbose: print(f"  Sel2({label}): {len(cand)} elements (dim {len(cand).bit_length()-1}): {sorted(cand)}")
    mult = sorted({abs(sqfree_class(d1)) for (d1, d2) in cand})
    if verbose: print(f"  first-coordinate squarefree multipliers: {mult}")
    return cand, mult

def real_image_of(e1, e2):
    """real 2-descent image for y^2 = x(x-e1)(x-e2): sample x over the real locus"""
    pts = set(); rs = sorted([F(0), F(e1), F(e2)])
    xs = [rs[0] - 1, (rs[0] + rs[1]) / 2, (rs[1] + rs[2]) / 2, rs[2] + 1]
    for x in xs:
        if x * (x - e1) * (x - e2) > 0: pts.add((cls_real(x), cls_real(x - e1)))
    for r in rs:   # branch points: leading coefficients
        d = (r - F(0)) * (r - e1) * (r - e2)  # zero; use derivative sign convention: x - r ~ (1/f'(r)) s^2
        fp = 1
        for q in (F(0), e1, e2):
            if q != r: fp *= (r - q)
        # x = r + s^2/fp -> classes of x, x-e1 at the branch point
        vals = []
        for g in (F(0), e1):
            if r == g: vals.append(cls_real(1 / fp))
            else: vals.append(cls_real(r - g))
        pts.add(tuple(vals))
    return pts

def sel2(t, verbose=True):
    """Sel2(E_23) at fibre t (coordinates ([X],[X+1]))"""
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b
    S = bad_primes(u); e1 = F(-1); e2 = -4 * u * u
    return sel2_gen(e1, e2, S, real_image_of(e1, e2), verbose, label=f'E_23 t={t}')

def sel2_E12(t, verbose=True):
    """Sel2(E_12): y^2 = x(x-(1+2u))(x-(1-2u)), coordinates ([x],[x-(1+2u)])"""
    t = F(t); a = (1 - t * t) / (1 + t * t); b = 2 * t / (1 + t * t); u = a * b
    S = bad_primes(u); e1 = 1 + 2 * u; e2 = 1 - 2 * u
    return sel2_gen(e1, e2, S, real_image_of(e1, e2), verbose, label=f'E_12 t={t}')

if __name__ == "__main__":
    for t in sys.argv[1:] or ["3/10"]:
        sel2(F(t)); sel2_E12(F(t))
