# Reconstruction checkpoint — 2026-08-22 02:29 UTC

Fresh session reconstructed the trustworthy frontier from disk, then resumed active
research. This file is for the NEXT fresh agent; it is NOT a project history.
Constitution: `CLAUDE.md`. Prior state: `STATE.md`, `CLAIMS.md`, `RUNNING_JOBS.md`.

## VERIFIED CURRENT STATE
(Re-verified by me in this session, not inherited on trust.)

- **Master-tuple parametrization is correct AND complete** (C1/C2, attempt 0001).
  Completeness was re-confirmed by direction-B cross-check in `code/attempt0001.py`
  (naive edge search X<Y<Z≤400, all reproduced, missing=0). `code/pcuboid.py`.
- **1071/2040 fibers (max(m,n)≤100) rigorously eliminated** (C4), agreeing with the
  reference 2039/2040. The 1 gap (53,22) is a resource ceiling, not a contradiction.
- **The rank-0 elimination method is sound** (C3/C8/C10/C11): E_uV rank 0 + tors Z/8
  + exact lift-count 8 ⇒ H(Q)=8 trivial points ⇒ no perfect cuboid on the fiber.
  `elim` in the worker is EXACT (h==8 AND comp==1); a false elim is impossible; a
  missed rank-0 is caught by the `.lval` audit (rank-0 L ~O(1) vs rank≥1 L ~1e-30).
- **I independently two-verified the 10 bigstack eliminations** (0020-era, WSL) with
  `code/verify_lift_closedform.py m n 8 1500` → ALL 10 `VERDICT true` (h=8, complete,
  f1rat=False, n_aff=6). These are VALID frontier eliminations:
  (77,32)(35,24)(41,2)(44,9)(36,29)(60,1)(48,5)(65,18)(37,24)(31,26).
- **The 297-fiber pure-GP batch produced 3 new eliminations (all in the 968, all
  two-verified VERDICT true): (41,22), (44,15), (38,29).** Batch still running.
- **13 distinct new rank-0 eliminations in the 968 so far** (10 bigstack + 3 batch),
  all independently two-verified. **Frontier lower bound: 968 → 955** (and falling —
  the batch has ~293 fibers left; expect more rank-0 eliminations among them).

## IMPORTANT PROVISIONAL STATE
- **297-fiber pure-GP Track-B batch RUNNING on Z840** (supervisor PID 3348034,
  40 workers). At 02:29: 4 rows (3 elim + 1 NZ0 (45,14)). Each fiber ~26–43 min
  CPU-bound `ellL1`; ETA several hours. Every `elim==1` must be two-verified before
  counting (I am doing this as rows land).
- **Witness (existence) search RUNNING on Z840** (44 workers, 968 fibers, B=20000).
  At 02:29: 4/968 fibers done, 0 hits, max_edge up to ~3×10¹¹. This is a NEW
  region — see "COMPLETED SEARCH COVERAGE" for what it actually covers.
- **(37,30) is analytic-rank-0** (calibration: L(E,1)=0.95686… ≠ 0 at 30 digits,
  w=+1, t=6940s). The 297 batch will give its exact lift count; if h==8∧comp==1 it is
  a further elimination.
- **The 968 unresolved fibers have only ever been *eliminated*-on, never
  witness-searched.** My B=20000 witness run is the first direct existence search on
  them. Whether a cuboid exists on any of them is exactly the open question.

## RETRACTED / SUSPECT WORK
- **RETRACTED (superseded 2026-08-22 ~07:00, by the SAME session's re-derivation):
  the "completeness gap" finding in this file is FALSE.** This checkpoint claimed
  "`code/fiber_exact_search.py` restricts (a,b) to OPPOSITE parity. That is NOT
  complete... The known primitive brick (44,117,240) has ZERO opposite-parity (a,b)
  representations — all 78 of its master-tuple reps use both-odd (a,b) (e.g.
  (13,9,6,5))." Re-derivation (claim C15, 2026-08-22) shows the OPPOSITE: direct
  computation gives (11,2,8,5)[opposite-parity] → (44,117,240) gcd 1, while
  (13,9,6,5)[both-odd] → (88,234,480) = 2×(44,117,240) gcd 2. A 200k-tuple check:
  87,689 opposite-parity Euler bricks ALL primitive (gcd 1); 42,203 both-odd bricks
  ALL even (gcd ≥ 2), zero exceptions. 2-adic: opposite-parity (a,b) → edges
  (odd, 0 mod 4, 0 mod 4) [the primitive pattern]; both-odd (a,b) → edges all even
  (v2 = 3,1,5 pattern) [always a 2×-scaled non-primitive brick]. Since the
  cuboid equations are homogeneous, every cuboid has a primitive form, so the
  opposite-parity (a,b) class ALONE is complete for perfect-cuboid hunting; the
  both-odd class is redundant (it only finds 2× copies of already-found bricks).
  The prior "all 78 both-odd, e.g. (13,9,6,5)" was a computational error (the
  example tuple yields the 2× brick, not the primitive). **Downstream effect:
  NONE on the search** — `witness_search.py` searches a SUPERSET (both classes),
  so the B=20000 run is still complete; `fiber_exact_search.py` was complete all
  along. The "parity-complete engine" motivation was misdiagnosed, but the engine
  is harmless (it just does redundant both-odd work).
- **RETRACTED (my audit, this session): the 0025 note's characterization of (37,30)
  as "the known-slowest (rank-2, vanishing-L) fiber" was an UNVERIFIED inference.** It
  was inferred from (37,30) timing out at 3600s under the old rp50/8MB-default config
  — but that timeout was the PARI stack-overflow (0025's own root cause), not true
  slowness. The clean rp30 calibration shows L(E,1)=0.9568 ≠ 0 ⇒ **rank 0, not rank 2**.
  Downstream effect: none (the batch decides elimination by exact lift count, not by
  the L-value magnitude; the `.lval` audit still guards it). The "3 known-slowest
  rank-2 fibers" framing of the 3-fiber test batch is suspect for the same reason.
- **SUSPECT / COMPLETENESS GAP (this session): `code/fiber_exact_search.py` restricts
  (a,b) to OPPOSITE parity. That is NOT complete.** The known primitive brick
  (44,117,240) has **zero** opposite-parity (a,b) representations — all 78 of its
  master-tuple reps use both-odd (a,b) (e.g. (13,9,6,5)). A perfect cuboid whose
  t=b/a has both-odd lowest terms would be silently missed by that script. I verified
  the fast N_P/N_Q square test is valid for the both-odd class (26k random tuples,
  0 mismatches vs the direct edge square tests). **I wrote `code/witness_search.py`,
  which searches ALL coprime (a,b) (both-odd AND opposite-parity) — this is the
  parity-complete engine now in use.** Do not use `fiber_exact_search.py` for a
  completeness claim.

## WORKING SEARCH AND VERIFICATION CODE
- `code/witness_search.py` (NEW, this session) — parity-complete exact witness
  hunter. One worker process per fiber, resumable (results.jsonl), reports
  checked/near/max_edge/hits per fiber, exact-integer only (math.isqrt), reconstructs
  (X,Y,Z) on a hit and flags CANDIDATE. Cross-checked against an independent naive
  perfect-cuboid reference (5 fibers, exact match) and reproduces the both-odd brick
  (44,117,240).
- `code/uv328_gp_child.gp` + `code/uv328_gp_worker.py` — pure-PARI Track-B
  elimination child + supervisor (the running 297 batch). Sage-free.
- `code/verify_lift_closedform.py` — INDEPENDENT closed-form two-verifier (pure
  Python, no PARI). JSON `"VERDICT": true`.
- `code/pcuboid.py` — exact core + master-tuple + `verify_cuboid`.
- `code/local_obstruction_scan.py`, `code/adic2_obstruction.py` — Track-C filters
  (forced-prime set {3,5,7,11,19}; 2-adic: ≥2 edges div by 4).

## COMPLETED SEARCH COVERAGE
- **Fiber elimination:** 2040 fibers max(m,n)≤100. 1071 eliminated (reference) +
  our 1071/2040 independent. +13 new in the 968 (verified) + more pending from the
  297 batch. 968 were unresolved; now ≤955 (lower bound, batch in progress).
- **Witness (existence) search — NEW region:** the 968 unresolved fibers × all
  coprime (a,b) up to B=20000 (BOTH parity classes), i.e. cuboid edges up to
  ~10¹² on the largest fibers (max(m,n)~100), less on smaller fibers. This includes
  the both-odd (a,b) class that all prior witness scripts missed. In progress; no
  hit in the first fibers. **Exact region = { (m,n) ∈ 968 } × { coprime (a,b), a<b≤B }**,
  NOT an edge-space ball (edge bound varies per fiber — see max_edge per fiber in
  `data/witness_search/results.jsonl`). Do not state a single "searched to N" edge
  bound without per-fiber max_edge.
- **Local obstructions (necessary, not sufficient):** edges satisfy mod-3 (≥2 edges
  ≡0), mod-p (≥1 edge ≡0, p∈{5,7,11,19}), and 2-adic (≥2 edges div by 4). These
  prune a direct edge-space search but do NOT prune the (a,b) fiber search (they are
  consequences of a cuboid, not of the parameter).

## REAL RUNNING JOBS
(Verified on the actual host by PID, 2026-08-22 02:29 UTC.)
- **Z840 297-batch** — supervisor PID 3348034, ~40 gp children, `~/trackB/data/
  trackB_gp.tsv` (4 rows), log `~/trackB/data/trackB_gp.log`. Liveness: pgrep.
- **Z840 witness** — 44 `python3 witness_search.py` workers, `~/witness/data/
  witness_search/results.jsonl` (4/968), log `~/witness/data/witness_search.log`.
- WSL: no heavy workers (24GB budget). Monitors here: 297-batch (bppp5fcnj),
  witness (baqprylay) — monitors are NOT workers.
- Load on Z840 ~76/88 (both jobs share the 88 threads).

## MOST PROMISING OPEN BRANCHES
1. **Let the 297 batch finish** — each rank-0 fiber is a frontier elimination; the
   968→? count is the concrete measurable progress. Two-verify every elim.
2. **Let the witness baseline finish (B=20000), collect honest stats** (pairs/s,
   per-fiber max_edge, near-miss counts). Then extend B on the fibers with the
   best near-miss density, or push into NEW parameter regions (m,n beyond 100, or
   the (a,b)-beyond-B regime) — but only where it opens genuinely new cuboid space.
3. **The both-odd (a,b) class is now searchable** (was a blind spot). If the B=20000
   run is clean, a both-odd-focused search at larger B is a genuinely new region.
4. Track-F closure of the w=−1 (rank≥1) fibers via 2-descent on H→E_uV (0026) —
   lower priority until the rank-0 route (the batch) is exhausted.

## NEXT DIRECT WITNESS-SEARCH ACTION
Wait for the B=20000 witness baseline to complete (~40 min on 44 workers), then:
(a) record measured throughput + per-fiber max_edge in `data/witness_search/` and
`SEARCH_LEDGER.md`; (b) if any HIT → CANDIDATE EMERGENCY (constitution 24);
(c) if clean, decide the extension by near-miss density (which fibers have N_P
squares but not N_Q — those are closest to a hit). Do NOT extend B blindly; the
expected cuboid edge grows ~B²m², so prefer the region with the most near-misses
per wall-clock.
