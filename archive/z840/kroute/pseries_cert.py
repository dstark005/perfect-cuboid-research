"""pseries_cert.py -- q-adic power series with ALL-ORDER lower bounds on their coefficients (C183 item 1), version 3.
A BSeries holds the truncated series c_0 + c_1 T + ... + c_ORD T^ORD (exact to the working precision) and a BOUND LIST
[(alpha_1, beta_1), ...] meaning:  v(c_n) >= min_i (alpha_i + beta_i * n)  for EVERY n >= 1 (tail included), beta_i >= 0.
(v(c_0) is read off exactly.)  Rules (all ultrametric):
  sum: union of the lists;  scalar c: alpha += v(c);  product (a0 + A)(b0 + B) = a0 b0 + a0 B + b0 A + AB:
      pairs {(v(a0) + aB, bB)} u {(v(b0) + aA, bA)} u {(aA + aB + |bA - bB|, min(bA, bB))}  (in AB both indices are >= 1, so
      bA i + bB (n-i) >= min(bA,bB) n + |bA - bB|);
  sqrt(1 + H) and (1 + H)^-1 for H with c_0 = 0: coefficient n of H^k vanishes for n < k and is bounded by k*alpha + beta*n for n >= k
      (product rule), so sum_k b_k H^k has v(c_n) >= min_{1<=k<=n} v(b_k) + k*alpha_H(pair) + beta*n; with v(b_k) >= 0 (odd q, and for
      the geometric series) or >= 1 - 2k (binomial(1/2,k) at q = 2) this is >= min over pairs of min(alpha + beta n, [1-2n]_q=2 + n(alpha + beta)),
      i.e. the bound list {(alpha, beta)} u {(1 if q=2 else 0, alpha + beta - (2 if q=2 else 0))}; CONVERGENCE/decidedness of the square
      class needs alpha + beta >= NEED for every pair (the n = 1 coefficient bound), which is exactly factor-wise decidedness.
Dominance on the disc: v(c_0) < min( min_{1<=n<=ORD} v(c_n), min_i alpha_i + beta_i (ORD+1) )  proves v(h(t)) = v(c_0) for all t in Z_q."""
from sage.all import *
BIG = 10**6
def _prune(pairs):
    out = []
    for a, b in sorted(set((QQ(a), QQ(b)) for a, b in pairs)):
        if any(a2 <= a and b2 <= b for a2, b2 in out): continue
        out.append((a, b))
    return out
class BSeries:
    def __init__(self, K, ORD, coeffs, bounds):
        self.K = K; self.ORD = ORD; self.c = list(coeffs)[:ORD + 1]
        while len(self.c) < ORD + 1: self.c.append(K(0))
        self.bnd = _prune(bounds)
    @staticmethod
    def const(K, ORD, a):
        return BSeries(K, ORD, [K(a)], [(BIG, 0)])
    @staticmethod
    def var(K, ORD, scale):
        s = K(scale); return BSeries(K, ORD, [K(0), s], [(0, s.valuation())])       # v(c_1) = v(scale) = 0 + beta*1; c_n = 0 for n >= 2
    def val(self, k): return self.c[k].valuation() if self.c[k] != 0 else BIG
    def v0(self): return self.val(0)
    def _lift(self, o): return o if isinstance(o, BSeries) else BSeries.const(self.K, self.ORD, o)
    def __add__(self, o):
        o = self._lift(o); return BSeries(self.K, self.ORD, [a + b for a, b in zip(self.c, o.c)], self.bnd + o.bnd)
    __radd__ = __add__
    def __neg__(self): return BSeries(self.K, self.ORD, [-a for a in self.c], self.bnd)
    def __sub__(self, o): return self + (-self._lift(o))
    def __rsub__(self, o): return self._lift(o) - self
    def __mul__(self, o):
        o = self._lift(o); N = self.ORD + 1; out = [self.K(0)]*N
        for i, a in enumerate(self.c):
            if a == 0: continue
            for j, b in enumerate(o.c):
                if i + j >= N: break
                out[i + j] += a*b
        va, vb = self.v0(), o.v0(); pairs = []
        for aB, bB in o.bnd: pairs.append((va + aB, bB))
        for aA, bA in self.bnd: pairs.append((vb + aA, bA))
        for aA, bA in self.bnd:
            for aB, bB in o.bnd: pairs.append((aA + aB + abs(bA - bB), min(bA, bB)))   # both indices >= 1 in A*B: gains (b_max - b_min)
        return BSeries(self.K, self.ORD, out, pairs)
    __rmul__ = __mul__
    def __pow__(self, k):
        r = BSeries.const(self.K, self.ORD, 1)
        for _ in range(k): r = r*self
        return r
    def poly(self, coeffs):
        r = BSeries.const(self.K, self.ORD, 0); pw = BSeries.const(self.K, self.ORD, 1)
        for a in coeffs: r = r + pw*self.K(a); pw = pw*self
        return r
    def n1_bound(self):
        """certified lower bound of v(c_n) for all n >= 1"""
        return min(a + b for a, b in self.bnd)
    def unit_part(self):
        a = self.c[0]; assert a != 0, "zero constant term"; va = a.valuation()
        return a, BSeries(self.K, self.ORD, [self.K(0)] + [x/a for x in self.c[1:]], [(al - va, be) for al, be in self.bnd])
    def _series_of_one_plus(self, coeff_fn, vb_fn):
        """sum_k b_k self^k for self with c_0 = 0; vb_fn(k) = lower bound of v(b_k)"""
        S = BSeries.const(self.K, self.ORD, 1); term = BSeries.const(self.K, self.ORD, 1)
        for k in range(1, self.ORD + 1):
            term = term*self; S = S + term*self.K(coeff_fn(k))
        pairs = []
        for al, be in self.bnd:
            pairs.append((al + vb_fn(1), be))                                   # k = 1 dominant
            pairs.append((vb_fn(1) + 0, al + be + vb_fn(2) - vb_fn(1)))           # placeholder replaced below
        # exact treatment: v(c_n) >= min_{1<=k<=n} vb(k) + k*al + be*n  with vb(k) = 0 (odd) or 1-2k (q=2): the minimum over k is at k=1 or k=n
        q = self.K.prime(); pairs = []
        for al, be in self.bnd:
            pairs.append((vb_fn(1) + al, be))
            pairs.append(((1 if (q == 2 and vb_fn(2) < 0) else 0), al + be - (2 if (q == 2 and vb_fn(2) < 0) else 0)))
        S.bnd = _prune(pairs); return S
    def sqrt_of_one_plus(self, need):
        assert self.c[0] == 0 and self.n1_bound() >= need, ("sqrt: square class not decided", self.n1_bound(), need)
        q = self.K.prime()
        def coeff(k):
            b = QQ(1)
            for i in range(1, k + 1): b = b*(QQ(1)/2 - (i - 1))/i
            return b
        return self._series_of_one_plus(coeff, (lambda k: 0) if q != 2 else (lambda k: 1 - 2*k))
    def inv_of_one_plus(self):
        assert self.c[0] == 0 and self.n1_bound() >= 1, ("inverse: not contractive", self.n1_bound())
        return self._series_of_one_plus(lambda k: (-1)**k, lambda k: 0)
    def inverse(self):
        a, H = self.unit_part(); return H.inv_of_one_plus()*(1/a)
def dominance(h):
    v0 = h.v0(); tail = min(min(h.val(k) for k in range(1, h.ORD + 1)), min(a + b*(h.ORD + 1) for a, b in h.bnd))
    return v0, tail
