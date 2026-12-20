# Attempt 0005 — First E_uV eliminations from the 328-fiber run: (33,32) and (32,21)

## Hypothesis
The 328 E_uV [0,2] tors-8 unresolved fibers include genuinely rank-0 ones (the
reference's L-ratio just overflowed). The first fibers processed by the 4 GB-stack
worker should certify rank 0 (L-ratio ≠ 0) and, for the eliminable subset, give
refined lift-count 8.

## Reason
Worker 0 and worker 1 (attempt 0002's pipeline, scaled) each finished their
first fiber. These are the first results of the live 328-fiber run.

## Method
`code/uv328_worker.py` (2 workers, 4 GB stack, conductor-ordered, resumable):
exact `E.lseries().L_ratio()` + semistability; on L≠0, the reference's refined
genus-3 preimage count `count_H_preimages_via_E_uV` with completeness check.

## Result
Two more rigorous eliminations of previously-unresolved fibers:
```
(33,32) nz=1 semistab=1 h_count=8 n_affine=6 complete=1  => ELIMINATED (217s)
(32,21) nz=1 semistab=1 h_count=8 n_affine=6 complete=1  => ELIMINATED (248s)
```
Both: E_uV rank 0 (L≠0 + semistable ⇒ Kolyvagin), refined preimage count = 8 =
2|tors| with complete enumeration (6 affine + 2 at ∞) ⇒ H(Q) = 8 trivial points
⇒ no perfect cuboid. Both were `proven=False` in the reference.
**Cumulative new eliminations so far: (29,6) [attempt 0002] + (33,32) + (32,21)
= 3, moving the frontier 968 → 965.**

## Verification
- Same rigor as attempt 0002 (C8): exact L-ratio, semistability, reference's
  lift-count with completeness. Each fiber's rank-0 + lift=8 is independently
  checkable from the on-disk row.
- These are the conductor-smallest fibers (14 digits), so they finish fastest;
  the run is ordered easy-first.

## Classification
NEW RIGOROUS RESULT (2 more eliminations; frontier 968→965). The method is
validated on 3 independent fibers.

## Next consequence
Let the 2-worker run continue (conductor-ordered; the 19–20 digit fibers at the
end may still overflow 4 GB — those need a bigger stack or a different method).
When the run finishes, aggregate: count eliminated (L≠0 & lift=8), rank-0-but
lift>8, and L=0 (rank 2). Then attempt the overflowed large-conductor fibers with
an 8 GB single-worker pass.
