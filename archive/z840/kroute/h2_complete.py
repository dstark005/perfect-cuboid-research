"""h2_complete.py m n p [dump.json] -- QC ROOT-COMPLETENESS AUDIT (C182 gap 2).
Exhaustive residue tree: for each residue disc (rho series from the instrumented Bianchi run) and ALL omega in Omega at once, enumerate every
residue t mod p^j with rho(t) = omega (mod p^(j+vmin)), lifting all p children, j = 1..J (J = N - vmin = the precision of rho).  Every
level-J ball is a modular root class; it is classified Hensel-UNIQUE (v(G(t0)) > 2 v(G'(t0)), G = p^-vmin (rho - omega)) or AMBIGUOUS, and
compared with the roots Bianchi's polrootspadic retained (same disc, same omega, congruent mod p^min(J, prec)).  Automorphism-fixed discs
(rho even: coefficient u_1 = 0): the double root at t = 0 for omega_0 = rho(0) is handled by proving h(t) = (R(t) - u_0)/t^2 is a unit on Z_p
(v(u_2) < v(u_i) for all i >= 3), so t = 0 is its only root; omega_0 is excluded from the tree on that disc.
Output: h2_complete_{m}_{n}_p{p}.json with every unmatched or ambiguous ball (the candidates Bianchi's list may lack)."""
import sys, json, os, re, time
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
m, n, p = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); TOL = int(os.environ.get('H2_MATCH_DIGITS', '10'))
dump = sys.argv[4] if len(sys.argv) > 4 else f"{OUT}/qc_dump_{m}_{n}_p{p}_ours_prec20.json"
d = json.load(open(dump)); nprec = d["n"]
def parse(s):
    s = s.strip(); val = 0; prec = None
    for term in s.split(" + "):
        term = term.strip()
        mm = re.fullmatch(r"O\((\d+)(?:\^(-?\d+))?\)", term)
        if mm: prec = int(mm.group(2) or 1); continue
        mm = re.fullmatch(r"(?:(\d+)\*)?(\d+)(?:\^(-?\d+))?", term)
        a = int(mm.group(1) or 1); base = int(mm.group(2)); k = int(mm.group(3) or 1)
        if base != p: a, k = base, 0
        assert k >= 0, "negative valuation in %r" % s
        val += a * p**k
    return val, prec
def vp(x):
    if x == 0: return 10**9
    v = 0
    while x % p == 0: x //= p; v += 1
    return v
Om = [parse(s) for s in d["Omega"]]                                        # (value mod p^prec, prec)
PO = min(pr for _, pr in Om); MO = p**PO
# Bianchi's roots per (disc, omega index): list of (t = stored/p, precision of t)
broots = {}
for rec in d["roots"]:
    di, l = rec[0], rec[1]
    if isinstance(rec[2], str): broots.setdefault((di, l), []).append(("double", None)); continue
    for s in rec[2]:
        val, pr = parse(s); assert val % p == 0; broots.setdefault((di, l), []).append((val // p, pr - 1))
results = {"discs": [], "extra": []}; t0 = time.time()
for disc in d["discs"]:
    di = disc["idx"]; vmin = disc["vmin"]; N = disc["N"]; M = disc["M"]; assert vmin >= 0
    us = [u for u, e in disc["coeffs"]]; pe = min(e for u, e in disc["coeffs"] if e < 10**6)      # coefficient precision (of R = p^-vmin rho)
    J = N - vmin                                                             # R accurate mod p^J as a value
    PR = min(pe, PO - vmin); MR = p**PR                                      # arithmetic modulus for R and omega'
    om_p = {}                                                                # omega' = omega / p^vmin  mod p^PR -> index
    for i, (val, pr) in enumerate(Om):
        assert val % p**vmin == 0, "omega not divisible by p^vmin"
        om_p.setdefault((val // p**vmin) % MR, []).append(i)
    fixed = None
    if us[1] % MR == 0:                                                      # rho even: double root at t=0 for omega_0 = p^vmin u_0
        u0 = us[0] % MR; idx0 = om_p.get(u0)
        v2 = vp(us[2]); ok = all(vp(us[i]) > v2 for i in range(3, M) if us[i] % MR)
        fixed = {"omega_index": idx0, "v(u2)": v2, "cofactor_unit_certified": ok}
        print(f"disc {di} {disc['P']}: rho even; fixed-point omega index {idx0}; cofactor h=(R-u0)/t^2 unit on Z_p: {ok} (v(u2)={v2})", flush=True)
        if ok and idx0 is not None:
            for i in idx0: pass
            del om_p[u0]                                                      # its only root is t = 0 (certified)
    def R_at(t, mod):
        r = 0
        for u in reversed(us): r = (r*t + u) % mod
        return r
    front = [0]; sizes = []
    for j in range(1, J + 1):
        mod = p**j; S = set(k % mod for k in om_p.keys())
        nxt = []
        for t in front:
            for c in range(p):
                tt = t + c*p**(j-1)
                if R_at(tt, mod) in S: nxt.append(tt)
        front = nxt; sizes.append(len(front))
    # classify level-J balls
    uniq = amb = matched = 0; extra = []; per_om = {}; digits = []
    for t in front:
        x = R_at(t, MR)
        # omega index: match mod p^J (values distinct there)
        cands = [i for key, idxs in om_p.items() if key % p**J == x % p**J for i in idxs]
        assert len(cands) >= 1, "ball without omega"
        if len(cands) > 1: amb_omega = True
        i = cands[0]; omv = (Om[i][0] // p**vmin) % MR
        G = (x - omv) % MR; vG = vp(G) if G else PR
        Gd = 0
        for k in range(M - 1, 0, -1): Gd = (Gd*t + k*us[k]) % MR
        vGd = vp(Gd) if Gd else PR
        hensel = vG > 2*vGd
        uniq += hensel; amb += (not hensel)
        hit = False; hit_digits = 0
        for r, pr in broots.get((di, i), []):
            if r == "double": continue
            k = min(J, pr, TOL)                                              # polrootspadic roots are roots of an exact truncation: reliable to ~TOL digits only
            if (r - t) % p**k == 0: hit = True; hit_digits = max(hit_digits, max(kk for kk in range(1, J + 1) if (r - t) % p**kk == 0)); break
        matched += hit
        if hit: digits.append(hit_digits)
        results.setdefault("all_balls", []).append((di, i, t, int(vGd), hit))
        if not hit or not hensel: extra.append({"disc": di, "omega": i, "t": t, "J": J, "hensel": hensel, "vG": vG, "vGd": vGd, "matched": hit, "vector": d.get("vectors", {}).get(d["Omega"][i]) if "vectors" in d else None})
    # Bianchi roots not covered by any ball (should not happen)
    balls = set(front); orphan = 0
    for (dd, l), lst in broots.items():
        if dd != di: continue
        for r, pr in lst:
            if r == "double": continue
            k = min(J, pr)
            if not any((r - t) % p**k == 0 for t in front): orphan += 1
    import collections
    print(f"disc {di}: frontier {sizes[-4:]} -> {len(front)} balls at J={J}; Hensel-unique {uniq}, ambiguous {amb}; matched to Bianchi roots {matched} (agreement digits: {sorted(collections.Counter(digits).items())}); UNMATCHED {len(front)-matched}; Bianchi roots outside all balls {orphan}  [{time.time()-t0:.0f}s]", flush=True)
    results["discs"].append({"idx": di, "J": J, "frontier": sizes, "balls": len(front), "unique": uniq, "ambiguous": amb, "matched": matched, "orphan_bianchi": orphan, "fixed": fixed})
    results["extra"].extend(extra)
# Hensel grouping (review #6 (iv)): a modular class at level J with d = v(G'(t0)) determines its analytic root only modulo p^(J-d); group
# the level-J classes by (disc, omega, t mod p^(J-d)) -- each group must contain EXACTLY ONE retained Bianchi root, and its uncertainty ball
# (radius p^-(J-d)) must be small enough that one coset mod p^ndig is determined (J - d >= ndig + 1 with the log's valuation loss <= 1).
groups = {}
for di, i, t, dd, hit in results.get("all_balls", []):
    Jd = [x["N"] - x["vmin"] for x in d["discs"] if x["idx"] == di][0] - dd
    groups.setdefault((di, i, t % p**Jd), []).append((t, dd, hit))
nb = 0; bad_groups = []
for key, lst in groups.items():
    di, i, tt = key
    # retained Bianchi roots in this group's neighbourhood
    Jd = [x["N"] - x["vmin"] for x in d["discs"] if x["idx"] == di][0] - lst[0][1]
    nroots = sum(1 for r, pr in broots.get((di, i), []) if r != "double" and (r - tt) % p**min(Jd, pr) == 0)
    if nroots != 1 or Jd < 9: bad_groups.append((key, len(lst), nroots, Jd))
print(f"Hensel groups (disc, omega, t mod p^(J-d)): {len(groups)} (retained Bianchi roots: {sum(1 for k, v in broots.items() for r, pr in v if r != 'double')}); groups without exactly one retained root or with J-d < 9: {len(bad_groups)}" + (f" e.g. {bad_groups[:3]}" if bad_groups else ""))
results["hensel_groups"] = len(groups); results["bad_groups"] = bad_groups[:100]
print(f"TOTAL extra candidates (unmatched or ambiguous balls): {len(results['extra'])}")
json.dump(results, open(f"{OUT}/h2_complete_{m}_{n}_p{p}.json", "w"))
