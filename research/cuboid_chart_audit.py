"""Exact polynomial size audit for the three compressed cuboid charts.

Python 3.10+, SymPy. All printed bounds are integers or symbolic formulae.
No tower, factorial of a tower, or exponential of a tower is expanded.
"""
from fractions import Fraction
from math import comb
import sympy as sp

x, y, Z = sp.symbols("x y Z")
# U[j] is the square of coordinate j divided by r^2.
U = dict(a=x**2, b=1-x**2, d=y**2, c=1+y**2,
         p=1-x**2+y**2, q=x**2+y**2, r=sp.Integer(1))
# denominator, u,v,w,P,Q, numerator and denominator of parametrization t=n/m
ROWS = (("r", "abdpq", -3*Z-1, Z-1),
        ("q", "adbpr", Z-1, -2*Z),
        ("p", "bdaqr", Z, sp.Integer(1)))


def size(f):
    p = sp.Poly(f, x, y, Z, domain=sp.ZZ).primitive()[1]
    assert not p.is_zero
    d, norm = p.total_degree(), sum(abs(int(c)) for c in p.coeffs())
    assert d <= 8 and norm <= 2**8, (p, d, norm)
    return d, norm


def audit():
    assert len(ROWS)-1 + 6 == 8
    for h, names, n, m in ROWS:
        u, v, w, P, Q = names
        assert set(h + names + "c") == set(U)
        for zero in (U[h]-U[u]-U[v], U["c"]-U[h]-U[w],
                     U[P]-U[v]-U[w], U[Q]-U[u]-U[w],
                     U[u]*U[v]+U[w]*U["c"]-U[P]*U[Q]):
            assert sp.expand(zero) == 0
        assert sp.expand(n.diff(Z)*m-m.diff(Z)*n) != 0
        table = {j: size(U[h]*Z**2-U[j]) for j in (u, w, "c")}
        for j in ("c", P, Q):
            table[v+"+"+j] = size((U[h]*Z**2-U[v]-U[j])**2-4*U[v]*U[j])
        table["parameter"] = size(U[w]*U["c"]*(m**2-n**2)**2-4*U[u]*U[v]*n**2*m**2)
        print(h, table)
    print("form", size(U["b"]*U["p"]*U["q"]*Z**2-1))
    print("sections", size(Z-1), size(U["c"]*Z**2-U["a"]), size(U["c"]*Z**2-U["d"]))
    # A/B for the first two deleted directions. Unsquared signs are essential.
    ratios = []
    for _, _, n, m in ROWS[:2]:
        t = Fraction(int(n.coeff(Z)), int(m.coeff(Z)))
        assert t < 0 and t != -1
        ratios.append((1-t*t)/(2*t))
    assert ratios[0]*ratios[1] != 1 and ratios[0] != -ratios[1]
    print("deleted A/B", *ratios, "product", ratios[0]*ratios[1], "sum", sum(ratios))
    g = 8
    top = 10**16*(g+1)**5
    inner = 2*10**15*(g+2)**5 + 1
    assert inner < top
    print("inner seed", inner, "L seed", top, "six-level upper seed", top+1)
    # Under g=8 the comparison 15*(16L) <= L^2 holds for all L >= 240.
    # Check the small integer exponents in the outer tower comparison.
    assert 2*(2*10**9)+33 < 2*(4*10**16) and 2*(4*10**16)+3 < 10**17
    assert 2**60 > 2*10**17 and 2**10 > 60
    for l in (10**6, 10**8, 10**12):
        r = comb(l+10, 6)
        a = r*(r+2*l+(16*l)**2+20)
        W = a+(a+3)*r*(r+2)+4
        assert r < l**7 and a < 2*l**14 and W < l**32
    print("All size checks passed. Small numerical tests do not prove asymptotic inequalities.")


if __name__ == "__main__":
    audit()
