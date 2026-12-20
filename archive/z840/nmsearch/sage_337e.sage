# MORDELL-WEIL SIEVE on E_0 for the fibre q=3/37.
# A point of H_q(Q) maps to E_0(Q) = <P0> + <T>, and its image reduces into the image of
# H_q(F_p) -> E_0(F_p) for every good p.  Intersecting those conditions over many p constrains
# k mod N.  If only the known points survive, H_q(Q) is certified.
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
rho = QQ(654165538)/111; sig = QQ(901440111364); c0 = QQ(-1458490982400)
Ru.<u> = QQ[]
cub = c0*(2*rho*u + 1)*((rho*u + 1)^2 + sig*u^2)
co = cub.coefficients(sparse=False); a0c,a1c,a2c,a3c = co[0],co[1],co[2],co[3]
E  = EllipticCurve([0, a2c, 0, a1c*a3c, a0c*a3c^2])
Em = E.minimal_model(); inv = Em.isomorphism_to(E)
P0 = Em.gens()[0]; T = Em.torsion_subgroup().gens()[0].element()
N  = Em.conductor()
print("E_0:", Em, " rank 1, tors Z/4, conductor", N)

def Xof_modp(Pt, p):
    """image X-coordinate of a point of Em, reduced mod p; returns list of X in F_p or None"""
    if Pt.is_zero(): return None
    Q = inv(Pt)
    if Q.is_zero() or Q[2] == 0: return None
    try:
        U = QQ(Q[0]/Q[2]); uu = U/a3c
        if uu == 0: return None
        mu = rho + 1/uu; nu = mu^2
        den = A^2*(nu - A^2*B^2)
        if den == 0: return None
        V = (-nu*beta + A^4*gamma)/den
        d2 = V^2 - 4
        if d2 < 0 or not QQ(d2).is_square(): return None
        D = QQ(d2).sqrt()
        return [(V+D)/2, (V-D)/2]
    except Exception:
        return None

# Sieve: for each good prime p, find which residues k mod ord_p(P0) can come from an H_q(F_p) point.
Rt.<t> = QQ[]
aa = A^2*t^4 + (8*B^2-2*C^2)*t^2 + A^2
bb = B^2*t^4 + (C^2+2*B^2)*t^2 + B^2
allowed = None; modulus = 1
print("\n p   ord(P0 mod p)   #allowed k residues")
for p in primes(5, 400):
    if N % p == 0: continue
    try:
        Ep = Em.change_ring(GF(p))
        P0p = Ep(P0); Tp = Ep(T)
    except Exception:
        continue
    n = P0p.order()
    if n > 4000: continue
    # set of E_0(F_p) points that are images of H_q(F_p): X = tt^2 with w^2 = aa(tt)bb(tt)
    good = set()
    Fp = GF(p)
    for tt in Fp:
        val = Fp(aa(tt))*Fp(bb(tt))
        if val.is_square():
            good.add(Fp(tt)^2)          # the X-coordinate of the E_0 image
    # which (k mod n, j) give an X landing in `good`?
    ok = set()
    for j in range(4):
        for k in range(n):
            Pt = k*P0 + j*T
            Xs = Xof_modp(Pt, p)
            if Xs is None:
                ok.add(k); continue      # cannot decide -> keep
            hit = False
            for X in Xs:
                try:
                    if Fp(X) in good: hit = True
                except Exception:
                    hit = True
            if hit: ok.add(k)
    if len(ok) < n:
        if allowed is None:
            allowed = {(x % n) for x in ok}; modulus = n
        else:
            newmod = lcm(modulus, n)
            allowed = {a for a in range(newmod) if (a % modulus) in allowed and (a % n) in ok}
            modulus = newmod
        print("  %4d      %5d          %d/%d   (cumulative: %d residues mod %d)"
              % (p, n, len(ok), n, len(allowed), modulus))
    if allowed is not None and len(allowed) <= 2 and modulus > 500: break
print("\nFINAL: k must lie in", sorted(allowed)[:12] if allowed else "no info", "mod", modulus)
