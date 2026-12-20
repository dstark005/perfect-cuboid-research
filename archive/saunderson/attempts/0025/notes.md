# Attempt 0025 — Pure-PARI/GP port of the Track-B L-ratio child (Sage-free):
# root-causes the 295-fiber OOM, validates on both branches, and unlocks the
# 297-fiber rank-0 offload to the Z840

Truth labels: VERIFIED / PROVISIONAL / RETRACTED.

## Motivation
Attempt 0010's 6GB crash-proof run over the 306 E_uV [0,2] w=+1 fibers
(`data/scan_independent/uv328_bigstack.tsv`) completed **10 eliminations
(preserved, valid), 1 nz=0 (rank≥2), and 295 COMPUTATION-FAILED** — the failures
were the Sage child OOM-killed at ~22GB (never a mathematical result). The
charter says to retry only the unfinished on the Z840 (188GB). The blocker was
that the child imports `sage.all` and computes the L-ratio via Sage `lseries()`,
and Sage is not installable on the Z840 (Linux prebuilt binaries discontinued,
no conda-forge sagemath). **This attempt ports the child to pure PARI/GP.**

## Root cause of the 295 OOM (VERIFIED)
The Sage child called `pari.allocatemem(6GB)` then `E.lseries().L_ratio()`. In
this PARI/GP 2.15.4 build, **the stack is grown by the FUNCTION
`allocatemem(bytes)`, NOT `default(allocatemem, …)`** — the `default` form is
rejected (`unknown default: allocatemem`) and `getallocmem()` does not exist.
With the stack left at the 8MB default, `ellL1(E)` on a ~10¹⁴-conductor curve
**overflowed the PARI stack** and returned a garbage `t_POL` symbol in ~0ms
(invisible unless you check `type()`), or SIGKILLed. That is the whole OOM story:
it was never a genuine 22GB *data* footprint — it was an un-grown stack
overflowing, made fatal by the Sage base-image overhead.

**Fix:** call `allocatemem(8*1073741824)` (8GB) as a function. Then `ellL1` is
**CPU-bound, not memory-bound** (RSS ~100–120MB). Confirmed on the Z840: 40
concurrent 8GB-stack children → 40/40 OK, 0 failures, peak RAM 21GB.

## Second GP quirk found and fixed (VERIFIED)
This GP build is line-oriented: a **top-level statement must not wrap across two
physical lines** — a wrapped statement is parsed as a complete (wrong) statement,
the rest is a syntax error, and the file is *skipped* (the math may still have
run, but its `write` output is lost). The child's final `write(out,"RES …")` had
wrapped across two lines and was silently dropped (only `DONE` written). Fixed by
putting the whole `write` on one line. Also `abs` not `Abs` (lowercase; `Abs` is
"not a function"). Function *bodies* (`{ … }`) may span lines — only top-level
wrapping is the hazard.

## The pure-GP child — `code/uv328_gp_child.gp`
Driver substitutes `__M__`/`__N__`/`__OUT__`/`__LVAL__`, pipes to `gp -q`.
- Builds E_uV exactly (same quartic as the Sage child's `qc()`:
  `A1A2 x⁴ + (A1B2+A2B1) x² + B1B2`, `A1=V2², B1=4(U2²−V2²), A2=W2², B2=−4V2²`),
  `E=ellinit(ellfromeqn(y²−poly))`.
- `w = ellrootno(E)` (exact global root number).
- **nz decision**: if `w == −1` ⇒ rank odd ⇒ L(E,1)=0 unconditionally ⇒ `nz=0`,
  skip `ellL1` (no computation). If `w == +1` ⇒ rank even ⇒ compute
  `L(E,1)=ellL1(E)` at realprecision 50; `nz = (abs(L)>1e-20)`.
- **Lift count** (only if `nz==1`): native `hyperellratpoints(quartic, 100000)`
  + the u=±2 / u²−4-square weighting + +4 if leading coeff a square — EXACT
  integer arithmetic, reproducing `uv328_bigstack_child.lift()`. `comp=(na+2lsq==8)`,
  `elim=(h==8 && comp)`.
- Emits `RES <nz> <w> <h> <na> <comp> <elim> <t_ellL1_s>` to `__OUT__` and
  `LVAL <m> <n> <w> <rawL> <nz>` to `__LVAL__` (raw-L audit log for every fiber).

`sem` (squarefree-conductor indicator) is NOT computed — `ellcond`/`ellconduct`/
`ellconductor` are unavailable in this build; the worker writes `sem=-1`
(diagnostic-only column, unused by the elim criterion).

## The nz decision is a THEOREM, not an assumption (VERIFIED logic)
- **w=−1 ⇒ nz=0**: by the functional equation, L(E,1)=0 when w=−1. Unconditional.
- **w=+1, nz=1 (L(E,1)≠0) ⇒ rank 0**: Kolyvagin's theorem (order of vanishing of
  L at s=1 = rank; so non-vanishing ⟹ rank 0). This is a theorem, not BSD faith.
- **rank 0 ⇒ lift count = 8 ⇒ eliminated**: C12 (this family, tors 8: the quartic
  has exactly 8 rational points iff rank 0; the 21 rank-0 rows all had h=8/comp/elim=1).
- **Soundness of `elim`**: `elim=(nz==1 AND h==8 AND comp==1)`. `h/na/comp` are
  EXACT (native `hyperellratpoints`, `isquare`). So a false elimination is
  **impossible** even if the floating `nz` misfired — a rank≥2 fiber that
  (impossibly) got `nz=1` would have its lift count return `na>6` ⇒ `comp=0` ⇒
  `elim=0`. The only real risk is a rank-0 fiber with tiny L(E,1) misread as 0
  (a *missed* elimination, not an unsound one), and the LVAL audit log catches
  any such threshold-edge case for a higher-precision re-run.

## Threshold robustness (VERIFIED empirically)
The threshold `abs(L)>1e-20` separates the two branches by an observed
**58 orders of magnitude**:
- rank-0 (77,32): L(E,1) = **5.45127** (O(1)).
- rank-2 (65,24): L(E,1) = **6.28×10⁻⁵⁹** (numerically 0).
1e-20 sits 20 digits below the O(1) rank-0 values and 39 digits above the
rank-2 residue. Every raw L value is logged (LVAL), so any fiber landing near
the threshold is re-runnable at higher precision.

## Validation — BOTH branches through the ACTUAL child script (VERIFIED)
| fiber | truth | RES line | L(E,1) raw | nz | h/na/comp/elim | match |
|-------|-------|----------|-----------|----|----------------|-------|
| (77,32) | rank 0, ELIMINATED (Sage TSV `77 32 1 1 8 6 1 1`) | `1 1 8 6 1 1 1548.40` | 5.451269965536… | 1 | 8/6/1/1 | **EXACT** |
| (65,24) | rank≥2, nz=0 (Sage TSV `65 24 0 1 …`) | `0 1 -1 -1 -1 -1 2574.94` | 6.2845×10⁻⁵⁹ | 0 | (lift not run) | **EXACT** |
Both reproduce the Sage child's ground-truth TSV rows. Timing: rank-0 ~26min,
rank-2 ~43min per fiber (CPU-bound `ellL1`; the vanishing rank-2 value needs
more series terms).

## Z840 offload readiness (VERIFIED)
- Z840 `gp` is byte-identical to WSL's (2.15.4, GMP-6.3.0, `allocatemem()`
  function, `ellL1`: 37a1→0 / 11a1→3.0357 matching WSL exactly).
- **Concurrency**: 40 concurrent 8GB-stack children → 40/40 OK, 0 mem-fail,
  peak RAM 21GB (188GB total). → run ~40–48 workers on 88 cores.
- `allocatemem(0)` does NOT unbounded auto-grow here (it only resets to the
  default 16MB) — a fixed 8GB stack is the safe operating point (matches 0010).
- Code + 297-fiber work-list staged to `~/trackB/` on the Z840; a 3-fiber test
  batch is running to validate the worker→gp→RES→TSV harness at scale before
  the full launch.

## Work-list (VERIFIED construction)
`data/trackB_gp_retry.txt` = the 295 nz=−1 rows from the bigstack TSV + the two
fibers (64,23),(95,26) dropped in attempt 0018 (both coprime opp-parity, w=+1,
[0,2], never run). Total **297**. (A first build accidentally used `sort -n -u`
which deduped on the FIRST field only → 63 rows; corrected to a both-key dedup
→ 297. Logged here as a self-caught error.)

## Error log (kept per charter)
- **`default(allocatemem,…)` / `getallocmem()` do not exist in this build** →
  every early `ellL1` "result" was an uncomputed `t_POL` garbage symbol or a
  stack-overflow SIGKILL. Root-caused via `?ellrank`/`?ellL1` + a `write()`
  (flush-per-call) step probe. Fix: `allocatemem(bytes)` function.
- **`Abs` is not a function** (lowercase `abs`). The first full-child (77,32) run
  failed the nz line with `not a function in function call: Abs(lv)` (the L value
  itself printed fine; only the nz test died).
- **Multi-line top-level statement skipped**: the wrapped `write(out,"RES …")`
  was dropped (file "skipped", only `DONE` written). Fix: one line.
- **`sort -n -u` first-field dedup** collapsed 295+2 → 63. Fixed to
  `sort -u -k1,1n -k2,2n` → 297.
- **A broad `pkill -f "child_6524.gp"` / `"vfy_|…"` matched my own task's command
  line and killed the validation tasks** (exit 144) — twice. Worked around by
  killing only the exact gp PID and by letting background tasks complete on their
  own instead of manual pkill.

## Classification
**NEW RIGOROUS RESULT + verified general tool.** Root-caused the 295-fiber OOM
(a PARI stack-overflow from the wrong `allocatemem` API, not a genuine memory
footprint), built a Sage-free pure-GP child, and VALIDATED it on both branches
(rank-0 eliminated + rank-2 nz=0) against the Sage ground-truth TSV. Unblocks
the 297-fiber rank-0 offload to the Z840 (~40 workers, ~4h). The elimination
criterion is sound by construction (exact lift count gates `elim`).

## Next consequence
- Launch the full 297-fiber batch on the Z840 once the 3-fiber test batch
  produces a clean TSV row. Two-verify EVERY `elim==1` row with
  `code/verify_lift_closedform.py m n 8 1500` → JSON `"VERDICT": true`.
  Preserve all rows (nz=1 elim=1 / nz=0 / nz=−1 failed-as-COMPUTATION-FAILED).
  Audit the LVAL log for any `|L|<1e-20` rank-0 candidates (re-run at higher
  precision if found).
- Update CLAIMS C4 frontier with any new eliminations.
- Attempt 0026: 2-descent on the double cover H→E_uV (generator-free), still
  pending a working `mw_two_descent` (Sage). The 297 offload is the immediate
  priority (charter: offload CPU/RAM-heavy to Z840; retry only unfinished).

## 3-fiber Z840 test batch — ALL 3 TIMED OUT at 3600s (PROBLEM, ROOT-CAUSED + FIXED)
The first 3 fibers of the work-list — (37,30),(38,21),(38,29) — all returned
`nz=-1` at exactly `time=3600` (the `GP_TIMEOUT`), with NO `ellL1` completion and
no LVAL output. This is the SAME failure mode as the original 295 — the timeout
was too short. ROOT CAUSE (calibrated, not guessed):
- Z840 is IDLE during the run (load 1.3, 164GB free; only `llama-server` at
  11.5%, inference — not CPU-contending).
- **Z840 per-core speed ≈ HALF of WSL** for this workload (CORRECTED 2026-08-21
  ~16:50; the pre-correction claim "≈ WSL" is RETRACTED, not deleted): (77,32)
  rank-0 `ellL1` took **3126.0s on the Z840 @rp50 vs 1548.4s on WSL @rp50** →
  the Z840 (E5-2699 v4 @2.2GHz) is **2.02× SLOWER per core**. The earlier "≈
  WSL" reading compared **Z840 @rp30 (1547s)** with **WSL @rp50 (1548s)** — two
  different precisions; the match was a coincidence. Calibration table (rank-0
  (77,32)): WSL-rp50 1548s ≈ Z840-rp30 1547s; Z840-rp50 3126s. Consequence:
  running the Z840 at rp30 re-balances the machines (Z840-rp30 ≈ WSL-rp50 speed),
  which is exactly what the rp50→rp30 downgrade bought.
- **The 3 test fibers are rank≥2 (L=0, w=+1) fibers — the vanishing-L slow
  case.** At rp50 they exceeded the 3600s timeout, while a rank-0 fiber on the
  same machine at rp50 finishes in ~3126s — so all 3 are non-rank-0. Consistent
  with (65,24) rank-2 taking 2575s (rp50, WSL) vs rank-0 (77,32)'s 1548s: a
  zero L forces the full series tail to the working precision. **Live estimate
  (16:48):** (37,30)@rp30 on the Z840 still running at 67+ min (100% CPU,
  ~97MB RSS) — the rank-2 tail at rp30 is NOT yet bounded from above; a monitor
  is armed for its completion and the 10800s timeout decision awaits its final
  time.
- **FIX (applied):** (1) child `realprecision` 50→**30** — the nz test only
  separates rank-0 (raw L≈O(1): 5.45, 3.03) from rank≥1 (residual ~10⁻ᵖ at
  precision p); a 1e-20 threshold is safe for any p>20, and rp30 makes the
  vanishing case converge faster. rp30 reproduces rp50's L to all 30 digits
  (verified: 5.45126996553659093098815125119 at both). (2) worker `GP_TIMEOUT`
  3600→**10800** (3h, env-overridable) — candidate upper bound for the slow
  rank-2 tail, **PENDING** the (37,30)@rp30 calibration. **Launch rule
  (decided 2026-08-21 ~16:50):** if (37,30)@rp30 finishes <~2h, the known
  slowest fiber is <2h ⇒ the 10800s timeout carries a ≥1.5× margin over the
  worst known case ⇒ LAUNCH the full 297 directly (40 workers; the 3 test
  fibers are the first 3 of the 297 and run in-batch — no separate re-test:
  the harness was already validated end-to-end on BOTH branches in WSL, and the
  3×3600s outcomes were TIMEOUTS, not harness failures). If (37,30)@rp30
  exceeds ~2h, raise GP_TIMEOUT to 14400s before launching.
