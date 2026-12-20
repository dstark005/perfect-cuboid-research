import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
X=sp.symbols('X'); Y=sp.Symbol('Y')
cubic=X**3+a2*X**2+a4*X+a6
F=lambda f: c4*f**4+c2*f**2+c0
p=sp.symbols('p')
u=Y/(X-d)+p
Fu=F(u)
def red(e):
    e=sp.expand(e); out=sp.sympify(0)
    for m in range(0,10):
        try: cm=sp.Poly(e,Y).nth(m)
        except Exception: cm=0
        if cm==0: continue
        out += (cm*cubic**(m//2)) if m%2==0 else (cm*cubic**((m-1)//2)*Y)
    return sp.expand(out)
Fre=red(Fu)
# Fre = (N0 + N1*Y) / DEN  where DEN = (X-d)^4
Fre = sp.together(Fre)
numF = sp.numer(Fre); denF = sp.denom(Fre)
print("den =", sp.factor(denF))
r0 = sp.expand(sp.Poly(numF, Y).nth(0))
r1 = sp.expand(sp.Poly(numF, Y).nth(1))
print("r0 degX =", sp.degree(r0,X), " r1 degX =", sp.degree(r1,X))
# Need r0 = a^2 + b^2*cubic, r1 = 2 a b for rational a(X),b(X).
# Degrees: r1 deg? If a deg A, b deg B: r1=2ab deg A+B, r0=a^2+b^2 cubic deg max(2A,2B+3).
# r1 degX = d1, r0 degX = d0. Try a deg 0, b deg 0: r1 deg 0, r0 deg 3.
# r1 is deg? let's see
print("trying a,b constants")
a0,b0=sp.symbols('a0 b0')
eq1=sp.expand(r1-2*a0*b0)
eq2=sp.expand(r0-(a0**2+b0**2*cubic))
allc=[sp.expand(c) for c in (sp.Poly(eq1,X).all_coeffs()+sp.Poly(eq2,X).all_coeffs()) if c!=0]
print("equations:",len(allc))
for e in allc: print("  ", e)
sols=sp.solve(allc,[p,a0,b0],dict=True)
print("solutions:",len(sols))
for so in sols:
    print("  p =", so.get(p))
