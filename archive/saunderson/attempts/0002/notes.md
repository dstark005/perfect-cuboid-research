# Attempt 0002 — Eliminate fiber (29,6): an unresolved fiber the reference left open

## Hypothesis
The 328 unresolved E_uV fibers (bounds [0,2], torsion 8, root number +1) were
left unresolved by the 2026 reference computation NOT because they have positive
rank, but because the reference's exact L-ratio step **timed out / overflowed**.
If I compute the exact L-ratio with a larger PARI stack, some of them will have
L(E,1)/Ω ≠ 0 on a semistable conductor ⇒ rank 0 by Kolyvagin. For a tors-8 E_uV
quotient, rank 0 plus the reference's refined genus-3 preimage count == 8 then
rigorously eliminates the fiber. So I should be able to eliminate at least one
previously-unresolved fiber.

## Reason
The reference worker (`jh_torsion_full_worker.py`, `safe_rank`) computes the exact
L-ratio inside `with_timeout(TIMEOUT_ARUB=300, ...)` and stores `L_ratio_nonzero =
None` (method `'ambiguous'`) whenever that step raises — including PARI stack
overflow. I found that ALL 328 of these fibers have `L_ratio_nonzero_E_uV = None`
(method `ambiguous`), and the reference's `proven_fibers.csv` shows the ONLY
E_uV elimination path it ever used is "rank 0 + tors 8 + refined lift-count == 8"
(245 fibers, all tors 8). My pilot showed (29,6)'s L-ratio overflows the default
1 GB PARI stack but completes in ~263 s at an 8 GB stack, giving L-ratio 131072 ≠ 0
on a semistable conductor. This is a genuine, attackable gap in the reference.

## Method
1. **Exact L-ratio, larger stack** (`code/pilot_lratio3.py`): build E_uV from the
   quartic `V²=(V2²u²+4(U2²−V2²))(W2²u²−4V2²)`, `pari.allocatemem(8GB)`, compute
   `E.lseries().L_ratio()` (exact modular symbols) + semistability test.
2. **Refined genus-3 preimage count** (`code/liftcount.py`, the reference's
   `count_H_preimages_via_E_uV` verbatim): enumerate rational points on the E_uV
   quartic via PARI `hyperellratpoints`, count H-preimages (u=±2 → 1; affine
   non-ram → 2 iff u²−4 is a non-negative square; 2 points at ∞ → 2 each, leading
   coeff V2²W2² is a square). Require the enumeration to be complete
   (n_affine + 2 = |tors| = 8) before trusting the count.
3. Elimination criterion (Paper 3 Thm 4.4 + refined E_uV argument): rank 0 (Kolyvagin)
   AND refined H-preimage count == 8 ⇒ H(Q) = 8 trivial points ⇒ no perfect cuboid.

## Result
Fiber **(29,6)**:
- E_uV exact L-ratio = **131072 ≠ 0**, conductor semistable ⇒ **rank 0** (Kolyvagin).
- Refined lift-count: 6 affine + 2 at ∞ = 8, enumeration complete (6+2 = |tors|).
- ⇒ **|H_{29,6}(Q)| = 8 = trivial points only. Fiber (29,6) is ELIMINATED.**
- Reference had `proven=False` on this fiber (method `ambiguous`, L-ratio=None).
- Cross-checks: my independent scan agrees with reference on rank bounds [0,2] and
  my root-number computation gives E_uV root +1 (consistent with rank 0 possible);
  E_3 has root −1 and rank 1 (not the eliminating quotient).

## Verification
- L-ratio is EXACT modular-symbol arithmetic (no numerics); semistability checked
  by `conductor == squarefree_part(conductor)`.
- The lift-count reuses the reference's exact algorithm and independently re-derived
  the preimage bookkeeping; completeness (6+2=8) verified so the count is an upper
  bound, not a lower bound.
- (29,6) confirmed present in the reference's own unresolved list (proven=False).
- Independent of the reference code path for the L-ratio (my own 8 GB stack run).

## Classification
**CANDIDATE BREAKTHROUGH / NEW RIGOROUS RESULT** — one previously-unresolved
fiber (29,6) is now rigorously eliminated, moving the frontier 968 → 967.
Method generalizes: the entire 328-fiber E_uV set is attackable by the same
larger-stack L-ratio + lift-count pipeline.

## Next consequence
Scale the 8 GB-stack exact L-ratio over all 328 E_uV [0,2] tors-8 fibers
(parallel, resumable), then run the lift-count on every fiber that certifies
rank 0. Count newly-eliminated fibers. Also attack the 5 E_3 candidates (rank 0 +
tors 4 ⇒ immediate elimination, no lift-count needed). Track timing/hit-rate.
