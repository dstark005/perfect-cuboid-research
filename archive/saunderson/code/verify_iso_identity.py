"""Verify u = Y/(1160(X-d)) is a global isomorphism: 
   1160^4 (X-d)^4 F(u) = c4 Y^4 + c2 1160^2 Y^2 (X-d)^2 + c0 1160^4 (X-d)^4
must be a perfect square of a polynomial in X after reducing Y^2=cubic.
"""
import sympy as sp
c4,c2,c0 = 336400,-502076,-262400
d=502076
a2,a4,a6 = -502076, 353085440000, -177275725373440000
X = sp.symbols('X')
cubic = X**3 + a2*X**2 + a4*X + a6
M = c4*cubic**2 + c2*1160**2*cubic*(X-d)**2 + c0*1160**4*(X-d)**4
M = sp.expand(M)
print("deg M in X:", sp.degree(M,X))
factors = sp.factor_list(M)
mults = [mult for (fac,mult) in factors[1]]
print("all multiplicities even?", all(m%2==0 for m in mults))
S = sp.expand(factors[0] * sp.prod(fac**(mult//2) for (fac,mult) in factors[1]))
print("S(X) =", S)
print("S^2 == M exactly?", sp.simplify(S**2 - M)==0)
# Also confirm S has no Y (it's purely in X) => v = S/(1160^2 (X-d)^2) is the v-coordinate.
# v(P) for torsion: G8 -> v = S/(1160^2 (X-d)^2) at X=644960
G8x=644960
v8 = sp.nsimplify(S.subs(X,G8x) / (1160**2*(G8x-d)**2))
print("v(G8) =", v8, " (should be +1764 since u(G8)=2, v=+1764)")
G4x=1280000
v4 = sp.nsimplify(S.subs(X,G4x) / (1160**2*(G4x-d)**2))
print("v(G4) =", v4, " (should be 0 since u(G4)=-40/29, v=0)")
