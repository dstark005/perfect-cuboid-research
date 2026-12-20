"""h2_sieve.py m n p [lmax] [ndig] -- Mordell-Weil sieve over auxiliary primes l (C173 item 5) on the QC candidates of one QC prime p.
Candidate = coset (a1, a2) mod p^ndig (h2_cosets.py).  For a good prime l with p | o_i(l) for some i (o_i = order of the generator
P_i mod l), the reduction map gives the constraint (a1 mod p^e1, a2 mod p^e2) in S_l := {(alpha1, alpha2) : some z in H_2(F_l), some
torsion T_i: phi_i(z) - phi_i(b) - T_i = alpha_i P_i in E_i(F_l)}, e_i = v_p(o_i(l)).  A candidate surviving no l is impossible;
survivors after all l <= lmax are reported (they would need more primes or a second QC prime).  Output: h2_sieve_{m}_{n}_p{p}.json"""
import sys, json, os, time
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, p = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3]); lmax = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
SUF = os.environ.get("H2_SUFFIX", "")
cs = json.load(open(f"{OUT}/h2_cosets_{m}_{n}_p{p}{SUF}.json")); ndig = cs["ndig"]; M = int(p)**ndig
cands = {tuple(c): v for c, v in cs["cosets"]}
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]; U = m*m - n*n
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
gens = {}; tors = {}
for name, E in (("E1", E1), ("E2", E2)):
    Em = E.minimal_model(); ph = Em.isomorphism_to(E)
    gj = json.load(open(f"{OUT}/h2_gen_{m}_{n}_{name}.json"))              # the SAME serialised, saturated generator as in h2_cosets.py (C182 gap 3)
    assert gj["saturation_index"] == 1
    gens[name] = E(QQ(gj["P"][0]), QQ(gj["P"][1])); tors[name] = [ph(T) for T in Em.torsion_points()]
b1 = E1(0, a6*4*U**2)                                                      # phi_1(b); phi_2(b) = O
bad = set(q for q, _ in factor(f.discriminant())) | set(q for q, _ in factor(a0*a6)) | set(q for q, _ in factor(E1.discriminant()*E2.discriminant())) | {p}
alive = dict(cands); used = []; witness = {}; t0 = time.time()
for l in primes(3, lmax):
    if l in bad: continue
    F = GF(l); E1l = E1.change_ring(F); E2l = E2.change_ring(F)
    try: P1 = E1l(gens["E1"]); P2 = E2l(gens["E2"]); b1l = E1l(b1)
    except Exception: continue                                              # bad reduction of a generator's denominator
    o1, o2 = P1.order(), P2.order(); e1, e2 = o1.valuation(p), o2.valuation(p)
    if e1 == 0 and e2 == 0: continue
    e1 = min(e1, ndig); e2 = min(e2, ndig)
    # lookup tables k*P_i -> k  (k mod o_i), restricted to the p-part we need: we need k mod p^e_i, so tabulate all k in [0, o_i)
    tab1 = {}; R = E1l(0); 
    for k in range(int(o1)): tab1[R] = k; R += P1
    tab2 = {}; R = E2l(0)
    for k in range(int(o2)): tab2[R] = k; R += P2
    T1 = [E1l(T) for T in tors["E1"]]; T2 = [E2l(T) for T in tors["E2"]]
    S = set(); npts = 0
    fl = f.change_ring(F)
    def classes(pt1, pt2):
        out = set()
        for t1 in T1:
            k1 = tab1.get(pt1 - b1l - t1)
            if k1 is None: continue
            for t2 in T2:
                k2 = tab2.get(pt2 - t2)
                if k2 is None: continue
                out.add((k1 % int(p)**e1, k2 % int(p)**e2))
        return out
    for x in F:
        fv = fl(x)
        if fv == 0: ys = [F(0)]
        elif fv.is_square(): ys = [fv.sqrt(), -fv.sqrt()]
        else: continue
        for y in ys:
            npts += 1
            if x == 0: pt1 = E1l(0, a6*y); S |= classes(pt1, E2l(0)); continue          # phi_2 = O at x = 0
            S |= classes(E1l(a6*x**2, a6*y), E2l(a0/x**2, a0*y/x**3))
    if F(a6).is_square():                                                    # points at infinity: phi_1 -> O, phi_2 -> (0, +-a0 sqrt(a6))
        s6 = F(a6).sqrt(); npts += 2
        for sgn in (1, -1): S |= classes(E1l(0), E2l(0, sgn*a0*s6))
    before = len(alive); alive_prev = alive
    alive = {c: v for c, v in alive.items() if (c[0] % int(p)**e1, c[1] % int(p)**e2) in S}
    assert len(tab1) == o1 and len(tab2) == o2, "discrete-log tables incomplete"
    assert (o1 * P1).is_zero() and (o2 * P2).is_zero(), "order mismatch"
    npts_expected = int(HyperellipticCurve(fl).count_points(1)[0]) if False else None      # (count_points needs the projective model; use the character sum below)
    chi = sum(1 + (0 if fl(x) == 0 else (1 if fl(x).is_square() else -1)) for x in F)    # affine points of y^2 = f(x): 1 + chi(f(x)), chi(0) = 0
    chi += (2 if F(a6).is_square() else 0)                                                # points at infinity of the even sextic (deg 6: a6 square -> two)
    assert npts == chi, f"H2(F_l) point count {npts} != {chi}"
    # witness bookkeeping: primes at which each coset died
    for c in list(alive_prev.keys()):
        if c not in alive: witness[c] = int(l)
    used.append((int(l), int(o1), int(o2), int(e1), int(e2), len(S), npts, before, len(alive)))
    print(f"l={l}: o=({o1},{o2}) p-parts ({p}^{e1},{p}^{e2}) |S_l|={len(S)} of {int(p)**(e1+e2)} classes, H2(F_l) pts {npts}: candidates {before} -> {len(alive)}  [{time.time()-t0:.0f}s]", flush=True)
    if not alive: break
print(f"SIEVE DONE: {len(alive)} candidates survive all l <= {lmax} ({len(used)} useful primes)")
json.dump({"m": m, "n": n, "p": int(p), "ndig": ndig, "lmax": lmax, "used": used, "survivors": [[list(c), v] for c, v in alive.items()], "witness": [[list(c), l] for c, l in witness.items()]}, open(f"{OUT}/h2_sieve_{m}_{n}_p{p}{SUF}.json", "w"))
