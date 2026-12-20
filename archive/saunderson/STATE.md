# STATE — Project Saunderson (Perfect Cuboid, 1000-attempt program)

August 22, 2026 snapshot. Machine setup and reconnection instructions omitted.

## The big picture (what is true, rigorously)
- **Master-tuple reduction correct** (0001): sympy + 99,225-tuple cross-check.
  `code/pcuboid.py`, `code/attempt0001.py`.
- **Independent reproduction: 1071/2040 fibers eliminated** (max(m,n)≤100), agreeing
  with the reference 2039/2040; the one gap (53,22) is a resource ceiling. Torsion
  orders match 100%. (`data/scan_independent/full.tsv`, `lratio_all.tsv`.)
- **E_PQ can never eliminate** (0009, C9): R_PQ(1)=(4U2²)² ⇒ (1,±4U2²) is a
  non-torsion point on E_PQ for EVERY fiber ⇒ rank(E_PQ)≥1 always. E_PQ dead.
- **Constant rational 2-torsion** (C10): all 2040 fibers have E_PQ tors Z/2,
  E_3 tors Z/2×Z/2, E_uV tors Z/8 (cyclic). **Independently re-confirmed in 0021**
  (16/16 good-prime F_p point-count agreement quartic↔Weierstrass + `elltors`=[8,[8],…]
  on 4 fibers + single-rational-root cubic). The prior session's "CRITICAL
  DISCREPANCY" against C10/`ellfromeqn` was a sign-flip transcription bug in my
  own test (attempt 0021) — RETRACTED; the method stands.
- **Chabauty cannot apply to H** (0013, C12): H is bielliptic with (Z/2)² action
  (F even in t, F(1/t)=F(t)/t⁸), J(H)≅E_uV×E_3×E_PQ, p-rank=3=genus at all good
  primes. The 608 w=−1 fibers need a Mordell-Weil sieve / 2-covering, NOT Chabauty.

## THE 968 FRONTIER — two clean structural splits
1. **By root number (0018, C13 — the master invariant).** w(E_uV) = **+1 on 360,
   −1 on 608**. Unconditionally w=−1 ⟹ L(E_uV,1)=0 (functional equation, no BSD),
   so the entire analytic L-ratio/Kolyvagin method is IMPOSSIBLE on the 608.
   - **360 w=+1** = analytic-reachable = 330 ambiguous-E_uV-[0,2] (the Track B
     target) + 30 point-found rank≥1 (w=+1).
   - **608 w=−1** = Track-F-ONLY (Mordell-Weil/2-covering). This is the honest
     split: Track B can never touch them; they are the hard frontier (incl. (5,2)).
   - The root number is the canonical "what is actually attackable" oracle.
2. **By 2-descent** (0003): 631 both-positive (E_uV lb≥1 AND E_3 lb≥1, incl. (5,2));
   330 ambiguous E_uV [0,2]. Consistent with (1): 608 w=−1 ⊆ the 638 point-found
   rank≥1; all 330 [0,2] are w=+1.

**CORRECTION (0018): the "328" attack set is actually 330.** Fibers (64,23) and
(95,26) — both E_uV tors 8, w=+1, coprime opp-parity, reference [0,2] — were dropped
from `data/trackB_uv330.json` (mislabeled "330" while holding 328). Both appended
to `uv328_bigstack_jobs.jsonl` (now 308 = 306+2); picked up on the next relaunch.
So the full Track B target is **330** [0,2] fibers.

## Track B status — 6GB bigstack run: FINISHED-DEGRADED / PAUSED (2026-08-20 22:23)
**No worker process is running** (verified: no uv328/PARI PID). The supervisor ran
all 306 rows; `data/scan_independent/uv328_bigstack.tsv` holds **305 rows: 10
ELIMINATED (valid, preserved) + 295 COMPUTATION FAILED** — early rows OOM at ~6.2GB
peak (honest WSL memory wall), late rows (from ~row 150) failed in 1 second at
peakRSS 0.22GB: the machine entered a degraded state mid-run (cause unrecorded —
suspected swap/OOM-killer pathology; dmesg not readable). Per user directive:
**failed rows are COMPUTATION FAILED, not mathematical eliminations** — those
fibers remain unresolved. **Do not relaunch in WSL**; resume on the Z840 (192GB)
working. The 10 bigstack eliminations still need the 0019 two-verification
(`code/verify_lift_closedform.py m,n,8,1500` → JSON `"VERDICT":true`) before
counting; then aggregate with `code/finalize_uv328.py` (4GB+6GB runs) and record
the final frontier in CLAIMS C4. Dead fibers found so far ((41,18),(48,25),(65,24):
L=0 ⇒ rank 2 ⇒ un-eliminable by rank-0) stand as before.

**Resource wall (0010, SUPERSEDED for the Z840 by 0025):** 6GB stack = WSL
operating point (peak ~22.4GB); 8GB OOM-kills in WSL; 19–20-digit-conductor
fibers OOM at 6GB = the honest WSL memory boundary.

### 0025 — the 295 failed fibers are now attackable Sage-free on the Z840 (VERIFIED)
The 295 bigstack failures were a **PARI stack-overflow, not a genuine memory
footprint.** Root cause: this GP 2.15.4 build grows the stack via the FUNCTION
`allocatemem(bytes)`, NOT `default(allocatemem, …)` (rejected: "unknown default");
with the 8MB default, `ellL1` on a ~10¹⁴-conductor curve overflowed the stack and
returned a garbage `t_POL` (or SIGKILL'd). Calling `allocatemem(8GB)` makes
`ellL1` **CPU-bound (RSS ~100MB)** — so the 295 fibers run on the Z840 with the
**system `gp`, no Sage needed**. Built `code/uv328_gp_child.gp` (exact E_uV;
`w=ellrootno`; nz: w=−1⇒nz=0 skip, w=+1⇒nz=(abs(ellL1(E))>1e-20); lift via native
`hyperellratpoints` bound 100000, EXACT; `elim=(nz==1 AND h==8 AND comp==1)`;
sem=−1 [conductor fns unavailable]). **VALIDATED on both branches vs the Sage
ground-truth TSV:** (77,32) rank0→`RES 1 1 8 6 1 1`, L=5.45127, elim=1 (matches
`77 32 1 1 8 6 1 1`); (65,24) rank2→`RES 0 1 -1 -1 -1 -1`, L=6.28e-59, nz=0.
Rank-0 vs rank-2 L-values differ by **58 orders of magnitude** (5.45 vs 6.3e-59);
threshold 1e-20 sits safely between (every raw L logged to a `.lval` audit file).
Soundness: `h/na/comp` are EXACT ⇒ a false `elim` is impossible; a missed rank-0
(tiny L) is caught by the LVAL audit. **Z840 verified:** gp identical to WSL; 40
concurrent 8GB-stack children → 40/40 OK, peak 21GB/188GB (run ~40 workers on 88
cores). Work-list `data/trackB_gp_retry.txt` = 295 nz=−1 + (64,23),(95,26) =
**297**. 3-fiber Z840 test batch live (see RUNNING_JOBS); full ~40-worker launch
pending a clean test row. Two-verify every `elim==1` with
`code/verify_lift_closedform.py m n 8 1500` → `"VERDICT":true`.

### 2026-08-22 — the 297-fiber pure-GP rank-0 batch is LIVE on the Z840 (progress)
Supervisor **PID 3348034** (40 workers, `python3 code/uv328_gp_worker.py
data/trackB_gp_retry.txt data/trackB_gp.tsv 40`, launched 2026-08-21 ~00:47 UTC),
ALIVE and draining. **At 16:55 UTC (shutdown check): 204/297 rows = 19 ELIM + 5
NZ0 + 180 TIMEOUT (t=10800)**; supervisor elapsed 16:11, still ALIVE; Z840 load
~61/88. The timeouts are the hardest large-conductor vanishing-L fibers (bursts
m≈77–89, e.g. the whole m=84–86 series). **Every `elim==1` is
two-verified** (`code/verify_lift_closedform.py m,n,8,1500` → `"VERDICT":true`);
**31 verified eliminations in the 968 so far (10 bigstack + 21 batch) ⇒ frontier
968 → 937** (new since 12:22: (80,39), (73,36), (80,33), (80,73), (89,32) — all
VERDICT true; the 12:22 snapshot's 17 included the same (80,*) rows as
unverified-at-the-time). See `NEW_Eliminations_968.md` (the running ledger; note the (43,40)/
(46,45) `comp`-artifact rows are closed-form-verified eliminations despite the
PARI raw-count duplication). **OPERATIONAL RULE:** do NOT launch the retry
supervisor until 3348034 has written all 297 rows (it exits); a premature second
supervisor re-runs every not-yet-written fiber (learned 07:15 — caught & killed
cleanly). Correct retry when it exits: `GP_TIMEOUT=14400 python3
code/uv328_gp_worker.py data/trackB_gp_retry.txt data/trackB_gp.tsv 40` (its
`_done_map` then selects exactly the nz=−1 rows). A background watcher fires the
retry; two-verify every new `elim==1` as it lands.

## Witness track (Priority 1) — 2026-08-22 status: W4/W5 LIVE (post-Matson pivot)
The direct witness hunt is the PRIMARY objective (§1/§37). `code/witness_search.py`
is the engine (parity-complete master-tuple (a,b) enumeration, exact integer only,
resumable, per-fiber worker). It gained this session: a 5th arg **P** = a·m floor
(P=0 = old engine, regression-verified; P=5e6 targets edge>2.5e13 post-Matson) and
a 6th arg **opp_only** (C15: opposite-parity (a,b) alone is complete for primitive
cuboids; ~1.5× speedup). Near-misses (N_P square, N_Q not) are logged with their
(a,b) (`near_ab`) for §29 analysis.
- **W1 (B=20000, 968 fibers, both parities):** COMPLETED, **0 HITS, 1081
  near-misses**. Corroborates no-cuboid on the 968 up to per-fiber max_edge
  (≤7.8e12 — entirely BELOW Matson's 2.5e13 bound).
- **W2/W3 (B=50000, top ALIVE near-miss fibers):** COMPLETED, **0 HITS**. **KEY:
  near-miss counts are small (~O(10)) and move little as B:2e4→5e4** ⇒ the
  marginal B-scaling yield on m≤100 is low AND logarithmic (C16(b)); B-scaling on
  m≤100 is low-yield (a naive "finite saturation" reading was RETRACTED — C16(b)).
- **W4 (LIVE):** 6 top-near ALIVE fibers, a·m≥5e6 (P=5e6), a≤B=200000 ⇒ FIRST
  post-Matson run, edges up to ~1e14–1e15. Z840 PID 82276, 8 workers, launched
  ~09:40 UTC. **At 16:55: 2/6 done, 0 near-misses, 0 hits, no HITS.jsonl** (last
  (40,29): 7.4e9 pairs, 22365 s, max_edge 9.28e13).
- **W5 (LIVE):** 890 new fibers m∈101..120 (entirely new parameter space), a·m≥
  5e6, a≤1e5, opp_only. Z840 PID 172540, 16 workers, launched ~10:41 UTC.
  **At 16:55: 61/890 done (through m=102), 0 near-misses so far, 0 hits, no
  HITS.jsonl** (last (102,41): 1.54e9 pairs, 5136 s, max_edge 1.74e14). The
  sustained 0 near-misses in the P-floor region is the first hard datum for the
  open audit items 6/8 (C16(d) note).
- **Structural result (0027, C16):** a near-miss is exactly a rational point of a
  genus-1 curve C_P (w²=V2²t⁴+(4U2²−2V2²)t²+V2², t=b/a); a perfect cuboid is the
  isolated point where Q(t) is ALSO square. rank(C_P)=0 elimination is DEAD (≈20
  near-misses ⇒ rank≥1) and C_P(Q) is therefore INFINITE (near-miss count grows
  slowly, ~log^rank B, NOT finite — a first-draft Siegel-saturation reading was
  RETRACTED, C16(b)). This still steers AWAY from blind B-scaling on m≤100 (low
  AND logarithmic marginal yield) and toward the high-a·m / m>100 axis (edge~B²m²
  is the efficient deep-edge axis). See `SEARCH_LEDGER.md` W1–W5 + `CLAIMS.md` C16.
- A HIT on W4/W5 triggers the CANDIDATE EMERGENCY (§24) immediately.

## Track F foundation (0020) — for the 608 w=−1 fibers
- **Point-level lifting criterion:** (u,v)∈E_uV(Q) lifts to H(Q) ⟺ **u²−4 ∈ Q²∪{0}**
  (preimages 1 if u²−4=0, 2 if nonzero square, 0 otherwise). Descent:
  F=P·Q = F_PQ(t²) = t⁴·F_uV(t+1/t) = t⁴·F_3(t−1/t), with quotient coordinate
  v=y/t². Verified as exact polynomial identities.
- **MODEL-TRAP:** `ellfromeqn`/`EllipticCurve` convert the quartic to a Weierstrass
  model whose x-coordinate ≠ the quartic u. A sieve testing x²−4 on the Weierstrass x
  is WRONG. Any Track-F sieve MUST work in the quartic model (or carry the
  quartic↔Weierstrass map). (A first (5,2) test on the Weierstrass x was
  model-incorrect — the very trap.) **0021 clarification:** `ellfromeqn` itself is
  CORRECT (the Weierstrass model it returns matches the quartic's F_p point counts at
  all good primes; the earlier "mismatch" was my own sign-flip transcription of a2/a4).
  The trap is only that the Weierstrass x is not the quartic u — not that the model is
  wrong.
- **0021 (C10 re-confirmed):** E_uV tors ≅ Z/8 cyclic is independently verified
  (16/16-prime point-count + 4-fiber `elltors`=[8,[8],…] + single-rational-root cubic).
  The elimination method (rank 0 + tors Z/8 + lift-count 8) is sound; no re-derivation
  of the 30 eliminated fibers is needed.
- **0022 (VERIFIED):** explicit E_uV quartic↔Weierstrass isomorphism for (5,2)
  with a GENERAL FAMILY RECIPE — `code/quartic_isom.py`. u(X,Y)=Y/(1160(X−502076)),
  v(X,Y)=S(X)/(1160²(X−502076)²) (S degree 3; certificate S²=M(X) a perfect
  square in Q[X]). Lift criterion in Weierstrass coords: **R(X)∈Q²** where
  R(X)=(X−d)(X−e)(X−ep)=(X−502076)(X−4737440)(X−644960) [u²−4=R/(1160(X−d))²].
  Recipe: c4=(V2·W2)² always a square (2 ∞-pts); u=B·Y/(X−d) (odd, poles at O and
  2-torsion (d,0)); B from one order-4 point. First lift test: 1G..4G do NOT lift.
- **0023 (VERIFIED structure + USEFUL NEGATIVE on (5,2)):** Mordell-Weil sieve on
  the (5,2) orbit (`code/mw_sieve_preview.py`). Result: **±G4 cosets (2T8+nG,
  6T8+nG) locally eliminated** at p=83,107,127 (no lift for any n); naive 40-prime
  residue sieve does NOT close (6 cosets keep ~24 classes mod M) — a residue sieve
  can never close (CRT leaves ≥1 class). Bounded exact search 0<|n|≤60: 0 lifts;
  torsion lifts = exactly the 8 trivial Euler points (t0,t1,t3,t4,t5,t7; t2,t6 not).
  **Structure (the key new result):** the lift curve is C″:=Y²=(X−d)(X²+a), s²=R(X)
  ≅ H, a **double cover of E_uV branched at exactly 4 pts {(e,±9826044480),
  (ep,±331490880)}** (=the u=±2 lift pts; (d,0) is UNBRANCHED, v=2) ⇒ g=3 (RH, and
  =genus(H) via Sage). The three elliptic quotients are E_uV(r1,Z/8), E_3(r≥1,Z/2×
  Z/2), and the "diagonal" V4 subfield E0:=W²=(X²+a)(X−e)(X−ep) which is
  **Q-ISOMORPHIC to E_PQ** (j=313309705912559/38768430845025, conductor 68880, tors
  Z/2, rank 2 — 4 independent exact checks: a_p 20/20 good primes, j, conductor,
  rank). This INDEPENDENTLY cross-verifies C12's J(H)≅E_uV×E_3×E_PQ. So rank-
  quotient data (E_PQ rank 2) does NOT contradict H(Q) finite (Faltings, g=3) —
  the "rank-0 elimination" misidentified the lift curve. **RETRACTED (my own,
  logged):** a false mid-session retraction of the E0≅E_PQ claim, caused by an
  invalid quartic→Weierstrass transform (33/22-digit garbage conductors) — the same
  error class as the 0021 a2/a4 sign-flip.
  **HONEST: (5,2) is NOT eliminated.** Full closure needs the height-bounded
  (Zhang–Smart) sieve or a 2-descent on the double cover H→E_uV.
- **0024 (USEFUL NEGATIVE confirming the 0023 ceiling + NEW RIGOROUS census +
  verified general tool + bottleneck identified):** generalized per-fiber MW
  coset-sieve batched over the 482 rank-1 E_uV fibers (Track-F target set).
  `code/trackF_sieve.py` (generalized 0023 sieve) + `code/trackF_fiber_setup.gp`
  (template: E_uV via `ellinit(ellfromeqn)`, emits A2/A4/A6, d, lift poly
  R(X)=(X−d)(X−e)(X−ep), generator G, T8, rank bounds, tord) +
  `code/trackF_batch.py` (resumable parallel driver). (5,2)@40p reproduces 0023
  EXACTLY (±G4 cosets {t2,t6} eliminated; 6 survive; M=1441440; not eliminated).
  **TORSION CENSUS (VERIFIED):** all 482 rank-1 fibers have E_uV torsion ≅ Z/8
  and rank exactly 1 (`elltors`+`ellrank`, exact) — `data/trackF_coset_sieve/
  rank1_tord_census.txt`. Independent confirmation the 0022 Z/8 structure holds
  family-wide. **NO FIBER ELIMINATED by the naive sieve:** PARI `ellrank` proves
  rank 1 for all 482 (analytic) but returns an explicit generator for only the 10
  smallest-conductor ones (472 larger: empty generator list; (17,6) isolated
  0.06 s rlb=rub=1 tord=8 Gx=INF). All 10 reachable: IDENTICAL pattern ±G4 out, 6
  survive. Since 0023 PROVED a residue sieve can never close, sieving the 472 is
  decorative and was NOT done. **ERROR LOG:** a Sage cross-check used a sign-FLIP
  quartic string (`y²−(c4)x⁴+(c2)x²+(c0)` vs GP `y²−(c4x⁴+c2x²+c0`), causing a
  false tord 8-vs-2 "discrepancy" — self-caught, RETRACTED, not a model
  disagreement; WSL Sage is degraded (no `mw_base`/`VERSION`).

## Local obstructions (Track C, 0014/0015/0016) — combined filter for Track D
Any perfect cuboid (X,Y,Z) with all 4 sums squares satisfies, **independently**:
- **mod 3:** at least 2 edges ≡ 0 mod 3 (2-line proof: x²+y²≡2 not a square mod 3).
- **mod p, p∈{5,7,11,19}:** at least 1 edge ≡ 0 mod p. **The forced set is exactly
  {3,5,7,11,19} for all p≤10000** (finite; every p≥23 allowed; no congruence law —
  5≡1 mod 4 forced, 13,17,23 not). `code/local_obstruction_scan.py`.
- **2-adic (0016):** at most 1 edge has v₂≤1; the two even edges have v₂≥2 (both
  div by 4). 3-case proof; sharp on (44,117,240) pattern (0,2,4). **Invisible to the
  F₂/mod-p scan** (which sees only mod 2, where the all-odd triple is allowed).
  `code/adic2_obstruction.py`.
Combined: edges lie in a very thin lattice — factor 3²·5·7·11·19·4² reduction.
These are NECESSARY (Euler bricks satisfy them), not sufficient.

## (5,2) exact search (0017, Track D)
`code/fiber_exact_search.py`: perfect cuboid on (5,2) ⟺ coprime opp-parity (a,b) with
N_P,V2²b⁴+(4U2²−2V2²)b²a²+V2²a⁴ and N_Q,W2²b⁴+2(U2²−V2²)b²a²+W2²a⁴ both integer
squares. **Independently recovers the smallest Euler brick (1155,1008,1100)** from
the parametrization (validates C1/C2 on this hard fiber). **No perfect cuboid to
B=50000** (edges ≲10¹⁵); P-only (Euler) count grows 2→4, P∧Q stays 0. Not a
nonexistence proof ((5,2) is rank≥1 / w=−1 — Track F only).

## Important code paths
- `code/pcuboid.py` — exact core + parametrization + verifier.
- `code/uv328_bigstack_{worker,child,launch.sh}` — live 6GB crash-proof run.
- `code/finalize_uv328.py` — aggregate 4GB+6GB → `data/uv328_final.json`.
- `code/verify_lift_closedform.py` — INDEPENDENT closed-form verifier (pure Python).
- `code/rootnumber_uv_sage.py` — w(E_uV) + conductor (Sage, light ~1GB).
- `code/local_obstruction_scan.py`, `code/adic2_obstruction.py` — Track C filters.
- `code/fiber_exact_search.py` — Track D single-fiber exact search.
- `code/lratio_calib.py` — single-fiber L-ratio + peak-RSS calibrator.
- `data/scan_independent/{full.tsv,lratio_all.tsv,uv328_worker_0{0,1}.tsv,
  uv328_bigstack.tsv,uv328_bigstack_jobs.jsonl}`. `data/unresolved_968.jsonl`.
- `papers/euler-brick-obstructions/` — reference. `RESUME.md` — reboot recovery.

## Approaches NOT to repeat (accumulated pitfalls)
- No `sage` CLI; use `…/envs/sage/bin/python`. No `return [list]` in PARI; no
  C-ternary; `fact()`/`roots()` → `factor()`/`polroots()`; `ellsearch(N)` is LMFDB
  search not point search; **no `ellrootnumber` in this PARI** (use Sage); `gp -e`
  doesn't eval (use stdin). `ellrootnumber`-style: `E.root_number()` in Sage.
- **No heavy parallel Sage/PARI while the 6GB worker runs** — each child needs ~22GB;
  a second heavy process OOMs one. Light computations (sympy, <1GB Sage root-number,
  pure-Python scans) are fine alongside it; the 22GB child is the only constraint.
- Don't trust the fast-scan rank lower bound (shallow point search); re-run `ellrank`
  deeply before concluding lb=0.
- **Weierstrass x ≠ quartic u** (0020) — the #1 Track-F bug source.
- **Transcribe `ellfromeqn` output verbatim** (0021): a sign-flip of a2/a4 between
  the PARI output and the test model silently produces a *different* curve (matched
  2/18 primes instead of 16/16) and looks like an `ellfromeqn` bug. `ellfromeqn` is
  correct; always copy its returned coefficients exactly and verify against the
  quartic's F_p point counts at ≥5 good primes before trusting any Weierstrass model.
- The `verify_lift_closedform.py` output is JSON (`"VERDICT": true`); grep for
  `VERDICT: true` (no quotes/colon-after-quotes) returns false 0/30.

