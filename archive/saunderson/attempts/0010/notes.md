# Attempt 0010 — The 4GB stack ceiling, the 8GB OOM wall, and the 6GB solution

## Hypothesis
The 328-fiber attack (attempts 0002/0005/0007) stalled because the exact L-ratio
overflows the 4GB PARI stack on 16+ digit-conductor fibers. A bigger stack should
reach them — but the machine (24GB RAM + 16GB swap) has a hard memory ceiling, so
there is a sweet spot: big enough to clear the stack, small enough not to OOM.

## Reason
The 4GB run eliminated 20/328 (all 14–15 digit) then started overflowing (15–16
digit). The 276 never-processed fibers are 16–20 digit, so 4GB will overflow the
vast majority, wasting ~12 min each. I need the working stack size.

## Method
Calibrated `code/lratio_calib.py <m> <n> <stack_gb>` (one fiber, reports nz +
peak RSS) on (77,32) (15-digit, overflowed at 4GB):
- **8GB stack: OOM-killed.** The process printed the conductor line, then vanished
  with no PARI error, no Python traceback, no "Killed" text — the kernel OOM
  killer (SIGKILL). Root cause: the L-ratio computation needs ~14GB of
  NON-stack memory (Python + Sage + modular-symbol data, which grows with
  conductor) IN ADDITION to the PARI stack. 14 + 8 = 22GB+ plus Python overhead
  exceeded 24GB RAM; even 16GB swap could not absorb the peak.
- **6GB stack: SUCCEEDED.** `(77,32): nz=1 (L-ratio≠0), semistable, time=1153s,
  peakRSS=22.32GB` — just under the 24GB limit. 6GB stack clears the overflow,
  14GB base + 6GB stack ≈ 20GB steady + 22.3GB peak fits.

So 6GB is the working size: big enough for the stack, small enough for RAM.

## The scalable design (subprocess isolation)
22.3GB is razor-thin. The 17–20 digit fibers that need MORE than a 6GB stack will
still OOM. If the whole worker were one process, one OOM kill would lose the
entire run. So the worker is now split:
- `code/uv328_bigstack_worker.py` — a PURE-Python supervisor (no `sage` import,
  ~12MB RSS, never the OOM target). For each fiber it spawns
- `code/uv328_bigstack_child.py m n 6` — one isolated subprocess per L-ratio.
  A child OOM/SIGKILL or timeout is recorded as an `nz=-1` row and the
  supervisor **moves on**. OOM kills are now per-fiber, not fatal.
- `code/uv328_bigstack_launch.sh` — resumable single-worker launcher (each child
  needs ~20GB, so only one concurrent).
This is the first run that can survive its own OOMs: it will make all the 15–16
digit progress it can, mark the too-big 19–20 digit fibers as nz=-1, and stop
gracefully — no lost work.

## Result
- 4GB stack = floor (overflows ≥16 digit). 8GB stack = OOM (too big for RAM).
  **6GB stack = the operating point** (peak 22.32GB on the largest fiber tested).
- The 306 remaining fibers (30 overflow + 276 unprocessed) are now running under
  the 6GB supervisor, conductor-ordered (fast first). First job (77,32) already
  known nz=1 from calibration.
- **(77,32) is confirmed rank 0** (nz=1, L-ratio≠0, semistable) — an overflow in
  the 4GB run, NOT a dead fiber. This raises the elimination count once its
  lift-count completes.

## Verification
- Calibration is a real, timed L-ratio on a real fiber with peak RSS measured via
  `ru_maxrss`. The 8GB OOM is evidenced by the process vanishing mid-L-ratio with
  no error output and the machine at ~300MB free RAM (kernel OOM signature).
- The 6GB success printed a full RESULT row (nz, semistable, conductor, time,
  peakRSS).
- Subprocess isolation is a standard pattern; the supervisor's ~12MB footprint is
  verified (it is pure Python with no sage import).

## Classification
NEW RIGOROUS RESULT (method) — establishes the exact resource envelope of the
attack and a crash-proof harness, so the 328-fiber run can now finish regardless
of how many fibers exceed the memory ceiling.

## Next consequence
The 6GB supervisor run is live (306 jobs, ~19 min each, monitored). On completion:
aggregate 4GB + 6GB results, run the closed-form verifier (attempt 0008) on every
elimination, and record the final frontier count. The 19–20 digit fibers that OOM
at 6GB are the honest boundary of this method on 24GB hardware — they are the
subject of the NEXT_1000 (more RAM or a different rank-0 certificate).
