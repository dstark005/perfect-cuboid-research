"""h2_findgen.py m n name [jobs] -- find a NON-TORSION RATIONAL POINT on Bianchi's E_name (name = E1 or E2) of fiber (m,n) when Sage's
mwrank and PARI's default ellrank fail (rank 1 proven, generator of large height).  Strategy, run in parallel over the curves of the
Q-isogeny class (a point on any member transfers to E_name by an explicit isogeny chain): (a) PARI ellrank with effort 5, 12, 25;
(b) 2-covering quartics from PARI ell2cover + hyperellratpoints with growing height bounds.  The first point found is written to
h2_gen_found_{m}_{n}_{name}.json = {"curve": ainvs of the class member, "P": [x, y]}; h2_qc_run.py transfers it through the class."""
import sys, json, os, time, multiprocessing as mp
from sage.all import *
D = __file__.rsplit('/', 1)[0]; sys.path.insert(0, D)
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
from h2_bianchi import bianchi_sextic
m, n, name = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 8
f, Q = bianchi_sextic(m, n); a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
E = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]) if name == "E1" else EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
Em = E.minimal_model(); cls = Em.isogeny_class(); curves = list(cls.curves)
print(f"{name}: class of {len(curves)} curves; conductor {Em.conductor()}", flush=True)
tasks = []
for i, C in enumerate(curves):
    for eff in (5, 12, 25): tasks.append(("ellrank", i, eff))
    for bound in (10**5, 10**6, 10**7): tasks.append(("cover", i, bound))
def work(task):
    kind, i, par = task; C = curves[i]; t0 = time.time()
    try:
        if kind == "ellrank":
            r = gp(f"ellrank(ellinit({list(C.ainvs())}), {par})"); pts = r[4]
            if len(pts) >= 1:
                P = C(QQ(str(pts[1][1])), QQ(str(pts[1][2])))
                if P.order() == oo: return (task, [str(P[0]), str(P[1])], time.time() - t0)
            return (task, None, time.time() - t0)
        # 2-covering quartics: PARI ell2cover returns [quartic, map] pairs; search rational points on each quartic
        covs = gp(f"ell2cover(ellinit({list(C.ainvs())}))")
        for k in range(1, len(covs) + 1):
            quart = covs[k][1]; R = PolynomialRing(QQ, 'x'); qpoly = R(str(quart).replace('^', '**')) if False else None
            # evaluate the quartic's coefficients via PARI
            coeffs = [QQ(str(gp(f"polcoeff({quart}, {d})"))) for d in range(5)]
            qpoly = R(coeffs)
            try: pts = qpoly.parent()(qpoly).hyperelliptic_rational_points if False else None
            except Exception: pts = None
            H = HyperellipticCurve(qpoly) if qpoly.degree() == 4 and qpoly.discriminant() != 0 else None
            if H is None: continue
            found = H.rational_points(bound=par) if par <= 10**5 else [pt for pt in gp(f"hyperellratpoints({quart}, {par})")]
            for pt in found:
                try:
                    if par <= 10**5:
                        x, y = QQ(pt[0]), QQ(pt[1])
                    else:
                        x, y = QQ(str(pt[1])), QQ(str(pt[2]))
                    # map to the curve via PARI's second component
                    img = gp(f"subst(subst({covs[k][2]}, x, {x}), y, {y})")
                    P = C(QQ(str(img[1])), QQ(str(img[2])))
                    if P.order() == oo: return (task, [str(P[0]), str(P[1])], time.time() - t0)
                except Exception: continue
        return (task, None, time.time() - t0)
    except Exception as e:
        return (task, f"err {str(e)[:60]}", time.time() - t0)
t0 = time.time(); found = None
with mp.get_context('fork').Pool(jobs) as pool:
    for task, res, dt in pool.imap_unordered(work, tasks):
        print(f"  {task}: {'POINT' if isinstance(res, list) else res} [{dt:.0f}s]", flush=True)
        if isinstance(res, list):
            found = {"curve": [str(c) for c in curves[task[1]].ainvs()], "P": res, "method": list(task), "name": name}
            json.dump(found, open(f"{OUT}/h2_gen_found_{m}_{n}_{name}.json", "w")); print("FOUND:", found, flush=True); pool.terminate(); break
print("DONE" if found else "NO POINT FOUND", f"[{time.time()-t0:.0f}s]")
