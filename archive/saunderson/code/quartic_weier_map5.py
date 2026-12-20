"""Same as map4 but substitute the linearly-forced q=0, s=1160p up front,
then solve the reduced system in (p,t,r,w). Print each reduced equation.
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
assert d**3+a2*d**2+a4*d+a6==0
X=sp.symbols('X'); Y=sp.Symbol('Y')
cubic=X**3+a2*X**2+a4*X+a6
F=lambda f: c4*f**4+c2*f**2+c0
p,t,r,w=sp.symbols('p t r w')
q=0; s=1160*p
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
eqs=[sp.expand(e) for e in (list(sp.Poly(R0,X).all_coeffs())+list(sp.Poly(R1,X).all_coeffs()))]
eqs=[e for e in eqs if e!=0]
print("reduced equations:", len(eqs))
for i,e in enumerate(eqs):
    print(f" eq{i}: degX={sp.degree(e,X)}  {e}")
