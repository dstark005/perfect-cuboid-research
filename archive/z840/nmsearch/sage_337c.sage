r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
rho = QQ(654165538)/111; sig = QQ(901440111364); c0 = QQ(-1458490982400)
# E_0 in mu:  W^2 = c0*(mu^2 - rho^2)*(mu^2 + sig).   mu = rho + 1/u  ->  cubic in u.
Ru.<u> = QQ[]
cub = c0*(2*rho*u + 1)*((rho*u + 1)^2 + sig*u^2)
print("cubic in u (corrected sign, c0 not -c0):", cub)
E = EllipticCurve(cub.coefficients(sparse=False)[::-1] if False else None) if False else None
# build the Weierstrass model directly from the cubic y^2 = cubic(u)
co = cub.coefficients(sparse=False)          # [a0, a1, a2, a3] ascending
a3c, a2c, a1c, a0c = co[3], co[2], co[1], co[0]
print("y^2 = %s u^3 + %s u^2 + %s u + %s" % (a3c, a2c, a1c, a0c))
# scale to monic: y^2 = a3 u^3 + ... ; put u = U/a3, y = Y/a3  -> Y^2 = U^3 + a2 U^2 + a1 a3 U + a0 a3^2
Ec = EllipticCurve([0, a2c, 0, a1c*a3c, a0c*a3c^2])
Ec = Ec.minimal_model()
print("\nE_0 =", Ec)
print("  conductor =", Ec.conductor())
print("  torsion   =", Ec.torsion_subgroup().invariants())
print("  rank      =", Ec.rank())
G = Ec.gens()
print("  gens      =", G)
for g in G: print("    height =", g.height())
