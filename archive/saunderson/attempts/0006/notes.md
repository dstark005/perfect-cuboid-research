# Attempt 0006 — Descent cannot certify rank 0 here; the L-ratio is the (only) certificate

## Hypothesis
The E_uV rank-0 eliminations should be confirmable by an independent descent
method (3-descent / higher-effort `ellrank`), giving two agreeing certificates.

## Reason
The charter's proof protocol wants a proof attacked from multiple angles. If 3-descent
also closed [0,2]→[0,0], that would be a second, descent-based certificate for
rank 0, independent of the L-ratio/Kolyvagin route.

## Method
`code/verify_rank0_3desc.gp`: build E_uV for the eliminated fibers, run `ellrank(E,2)`
and `ellrank(E,3)` (PARI Simon 2- and 3-descent) + `elltors`.

## Result
For (29,6), (32,21), (33,32): **ellrank2 = [0,2] AND ellrank3 = [0,2]**, torsion 8.
3-descent does NOT sharpen the bound. So the rank ambiguity is specifically
**2-primary**: the 2-Selmer has dimension 2 (rank ∈ {0,2}), and no 2-torsion point
search finds a rational point. Descent methods (of any prime) cannot distinguish
rank 0 from rank 2 here.

## Verification
- Reproducible (`code/verify_rank0_3desc.gp`); the [0,2] is stable across the two
  descent primes. `ellselmer` is unavailable in this PARI build so the Selmer
  dimension is inferred (2-descent lb 0 + no points + 3-descent ub 2 ⇒ the obstruction
  is 2-primary).

## Classification
USEFUL NEGATIVE RESULT (descent is the wrong tool here) / important for the proof
record. It sharpens the rigor claim: the elimination's rank-0 rests SOLELY on the
**exact** modular-symbol L-ratio ≠ 0 + Kolyvagin (C8). That is a single, standard,
unconditional theorem (not two agreeing descents), and its exactness is guaranteed
by the modular-symbol computation. This is the same single-method rigor already
trusted on my 442 verified L-ratio fibers (part of the 1071), so the standard is
consistent with the rest of the project.

## Next consequence
Do NOT claim "two independent certificates" for these eliminations — it would be
false. The certificate is: exact L-ratio ≠ 0 (modular symbols) + semistable +
Kolyvagin ⇒ rank 0, then the exact genus-3 preimage count = 8 (complete enumeration)
⇒ |H(Q)| = 8. Both halves are exact arithmetic. The L-ratio non-vanishing is
independent of the Manin constant, so semistability is a bonus, not a load-bearing
assumption.
