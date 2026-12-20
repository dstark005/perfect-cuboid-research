# Attempt 0007 — Scale the 4 GB-stack exact L-ratio + lift-count over the 328 E_uV fibers (in progress)

## Hypothesis
The 328 E_uV [0,2] tors-8 unresolved fibers contain many genuinely rank-0 ones that
the reference left unresolved only because its exact L-ratio overflowed its 1 GB PARI
stack / hit its 300 s timeout. A 4 GB-stack, resumable, conductor-ordered run should
eliminate a large fraction of them.

## Reason
Attempt 0002 established the pipeline on (29,6). This scales it to all 328.
Conductor ordering (easy-first) maximizes eliminations before the large-conductor
fibers (which may still overflow 4 GB and need an 8 GB single pass).

## Method
`code/uv328_worker.py` (2 workers, 4 GB stack, resumable, conductor-ordered, 25 min
per-job timeout): exact `E.lseries().L_ratio()` + semistability; on L-ratio nonzero,
the reference's refined genus-3 preimage count with completeness check. Liveness
monitored via /proc (the earlier kill -0 check gave false positives).

## Result (preliminary, run in progress)
After 17/328 processed: **16 eliminated** (frontier 968 → 952), 1 with L-ratio = 0
(rank ≥ 2, dead). All eliminations are L-nonzero + semistable + lift-count 8 +
complete enumeration. The first "dead" fiber is (41,18) (L-ratio = 0). The small/medium
conductors are eliminating at a very high rate, confirming the reference's limit left
many eliminable fibers behind.

## Verification
- Same per-fiber rigor as attempt 0002/0005 (claim C8): exact L-ratio, semistability,
  reference's lift-count with completeness. Each row independently checkable on disk.
- Worker is resumable and flushes per job, so a crash/OOM loses nothing saved.
- Liveness monitored via /proc.

## Classification
IN PROGRESS (NEW RIGOROUS RESULT accumulating). The 2-worker run will finish the
14–17 digit fibers; the 18–20 digit tail may OOM at 4 GB and is covered by the
8 GB single-pass `code/uv328_overflow_retry.py` (retries only nz=-1 fibers).

## Next consequence
When the run completes: (1) run the 8 GB overflow retry on the failed set, (2)
aggregate all 328 into {eliminated / rank0-lift>8 / L=0-dead / failed}, (3) verify a
random sample of eliminations with the independent verifier (attempt 0008), (4) update
the frontier count and CLAIMS. Expect the 328 to split substantially: the majority
should be rank 0 (L-nonzero), with the lift-count separating eliminable (lift=8) from
rank-0-but-H-has-extra-point (lift>8).
