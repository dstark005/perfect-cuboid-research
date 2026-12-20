"""Isomorphism E_Weier(Y^2=X^3+a2X^2+a4X+a6) -> C_quartic(v^2=c4u^4+c2u^2+c0) for (5,2).
Pole orders: u~pole1 => u=(Y+pX+q)/X.  v~pole2, v~+/-580 u^2 => v=(580 Y^2+sXY+tX^2+rX+w)/X^2.
Solve v^2 - F(u) = 0 in Q(X,Y)/(Y^2-cubic). Verify by exact substitution.
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
a2,a4,a6 = -502076,353085440000,-177275725373440000
s4 = 580   # sqrt(c4)
X = sp.symbols('X'); Y = sp.Symbol('Y')
cubic = X**3 + a2*X**2 + a4*X + a6
F = lambda f: c4*f**4 + c2*f**2 + c0
p,q,s,t,r,w = sp.symbols('p q s t r w')
u = (Y + p*X + q)/X
v = (s4*Y**2 + s*X*Y + t*X**2 + r*X + w)/X**2
expr = sp.together(v**2 - F(u))
num = sp.expand(sp.numer(expr))
# reduce num mod (Y^2 - cubic): replace Y^2 -> cubic, Y^3 -> Y*cubic, ...
def red(e):
    e = sp.expand(e)
    # collect by power of Y
    out = sp.sympify(0)
    for m in range(0, 12):
        try: cm = sp.Poly(e, Y).nth(m)
        except Exception: cm = 0
        if cm == 0: continue
        if m % 2 == 0:
            out += cm * cubic**(m//2)
        else:
            out += cm * cubic**((m-1)//2) * Y
    return sp.expand(out)
rednum = red(num)
# rednum = R0(X) + R1(X)*Y. Must be identically 0.
R1 = sp.simplify(sp.Poly(rednum, Y).nth(1))
R0 = sp.simplify(sp.Poly(rednum, Y).nth(0))
eqs = list(sp.Poly(R0, X).all_coeffs()) + list(sp.Poly(R1, X).all_coeffs())
print("equations:", len(eqs))
sol = sp.solve(eqs, [p,q,s,t,r,w], dict=True)
print("solutions:", len(sol))
for so in sol:
    uu = sp.simplify(u.subs(so)); vv = sp.simplify(v.subs(so))
    print("u(X,Y) =", uu)
    print("v(X,Y) =", vv)
    print("---")
