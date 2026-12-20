# Explicit model with the covering map under control, via the palindromic structure.
# E_0 quartic f(X)=aX*bX is PALINDROMIC.  Put V = X + 1/X, Z = Y/X:
#     Z^2 = (A^2 V + beta)(B^2 V + gamma)          [a conic in (V,Z)]
#     X^2 - V X + 1 = 0   so   X = (V + D)/2  with  D^2 = V^2 - 4
# Parametrise the conic from its rational point (V0,0), V0 = -beta/A^2, by Z = mu (V - V0):
#     V(nu) = (-nu*beta + A^4*gamma) / (A^2 (nu - A^2 B^2)),   nu = mu^2
# Then E_0  <->  { nu : nu = square AND V(nu)^2 - 4 = square }.
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
Rn.<nu> = QQ[]
Vnum = -nu*beta + A^4*gamma
Vden = A^2*(nu - A^2*B^2)
# V^2 - 4 = (Vnum^2 - 4*Vden^2)/Vden^2 ; square iff numerator is a square
P = Vnum^2 - 4*Vden^2
print("P(nu) = Vnum^2 - 4 Vden^2 =", P.factor())
Rm.<mu> = QQ[]
Q4 = P(mu^2)
print("\nE_0 in the mu-coordinate:  W^2 = P(mu^2), a quartic in mu:")
print("  ", Q4.factor())
# sanity: the trivial points X=0,1 correspond to which mu?
# X=1 -> V=2 -> D=0 -> P(nu)=0.  X=0 is the degenerate end (V=infinity).
print("\ncheck: V=2 gives D=0, i.e. P(nu)=0.  Roots of P:", P.roots(QQ))
for (nv, m) in P.roots(QQ):
    print("   nu =", nv, "  is it a square?", QQ(nv).is_square(), "  V =", Vnum(nv)/Vden(nv))
