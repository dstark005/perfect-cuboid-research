"""u = c*Y/(X-d) (odd function, poles at O and T2). F(u) = M(c)/(X-d)^4 with
M(c) = c4*c^4*cubic^2 + c2*c^2*cubic*(X-d)^2 + c0*(X-d)^4  (no Y part!).
F(u) is a square in the function field  <=>  M(c) is a square polynomial S(X)^2.
Solve for c exactly.
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
X=sp.symbols('X')
cubic=X**3+a2*X**2+a4*X+a6
c,s1,s2,s3=sp.symbols('c s1 s2 s3')
M = c4*c**4*cubic**2 + c2*c**2*cubic*(X-d)**2 + c0*(X-d)**4
M = sp.expand(M)
print("deg M in X:", sp.degree(M,X))
S = 580*c*X**3 + s1*X**2 + s2*X + s3
diff = sp.expand(M - S**2)
coefs = [sp.expand(e) for e in sp.Poly(diff,X).all_coeffs() if e!=0]
print("num eqs:", len(coefs))
sol = sp.solve(coefs, [c,s1,s2,s3], dict=True)
print("solutions:", len(sol))
for so in sol:
    cv = so[c]
    print("  c =", cv)
    print("    s1 =", so.get(s1))
    print("    S(X) =", sp.expand((580*cv*X**3 + so.get(s1)*X**2 + so.get(s2)*X + so.get(s3))))
    # verify M(c) == S^2 exactly
    chk = sp.simplify(M.subs(c,cv) - sp.expand((580*cv*X**3 + so.get(s1)*X**2 + so.get(s2)*X + so.get(s3))**2))
    print("    VERIFY M-S^2 == 0:", chk==0)
