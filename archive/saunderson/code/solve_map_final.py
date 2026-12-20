import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
X=sp.symbols('X'); Y=sp.Symbol('Y')
cubic=X**3+a2*X**2+a4*X+a6
F=lambda f: c4*f**4+c2*f**2+c0
p,t,r,w=sp.symbols('p t r w')
U=Y+p*X                      # q=0
V=580*Y**2+1160*p*X*Y+t*X**2+r*X+w   # s=1160p
expr=V**2 - c4*U**4 - c2*U**2*(X-d)**2 - c0*(X-d)**4
def red(e):
    e=sp.expand(e); out=sp.sympify(0)
    for m in range(0,10):
        try: cm=sp.Poly(e,Y).nth(m)
        except Exception: cm=0
        if cm==0: continue
        out += (cm*cubic**(m//2)) if m%2==0 else (cm*cubic**((m-1)//2)*Y)
    return sp.expand(out)
re=red(expr)
R0=sp.simplify(sp.Poly(re,Y).nth(0)); R1=sp.simplify(sp.Poly(re,Y).nth(1))
eqs=[sp.expand(e) for e in (list(sp.Poly(R0,X).all_coeffs())+list(sp.Poly(R1,X).all_coeffs()))]
eqs=[e for e in eqs if e!=0]
print("solving", len(eqs), "equations in (p,t,r,w)...")
sols=sp.solve(eqs,[p,t,r,w],dict=True)
print("solutions:",len(sols))
for so in sols:
    pv=so[p]
    print("p =", pv, " (rational? ", sp.nsimplify(pv).is_Rational, ")")
    # u(X,Y) = (Y + p X)/(X - d)
    uexpr=(Y+pv*X)/(X-d)
    # apply to generator G=(13452805/9, 43271170145/27)
    GX=sp.Rational(13452805,9); GY=sp.Rational(43271170145,27)
    uG=uexpr.subs({X:GX,Y:GY})
    print("u(G) =", sp.nsimplify(uG), "=", float(uG))
    uG2_4=uG**2-4
    print("u(G)^2-4 =", sp.nsimplify(uG2_4))
    print("  ----")
