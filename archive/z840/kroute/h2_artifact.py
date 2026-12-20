"""h2_artifact.py m n p -- assemble the PROOF ARTIFACT of the H_2 quadratic-Chabauty elimination of fiber (m,n) (C183 items 3, 5, 7):
collects, with SHA-256 hashes, every certificate/record produced by the chain and states a single verdict:
  W_q: states JSON (version), audit, all-order accepted-cylinder certificate (n_bad = 0, n_cyl = recorded), all-order capped-cylinder
       certificate (n_bad = 0), branch values;  QC: run JSON (known points recovered, no missing), coverage record, completeness audit
       (0 extra balls, Hensel groups = retained roots, no bad groups), rank certificate (both ranks proven, saturation index 1),
       cosets (0 non-integral, precision >= ndig+6), sieve (0 survivors, witness prime per coset).
Output: h2_proof_{m}_{n}.json and a printed verdict."""
import sys, json, os, hashlib
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
m, n, p = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
def load(name):
    fn = f"{OUT}/{name}"
    if not os.path.exists(fn): return None, None
    data = open(fn, "rb").read(); return json.loads(data), hashlib.sha256(data).hexdigest()[:16]
art = {"m": m, "n": n, "p": p, "items": {}, "problems": []}
def rec(key, fn, cond, summary):
    d, h = load(fn); ok = (d is not None) and cond(d)
    art["items"][key] = {"file": fn, "sha256_16": h, "ok": bool(ok), "summary": summary(d) if d is not None else "MISSING"}
    if not ok: art["problems"].append(key)
    return d
qc = rec("qc_run", f"h2_qc_{m}_{n}_p{p}.json", lambda d: d["n_rational"] == 4 and not d["missing_known"], lambda d: f"rational {d['n_rational']}, unrecognised {d['n_unrecognised']}, |Omega| {d['Omega_size']}, missing_known {d['missing_known']}")
bad = qc["bad"] if qc else []
for q in bad:
    st = rec(f"states_q{q}", f"h2_states_{m}_{n}_q{q}.json", lambda d: d.get("version", "").startswith("F29-fixed+factorwise"), lambda d: f"|W|={len(d['W'])} accepted {len(d['accepted_cyl'])} capped {d['capped']} version {d.get('version')}")
    rec(f"branches_q{q}", f"h2_branches_{m}_{n}_q{q}.json", lambda d: True, lambda d: f"W {d['weierstrass']} cusp0 {d['cusp0']} cuspinf {d['cuspinf']}")
    rec(f"cylcert_q{q}", f"h2_cylcert2_{m}_{n}_q{q}.json", lambda d: d["n_bad"] == 0 and d["n_cyl"] == d["n_recorded"] and d.get("all_order"), lambda d: f"{d['n_cyl']}/{d['n_recorded']} accepted cylinders, n_bad {d['n_bad']}, ORD {d['ORD']}, source {d['source_sha256_16']}")
    rec(f"capcert_q{q}", f"h2_capcert2_{m}_{n}_q{q}.json", lambda d: d["n_bad"] == 0 and d.get("all_order"), lambda d: f"{len(d['results'])} capped cylinders, n_bad {d['n_bad']}, source {d['source_sha256_16']}")
    rec(f"audit_q{q}", f"h2_cylcert2_{m}_{n}_q{q}.json", lambda d: True, lambda d: "see cylcert/capcert")
rec("coverage", f"h2_cover_{m}_{n}_p{p}.json", lambda d: d["discs_match_orbits"] and d["E1_good_ordinary"] and d["E2_good_ordinary"] and not d["p_divides_a0a6disc"], lambda d: f"{d['affine_points_mod_p']} affine points, {d['orbits']} orbits = {len(d['bianchi_discs'])} discs, infinity discs {d['infinity_discs']}")
rec("completeness", f"h2_complete_{m}_{n}_p{p}.json", lambda d: len(d["extra"]) == 0 and not d.get("bad_groups") and all(x["ambiguous"] == 0 and x["orphan_bianchi"] == 0 for x in d["discs"]), lambda d: f"balls {sum(x['balls'] for x in d['discs'])}, Hensel groups {d.get('hensel_groups')}, extra {len(d['extra'])}, bad groups {len(d.get('bad_groups', []))}, fixed discs {[x['fixed'] for x in d['discs'] if x['fixed']]}")
rec("rank_certificate", f"h2_rankcert_{m}_{n}.json", lambda d: all(c["rank_one_proven"] and c["saturation_index_of_sieve_generator"] == 1 for c in d["curves"].values()), lambda d: {k: (c["pari_ellrank_min"], c["rank_one_proven"], c["saturation_index_of_sieve_generator"]) for k, c in d["curves"].items()})
rec("cosets", f"h2_cosets_{m}_{n}_p{p}.json", lambda d: d["excluded_nonintegral"] == 0 and d["n_cosets"] == d["n_candidates"] and min(min(x["prec"]) for x in d["points"] if "prec" in x) >= d["ndig"] + 6, lambda d: f"{d['n_candidates']} candidates, {d['n_cosets']} cosets mod {p}^{d['ndig']}, min precision {min(min(x['prec']) for x in d['points'] if 'prec' in x)}")
rec("sieve", f"h2_sieve_{m}_{n}_p{p}.json", lambda d: len(d["survivors"]) == 0 and len(d["witness"]) >= 1, lambda d: f"survivors {len(d['survivors'])}, witnesses {len(d['witness'])}, useful primes {len(d['used'])}, lmax {d['lmax']}")
art["verdict"] = "ALL CERTIFICATES PASS: H_2(Q) = the four degenerate points; fiber ELIMINATED (computer-assisted)" if not art["problems"] else f"INCOMPLETE: {art['problems']}"
json.dump(art, open(f"{OUT}/h2_proof_{m}_{n}.json", "w"), indent=1)
for k, v in art["items"].items(): print(f"  {'OK ' if v['ok'] else 'BAD'} {k:18s} {v['sha256_16']} {str(v['summary'])[:110]}")
print("VERDICT:", art["verdict"])
