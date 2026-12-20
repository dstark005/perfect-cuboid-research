import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
X=sp.symbols('X')
p,q=sp.symbols('p q')
U=p*X+q            # U = Y + pX + q, we track the Y-free part P=pX+q
D=X-d
# LHS = c4 U^4 + c2 U^2 D^2 + c0 D^4 where U = Y+P. Collect in Y.
Y=sp.Symbol('Y')
Uf=Y+p*X+q
LHS=sp.expand(c4*Uf**4 + c2*Uf**2*D**2 + c0*D**4)
# LHS = L4 Y^4 + L3 Y^3 + L2 Y^2 + L1 Y + L0
L4=sp.expand(LHS.coeff(Y,4)); L3=sp.expand(LHS.coeff(Y,3))
L2=sp.expand(LHS.coeff(Y,2)); L1=sp.expand(LHS.coeff(Y,1))
L0=sp.expand(LHS.coeff(Y,0))
# RHS = (580 Y^2 + b Y + g)^2
alpha=580
b=2*alpha*0  # placeholder
# b determined by Y^3: 2*alpha*b = L3 => b = L3/(2 alpha)
b = sp.simplify(L3/(2*alpha))
# g determined by Y^2: 2*alpha*g + b^2 = L2 => g = (L2 - b^2)/(2 alpha)
g = sp.simplify((L2 - b**2)/(2*alpha))
print("b =", b)
print("g =", sp.expand(g))
# Constraints:  Y^1: 2 b g = L1 ;  Y^0: g^2 = L0
eq1 = sp.expand(2*b*g - L1)
eq0 = sp.expand(g**2 - L0)
# Both must be identically 0 in X. Collect coeffs in X.
def allc(e):
    return [sp.expand(c) for c in sp.Poly(sp.expand(e),X).all_coeffs() if c!=0]
e1=allc(eq1); e0=allc(eq0)
print("eq1 coeffs (deg):", [sp.degree(c,X) for c in e1])
print("eq0 coeffs (deg):", [sp.degree(c,X) for c in e0])
# Solve for p,q. Use a couple of the equations.
print("solving...")
sol=sp.solve(e1+e0, [p,q], dict=True)
print("solutions:", len(sol))
for so in sol:
    print("  p =", so.get(p), "  q =", so.get(q))
