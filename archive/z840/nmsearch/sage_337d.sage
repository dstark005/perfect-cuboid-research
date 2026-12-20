# DECISIVE: enumerate k*P0 + T on E_0 and test whether the corresponding X is a rational square.
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
rho = QQ(654165538)/111; sig = QQ(901440111364); c0 = QQ(-1458490982400)
Ru.<u> = QQ[]
cub = c0*(2*rho*u + 1)*((rho*u + 1)^2 + sig*u^2)
co = cub.coefficients(sparse=False); a0c,a1c,a2c,a3c = co[0],co[1],co[2],co[3]
E  = EllipticCurve([0, a2c, 0, a1c*a3c, a0c*a3c^2])     # Y^2 = U^3 + a2 U^2 + a1a3 U + a0a3^2 ; U = a3*u
Em = E.minimal_model(); inv = Em.isomorphism_to(E)
print("E_0 minimal:", Em, " rank", Em.rank(), " tors", Em.torsion_subgroup().invariants())
P0 = Em.gens()[0]; T = Em.torsion_subgroup().gens()[0].element()
print("generator P0 =", P0, "  torsion gen T =", T, " order", T.order())

def Xof(Pt):
    """map a point of Em back to the X-coordinate of the E_0 quartic (or None)"""
    if Pt.is_zero(): return None
    Q = inv(Pt)                      # point on E
    if Q.is_zero(): return None
    U = Q[0]/Q[2] if Q[2]!=0 else None
    if U is None: return None
    uu = U/a3c
    if uu == 0: return None
    mu = rho + 1/uu
    nu = mu^2
    den = A^2*(nu - A^2*B^2)
    if den == 0: return None
    V = (-nu*beta + A^4*gamma)/den
    d2 = V^2 - 4
    if d2 < 0 or not QQ(d2).is_square(): return None
    D = QQ(d2).sqrt()
    return [(V+D)/2, (V-D)/2]        # the two roots X of X^2 - VX + 1

print("\n k  T-shift :  X candidates  (X a square => lifts to H_q)")
hits = []
K = 40
for j in range(4):
    for k in range(-K, K+1):
        Pt = k*P0 + j*T
        Xs = Xof(Pt)
        if Xs is None: continue
        for X in Xs:
            if X != 0 and QQ(X).is_square():
                t = QQ(X).sqrt()
                hits.append((k, j, X, t))
                if abs(k) <= 6: print("   k=%3d j=%d : X = %s  -> t = %s" % (k, j, X, t))
print("\ntotal (k,j) with |k|<=%d giving X a perfect square: %d" % (K, len(hits)))
print("distinct t values found:", sorted(set([abs(h[3]) for h in hits])))
