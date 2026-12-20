# MW SIEVE, optimized.  Fixes vs the timed-out version:
#  * all Fp constants precomputed once per prime (previously huge QQ rationals were coerced per call)
#  * incremental point addition instead of recomputing k*P0p
#  * per-torsion-shift j sieve on k, so the state is (j, k mod n) not a merged set
#  * order cap so no single prime dominates
import time
r, s = 3, 37
A = s^2 + r^2; C = s^2 - r^2; B = r*s
beta = 8*B^2 - 2*C^2; gamma = C^2 + 2*B^2
rho = QQ(654165538)/111; sig = QQ(901440111364); c0 = QQ(-1458490982400)
Ru.<u> = QQ[]
cub = c0*(2*rho*u + 1)*((rho*u + 1)^2 + sig*u^2)
co = cub.coefficients(sparse=False); a0c,a1c,a2c,a3c = co[0],co[1],co[2],co[3]
E  = EllipticCurve([0, a2c, 0, a1c*a3c, a0c*a3c^2])
Em = E.minimal_model()
P0 = Em.gens()[0]; T = Em.torsion_subgroup().gens()[0].element()
N  = Em.conductor()
print("E_0 rank 1, tors Z/4, cond", N, " hhat(P0) =", P0.height())

# state: for each j in 0..3, a set of allowed k residues mod modulus_j
state = {j: None for j in range(4)}
mods  = {j: 1 for j in range(4)}
t0 = time.time()
print("\n   p    ord   j: allowed/total          cumulative (residues mod M)")
for p in primes(7, 600):
    if N % p == 0: continue
    if time.time() - t0 > 2400: print("[time cap]"); break
    Fp = GF(p)
    try:
        Ep = Em.change_ring(Fp); P0p = Ep(P0); Tp = Ep(T)
    except Exception:
        continue
    n = P0p.order()
    if n < 3 or n > 1200: continue
    EpE = E.change_ring(Fp)
    iso = Em.change_ring(Fp).isomorphism_to(EpE)
    # precompute constants in Fp
    a3f = Fp(a3c); rhof = Fp(rho); betf = Fp(beta); gamf = Fp(gamma)
    A4g = Fp(A)^4*gamf; A2f = Fp(A)^2; AB2 = Fp(A)^2*Fp(B)^2
    def Xsq(Q):
        if Q[2] == 0: return True                    # undecidable -> keep
        U = Q[0]/Q[2]; Y = Q[1]/Q[2]
        if U == 0: return True
        mu = rhof + a3f/U
        W  = Y*a3f/U^2
        Vd = A2f*(mu^2 - AB2)
        if Vd == 0: return True
        X = (-mu^2*betf + A4g + W)/(2*Vd)
        return X.is_square()
    changed = False
    for j in range(4):
        ok = set()
        Pt = j*Tp                                     # k = 0
        for k in range(n):
            if Pt.is_zero(): ok.add(k)
            else:
                if Xsq(iso(Pt)): ok.add(k)
            Pt = Pt + P0p
        if len(ok) < n:
            changed = True
            if state[j] is None:
                state[j] = {x % n for x in ok}; mods[j] = n
            else:
                M = lcm(mods[j], n)
                state[j] = {a for a in range(M) if (a % mods[j]) in state[j] and (a % n) in ok}
                mods[j] = M
    if changed:
        desc = ", ".join("j=%d:%d mod %d" % (j, len(state[j]) if state[j] is not None else -1, mods[j])
                         for j in range(4))
        print("  %4d %6d   %s" % (p, n, desc))
    if all(state[j] is not None and len(state[j]) <= 1 for j in range(4)) and min(mods.values()) > 2000:
        break
print("\nFINAL sieve state:")
for j in range(4):
    S = sorted(state[j]) if state[j] is not None else None
    print("  j=%d : %s  (mod %d)" % (j, S[:8] if S is not None else "no info", mods[j]))
print("\nKnown rational point of H_q corresponds to k=0, j=2 (X=1, t=±1).")
