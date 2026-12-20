"""Find isomorphism W(Y^2=cubic) -> C(v^2=F(u)) for (5,2).
u = alpha + beta*Y/W   (W=X-d, d=502076 the 2-torsion x)
v = (T0 + T1*Y)/W^2    (T0 deg<=3, T1 deg<=1)
Require F(u) - v^2 = 0 in Q(X,Y)/(Y^2-cubic).
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
assert d**3+a2*d**2+a4*d+a6==0
X=sp.symbols('X'); Y=sp.Symbol('Y')
cubic=X**3+a2*X**2+a4*X+a6
F=lambda f: c4*f**4+c2*f**2+c0
W=X-d
alpha,beta=sp.symbols('alpha beta')
t0,t1,t2,t3=sp.symbols('t0 t1 t2 t3')
b0,b1=sp.symbols('b0 b1')
u=alpha+beta*Y/W
T0=t0+t1*X+t2*X**2+t3*X**3
T1=b0+b1*X
v=(T0+T1*Y)/W**2
expr=W**4*F(u) - (T0+T1*Y)**2
# reduce mod Y^2=cubic
def red(e):
    e=sp.expand(e); out=sp.sympify(0)
    for m in range(0,12):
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
    print(f"  eq{i}: degX={sp.degree(e,X)}")
# Solve. Use the low-degree equations to fix beta,alpha first.
unk=[alpha,beta,t0,t1,t2,t3,b0,b1]
print("solving 8-unknown system...")
sol=sp.solve(allc, unk, dict=True)
print("solutions:", len(sol))
for so in sol:
    print("  alpha=",so.get(alpha)," beta=",so.get(beta))
