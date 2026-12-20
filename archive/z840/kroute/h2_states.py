"""h2_states.py -- joint local state set W_q of H_2(Q_q) in the conventions of Bianchi's QC_bielliptic code (C173 item 1).
H_2: y^2 = f(x) even sextic (h2_bianchi.bianchi_sextic); f_1(z) = (a6 x^2, a6 y) on E_1, f_2(z) = (a0/x^2, a0 y/x^3) on E_2.
State of z:  w(z) = -lambda_q(phi_1 f_1 z) + lambda_q(phi_2 f_2 z) - 2 v_q(x(z))   [units of log q; lambda in SAGE's normalisation
(= 2*Silverman - N/6, C168) on the MINIMAL models -- Bianchi's `Wqprime`].  The -2 v(x) term cancels the cusp growth.
Charts (F29a fix): chart 'z' is x in Z_q; chart 'inf' (|x| > 1) is the z-chart of the REVERSED sextic f*(s) = s^6 f(1/s) restricted to
s = 0 mod q, with E_1* = E_2, E_2* = E_1 and w(1/s) = -w*(s).  Decidedness of the square class is tested on f (resp. f*), which is
integral in the chart coordinate: v(f) < j (odd q) / v(f) <= j-3 (q = 2) at ONE point decides the class on the whole cylinder.
Sampler (F29b fix): every child of a cylinder is probed for q <= 13, else {0,1,2,q-1,q//2} + 3 random children (8 probes).  A cylinder is
accepted when all probes are decided squares with the same w; discarded when a probe is a decided non-square (rigorous: the class is
constant on the cylinder); refined otherwise; capped at maxdepth (capped cylinders are recorded for h2_certify.py).
Split (F3 fix): the tree is cut into tasks at depth split_depth (default 2); every task refines a 3-level window and defers deeper
cylinders as new tasks (dynamic load balancing: the undecided zones around roots no longer serialise on one worker). Serial and
parallel runs process the identical task set.
Usage: python h2_states.py m n q [maxdepth=40] [jobs=1] [split_depth=2]  -> prints W_q, writes $KROUTE_OUT/h2_states_m_n_q.json"""
import sys, json, os, multiprocessing as mp
import random as _random
OUT = os.environ.get("KROUTE_OUT", "/home/researcher/perfect_cuboid_1000/data/kroute/iso")
_G = {}
def _task_runner(batch):
    """run a BATCH of tasks in one worker call (cuts dispatch/IPC overhead when tasks are tiny); merged result."""
    acc = {}; cap = 0; ncyl = 0; ccl = []; pend = []; zh = {}; acl = []
    for task in batch:
        a, c, n, l, p, z, al = _G['run_task'](task)
        for v, k in a.items(): acc[v] = acc.get(v, 0) + k
        cap += c; ncyl += n; ccl.extend(l); pend.extend(p); acl.extend(al)
        for k2, v2 in z.items(): zh[k2] = min(zh.get(k2, v2), v2)
    return (acc, cap, ncyl, ccl, pend, len(batch), zh, acl)
from sage.all import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from local_states import silverman_local_height
from h2_bianchi import bianchi_sextic

def main():
    m, n, q = int(sys.argv[1]), int(sys.argv[2]), Integer(sys.argv[3])
    maxdepth = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    d0 = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    f, Q = bianchi_sextic(m, n)
    a0, a2, a4, a6 = [ZZ(f[i]) for i in (0, 2, 4, 6)]
    R = f.parent(); xx = R.gen()
    fstar = a6 + a4*xx**2 + a2*xx**4 + a0*xx**6                           # s^6 f(1/s)
    E1 = EllipticCurve([0, a4, 0, a2*a6, a0*a6**2]); E2 = EllipticCurve([0, a2, 0, a0*a4, a0**2*a6])
    E1m, E2m = E1.minimal_model(), E2.minimal_model()
    ph1, ph2 = E1.isomorphism_to(E1m), E2.isomorphism_to(E2m)
    N1, N2 = E1m.discriminant().valuation(q), E2m.discriminant().valuation(q)
    K = Qp(q, maxdepth + 40)
    def lam_min(Em, ph, X, Y, N):
        u, r, s, tt = ph.tuple()
        xm = (X - r)/u**2; ym = (Y - s*u**2*xm - tt)/u**3
        res = ym**2 + Em.a1()*xm*ym + Em.a3()*ym - (xm**3 + Em.a2()*xm**2 + Em.a4()*xm + Em.a6())
        if not (res == 0) and res.valuation() < res.precision_absolute() - 12:   # zero up to the precision of the inputs (roots r are approximate); a convention error gives v(res) ~ 0
            raise AssertionError(f"transported point not on the minimal model: v(X)={X.valuation()} prec(X)={X.precision_absolute()} v(Y)={Y.valuation()} prec(Y)={Y.precision_absolute()} v(xm)={xm.valuation()} v(ym)={ym.valuation()} v(res)={res.valuation()} prec(res)={res.precision_absolute()} u={u}")
        return 2*silverman_local_height(Em, xm, ym, q) - QQ(N)/6          # Sage normalisation
    # generic Bianchi state for a sextic with coefficients (c0 = a0-like, c6 = a6-like) and targets (M1, p1, n1) = E_1-side, (M2, p2, n2) = E_2-side
    def w_generic(x, y, c0, c6, M1, p1, n1, M2, p2, n2):
        l1 = lam_min(M1, p1, c6*x**2, c6*y, n1)
        l2 = lam_min(M2, p2, c0/x**2, c0*y/x**3, n2)
        return -l1 + l2 - 2*x.valuation()
    # q-adic Weierstrass roots per chart with e_r = v(g'(r)) (g = f or f*): the undecided zone of r at depth j is {c : v(c - r) >= j - e_r}
    roots = {}
    for chart, g in (('z', f), ('inf', fstar)):
        gd = g.derivative(); lst = []
        Tring = PolynomialRing(K, 'T'); T = Tring.gen()
        for r, mult in g.change_ring(K).roots():
            if r == 0 or r.valuation() < 0: continue
            if chart == 'inf' and r.valuation() < 1: continue                  # inf chart covers s = 0 mod q only
            assert mult == 1, "repeated root"
            gt = g.change_ring(K)(r + T)                                        # Taylor expansion at r: sum g_i T^i
            vg = {i: (int(gt[i].valuation()) if gt[i] != 0 else None) for i in range(1, g.degree() + 1)}
            lst.append((r, int(gd(r).valuation()), vg))
        roots[chart] = lst
    def newton(vg, k):
        """on the annulus v(x-r) = k: (v(g) there, dominant index, margin to the second-smallest term)"""
        vals = sorted((v + i*k, i) for i, v in vg.items() if v is not None)
        vmin, imin = vals[0]; margin = (vals[1][0] - vmin) if len(vals) > 1 else 10**6
        return vmin, imin, margin
    zones_hit = {}                                                             # (chart, root index) -> shallowest depth at which a zone cylinder was deferred to the analytic treatment
    def in_zone(chart, c, j):
        """cylinder c + q^j Z_q lies in the undecided annulus k = v(c - r) >= 1 of a root r (v(g) on that annulus >= j)"""
        for i, (r, e, vg) in enumerate(roots[chart]):
            k = (K(c) - r).valuation()
            if k >= j: return i                                                # contains the root itself
            if k >= 1 and newton(vg, k)[0] >= j: return i
        return None
    NEED = 3 if q == 2 else 1
    def decided_class(chart, x, D):
        """Is the square class of g constant on the cylinder x + q^D Z_q?  Factor-wise criterion (exact, Newton-polygon style):
        g = c * prod_j (x - r_j) * g_irr; on the cylinder each Q_q-root factor keeps its valuation and its unit class iff
        v(x - r_j) <= D - NEED (the cylinder does not contain r_j and x - r_j is known to NEED more digits than its valuation);
        the root-free part g_irr has bounded valuation and is treated by the crude bound v(g_irr(x)) <= D - NEED."""
        g = f if chart == 'z' else fstar
        vsum = 0
        for r, e, vg in roots[chart]:
            v = (x - r).valuation()
            if v > D - NEED: return False
            vsum += v
        gv = g(x)
        if gv == 0: return False
        return gv.valuation() - vsum <= D - NEED
    def probe(chart, s, j):
        if s == 0: return ('undecided', None)
        fv = f(s) if chart == 'z' else fstar(s)
        if fv == 0: return ('undecided', None)
        vf = fv.valuation()
        if vf >= fv.precision_absolute() - 1: return ('undecided', None)
        if not decided_class(chart, s, j): return ('undecided', None)
        if not fv.is_square(): return ('bad', None)
        y = fv.sqrt()
        if chart == 'z': return ('ok', w_generic(s, y, a0, a6, E1m, ph1, N1, E2m, ph2, N2))
        return ('ok', -w_generic(s, y, a6, a0, E2m, ph2, N2, E1m, ph1, N1))   # f*: E_1* = E_2, E_2* = E_1; w(1/s) = -w*(s)
    accepted = {}; capped = 0; ncyl = 0; capped_cyl = []; accepted_cyl = []
    rng = _random.Random(12345)
    def children(j):
        if q <= 13: return list(range(q))
        base = {0, 1, 2, int(q) - 1, int(q) // 2}
        while len(base) < 8: base.add(rng.randrange(int(q)))
        return sorted(base)
    SPLIT = 3                                                          # levels a task refines before deferring deeper cylinders
    ZONE_DEFER = os.environ.get('H2_ZONE_DEFER', '0') == '1'            # factor-wise decidedness makes root neighbourhoods cheap; zone analysis is optional (certificate)
    def refine(r, j, chart, jmax):
        nonlocal capped, ncyl
        if j > jmax: pending.append((chart, int(ZZ(r)), int(j))); return   # defer: becomes a new task (dynamic load balancing)
        ncyl += 1
        vals = []
        for c in children(j):
            st, w = probe(chart, r + c*q**j, j)
            if st == 'bad': return                                      # decided non-square at one point => whole cylinder non-square
            vals.append((st, w))
        if all(st == 'ok' for st, _ in vals) and all(w == vals[0][1] for _, w in vals):
            accepted[vals[0][1]] = accepted.get(vals[0][1], 0) + 1; accepted_cyl.append([chart, str(ZZ(r)), int(j), str(vals[0][1])]); return
        if ZONE_DEFER and all(st == 'undecided' for st, _ in vals):
            zi = in_zone(chart, r, j)
            if zi is not None:                                                 # whole cylinder inside a root zone: analytic annulus treatment
                key = (chart, zi); zones_hit[key] = min(zones_hit.get(key, j), j); return
        if j >= maxdepth: capped += 1; capped_cyl.append([chart, str(ZZ(r)), int(j)]); return
        for c in range(q): refine(r + c*q**j, j + 1, chart, jmax)
    pending = []
    def run_task(task):
        nonlocal capped, ncyl
        import time as _t; t0 = _t.time()
        chart, r, j = task
        capped = 0; ncyl = 0; accepted.clear(); capped_cyl.clear(); pending.clear(); zones_hit.clear(); accepted_cyl.clear()
        refine(K(r), j, chart, j + SPLIT - 1)
        dt = _t.time() - t0
        if dt > 30: print(f"  slow task {chart} r={r} d={j}: cylinders {ncyl} capped {capped} deferred {len(pending)} {dt:.0f}s", file=sys.stderr, flush=True)
        return (dict(accepted), capped, ncyl, list(capped_cyl), list(pending), dict(zones_hit), list(accepted_cyl))
    d0 = max(d0, 1)
    tasks = [('z', r, d0) for r in range(q**d0)] + [('inf', r, d0) for r in range(0, q**d0, q)]
    print(f"H2 ({m},{n}) q={q}: {len(tasks)} tasks at depth {d0}, jobs={jobs}, maxdepth={maxdepth}", flush=True)
    import time as _time, collections
    tot_acc = {}; tot_cap = 0; tot_cyl = 0; tot_ccl = []; ndone = 0; t_start = _time.time(); queue = collections.deque(tasks)
    last_print = [0]
    tot_zones = {}; tot_acl = []
    def merge(res):
        nonlocal tot_cap, tot_cyl, ndone
        acc, cp, nc, ccl, newt, nb, zh, acl = res
        for v, c in acc.items(): tot_acc[v] = tot_acc.get(v, 0) + c
        tot_cap += cp; tot_cyl += nc; tot_ccl.extend(ccl); queue.extend(newt); ndone += nb; tot_acl.extend(acl)
        for k2, v2 in zh.items(): tot_zones[k2] = min(tot_zones.get(k2, v2), v2)
        if ndone - last_print[0] >= 5000:
            last_print[0] = ndone; print(f"  progress: tasks done {ndone} queued {len(queue)} cylinders {tot_cyl} capped {tot_cap} states {len(tot_acc)} {(_time.time()-t_start)/60:.1f} min", file=sys.stderr, flush=True)
    def take_batch():
        b = max(1, min(64, len(queue) // (8 * max(jobs, 1))))
        return [queue.popleft() for _ in range(min(b, len(queue)))]
    _G['run_task'] = run_task
    if jobs <= 1:
        while queue: merge(_task_runner(take_batch()))
    else:
        with mp.get_context('fork').Pool(jobs) as pool:
            inflight = []
            while queue or inflight:
                while queue and len(inflight) < 4 * jobs: inflight.append(pool.apply_async(_task_runner, (take_batch(),)))
                ready = [a for a in inflight if a.ready()]
                if not ready: _time.sleep(0.01); continue
                for a in ready: inflight.remove(a); merge(a.get())
    accepted, capped, ncyl, capped_cyl = tot_acc, tot_cap, tot_cyl, tot_ccl
    print(f"  tasks processed: {ndone} in {(_time.time()-t_start)/60:.1f} min; root zones deferred: {len(tot_zones)}", file=sys.stderr, flush=True)
    # ---- analytic annulus treatment of each deferred root zone (consultant C173 item 3 / opus review F8) ----
    # Points of the zone: x = r + q^k u (u unit), k >= j0 - e_r.  On the annulus of index k the Silverman branch data of both targets are
    # functions of k (leading-term dominance near the 2-torsion image), so the state is constant on the annulus: we evaluate it at every
    # unit class u mod q (and u mod q^2 for q = 2) and REQUIRE constancy, and we continue in k until (i) the state equals the branch
    # value on 3 consecutive annuli and (ii) F8 saturation holds (v(B) >= N/2 on every multiplicative target); beyond that the state is
    # the branch value (h2_branches.py).  Failure of constancy or of saturation within k_max is reported as a zone flag (NOT certified).
    zone_info = []
    def stateB(chart, x, y):
        """(w, [v(B) or None per multiplicative target], [N per target]) at a square point"""
        if chart == 'z': tg = [(E1m, ph1, N1, a6*x**2, a6*y), (E2m, ph2, N2, a0/x**2, a0*y/x**3)]; w = w_generic(x, y, a0, a6, E1m, ph1, N1, E2m, ph2, N2)
        else: tg = [(E2m, ph2, N2, a0*x**2, a0*y), (E1m, ph1, N1, a6/x**2, a6*y/x**3)]; w = -w_generic(x, y, a6, a0, E2m, ph2, N2, E1m, ph1, N1)
        vb = []
        for Em, ph, N, X, Y in tg:
            u_, r_, s_, t_ = ph.tuple(); xm = (X - r_)/u_**2; ym = (Y - s_*u_**2*xm - t_)/u_**3
            if not Em.has_multiplicative_reduction(q) or xm.valuation() < 0: vb.append(None); continue
            B = 2*ym + Em.a1()*xm + Em.a3(); A = 3*xm**2 + 2*Em.a2()*xm + Em.a4() - Em.a1()*ym
            vb.append(None if (A.valuation() <= 0 or B.valuation() <= 0) else (int(B.valuation()), int(N)))
        return w, vb
    for (chart, zi), j0 in sorted(tot_zones.items()):
        r, e, vg = roots[chart][zi]; g = f if chart == 'z' else fstar
        k0 = 1                                                               # every root's analysis covers ALL annuli k >= 1 (duplicates with the main tree are harmless)
        others = [rr for rr, _, _ in roots[chart] if rr != r]
        wb = (w_generic(r, K(0), a0, a6, E1m, ph1, N1, E2m, ph2, N2) if chart == 'z' else -w_generic(r, K(0), a6, a0, E2m, ph2, N2, E1m, ph1, N1))
        UD = 30; need = 3 if q == 2 else 1
        def annulus(k):
            """valuation tree in the unit u of x = r + q^k u: (states->cells, capped, all_saturated, dominated)"""
            vmin, imin, margin = newton(vg, k); dominated = margin >= need    # square class of g decided by u mod q^need when dominated
            st_cells = {}; cap = [0]; sat = [True]; nodes = [0]
            def probe_u(uc, d):
                x = r + q**k * K(uc)
                if x == 0: return ('undecided', None, True)
                gv = g(x)
                if gv == 0 or gv.valuation() >= gv.precision_absolute() - 1: return ('undecided', None, True)
                decided = dominated or decided_class(chart, x, k + d)           # factor-wise criterion: x known mod q^(k+d)
                if not decided: return ('undecided', None, True)
                if not gv.is_square(): return ('bad', None, True)
                w, vb = stateB(chart, x, gv.sqrt())
                return ('ok', w, all(item is None or item[0] >= item[1]/2 for item in vb))
            def ref(uc, d):
                nodes[0] += 1
                if nodes[0] > 3000000: cap[0] += 1; return
                for rr in others:                                              # a u-cylinder containing ANOTHER root belongs to that root's analysis
                    if (r + q**k * K(uc) - rr).valuation() >= k + d: return
                if nodes[0] % 200000 == 0: print(f"    annulus k={k}: {nodes[0]} u-nodes, states so far {[str(v) for v in st_cells]}", file=sys.stderr, flush=True)
                vals = []
                for c in children(d):
                    stt, w, ok = probe_u(uc + c*q**d, d)
                    if stt == 'bad': return
                    vals.append((stt, w, ok))
                if all(stt == 'ok' for stt, _, _ in vals) and all(w == vals[0][1] for _, w, _ in vals):
                    st_cells[vals[0][1]] = st_cells.get(vals[0][1], 0) + 1
                    if not all(ok for _, _, ok in vals): sat[0] = False
                    return
                if d >= UD: cap[0] += 1; return
                for c in range(q): ref(uc + c*q**d, d + 1)
            for uc in range(1, q**need):
                if uc % q: ref(K(uc), need)                                     # unit classes mod q^need
            return st_cells, cap[0], sat[0], dominated
        ann = []; sat_run = 0; flag = None; k = k0
        while k <= k0 + 80:
            st_cells, cap, satur, dom = annulus(k)
            if cap: flag = f"u-tree capped (relative depth {UD} or node budget) on annulus k={k}"; break
            ann.append((k, {str(v): c for v, c in st_cells.items()}, satur, dom))
            for v, c in st_cells.items(): accepted[v] = accepted.get(v, 0) + c
            if st_cells:
                sat_run = sat_run + 1 if (set(st_cells) == {wb} and satur and dom) else 0   # annuli without square points neither count nor reset
            if sat_run >= 3: break
            k += 1
        if flag is None and sat_run < 3: flag = f"no saturation by k={k}"
        zone_info.append({"chart": chart, "root": str(r), "e": e, "vg": {str(i): v for i, v in vg.items()}, "j0": int(j0), "k0": int(k0), "branch_value": str(wb), "annuli": ann, "k_sat": int(k) if flag is None else None, "flag": flag})
        print(f"  zone {chart} v(r)={r.valuation()} e={e} vg={vg} j0={j0} k0={k0}: annuli {[(a[0], a[1], 'dom' if a[3] else 'tie') for a in ann if a[1]]} branch {wb} -> {'saturated at k=%d' % k if flag is None else 'FLAG: ' + flag}", file=sys.stderr, flush=True)
    W = sorted(accepted, key=lambda v: QQ(v))
    print(f"H2 ({m},{n}) q={q} maxdepth={maxdepth}: cylinders {ncyl}, accepted cells {sum(accepted.values())}, capped {capped} (inf-chart capped {sum(1 for c in capped_cyl if c[0]=='inf')})")
    print(f"  |W_q| = {len(W)}: {[str(v) for v in W]}   (cells per value {[accepted[v] for v in W]})   E1 {E1m.local_data(q).kodaira_symbol()} c={E1m.tamagawa_number(q)}, E2 {E2m.local_data(q).kodaira_symbol()} c={E2m.tamagawa_number(q)}")
    json.dump({"m": m, "n": n, "q": int(q), "maxdepth": maxdepth, "split_depth": d0, "cylinders": ncyl, "capped": capped, "capped_cyl": capped_cyl,
               "W": [[str(v), accepted[v]] for v in W], "zones": zone_info, "accepted_cyl": tot_acl, "version": "F29-fixed+factorwise 2026-08-29"}, open(f"{OUT}/h2_states_{m}_{n}_q{q}.json", "w"))

if __name__ == "__main__": main()
