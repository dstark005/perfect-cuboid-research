# MW SIEVE done correctly: X as an explicit rational function on E, evaluated entirely mod p.
# Derivation: E_0 in the mu-model is  W^2 = P(mu^2) = Vnum^2 - 4*Vden^2, so D = W/Vden = sqrt(V^2-4),
# and X = (V + D)/2 = (Vnum + W) / (2*Vden).   With  mu = rho + a3/U,  W = Y*a3/U^2  on
# E : Y^2 = U^3 + a2 U^2 + a1a3 U + a0a3^2   (U = a3*u, Y = a3*y).
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
rho = QQ(654165538)/111; sig = QQ(901440111364); c0 = QQ(-1458490982400)
Ru.<u> = QQ[]
cub = c0*(2*rho*u + 1)*((rho*u + 1)^2 + sig*u^2)
co = cub.coefficients(sparse=False); a0c,a1c,a2c,a3c = co[0],co[1],co[2],co[3]
E  = EllipticCurve([0, a2c, 0, a1c*a3c, a0c*a3c^2])
Em = E.minimal_model(); toE = Em.isomorphism_to(E)
P0 = Em.gens()[0]; T = Em.torsion_subgroup().gens()[0].element()
N  = Em.conductor()
print("E_0:", Em, "  rank 1  tors Z/4  cond", N)
print("verify against PARI: hhat(P0) =", P0.height())

def Xfun(U, Y, F):
    """X as a rational function of (U,Y) on E, computed in the field F"""
    a3 = F(a3c)
    if U == 0: return None
    mu = F(rho) + a3/U
    W  = Y*a3/U^2
    Vn = -mu^2*F(beta) + F(A)^4*F(gamma)
    Vd = F(A)^2*(mu^2 - F(A)^2*F(B)^2)
    if Vd == 0: return None
    return (Vn + W)/(2*Vd)

# sanity over Q: the generator and small multiples
print("\nsanity over Q (X-values of small multiples of P0):")
for k in range(-3,4):
    for j in range(4):
        Pt = k*P0 + j*T
        if Pt.is_zero(): continue
        Q = toE(Pt)
        if Q[2] == 0: continue
        X = Xfun(QQ(Q[0]/Q[2]), QQ(Q[1]/Q[2]), QQ)
        if X is not None and X != 0 and QQ(X).is_square():
            print("   k=%2d j=%d  X = %s  -> t = %s   (LIFTS to H_q)" % (k,j,X,QQ(X).sqrt()))

# the sieve
allowed = None; modulus = 1
print("\n   p   ord(P0)   allowed/total   cumulative")
for p in primes(7, 500):
    if N % p == 0: continue
    Fp = GF(p)
    try:
        Ep = Em.change_ring(Fp); P0p = Ep(P0); Tp = Ep(T)
    except Exception:
        continue
    n = P0p.order()
    if n < 3 or n > 3000: continue
    EpE = E.change_ring(Fp); isoP = Em.change_ring(Fp).isomorphism_to(EpE)
    ok = set()
    for k in range(n):
        base = k*P0p
        for j in range(4):
            Pt = base + j*Tp
            if Pt.is_zero(): ok.add(k); continue
            Q = isoP(Pt)
            if Q[2] == 0: ok.add(k); continue
            X = Xfun(Q[0]/Q[2], Q[1]/Q[2], Fp)
            if X is None: ok.add(k); continue
            if X.is_square(): ok.add(k)
    if len(ok) < n:
        if allowed is None: allowed = {x % n for x in ok}; modulus = n
        else:
            nm = lcm(modulus, n)
            allowed = {a for a in range(nm) if (a % modulus) in allowed and (a % n) in ok}
            modulus = nm
        print("  %4d   %6d    %4d/%-6d   %d residues mod %d" % (p, n, len(ok), n, len(allowed), modulus))
        if len(allowed) <= 1 and modulus > 1000: break
print("\nFINAL: k must lie in", sorted(allowed)[:10] if allowed else "(no info)", "mod", modulus)
