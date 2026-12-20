"""Clean check: M(X) = 1160^4 (X-d)^4 F(u) is a perfect square in Q[X]
where u = Y/(1160(X-d)). This is the certificate that u is a valid quartic coordinate.
"""
import sympy as sp
from math import isqrt
c4,c2,c0 = 336400,-502076,-262400
d=502076
a2,a4,a6 = -502076, 353085440000, -177275725373440000
X = sp.symbols('X')
cubic = X**3 + a2*X**2 + a4*X + a6
M = sp.expand(c4*cubic**2 + c2*1160**2*cubic*(X-d)**2 + c0*1160**4*(X-d)**4)
# content
P = sp.Poly(M, X)
content = P.content()
print("content(M) =", content, "  perfect square in Z?", isqrt(content)**2==content, "  sqrt =", isqrt(content) if isqrt(content)**2==content else "N/A")
# primitive part
prim = P.primitive()[0]
fac = sp.factor_list(prim)
mults = [m for (f,m) in fac[1]]
print("nonconstant factor multiplicities:", mults, " all even?", all(m%2==0 for m in mults))
if all(m%2==0 for m in mults) and isqrt(content)**2==content:
    # sqrt(M) = sqrt(content) * prod(f^{m/2})  ... but careful with leading sign
    sc = isqrt(content)
    S = sc * sp.expand(sp.prod(f**(m//2) for (f,m) in fac[1]))
    # fix sign so S^2 == M
    if sp.expand(S**2 - M) != 0:
        S = -S
    print("S(X) =", sp.expand(S))
    print("S^2 == M exactly?", sp.expand(S**2 - M)==0)
    # v(P) = S(X(P)) / (1160^2 (X-d)^2). Check on torsion.
    def v_of(Xp, sign):
        return sp.nsimplify(S.subs(X, Xp) / (1160**2*(Xp-d)**2))
    print("v(G8) at X=644960:", v_of(644960, +1), " (expect +-1764)")
    print("v(G4) at X=1280000:", v_of(1280000, +1), " (expect 0)")
