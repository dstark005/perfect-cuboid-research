import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
assert d**3+a2*d**2+a4*d+a6==0
X=sp.symbols('X'); Y=sp.Symbol('Y')
cubic=X**3+a2*X**2+a4*X+a6
F=lambda f: c4*f**4+c2*f**2+c0
p,q,s,t,r,w=sp.symbols('p q s t r w')
U=Y+p*X+q
V=580*Y**2+s*X*Y+t*X**2+r*X+w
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
allc=[sp.expand(c) for c in (sp.Poly(R0,X).all_coeffs()+sp.Poly(R1,X).all_coeffs()) if c!=0]
print("num equations:", len(allc))
for i,e in enumerate(allc):
    print(f"  eq{i} degX={sp.degree(e,X)}")
# All should be degX=0 (constant). Solve the 6-var polynomial system.
consts=[e for e in allc if sp.degree(e,X)==0]
nonconst=[e for e in allc if sp.degree(e,X)>0]
print("constant eqs:", len(consts), " nonconstant:", len(nonconst))
print("solving (p,q,s,t,r,w)...")
sol=sp.solve(consts,[p,q,s,t,r,w],dict=True)
print("solutions:",len(sol))
for so in sol:
    print("  p,q =", so.get(p), so.get(q), " | s,t,r,w =", so.get(s),so.get(t),so.get(r),so.get(w))
