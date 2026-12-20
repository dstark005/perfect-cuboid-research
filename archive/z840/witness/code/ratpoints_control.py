#!/usr/bin/env python3
"""ratpoints_control.py -- 20-fiber control for the ratpoints intersection
engine at exactly B=50000.

Ground truth: saved W6 exhaustive results (witness_search.py, B=50000, P=0,
opp_only=1 — verified from the launch command in RUNNING_JOBS.md and the
checked-count parity) — 36 near-miss (a,b) across 19 fibers, all
opposite-parity.

Parity note (C15): witness_search with opp_only=1 tests only (a,b) with
a%2 != b%2; the both-odd coprime pairs yield only 2x-scaled (even) bricks.
The ratpoints engine is parity-agnostic and enumerates ALL coprime (a,b).
Therefore the correct comparison is:

  set(new sp_only) == set(saved W6 near_ab) ∪ set(new sp_only ∩ both-odd)
  i.e. saved ⊆ new, AND (new \\ saved) ⊆ both-odd.

Per-fiber PASS:
  1. sub_ok      — new engine status ok/CANDIDATE (every returned (t,w)
                   exact-substituted into its quartic; no error/mismatch);
  2. saved_covered — every saved W6 (a,b) appears in the new output
                   (no missing witnesses);
  3. extra_ok    — every new (a,b) not in saved is both-odd (the 2x-scaling
                   class C15; never a primitive-cuboid witness);
  4. live parity — on 2 fibers, live witness_search search_fiber (both
                   variants) reproduces the saved set (ground-truth guard).

New-engine wall+CPU per fiber; speedup vs the old engine measured on the
live-parity fibers (opp_only variant = same parity class).
Exit 0 + /tmp/control_pass.json iff 20/20.
"""
import sys, os, json, time, math
try:
    sys.set_int_max_str_digits(10_000_000)
except AttributeError:
    pass
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "code"))
import ratpoints_sweep as R
import witness_search as W

B = 50000
GT = json.load(open("/tmp/known_near_ground_truth.json"))
LIVE_PARITY_FIBS = {(99, 64), (97, 20)}   # one saved-full, one saved-truncated

def both_odd(a, b):
    return (a % 2) == (b % 2)

def main():
    near_fibs = sorted((int(k.split(",")[0]), int(k.split(",")[1]))
                       for k, v in GT.items()
                       if v["near"] and 50000 in v["B"])
    control_fibs = near_fibs + [(98, 47)]
    assert len(control_fibs) == 20, len(control_fibs)
    rows = []; all_pass = True
    for i, (m, n) in enumerate(control_fibs):
        g = GT.get(f"{m},{n}", {"near": []})
        saved = {tuple(x) for x in g["near"]}
        # parity audit of saved set
        saved_parity = {tuple(x) for x in saved if both_odd(*x)}
        t0 = time.time()
        rec = R.sweep_fiber(m, n, B, timeout=180)
        wall_new = time.time() - t0
        new = {tuple(x) for x in rec.get("sp_only_ab", [])}
        sub_ok = rec["status"] in ("ok", "CANDIDATE")
        saved_covered = saved <= new
        extra = new - saved
        extra_ok = all(both_odd(*x) for x in extra)
        # all saved should be opposite-parity (C15); flag any both-odd saved
        saved_all_opp = all(not both_odd(*x) for x in saved)
        live_opp = live_all = None
        wall_live_opp = wall_live_all = None
        if (m, n) in LIVE_PARITY_FIBS:
            t0 = time.time()
            o = W.search_fiber(m, n, B, log_near=True, P=0, opp_only=True)
            wall_live_opp = round(time.time() - t0, 1)
            live_opp = {tuple(x) for x in o["near_ab"]}
            t0 = time.time()
            a_ = W.search_fiber(m, n, B, log_near=True, P=0, opp_only=False)
            wall_live_all = round(time.time() - t0, 1)
            live_all = {tuple(x) for x in a_["near_ab"]}
        fp = (sub_ok and saved_covered and extra_ok and saved_all_opp
              and (live_opp is None or live_opp <= new)
              and (live_all is None or new == live_all))
        all_pass = all_pass and fp
        row = {"m": m, "n": n, "pass": fp, "status": rec["status"],
               "sub_ok": sub_ok, "nP": rec.get("nP"), "nQ": rec.get("nQ"),
               "n_new": len(new), "n_saved": len(saved),
               "n_extra_bothodd": len([x for x in extra if both_odd(*x)]),
               "n_extra_bad": len(extra) - len([x for x in extra if both_odd(*x)]),
               "saved_covered": saved_covered, "extra_ok": extra_ok,
               "missing": sorted(saved - new),
               "extra": sorted(extra),
               "live_opp": sorted(live_opp) if live_opp is not None else None,
               "live_all_n": len(live_all) if live_all is not None else None,
               "live_opp_subset_of_new": (live_opp <= new) if live_opp is not None else None,
               "new_eq_live_all": (new == live_all) if live_all is not None else None,
               "max_h_P": rec.get("max_h_P"), "max_h_Q": rec.get("max_h_Q"),
               "wall_new_s": round(wall_new, 2), "cpu_new_s": rec.get("cpu_s"),
               "wall_live_opp_s": wall_live_opp, "wall_live_all_s": wall_live_all,
               "speedup_vs_opp": (round(wall_live_opp / wall_new, 1)
                                   if wall_live_opp else None)}
        rows.append(row)
        print(f"[{i+1:2d}/20] ({m},{n}) {'PASS' if fp else 'FAIL'} "
              f"nP={row['nP']} nQ={row['nQ']} new={len(new)} saved={len(saved)} "
              f"extra(both-odd)={row['n_extra_bothodd']} "
              f"new={row['wall_new_s']}s cpu={row['cpu_new_s']}s "
              f"live_opp={row['wall_live_opp_s']}s", flush=True)
    wnew = sorted(r["wall_new_s"] for r in rows)
    wcpu = sorted(r["cpu_new_s"] for r in rows)
    med = len(rows) // 2
    summary = {"B": B, "fibers": len(rows),
               "pass": sum(r["pass"] for r in rows),
               "verdict": "PASS" if all_pass else "FAIL",
               "total_wall_new_s": round(sum(r["wall_new_s"] for r in rows), 1),
               "median_wall_new_s": wnew[med], "median_cpu_new_s": wcpu[med],
               "rows": rows}
    json.dump(summary, open("/tmp/control_summary.json", "w"), indent=1)
    print(f"\nCONTROL: {summary['pass']}/20 {summary['verdict']}  "
          f"median new={wnew[med]}s cpu={wcpu[med]}s")
    if all_pass:
        json.dump({"verdict": "PASS", "ts": int(time.time()),
                   "note": "new engine = W6(opp) ground truth + C15 both-odd class; "
                           "exact substitution passed on all returned points"},
                  open("/tmp/control_pass.json", "w"))
    return 0 if all_pass else 1

if __name__ == "__main__":
    sys.exit(main())
