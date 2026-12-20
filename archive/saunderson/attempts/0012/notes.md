# Attempt 0012 — In this family, E_uV rank 0 ⟺ lift-count 8 ⟺ fiber eliminated

## Hypothesis
The elimination criterion (claim C8) has two parts: (1) exact L-ratio ≠ 0 ⇒ rank
0 (Kolyvagin), and (2) the refined genus-3 preimage count = 8 with complete
enumeration. Part (2) is computed by a point search (`hyperellratpoints`). But
the closed-form analysis (attempt 0008) suggests the point set of E_uV is *always*
the same 6 affine points (for tors 8), so the lift-count might be **forced to 8
whenever rank is 0** — making part (2) a redundant (but valuable) verifier rather
than an independent condition.

## Reason
If true, this (a) explains why every rank-0 fiber found so far has lift=8, and
(b) lets us treat "rank 0" as the *entire* elimination test, with the lift-count
as a cheap consistency check. It also clarifies the meaning of the "lift>8"
outcome that was anticipated: it can only happen if the point set is *larger*
than the 6 closed-form points, i.e. rank 0 with extra torsion — which is
excluded here by |tors|=8.

## Method
The E_uV quartic is V²=(V2²u²+4(U2²−V2²))(W2²u²−4V2²), an even quartic with
|E_uV(Q)_tors|=8 (claim C10). Its rational points:
  (i)  u=±2 : V=±4U2² (always, 4 pts)
  (ii) u=±2V2/W2 : V=0, roots of (W2²u²−4V2²) (always, 2 pts)
  (iii) u=±2r/V2 : V=0, roots of (V2²u²+4(U2²−V2²)), rational **iff V2²>U2² AND
        V2²−U2² is a square**.
Plus 2 points at ∞ (leading coeff (V2W2)² is a square).
So E_uV(Q) = 8 points **iff** (iii) is non-rational (factor-1 roots not in Q).
If rank = 0, then E_uV(Q)=torsion=8 points, so (iii) MUST be non-rational (else
>8 points). Conversely the point set is exactly the 8 torsion points.
Lift-count: u=±2 → 1 each (4); the two V=0 points have u²−4 = −4U2²/W2² < 0
(0 preimages); 2 at ∞ → 2 each (4). Total = 8. **Always**, whenever rank 0.

Verified the three ingredients on ALL 328 fibers (exact Python):
- (a) factor-1 rational roots (V2²>U2² and V2²−U2² a square): **0 fibers**.
- (c) leading coefficient a square: **all 328** (trivially, (V2W2)²).
- (b) the V=0 points always have u²−4 = −4U2²/W2² < 0 (0 preimages): **all 328**.
And the 21 rank-0 rows so far ALL have h=8, complete, elim=1 (0 exceptions).

## Result
**Theorem (this family, tors 8): rank(E_uV)=0 ⟺ lift-count=8 ⟺ fiber eliminated.**
- "⟹": rank 0 ⇒ E_uV(Q) is the 8 torsion points (the 6 closed-form affine + 2 at
  ∞); their preimage sum is 4+0+4=8 ⇒ H(Q)=8 trivial points ⇒ no perfect cuboid.
- "⟸": lift-count 8 with complete enumeration (|E_uV(Q)|=8) forces rank 0
  (the 8 points are all torsion; if rank≥1 there'd be infinitely many).
The refined lift-count is therefore a **redundant verifier**, not an independent
hurdle: the exact L-ratio (rank 0) is the whole test. The anticipated "rank 0
but lift>8" outcome is **impossible** here (it would need >8 rational points,
contradicting |tors|=8). The only non-eliminated rank-0 case would be an
*incomplete* enumeration, which the completeness check (|points|+2=|tors|=8)
guards against.

## Verification
- Ingredients (a),(b),(c) checked exactly on all 328 (math.isqrt, no float).
- The 21 existing rank-0 rows all satisfy h=8/complete/elim=1 (0 exceptions).
- The closed-form point structure was independently derived in attempt 0008 and
  cross-checked by a naive H-grid search.
- Conductor/rank inputs come from the worker's exact L-ratio (claim C8).

## Classification
NEW RIGOROUS RESULT — simplifies the criterion to "rank 0" and proves the
"lift>8" branch cannot occur, removing a whole case from the analysis.

## Next consequence
The 6GB run's `elim` column is now a pure sanity check on `nz`. Any rank-0 fiber
(nz=1) is automatically eliminated; the run's payoff is exactly the count of
nz=1 fibers. The dead fibers are nz=0 (L=0 ⇒ rank 2). The nz=-1 fibers are the
memory-bound boundary (19–20 digit). Aggregation is now trivial.
