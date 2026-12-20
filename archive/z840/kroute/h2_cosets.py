"""h2_cosets.py m n p [ndig] -- Mordell-Weil coordinates of the QC candidates (C173 item 5, sieve step 1).
For every unrecognised p-adic point z of h2_qc_{m}_{n}_p{p}.json compute a_i(z) = (log phi_i(z) - log phi_i(b)) / log(P_i), i = 1,2,
with b = (0, 4U^2) the rational basepoint, P_i a generator of E_i(Q)/torsion (Sage gens, saturation reported), log the p-adic elliptic
logarithm (formal group, log(R) := log_F(N_p R)/N_p).  A rational point has a_i in Z (up to the saturation index), so
 (i) candidates with v_p(a_i) < 0 are IMPOSSIBLE (excluded outright);  (ii) the others give cosets (a_1, a_2) mod p^ndig for the l-sieve.
Sanity: the four known rational points must give integral a_i.  Output: data/kroute/iso/h2_cosets_{m}_{n}_p{p}.json"""
import sys, json, os, re, time
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, p = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3]); ndig = int(sys.argv[4]) if len(sys.argv) > 4 else 8
SUF = os.environ.get("H2_SUFFIX", "")
d = json.load(open(f"{OUT}/h2_qc_{m}_{n}_p{p}{SUF}.json")); prec = d["prec"]
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]; U = m*m - n*n
E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
K = Qp(p, prec + 10)
def parse(s):
    s = s.strip(); val = 0
    for term in s.split(" + "):
        term = term.strip()
        if term.startswith("O("): continue
        mm = re.fullmatch(r"(?:(\d+)\*)?(\d+)(?:\^(-?\d+))?", term)
        a = int(mm.group(1) or 1); base = int(mm.group(2)); k = int(mm.group(3) or 1)
        if base != p: a, k = base, 0
        val += a * QQ(p)**k
    return K(val) + O(K(p)**(int(re.search(r"O\(\d+\^(\d+)\)", s).group(1)) if re.search(r"O\(\d+\^(\d+)\)", s) else prec))
def parse_pt(s):
    x, y, z = s.strip("()").split(" : "); return parse(x), parse(y)
class Logger:
    def __init__(self, E):
        self.E = E; self.Ep = E.change_ring(K); self.Np = E.Np(p); self.F = E.formal_group().log(prec + 10)
    def log(self, X, Y):
        R = self.Ep(X, Y); S = self.Np * R                                  # in the formal group (reduces to O)
        if S.is_zero(): return K(0)
        t = -S[0]/S[1]; assert t.valuation() >= 1, "not in the formal group"
        return self.F(t) / self.Np
t0 = time.time(); gens = {}; logs = {}
for name, E in (("E1", E1), ("E2", E2)):
    Em = E.minimal_model(); ph = Em.isomorphism_to(E); g = Em.gens(proof=False)
    assert len(g) == 1, f"{name}: expected rank 1 generators, got {len(g)}"
    sat, idx, _ = Em.saturation(g)                                          # proof artifact (C182 gap 3): must succeed and be 1
    assert idx == 1 and len(sat) == 1 and (sat[0] == g[0] or sat[0] == -g[0]), f"{name}: saturation index {idx} != 1 or basis changed"
    satnote = f"saturation index {idx} (asserted)"
    P = ph(g[0]); gens[name] = P; L = Logger(E); logs[name] = L
    json.dump({"curve": [str(c) for c in E.ainvs()], "P": [str(P[0]), str(P[1])], "height": float(g[0].height()), "saturation_index": int(idx)}, open(f"{OUT}/h2_gen_{m}_{n}_{name}.json", "w"))
    print(f"{name}: generator {P.xy() if abs(P[0]) < 10**15 else '(large)'} height {g[0].height():.4f} {satnote}; #E(F_p) = {L.Np}; log(P) valuation {L.log(*P.xy()).valuation()}", flush=True)
b1 = (K(0), K(a6 * 4 * U**2))                                              # phi_1(b), b = (0, 4U^2); phi_2(b) = O
logb1 = logs["E1"].log(*b1); logP1 = logs["E1"].log(*gens["E1"].xy()); logP2 = logs["E2"].log(*gens["E2"].xy())
def coords(x, y):
    l1 = logs["E1"].log(a6*x**2, a6*y) - logb1
    l2 = logs["E2"].log(a0/x**2, a0*y/x**3) if x != 0 else K(0)
    return l1/logP1, l2/logP2
print("known points:", flush=True)
for lst in d["rational"]:
    for s in lst:
        x, y, _ = [QQ(t) for t in s.strip("()").split(" : ")]
        if x == 0: print(f"  {s}: a = (0-based cusp) a1 = {(logs['E1'].log(a6*x**2, a6*y) - logb1)/logP1}, a2 = 0 (phi_2 = O)"); continue
        a1, a2 = coords(K(x), K(y)); print(f"  {s}: a1 = {a1}  a2 = {a2}")
res = []; excluded = 0; cosets = {}; tot = 0; t1 = time.time()
om = list(d["vectors"].keys())
for i, lst in enumerate(d["unrecognised"]):
    for s in lst:
        tot += 1
        x, y = parse_pt(s); a1, a2 = coords(x, y)                          # abort on any failure (C182): a skipped candidate would be an unsound gap
        v1, v2 = a1.valuation(), a2.valuation()
        if v1 < 0 or v2 < 0: excluded += 1; res.append({"omega": i, "v": [int(v1), int(v2)], "excluded": True}); continue
        c1 = int((a1 + O(K(p)**ndig)).lift()) % int(p)**ndig; c2 = int((a2 + O(K(p)**ndig)).lift()) % int(p)**ndig
        cosets[(c1, c2)] = cosets.get((c1, c2), 0) + 1; res.append({"omega": i, "coset": [c1, c2], "prec": [int(a1.precision_absolute()), int(a2.precision_absolute())]})
        if tot % 5000 == 0: print(f"  {tot} points, {excluded} excluded (non-integral a_i), {len(cosets)} distinct cosets mod p^{ndig}  [{time.time()-t1:.0f}s]", flush=True)
print(f"DONE: {tot} candidates; {excluded} excluded by non-integrality; {len(cosets)} distinct cosets (a1,a2) mod {p}^{ndig}; {time.time()-t0:.0f}s")
json.dump({"m": m, "n": n, "p": int(p), "ndig": ndig, "n_candidates": tot, "excluded_nonintegral": excluded, "n_cosets": len(cosets),
           "cosets": [[list(k), v] for k, v in cosets.items()], "points": res}, open(f"{OUT}/h2_cosets_{m}_{n}_p{p}{SUF}.json", "w"))
