"""h2_certlib.py -- shared machinery of the all-order certificates (h2_cylcert2.py, h2_capcert2.py)."""
import sys, os, hashlib
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
from h2_bianchi import bianchi_sextic
from local_states import silverman_local_height
from pseries_cert import BSeries, dominance, BIG, _prune

class Ctx:
    def __init__(self, m, n, q, maxdepth=40, ORD=10, extra_prec=60):
        self.m, self.n, self.q = m, n, Integer(q); q = self.q
        f, Q = bianchi_sextic(m, n); self.f = f; a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]; self.a0, self.a2, self.a4, self.a6 = a0, a2, a4, a6
        R0 = f.parent(); xx = R0.gen(); self.fstar = a6 + a4*xx**2 + a2*xx**4 + a0*xx**6
        self.E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); self.E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
        self.E1m, self.E2m = self.E1.minimal_model(), self.E2.minimal_model(); self.ph1, self.ph2 = self.E1.isomorphism_to(self.E1m), self.E2.isomorphism_to(self.E2m)
        self.N1, self.N2 = self.E1m.discriminant().valuation(q), self.E2m.discriminant().valuation(q)
        self.PREC = maxdepth + extra_prec; self.K = Qp(q, self.PREC); self.ORD = ORD; self.NEED = 3 if q == 2 else 1
        self.ROOTS = {}
        for chart, g in (('z', f), ('inf', self.fstar)):
            gK = g.change_ring(self.K); rts = [r for r, mult in gK.roots() if mult == 1]; h = gK
            for r in rts: h = h // (gK.parent().gen() - r)
            h = h / h.leading_coefficient(); self.ROOTS[chart] = (rts, h)
            assert h.degree() + len(rts) == 6, "factorisation degree mismatch"
    def g(self, chart): return self.f if chart == 'z' else self.fstar
    def transport(self, Em, ph, X, Y):
        K = self.K; u, r_, s_, t_ = [K(c) for c in ph.tuple()]
        xm = (X - r_)*(1/u**2); ym = (Y - xm*(s_*u**2) - t_)*(1/u**3)
        a1, a2_, a3, a4_, a6_ = [K(c) for c in Em.a_invariants()]; b2, b4, b6, b8 = [K(c) for c in Em.b_invariants()]
        return xm, ym, xm**2*3 + xm*(2*a2_) + a4_ - ym*a1, ym*2 + xm*a1 + a3, xm**4*3 + xm**3*b2 + xm**2*(3*b4) + xm*(3*b6) + b8
    def lam_const(self, Em, N, xm, ym, A, B, C):
        """(certified constant Sage-normalised lambda on the unit disc, reason)"""
        q = self.q; v0, t0 = dominance(xm)
        if v0 < 0: return (-v0, None) if v0 < t0 else (None, f"v(xm)={v0} tail {t0}")
        vA, tA = dominance(A); vB, tB = dominance(B)
        if (vA <= 0 and vA < tA) or (vB <= 0 and vB < tB): return (QQ(0), None)
        if not (vA >= 1 and tA >= 1 and vB >= 1 and tB >= 1): return (None, f"branch: v(A)={vA}/{tA} v(B)={vB}/{tB}")
        if Em.has_multiplicative_reduction(q):
            if vB >= N/2 and tB >= N/2: al = QQ(1)/2
            elif vB < tB: al = QQ(vB)/N if vB < N/2 else QQ(1)/2
            else: return (None, f"mult v(B)={vB} tail {tB}")
            return (2*(-al*(1-al)*N/2 + QQ(N)/12) - QQ(N)/6, None)
        vC, tC = dominance(C)
        if not (vB < tB and vC < tC): return (None, f"add v(B)={vB}/{tB} v(C)={vC}/{tC}")
        sil = (-QQ(vB)/3 + QQ(N)/12) if vC >= 3*vB else (-QQ(vC)/8 + QQ(N)/12)
        return (2*sil - QQ(N)/6, None)
    def targets(self, chart, xT, y):
        """[(Em, ph, N, X, Y)] for the two quotients; xT = chart coordinate series"""
        a0, a6 = self.a0, self.a6; xinv = xT.inverse()
        if chart == 'z': return [(self.E1m, self.ph1, self.N1, xT**2*a6, y*a6), (self.E2m, self.ph2, self.N2, xinv**2*a0, y*xinv**3*a0)]
        return [(self.E2m, self.ph2, self.N2, xT**2*a0, y*a0), (self.E1m, self.ph1, self.N1, xinv**2*a6, y*xinv**3*a6)]
    def sqrt_factorwise(self, chart, x0, j):
        """y = sqrt(g(x0 + q^j t)) as a BSeries with all-order bounds, built factor-wise; None + reason if not decided"""
        K, q, ORD, NEED = self.K, self.q, self.ORD, self.NEED; g = self.g(chart); rts, hpoly = self.ROOTS[chart]
        T = BSeries.var(K, ORD, q**j); xT = BSeries.const(K, ORD, x0) + T; g0 = K(g(x0))
        if g0 == 0 or not g0.is_square(): return None, None, "constant term not a nonzero square"
        y = BSeries.const(K, ORD, 1); const = K(1)
        for r in rts:
            d0 = x0 - r
            if d0 == 0 or d0.valuation() > j - NEED: return None, None, f"root within q^-{j-NEED} of the centre (undecided)"
            eps = BSeries(K, ORD, [K(0), K(q)**j/d0], [(0, j - d0.valuation())]); const *= d0
            y = y * eps.sqrt_of_one_plus(NEED)
        hT = xT.poly([K(c) for c in hpoly.list()]); h0, Hh = hT.unit_part()
        if Hh.n1_bound() < NEED: return None, None, f"root-free part not decided (n1={Hh.n1_bound()} < {NEED})"
        y = y * Hh.sqrt_of_one_plus(NEED); const *= h0 * K(g.leading_coefficient())
        assert const.is_square() and (const - g0).valuation() >= min(const.valuation(), g0.valuation()) + 5, "factorisation mismatch"
        return xT, y * const.sqrt(), None
    def certify_cylinder(self, chart, x0, j):
        """all-order constancy of the state on x0 + q^j Z_q (chart coordinate); returns (certified state or None, reason)"""
        K = self.K; x0 = K(x0)
        if x0.valuation() >= j: return None, "v(x) not constant on the cylinder"
        xT, y, reason = self.sqrt_factorwise(chart, x0, j)
        if reason: return None, reason
        lams = []
        for Em, ph, N, X, Y in self.targets(chart, xT, y):
            lam, r = self.lam_const(Em, N, *self.transport(Em, ph, X, Y))
            if r: return None, r
            lams.append(lam)
        st = -lams[0] + lams[1] - 2*x0.valuation()
        return (st if chart == 'z' else -st), None
    def lam_min(self, Em, ph, X, Y, N):
        u, r_, s_, t_ = ph.tuple(); xm = (X - r_)/u**2; ym = (Y - s_*u**2*xm - t_)/u**3
        return 2*silverman_local_height(Em, xm, ym, self.q) - QQ(N)/6
    def state_at(self, chart, s):
        a0, a6 = self.a0, self.a6; gv = self.g(chart)(s); y = gv.sqrt()
        if chart == 'z': x = s; return -self.lam_min(self.E1m, self.ph1, a6*x**2, a6*y, self.N1) + self.lam_min(self.E2m, self.ph2, a0/x**2, a0*y/x**3, self.N2) - 2*x.valuation()
        return -(-self.lam_min(self.E2m, self.ph2, a0*s**2, a0*y, self.N2) + self.lam_min(self.E1m, self.ph1, a6/s**2, a6*y/s**3, self.N1) - 2*s.valuation())
def source_hash(*files):
    h = hashlib.sha256()
    for fn in files: h.update(open(fn, "rb").read())
    return h.hexdigest()[:16]
