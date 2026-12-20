"""u = Y/(X-d) + p.  Find p so that F(u) = c4 u^4 + c2 u^2 + c0 is a square
in Q(X,Y)/(Y^2-cubic).  An element r0+r1*Y is a square iff it equals (a+bY)^2
= a^2 + b^2*cubic + 2ab Y  for rational a(X),b(X).  So require:
   r1 = 2 a b,   r0 = a^2 + b^2 cubic.
Equate:  r1^2 - 4 a b ... instead parametrize: from r1=2ab and r0=a^2+b^2 cubic,
   (r0 - b^2 cubic) = a^2, and a = r1/(2b) => r1^2/(4 b^2) = r0 - b^2 cubic
   => 4 cubic b^4 - 4 r0 b^2 + r1^2 = 0  (quartic in b, but quadratic in b^2).
Simplest: just require the "norm" N = r0^2 - r1^2*cubic  to be a square in Q(X)
  (N = (a+by)(a-by) = a^2 - b^2 cubic^2 ... let me just solve for p by requiring
  F(u) to be a square via Groebner / direct: pick a,b of small degree, solve.)
Let me instead just solve for p by matching: F(u) - (a+bY)^2 = 0 with a,b small degree in X.
"""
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
r0=sp.simplify(sp.Poly(Fre,Y).nth(0))
r1=sp.simplify(sp.Poly(Fre,Y).nth(1))
print("r1 =", r1)
print("r0 =", r0)
# For a square, r1 must be 2*a*b and r0 = a^2 + b^2*cubic.
# The clean necessary+ (for our purpose) condition: the discriminant of the
# element over Q(X): an element r0+r1Y of Q(X)[Y]/(Y^2-cubic) is a square iff
# there is z in Q(X) with r0+r1Y = (z + ... ) -- let's just solve for p by
# requiring r0^2 - r1^2*cubic to be a square in Q(X) AND r1 != 0 gives b^2 etc.
# Actually simplest: guess b as rational function, but let's just solve for p
# by requiring the quartic-in-Y F(u) to factor as a square. 
# Let me just numerically find p: pick a few candidate p from the torsion geometry.
# p should be rational. Let me solve the 2 equations by introducing a(X),b(X) degree 0 first.
a0,b0=sp.symbols('a0 b0')
eq1=sp.expand(r1-2*a0*b0)
eq2=sp.expand(r0-(a0**2+b0**2*cubic))
# eq1,eq2 are in X and p. Collect coeffs in X.
c1=sp.Poly(eq1,X).all_coeffs(); c2l=sp.Poly(eq2,X).all_coeffs()
allc=[sp.expand(c) for c in (c1+c2l) if c!=0]
print("coeff equations:",len(allc))
sols=sp.solve(allc,[p,a0,b0],dict=True)
print("solutions (a,b const):",len(sols))
for so in sols:
    print("  p=",so.get(p),"a0=",so.get(a0),"b0=",so.get(b0))
