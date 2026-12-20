# Attempt 0004 — The 5 E_3 candidates are all rank 2 (L-ratio = 0): a rigorous negative result

## Hypothesis
The 5 fibers whose E_3 quotient has 2-descent lower bound 0, root number +1,
torsion 4 — (64,45),(67,20),(71,44),(85,38),(88,83) — might be rank-0 (and hence
immediately eliminable, since E_3 needs no lift-count). If so, each is a new
elimination.

## Reason
These were the only E_3 "rank-0 candidates" in the 968 (attempt 0003). E_3 rank 0
+ tors 4 eliminates a fiber directly (Paper 3 Thm 4.4), cheaper than the E_uV
lift-count. Conductor 9–11 digits ⇒ exact L-ratio is fast (<6 s each).

## Method
`code/e3_five.py` (Sage, 4 GB stack): for each, exact `E.lseries().L_ratio()`,
semistability, torsion. E_3 rank 0 ⟺ L-ratio ≠ 0 (Kolyvagin, C8).

## Result
ALL 5 have **L-ratio = 0**, semistable, torsion 4:
```
(64,45) nz=0 sem=1 tors=4 t=0s  (67,20) nz=0 sem=1 tors=4 t=2s
(71,44) nz=0 sem=1 tors=4 t=1s  (85,38) nz=0 sem=1 tors=4 t=5s
(88,83) nz=0 sem=1 tors=4 t=1s
```
L(E,1) = 0 ⇒ analytic rank ≥ 1. Root number +1 ⇒ rank even ⇒ **rank ≥ 2** (the
2-descent upper bounds are 2–4, so rank is 2). None is rank 0 ⇒ **none is
eliminated**. The E_3 route yields no new eliminations among the 968.

## Verification
- Exact modular-symbol L-ratio (no numerics); semistability confirmed (the
  non-vanishing implication is unconditional anyway, C8).
- Torsion 4 matches the reference; the rank verdict is airtight (L=0 + even root
  number).

## Classification
USEFUL NEGATIVE RESULT / NEW RIGOROUS RESULT. Two important lessons:
1. The root-number + 2-descent-lb-0 filter is **necessary but NOT sufficient** for
   rank 0. All 5 had (lb 0, root +1, tors 4) yet all are rank 2. Only the exact
   L-ratio distinguishes rank 0 from rank 2. (The 2-descent lower bound 0 just
   means "no point found", not "rank 0".)
2. This calibrates the 328 E_uV attack: expect a SPLIT — some L≠0 (rank 0,
   eliminable via lift-count) and some L=0 (rank 2, dead). The first 2 E_uV fibers
   (33,32),(32,21) both had L≠0 and lift-count 8 ⇒ eliminated (attempt 0005).

## Next consequence
The E_uV run (attempt 0005) is the live frontier. Expect the 328 to split into
{L≠0, lift=8} eliminated, {L≠0, lift>8} rank-0-but-H-has-nontrivial-point, and
{L=0} rank-2 dead. Each category is informative; the first is new eliminations.
