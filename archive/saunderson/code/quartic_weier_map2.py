import sympy as sp
c4, c2, c0 = 336400, -502076, -262400
a2, a4, a6 = -502076, 353085440000, -177275725373440000
X = sp.symbols('X'); Y = sp.Symbol('Y')
cubic = X**3 + a2*X**2 + a4*X + a6
F = lambda f: c4*f**4 + c2*f**2 + c0
def red(expr):
    expr=sp.expand(expr); r0=0;r1=0
    for m in range(0,9):
        cm = sp.Poly(expr, Y).nth(m)
        if cm==0: continue
        if m%2==0: r0 += cm*cubic**(m//2)
        else: r1 += cm*cubic**((m-1)//2)*Y
    return sp.expand(r0), sp.expand(r1)
# u = (P + Q Y) with P,Q linear in X  (C=1)
P = sp.symbols('p0') + sp.symbols('p1')*X
Q = sp.symbols('q0') + sp.symbols('q1')*X
u = P + Q*Y
num = sp.expand(F(u))
r0,r1 = red(num)
# need r0 = A^2 + B^2*cubic, r1 = 2AB for rational A,B.
# => r1^2 = 4 A^2 B^2 = 4 B^2 (r0 - B^2 cubic). Let B^2 = t => r1^2 = 4 t (r0 - t cubic)
# => 4 cubic t^2 - (r1^2) t ... no: 4t r0 - 4 cubic t^2 = r1^2  => 4 cubic t^2 -4 r0 t + r1^2=0 in t=B^2.
# For a rational solution t we need this quadratic in t to have a rational root. Instead,
# directly solve for A,B as polynomials in X of small degree.
A = sp.symbols('a0') + sp.symbols('a1')*X + sp.symbols('a2')*X**2
B = sp.symbols('b0') + sp.symbols('b1')*X
eq0 = sp.expand(r0 - (A**2 + B**2*cubic))
eq1 = sp.expand(r1 - 2*A*B)
poly0 = sp.Poly(eq0, X).coeffs(); poly1 = sp.Poly(eq1, X).coeffs()
eqs = list(poly0)+list(poly1)
print("eqs:", len(eqs))
sol = sp.solve(eqs, [sp.symbols(s) for s in ['p0','p1','q0','q1','a0','a1','a2','b0','b1']], dict=True)
print("solutions:", len(sol))
for so in sol[:8]:
    uu = u.subs(so); vv = sp.sqrt(F(uu)).subs(so) if False else None
    print("u =", sp.simplify(uu))
    A_s = A.subs(so); B_s = B.subs(so)
    v_s = sp.simplify(A_s + B_s*Y)
    print("v =", v_s)
    # VERIFY: v^2 - F(u) should be 0 mod cubic
    chk = red(sp.expand(v_s**2 - F(uu)))
    print("  check v^2-F(u) = (", chk[0], ", ", chk[1], ")  OK" if (chk[0]==0 and chk[1]==0) else "  BAD")
    print("  ----")
