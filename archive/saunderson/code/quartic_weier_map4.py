"""Correct isomorphism: u has simple poles at O (Weier) AND at T2=(d,0) [the 2-torsion],
since u has simple poles at both infinity points of the quartic (P_inf^+=O, P_inf^-=T2).
So u = (Y + pX + q)/(X - d)  [degree-2 function],  v = (580Y^2 + sXY + tX^2 + rX + w)/(X-d)^2.
cubic = X^3 - d X^2 + a4 X + a6  (d = 502076 is the single rational root).
Solve v^2 = F(u) in Q(X,Y)/(Y^2 - cubic); verify by exact substitution.
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d = 502076
a4,a6 = 353085440000,-177275725373440000
# sanity: d is a root of cubic X^3 + a2X^2 + a4X + a6 with a2=-502076
a2=-502076
assert (d**3 + a2*d**2 + a4*d + a6)==0, "d not a root!"
X = sp.symbols('X'); Y = sp.Symbol('Y')
cubic = X**3 + a2*X**2 + a4*X + a6
F = lambda f: c4*f**4 + c2*f**2 + c0
p,q,s,t,r,w = sp.symbols('p q s t r w')
u = (Y + p*X + q)/(X - d)
v = (580*Y**2 + s*X*Y + t*X**2 + r*X + w)/(X - d)**2
U = Y + p*X + q              # numerator of u
V = 580*Y**2 + s*X*Y + t*X**2 + r*X + w   # numerator of v
# v^2 - F(u) = 0  <=>  V^2 - c4*U^4 - c2*U^2*(X-d)^2 - c0*(X-d)^4 = 0  (after clearing (X-d)^4)
expr = V**2 - c4*U**4 - c2*U**2*(X-d)**2 - c0*(X-d)**4
# reduce mod Y^2 = cubic
def red(e):
    e=sp.expand(e); out=sp.sympify(0)
    for m in range(0,10):
        try: cm = sp.Poly(e, Y).nth(m)
        except Exception: cm=0
        if cm==0: continue
        if m%2==0: out += cm*cubic**(m//2)
        else: out += cm*cubic**((m-1)//2)*Y
    return sp.expand(out)
re = red(expr)
R1 = sp.simplify(sp.Poly(re, Y).nth(1))
R0 = sp.simplify(sp.Poly(re, Y).nth(0))
eqs = list(sp.Poly(R0, X).all_coeffs()) + list(sp.Poly(R1, X).all_coeffs())
# filter trivially-zero
eqs = [e for e in eqs if e != 0]
print("equations:", len(eqs))
print("solving...")
sol = sp.solve(eqs, [p,q,s,t,r,w], dict=True)
print("solutions:", len(sol))
for so in sol:
    uu = sp.simplify(u.subs(so)); vv = sp.simplify(v.subs(so))
    print("u(X,Y) =", uu)
    print("v(X,Y) =", vv)
    # exact verification
    chk = red(sp.expand(vv**2 - F(uu)))
    ok = (sp.simplify(chk)==0)
    print("  VERIFY v^2-F(u)=0:", ok)
    print("  ----")
