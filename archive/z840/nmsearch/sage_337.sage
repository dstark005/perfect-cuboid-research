# Milestone: certify H_q(Q) for q = 3/37.
# H_q : w^2 = aa(t)*bb(t),  aa = A^2 t^4 + (8B^2-2C^2) t^2 + A^2,  bb = B^2 t^4 + (C^2+2B^2) t^2 + B^2
# E_0 = H_q/<t->-t> : Y^2 = f(X) with X = t^2, f = aX*bX (quartic).
# A point of E_0(Q) lifts to H_q(Q) iff its X-coordinate is a rational SQUARE.
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
print("A,C,B =", A, C, B, "   A^2-C^2-4B^2 =", A^2-C^2-4*B^2)
R.<X> = QQ[]
aX = A^2*X^2 + beta*X + A^2
bX = B^2*X^2 + gamma*X + B^2
f  = aX*bX
print("E_0 quartic f(X) =", f)
print("f(0) =", f(0), " = (AB)^2?", f(0) == (A*B)^2)
print("f(1) =", f(1), " = (4AB)^2?", f(1) == (4*A*B)^2)

# Jacobian of the quartic, with the covering map, via Sage
from sage.schemes.elliptic_curves.jacobian import Jacobian
E = Jacobian(f)                      # elliptic curve; Sage returns the Jacobian of y^2=f(X)
E = E.minimal_model()
print("\nE_0 Jacobian:", E)
print("  conductor =", E.conductor())
print("  torsion   =", E.torsion_subgroup().invariants())
print("  rank      =", E.rank())
gens = E.gens()
print("  gens      =", gens)
for G in gens:
    print("    height   =", G.height())
