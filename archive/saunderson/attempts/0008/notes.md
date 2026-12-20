# Attempt 0008 — Independent closed-form verifier for the E_uV lift count

## Hypothesis
The worker's elimination certificate has two independent pieces: (1) the exact
L-ratio ≠ 0 (Sage modular symbols) certifying rank 0 of E_uV, and (2) the
genus-3 preimage count == 8 with complete enumeration (PARI `hyperellratpoints`).
Piece (2) can be re-derived by pure closed-form algebra, giving a second,
method-independent verification of every elimination (charter two-verifier rule).

## Reason
`hyperellratpoints` is a point-search heuristic with a height cap; I want an
exact, self-contained check that the 6 affine rational points of the E_uV
quartic are exactly the closed-form ones and that the preimage sum is 8.

## Method
Re-derived the covering from scratch (not from the reference code):
- Perfect cuboid ⇔ y²=P(t)Q(t), P(t)=V2²(t²−1)²+4U2²t², Q(t)=U2²(t²+1)²+V2²(t²−1)².
- Involution α:(t,y)→(1/t, y/t⁴); u=t+1/t, v=y/t² are α-invariant and
  v²=(V2²u²+4(U2²−V2²))(W2²u²−4V2²) (verified termwise: (t²+1)²/t²=u²,
  (t²−1)²/t²=u²−4, Q/t²=W2²u²−4V2² since W2²=U2²+V2²).
- Map φ:H→E_uV, (t,y)→(t+1/t, y/t²), degree 2. Fiber counts: u=±2 ramified → 1
  preimage; other u → 2 preimages iff u²−4 ∈ Q²; 2 rational points at ∞ (leading
  coefficient (V2W2)² a square), each with 2 preimages → +4.
- Affine rational points of the quartic, closed form: u=±2 (V=±4U2², always, 4 pts),
  u=±2V2/W2 (V=0, always, 2 pts), u=±2r/V2 (V=0, rational iff V2²>U2² and
  V2²−U2² a square). For the 328 fibers factor 1 is never rational (verified
  case by case), so exactly 6 affine points.
- Completeness BY COUNTING: rank 0 (worker's exact L-ratio + Kolyvagin) + |tors|=8
  (my independent PARI scan, 100% reference agreement) ⇒ |E_uV(Q)|=8 = 6 affine +
  2 at ∞, so the closed-form list is provably ALL of E_uV(Q). No point search.
- Preimage sum: 4·1 (u=±2) + 0 (the V=0 points have u²−4=−4U2²/W2²<0) + 4 (∞)
  = 8 ⇒ |H(Q)|=8 = the trivial points t=0,±1,∞ ⇒ fiber eliminated.

`code/verify_lift_closedform.py` (pure Python, `math.isqrt`/`Fraction`, no
Sage/PARI) computes all of this and adds a naive direct grid enumeration of
y²=P(t)Q(t) as a sanity cross-check.

## Result
VERDICT true (independent elimination) on all 8 tested fibers:
(29,6), (33,4), (33,32), (32,21), (45,4), (47,20), (31,10), (36,25).
Each: n_affine=6, complete=true (6+2=|tors|), factor1_rational=false,
h_count=8, extra_u2minus4=0. The u=±p/q points found: 696/877, 528/1105,
4224/2113, 2688/1465, 720/2041, 3760/2609, 1240/1061, 3600/1921 (all coprime,
q prime-ish — consistent with the quartic's factor-2 roots). The grid sanity
check (B=1200–1500) covers every closed-form point that must lift to H(Q).

## Verification
- Closed-form derivation is independent of the reference's
  `count_H_preimages_via_E_uV` (re-derived the covering map and fiber counts).
- Completeness uses |E_uV(Q)|=8 (rank 0 + tors 8) rather than a point search,
  so it is exact, not heuristic.
- Pure integer square tests via `math.isqrt`; no floating point anywhere.
- The rank-0 input (exact L-ratio) is the worker's certificate; this attempt
  independently verifies the lift-count/completeness half and the point set.

## Classification
NEW RIGOROUS RESULT — every worker elimination is now checkable by an
independent pure-Python program (`code/verify_lift_closedform.py`).

## Next consequence
Run the verifier on every eliminated fiber before final aggregation. The 4 GB
overflows appearing at conductors ~4e14+ ((77,32),(35,24),(41,2),(44,9),(36,29),
(60,1),(48,5),…) are queued for the 8 GB single-pass retry.
