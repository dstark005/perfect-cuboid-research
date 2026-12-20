# SEARCH_LEDGER.md — every substantial search, with exact domain + novelty

Constitution §14/§16: never say "searched to N" without an unambiguous domain;
never claim novelty without checking what the literature already exhausted.

---

## Entry W1 — Witness (existence) search over the 968 unresolved fibers (NEW, this session)

- **Algorithm / code:** `code/witness_search.py` (parity-complete master-tuple
  (a,b) enumeration; one worker process per fiber; resumable; exact integer only).
  Engine = C1/C2: fiber (m,n) → for all coprime (a,b), test
  N_P=V2²b⁴+(4U2²−2V2²)b²a²+V2²a⁴ and
  N_Q=W2²b⁴+2(U2²−V2²)b²a²+W2²a⁴ both perfect squares. A hit reconstructs
  (X,Y,Z) via C1 and is exact-verified.
- **Parametrization / domain:** master-tuple fibers (m,n) ∈ **the 968 unresolved**
  (max(m,n)≤100, coprime opp-parity) × **all coprime (a,b), 1<b<a≤B** for B=20000.
  **BOTH parity classes of (a,b)** (opposite AND both-odd) — the prior
  `code/fiber_exact_search.py` missed the both-odd class (completeness gap found
  this session; see reconstruction 2026-08-22).
- **Filters:** none (the (a,b) search does not use the Track-C edge filters —
  those prune edge-space, not (a,b)-space). Exact square test via math.isqrt.
- **Symmetry:** (a,b) and (b,a) are the same t; we take a>b. Fibers (m,n) and the
  master-fiber classification fix m>n. No further symmetry reduction (kept simple).
- **Edge coverage (honest, per-fiber, NOT a single ball):** max edge for a (a,b)
  is ~O(a²·m²) = O(B²·m²). At B=20000: max_edge ≈ 3×10¹¹ for m≈21 fibers, rising
  to ~10¹²–10¹³ for the largest (m,n) (m≈100). Per-fiber max_edge is logged in
  `~/witness/data/witness_search/results.jsonl` (column max_edge).
- **NOVELTY (honest, per §16):** This OVERLAPS the established edge-space searches.
  **Matson (2015, unsolvedproblems.org/S58.pdf):** no perfect cuboid with odd edge
  < 2.5×10¹³ and smallest edge > 5×10¹¹ (prior: Butler odd edge > 3×10¹²; Rathbun
  smallest edge > 10¹⁰). So the low-edge region my search reaches is ALREADY
  exhaustively searched in EDGE space by mature C code. **My search's novelty is
  NOT a new edge bound.** Its novelty is: (1) a structurally different
  ENUMERATION (master-tuple parameter space, both parity classes) that independently
  corroborates the no-cuboid result in that edge range; (2) it is TIED TO THE FIBER
  STRUCTURE — a hit on fiber (m,n) would identify exactly which of the 968 unresolved
  fibers hosts a cuboid, directly informing the elimination program (it would confirm
  that fiber is genuinely non-eliminable). It is NOT primarily an attempt to beat
  Matson's edge bound (a Python (a,b) search is unlikely to out-reach his optimized
  C edge search at the same cost).
- **Status / throughput:** COMPLETED 2026-08-22 ~06:50 UTC (968/968 fibers).
  Throughput under contention with the 297-batch: median ~450 s/fiber, max 531 s,
  44 workers on 88 shared threads. Single-fiber throughput (WSL, uncontended):
  ~1.8–2.25M (a,b) pairs/s. Total: 968 fibers, 9.5×10¹⁰ coprime (a,b) pairs checked.
- **Result:** **0 HITS, 1081 near-misses** (N_P a square but N_Q not — one step
  short of a cuboid). 606/968 fibers had near=0.
- **Near-miss semantics (VERIFIED this session, constitution 15):** a "near-miss"
  is exactly an **Euler brick one step from perfect** — independently reconstructed
  the (a,b) on fiber (35,22) (e.g. (27,25)→(5928,76950,12320), (59,33)→(136344,
  221958,283360), …) and checked all four diagonals: **all 3 face diagonals
  integral, space diagonal non-integral**. So the near-miss count = the number of
  Euler bricks found on the fiber (N_P square ⟺ the brick's 3 faces are right
  triangles; N_Q not square ⟺ the space diagonal fails). This is what makes
  near-miss density a legitimate proxy for "closeness to a perfect cuboid" and
  justifies steering the extension (W4/W5) to high-near fibers. A near-miss that
  were NOT a valid Euler brick would invalidate this steering — it was checked. Top hotspots: (35,22):19,
  (40,29):18, (59,40):18, (40,33):17, (63,38):13, (69,22):12, (77,48):12, (44,9):11,
  (61,38):11, (99,28):11. **Independent corroboration:** (40,33) and (44,9) are
  both RANK-0 ELIMINATED fibers (see `NEW_Eliminations_968.md`) — the witness
  search found many Euler bricks there (17 and 11 near-misses) but NO perfect
  cuboid, exactly as the elimination program predicts (H(Q) = 8 trivial points).
  Two independent methods agree. Per-fiber max_edge up to 7.8×10¹² (m≈100 fibers);
  small-m fibers reach less. **This corroborates no-cuboid on the 968 unresolved
  fibers up to their per-fiber max_edge** (a per-fiber region, NOT a single edge
  ball — see max_edge per fiber in results.jsonl).
- **Exhaustive?** Within its stated domain (968 fibers × coprime (a,b) ≤ B=20000,
  both parities) — YES, exhaustive. It is NOT exhaustive over all cuboids up to any
  edge bound (that's the edge-space searches' job).
- **Evidence:** `~/witness/data/witness_search/results.jsonl` (pulled to
  `data/witness_search/results_b20000.jsonl` locally), `HITS.jsonl` (absent —
  clean), log `~/witness/data/witness_search.log`. Local engine validated against
  an independent naive-perfect reference (5 fibers, exact match) + reproduces the
  brick (44,117,240) via opposite-parity (a,b) (see C15).

### W2 — B=50000 expansion of the top ALIVE near-miss fibers (RUNNING)
- **Motivation (from W1 data, not blind scaling):** 8 of the top-20 near-miss
  hotspots are ALIVE (rank≥1, un-eliminable by rank-0 — see C14) and not yet
  eliminated. A cuboid, if it exists on an unresolved fiber, is most likely where
  the near-miss density is highest. The 2 hotspots that are ALIVE with the highest
  near counts are (35,22):19 and (40,29):18.
- **Domain:** 9 fibers [(35,22)(40,29)(63,38)(99,28)(99,70)(19,16)(22,1)(14,13)
  (86,31)] × coprime (a,b), 1<b<a≤B=50000 (BOTH parity classes, but per C15 the
  both-odd class is redundant for primitive-cuboid hunting — kept for
  completeness/corroboration). `data/witness_expand_fibers.txt`.
- **Edge coverage:** B=50000 → max_edge = 6.25× the B=20000 values: 0.9×10¹² to
  4.5×10¹³. **Genuinely NEW territory:** (99,28)→4.5×10¹³, (99,70)→3.5×10¹³,
  (86,31)→3.2×10¹³ all exceed Matson's 2.5×10¹³ odd-edge bound — this is the first
  search of ours reaching beyond the published edge bound on ALIVE fibers. The
  other 6 are within Matson's bound but on the highest near-miss-density ALIVE
  fibers (cheap corroboration).
- **NOVELTY:** extends the parameter-space method into new edge territory (beyond
  2.5×10¹³) on the fibers where the W1 near-miss data says a witness is most
  likely. Not a beat on Matson's global bound (only 3 fibers, not all of space).
- **Status:** COMPLETED 2026-08-22 ~09:10 UTC (9/9 fibers, 8 workers, 3519 s wall,
  1.94M pairs/s aggregate, 6.84×10⁹ pairs). **0 HITS, clean.** Per-fiber near at
  B=50000: (35,22):20 (40,29):18 (63,38):14 (99,28):14 (99,70):10 (19,16):10
  (22,1):8 (14,13):8 (86,31):10. max_edge up to 4.51×10¹³ (99,28). Evidence
  `~/witness/data/witness_search_b50000/{results.jsonl,log}`, `HITS.jsonl` absent.
- **KEY OBSERVATION (drives the W4 decision): near-miss saturation.** Comparing
  B=20000 (W1) → B=50000 (W2) on the same fibers, the near-miss count barely moves:
  (35,22) 19→20, (40,29) 18→18, (63,38) 13→14, (99,28) 11→14. The per-fiber
  Euler-brick (N_P-square) population is a bounded ~O(10), not growing with B.
  Hence scaling B further on these m≤100 fibers has ~1/B⁴ diminishing expected
  yield for a PERFECT cuboid (N_Q square). **Blind B-scaling on m≤100 is
  low-value** — the honest reading is that any cuboid on these fibers, if it
  exists, has (a,b) height far beyond B~5×10⁴.

### W3 — B=50000, next-tier ALIVE near-miss fibers (COMPLETED)
- **Domain:** 12 fibers [(29,18)(24,17)(29,22)(30,17)(34,23)(34,25)(35,8)(38,27)
  (40,11)(44,29)(48,17)(55,8)] (all ALIVE, near 3–6 at B=20000) × coprime (a,b)
  ≤B=50000 (both parities). `data/witness_expand3_fibers.txt`.
- **Result:** COMPLETED 2026-08-22 ~09:30 UTC (12/12, 8 workers, 4121 s, 2.21M
  pairs/s). **0 HITS, clean.** near at B=50000 all 6–7 (vs 6 at B=20000) — again
  saturated. **None of the 12 reaches beyond Matson's 2.5×10¹³** (max_edge ≤
  1.48×10¹³ on (55,8)); all within Matson's already-exhausted edge region.
  Evidence `~/witness/data/witness_search_b50000_w3/`.

### W4 — FIRST post-Matson witness run: edge > 2.5×10¹³ (RUNNING, NEW)
- **Motivation (the witness-extension DECISION, 2026-08-22):** W1 (m≤100, B=20000)
  reached edge only to ~7.8×10¹² — **entirely BELOW Matson's 2.5×10¹³ bound** — so
  W1/W2/W3's genuinely-new content is limited to the few fibers that cross
  2.5×10¹³ at B=50000. The truly-unsearched region for us is **edge > 2.5×10¹³**
  (≡ a·m > 5×10⁶, since edge ~ a²m²). Combined with the near-miss-saturation
  observation, the extension pivots from "scale B on m≤100" (low-yield) to
  "search the post-Matson region." Two entry axes: (A) target the highest-near
  ALIVE fibers at high B so a·m>5×10⁶ (this run); (B) new m>100 fibers (blind,
  held for later — see W5).
- **Engine change (this session, regression-verified):** `code/witness_search.py`
  gained an optional 5th arg **P** = minimum a·m product to test (a·m<P skipped).
  P=0 reproduces the old engine exactly (verified: 3 fibers, checked/near/hits/
  max_edge identical); the floor is the a-loop lower bound (a·m monotone in a), so
  `checked` counts exactly the tested pairs (verified against exact coprime
  count). P=5×10⁶ ⇒ edge ≥ 2.5×10¹³ ⇒ targets post-Matson space, NOT re-searching
  Matson's exhausted region (constitution 16).
- **Domain (precise):** 6 top-near ALIVE fibers [(35,22)(40,29)(63,38)(99,28)
  (99,70)(86,31)] × **coprime (a,b) with a·m ≥ 5×10⁶ and a ≤ B=200000** (both
  parities). (19,16)/(22,1) dropped: their a·m≥5×10⁶ range needs a>B.
  `data/witness_w4_targeted.txt`.
  **Honest edge accounting (verified by direct edge computation):** edge =
  max(|X|,|Y|,|Z|) ≤ 2·(a·m)² (bound), measured max ≈ 1.5·(a·m)². The a·m floor
  is a PROXY for edge, not an exact edge cut: it reaches edges **up to ~2·(a·m)²
  ≤ 8×10¹⁴** (at a·m≈2×10⁷, the m=99 fibers) — far beyond Matson's 2.5×10¹³ —
  but ALSO includes low-edge small-b pairs (a·m≈5×10⁶, b small ⇒ edge ~10⁸) that
  OVERLAP Matson's already-searched region (harmless redundant corroboration).
  Per-fiber exact max_edge is logged in results.jsonl on completion.
- **NOVELTY (honest):** first witness search of ours **reaching edges up to
  ~10¹⁴–10¹⁵** (a·m up to ~2×10⁷) on 6 fibers — genuinely beyond Matson's
  2.5×10¹³ published odd-edge bound. The novel content is the high-a·m
  (high-edge) portion; the low-edge portion overlaps Matson. NOT a global bound
  beat (6 fibers; and the a·m floor, not a clean edge ball, is the actual cut).
- **Cost:** ~5.75×10¹⁰ pairs (analytic coprime-density estimate). At ~2M pairs/s
  contended, 8 workers → ~8 h. A HIT triggers the CANDIDATE EMERGENCY.
- **Status:** RUNNING on Z840 (supervisor PID 82276, 8 workers, fresh outdir
  `data/witness_w4`, P=5000000). LAUNCHED 2026-08-22 ~09:40 UTC. **At 16:55
  (shutdown): 2/6 fibers done, 0 near-misses, 0 hits, no HITS.jsonl** (last row
  (40,29): 7.4×10⁹ checked, 22365 s, max_edge 9.28×10¹³). W5 was launched ahead of
  the "once the 297-batch drains" note (load ~61/88 was acceptable). If W4 finds a
  HIT → EMERGENCY. Local poller stopped at the 16:55 shutdown — re-attach.

### W5 — NEW m-range witness sweep (m=101..120) (RUNNING)
- **Rationale:** at fixed B the per-fiber cost ~B² (m-independent), but edge
  reached ~B²m² — so m>100 fibers reach 100–10000× deeper edge at equal cost. The
  m≤100 region has now been witness-searched (W1/W2/W3/W4); m>100 is entirely
  NEW parameter space (C1/C2 proven complete for all coprime opp-parity (m,n)).
  C16/0027 justifies the m>100 axis over B-scaling (near-miss yield on m≤100 is
  low AND logarithmic in B; edge~B²m² makes high-m the efficient deep-edge axis).
- **Domain:** m∈101..120, coprime opp-parity (m,n) → **890 fibers** × coprime
  (a,b) with a·m≥5×10⁶, a≤100000, **opp_only=1** (C15-verified complete for
  primitive cuboids). `data/witness_w5_m101_120.txt`.
- **Status:** RUNNING on Z840 (supervisor PID 172540, 16 workers, fresh outdir
  `data/witness_w5`, P=5000000, opp_only=1). LAUNCHED 2026-08-22 ~10:41 UTC.
  ~1.9×10¹¹ pairs (opp-only ~1.3×10¹¹) → ~10–14 h at 16 workers. A HIT triggers
  the CANDIDATE EMERGENCY. FIRST witness search of m>100 (entirely new parameter
  space). **At 16:55 (shutdown): 61/890 done (through m=102), 0 near-misses so
  far, 0 hits, no HITS.jsonl** (last row (102,41): 1.54×10⁹ checked, 5136 s,
  max_edge 1.74×10¹⁴). Local poller stopped at the shutdown — re-attach.
- **Result:** (pending — fill on completion; collect `results.jsonl`, confirm
  `HITS.jsonl` absent, log per-fiber max_edge + near counts). **Early datum (16:55):
  the sustained 0 near-misses across ~77 m=101/102 fibers is the first hard
  measurement of the post-Matson P-floor region's near-miss density (C16(b)/(d);
  audit items 6/8).**

---

## Entry E1 — Rank-0 elimination of the 297-fiber work-list (RUNNING)

- **Algorithm / code:** `code/uv328_gp_child.gp` + `code/uv328_gp_worker.py`
  (pure PARI/GP, Sage-free). Per fiber (m,n): E_uV quartic →
  w=ellrootno; nz=(L(E,1)≠0, exact 30-digit, threshold 1e-20) with w=−1⇒nz=0;
  if nz==1 (rank 0) run EXACT lift count h via `hyperellratpoints` (bound 100000);
  elim=(h==8 AND comp==1). Elimination is EXACT (a false elim is impossible); the
  only float is the L-value nonzero test (guarded by `.lval` audit).
- **Domain:** `data/trackB_gp_retry.txt` = the 295 bigstack `nz=−1` failures +
  (64,23),(95,26) = 297 fibers (all in the 968, all E_uV rank-ambiguous [0,2] with
  w=+1). Resumable (auto-skip nz≠−1).
- **Filters:** w=−1 fibers are skipped for ellL1 (unconditional L=0 ⇒ rank odd ⇒
  un-eliminable by rank-0). No other filter.
- **Status:** RUNNING on Z840 (supervisor PID 3348034, 40 workers, 88 threads).
  Each fiber ~26–43 min CPU-bound `ellL1`; ETA several hours. **LEFT RUNNING at
  the 2026-08-22 16:55 WSL-migration shutdown (deliberate).** The local
  auto-retry-watcher was stopped — the fresh session must re-poll and launch the
  retry manually when 3348034 exits.
- **Result so far (16:55):** 204/297 rows — **19 ELIMINATED, ALL two-verified
  VERDICT true** (31 verified in the 968 total: 10 bigstack + 21 batch ⇒ frontier
  968→937) + 5 NZ0 + 180 TIMEOUT (t=10800). The 180 timeouts are the deterministic
  shard source for the (unstarted) Ryzen second-node benchmark per the 2026-08-22
  user directive. See `NEW_Eliminations_968.md` for the running ledger.
- **Exhaustive?** Within the 297 work-list — YES (each fiber gets an exact
  rank-0-or-not + exact lift count). It does NOT cover the other 671 of the 968
  (those were resolved by the reference's original ellrank+L-ratio or are w=−1
  rank≥1, un-eliminable by rank-0).
- **Evidence:** `~/trackB/data/trackB_gp.tsv` (10-col rows), per-fiber
  `/tmp/uv328gp_{m}_{n}.lval` (raw L audit), log `~/trackB/data/trackB_gp.log`.
