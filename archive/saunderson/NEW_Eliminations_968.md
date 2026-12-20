# NEW_Eliminations_968.md — frontier eliminations found AFTER the 1071/2040 baseline

These are rank-0 E_uV eliminations of fibers that were in the **968 unresolved**
frontier (i.e. beyond the reference's 1071). Each is two-verified with
`code/verify_lift_closedform.py m n 8 1500` → `"VERDICT": true`.
Frontier count = 968 − (count of VERIFIED rows below).

| (m,n) | source | nz | h | comp | elim | t_s | two-verify | VERIFIED |
|-------|--------|----|---|------|------|-----|-----------|----------|
| (77,32)  | bigstack 0020 | 1 | 8 | 1 | 1 | 1165 | true 2026-08-22 | YES |
| (35,24)  | bigstack 0020 | 1 | 8 | 1 | 1 | 831  | true 2026-08-22 | YES |
| (41,2)   | bigstack 0020 | 1 | 8 | 1 | 1 | 874  | true 2026-08-22 | YES |
| (44,9)   | bigstack 0020 | 1 | 8 | 1 | 1 | 910  | true 2026-08-22 | YES |
| (36,29)  | bigstack 0020 | 1 | 8 | 1 | 1 | 920  | true 2026-08-22 | YES |
| (60,1)   | bigstack 0020 | 1 | 8 | 1 | 1 | 933  | true 2026-08-22 | YES |
| (48,5)   | bigstack 0020 | 1 | 8 | 1 | 1 | 1012 | true 2026-08-22 | YES |
| (65,18)  | bigstack 0020 | 1 | 8 | 1 | 1 | 1067 | true 2026-08-22 | YES |
| (37,24)  | bigstack 0020 | 1 | 8 | 1 | 1 | 1071 | true 2026-08-22 | YES |
| (31,26)  | bigstack 0020 | 1 | 8 | 1 | 1 | 1122 | true 2026-08-22 | YES |
| (41,22)  | 297-batch    | 1 | 8 | 1 | 1 | 4689 | true 2026-08-22 | YES |
| (44,15)  | 297-batch    | 1 | 8 | 1 | 1 | 4801 | true 2026-08-22 | YES |
| (38,29)  | 297-batch    | 1 | 8 | 1 | 1 | 6082 | true 2026-08-22 | YES |
| (38,21)  | 297-batch    | 1 | 8 | 1 | 1 | 6422 | true 2026-08-22 | YES |
| (40,33)  | 297-batch    | 1 | 8 | 1 | 1 | 7662 | true 2026-08-22 | YES |
| (44,23)  | 297-batch    | 1 | 8 | 1 | 1 | 8941 | true 2026-08-22 | YES |
| (47,12)  | 297-batch    | 1 | 8 | 1 | 1 | 9952 | true 2026-08-22 | YES |
| (55,16)  | 297-batch    | 1 | 8 | 1 | 1 | 10392 | true 2026-08-22 | YES |
| (43,40)  | 297-batch*   | 1 | 8 | 1 | 1† | 9561 | true 2026-08-22 | YES |
| (46,45)  | 297-batch*   | 1 | 8 | 1 | 1† | 10082 | true 2026-08-22 | YES |
| (59,24)  | 297-batch    | 1 | 8 | 1 | 1 | 6925 | true 2026-08-22 | YES |
| (64,19)  | 297-batch    | 1 | 8 | 1 | 1 | 6455 | true 2026-08-22 | YES |
| (64,5)   | 297-batch    | 1 | 8 | 1 | 1 | 7865 | true 2026-08-22 | YES |
| (64,35)  | 297-batch    | 1 | 8 | 1 | 1 | 9373 | true 2026-08-22 | YES |
| (62,1)   | 297-batch    | 1 | 8 | 1 | 1 | 9794 | true 2026-08-22 | YES |
| (73,36)  | 297-batch    | 1 | 8 | 1 | 1 | 10113 | true 2026-08-22 | YES |
| (72,25)  | 297-batch    | 1 | 8 | 1 | 1 | 10715 | true 2026-08-22 | YES |
| (80,39)  | 297-batch    | 1 | 8 | 1 | 1 | 7169  | true 2026-08-22 | YES |
| (80,73)  | 297-batch    | 1 | 8 | 1 | 1 | 9384  | true 2026-08-22 | YES |
| (80,33)  | 297-batch    | 1 | 8 | 1 | 1 | 9762  | true 2026-08-22 | YES |

\* **`na`/`comp` artifact — resolved (VERIFIED).** These two rows came back from the
GP child as `na=8, comp=0` (raw affine count 8, completeness flag 0). Root cause,
found by direct local re-enumeration in PARI: **`hyperellratpoints(qu,100000)`
double-lists the two v=0 (order-2) torsion points** on the E_uV quartic. The raw
list has 8 entries but only **6 DISTINCT** points (4 at u=±2 with v=±2U2², plus the
2 points u=±2V2/W2 with v=0, each printed twice). For (43,40): raw = {(-2,±248004),
(2,±248004), (-6880/3449,0)×2, (6880/3449,0)×2} = 6 distinct. For (46,45): same
shape, 6 distinct. The independent closed-form `verify_lift_closedform.py`
(6 closed-form affine pts, `complete=true`, `factor1_rational=false`) agrees exactly.
A clean fiber (47,12) enumerates `na=6` with no duplication, confirming the
duplication is a PARI artifact on these specific fibers, not the norm.

Why the elimination is still VALID: (a) the two duplicated points are the v=0
torsion points, which have **weight 0** in the lift sum (u∉{±2} and u²−4<0 not a
square), so the weighted count **h=8 is unchanged** by the duplication — it is
robust. (b) rank(E_uV)=0 is certified by L(E,1)≠0 (0.441…/2.208…) + Kolyvagin (C8),
and |E_uV(Q)_tors|=8 (C10), so |E_uV(Q)|=8 = 6 distinct affine + 2 at ∞ — the
closed form accounts for every rational point, so the enumeration is complete BY
COUNTING. Hence H(Q)=8 trivial points ⇒ no perfect cuboid. **The `comp=0` flag is a
FALSE-NEGATIVE artifact (raw length 8 ≠ 6), never a false-positive:** duplication
only inflates the raw count, pushing `comp` toward 0 and *missing* the `elim=1`
flag — it cannot create a spurious elimination. All 8 clean rows (na=6, comp=1) are
unaffected. † `comp` shown as the *corrected* completeness (6 distinct + 2∞ = 8).

## Running frontier count
- Verified eliminations in the 968: **30** (10 bigstack + 20 from the 297-batch:
  (41,22)(44,15)(38,29)(38,21)(40,33)(44,23)(47,12)(55,16)(43,40)(46,45)(59,24)
  (64,19)(64,5)(64,35)(62,1)(73,36)(72,25)(80,39)(80,73)(80,33))
- **Frontier: 968 → 938** (lower bound; the 297-batch is still running — 136/297
  rows at 12:22 UTC, ~161 fibers left in-flight + the accumulated timeout-failures
  (t=10800s) pending a retry pass after the supervisor exits — more rank-0
  eliminations expected among the still-unresolved fibers).
- NZ0 (rank≥1, NOT eliminations, un-eliminable by rank-0): (45,14),(47,46),(64,23) so far.
- **~63 timeout-failures** (t=10800s, nz=-1) are the hardest (large-conductor,
  vanishing-L) fibers. **OPERATIONAL RULE (learned 2026-08-22):** a retry supervisor
  is ONLY safe to launch after the first supervisor has written ALL 297 rows (i.e.
  after it exits) — the TSV reflects only WRITTEN rows, not the supervisor's
  in-flight `imap` queue. A premature second supervisor re-runs every not-yet-written
  fiber (it picked up 279 of 297 when only 52 rows existed), duplicating work and
  colliding on /tmp/uv328gp_{m}_{n}.* files. The premature launch was caught and
  killed (killed cleanly, 0 rows written, no spurious TSV entries — verified); the
  first supervisor (3348034) is intact. CORRECT retry: after the first supervisor
  exits (all 297 rows present), re-launch `GP_TIMEOUT=14400 python3
  code/uv328_gp_worker.py data/trackB_gp_retry.txt data/trackB_gp.tsv 40` — its
  `_done_map` then selects exactly the nz=-1 rows.

## L-value audit (2026-08-22 ~12:45 UTC) — no borderline rank-0 determination
Audited the raw `|L(E_uV,1)|` (`.lval` file, exact 30-digit) for every `nz=1`
(rank-0) row in the TSV. All 19 are **≥ 0.441**, i.e. a factor ~10²⁰ ABOVE the
1e-20 nonzero threshold:
  0.441 (43,40)  1.172 (62,1)  1.516 (80,73)  1.880 (80,33)  2.208 (46,45)
  2.869 (44,15)  4.751 (72,25)  5.179 (47,12)  6.499 (64,19)  7.725 (64,5)
  10.81 (59,24)  13.76 (38,29)  15.35 (80,39)  15.62 (38,21)  17.91 (44,23)
  20.57 (55,16)  22.45 (73,36)  26.35 (64,35)  33.74 (40,33)  46.84 (41,22)
The rank-0 (|L| large) vs rank≥2 (|L|~1e-59, see (65,24) control) branches are
separated by ~58 orders of magnitude, so **no elimination rests on a borderline
L-value and no rank-0 was missed** (a missed one would show |L| near 0, not a
large value). The elimination program is sound at the L-test stage.

## Cross-check note
(40,33) is simultaneously a witness-search near-miss hot-spot (17 Euler bricks
found there: 3 face diagonals integral, space diagonal not). The witness search and
the elimination program independently agree: that fiber has many Euler bricks but NO
perfect cuboid (H(Q) = 8 trivial points). No contradiction — the near-misses are
genuinely non-perfect.

## How to add a row
When a `elim==1` row lands in `~/trackB/data/trackB_gp.tsv` (Z840) or
`data/scan_independent/uv328_bigstack.tsv` (WSL):
1. Run `python3 code/verify_lift_closedform.py M,N,8,1500` (WSL, pure Python).
2. Confirm `"VERDICT": true`, `h_count=8`, `complete=true`, `factor1_rational=false`.
3. Confirm the fiber is in `data/unresolved_968.jsonl`.
4. Append a row with two-verify=true, VERIFIED=YES. Update the running count.
Do NOT count a fiber until all three checks pass. A `.lval` audit (|L|>1e-20) is
implicit in nz=1 but re-check if a fiber looks suspicious.
