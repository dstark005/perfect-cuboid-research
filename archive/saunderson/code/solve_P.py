import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076
X=sp.symbols('X'); Y=sp.Symbol('Y')
P=sp.symbols('P')
D=X-d
P1=P*X - P*d     # = P*(X-d)
# u = Y/(X-d) + P  (k=1).  v = (580Y^2 + bY + g)/(X-d)^2.
b = 1160*P1
g = (672800*P1**2 - 502076*D**2)/1160
# Y0 constraint: g^2 = c4*P1^4 + c2*P1^2*D^2 + c0*D^4
RHS = c4*P1**4 + c2*P1**2*D**2 + c0*D**4
eq = sp.expand(g**2 - RHS)
eq = sp.simplify(eq)
# collect as polynomial in X; each coeff is a polynomial in P.
poly = sp.Poly(sp.expand(eq), X)
coefs = [sp.expand(c) for c in poly.coeffs()]
print("num nonzero coeffs in P:", len(coefs))
for i,c in enumerate(coefs):
    print(f" c{i}: degP={sp.degree(c,P)}")
# Solve: take the highest-degree-in-P one (it's a polynomial in P).
sol = sp.solve(coefs, [P], dict=True)
print("solutions:", len(sol))
for s in sol:
    print("   P =", s.get(P))
