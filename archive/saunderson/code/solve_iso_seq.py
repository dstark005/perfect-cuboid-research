import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076; a2=-502076; a4=353085440000; a6=-177275725373440000
X=sp.symbols('X')
cubic=X**3+a2*X**2+a4*X+a6
p,q,A2,A1,A0,B0=sp.symbols('p q A2 A1 A0 B0')
P=p*X+q; D=X-d
# S = const part, T = Y part of  G = c4U^4+c2U^2D^2+c0D^4  reduced mod Y^2=cubic
S = c4*cubic**2 + (6*c4*P**2 + c2*D**2)*cubic + c4*P**4 + c2*P**2*D**2 + c0*D**4
T = 4*c4*P*cubic + 4*c4*P**3 + 2*c2*D**2*P
A = 580*X**3 + A2*X**2 + A1*X + A0
B = 1160*p*X + B0
lhsS = sp.expand(A**2 + B**2*cubic)
lhsT = sp.expand(2*A*B)
def coeffs(e, n=7):
    e=sp.expand(e)
    return [sp.expand(e.coeff(X,k)) for k in range(n,-1,-1)]
cS = coeffs(lhsS - S, 7)     # degrees 7..0
cT = coeffs(lhsT - T, 5)     # degrees 5..0
# We have unknowns p,q,A2,A1,A0,B0. Solve sequentially from highest degree.
# Collect all nonzero equations.
eqs=[e for e in (cS+cT) if e!=0]
print("num eqs:", len(eqs))
# Print degrees/leading to see which unknown each determines
for i,e in enumerate(eqs):
    print(f"eq{i}: {e}")
