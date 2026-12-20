# Attempt 0027 — Near-miss = rational point of genus-1 C_P (VERIFIED); rank(C_P)=0 hypothesis REJECTED; a naive Siegel-saturation explanation RETRACTED (self-caught) → slow log-growth reading

> (0026 is reserved for the 2-descent on H→E_uV, the closure route for the
> non-rank-0 fibers, as pre-booked in STATE.md / attempts/0025 / the 08-22
> reconstruction. This C_P work was written into the 0026 slot and renumbered
> to 0027 on 2026-08-22 to free 0026 for the 2-descent.)

**Date:** 2026-08-22
**Claim ref:** C16
**Status:** curve identity VERIFIED; saturation-explanation PROVISIONAL; rank(C_P)=0 REJECTED

## Question
What exactly IS a "near-miss" (N_P square, N_Q not) geometrically, and does the
near-miss saturation observed W1→W2 (19→20, 18→18, 13→14, 11→14 as B: 20000→50000)
open a NEW rank-0-style elimination route?

## Hypothesis (as first framed)
"If rank(C_P)=0 then only finitely many near-misses per fiber; enumerate them all
and if none is a cuboid, eliminate the fiber."

## Method / computation
1. **Curve identity (exact algebra, WSL, no float).** With U2=m²−n², V2=2mn,
   W2=m²+n², t=b/a:
   N_P(a,b) = a⁴·P(t), P(t)=V2²t⁴+(4U2²−2V2²)t²+V2²  (term-by-term re-expansion).
   N_P square ⟺ w=√N_P/a² ∈ Q ⟺ (t,w) ∈ C_P(Q), w²=V2²t⁴+(4U2²−2V2²)t²+V2².
   Quartic roots: t² = (2V2²∓√(4U2⁴−4V2⁴·... ))/... — for the fibers checked the
   discriminant c²−4V2⁴ ≠ 0 (c=4U2²−2V2²) ⇒ 4 distinct roots ⇒ smooth genus 1.
   Perfect cuboid = point of C_P with Q(t) also square (Q(t)=W2²t⁴+2(U2²−V2²)t²+W2²;
   the genus-3 H of C12).
   Cross-check against C15: near-miss = Euler brick (3 integral faces, space diag
   not) — independent reconstruction verified in SEARCH_LEDGER W1.
2. **Sage rank(C_P) attempt (ABANDONED as red herring).** `HyperellipticCurve` on
   the rational model: non-minimal ⇒ 2-descent fails ("lower bound on c too
   large"); minimal-model rank timed out (exit 143). Before investing more:
   **the hypothesis is empirically dead** — (35,22) has ~20 DISTINCT rational
   points (near-misses) ⇒ rank(C_P) ≥ 1 (torsion is O(1)). C_P is the Euler-brick
   curve; it is SUPPOSED to be rank ≥1. Consistent with user instruction
   (2026-08-22): the Sage rank computation is redundant — do not run it.

## Result / evidence
- Curve identity: VERIFIED (exact).
- **RETRACTED (self-caught 2026-08-22, same session):** the first draft explained
  the flat near-miss count (19→20, 18→18, 13→14, 11→14 for B 2e4→5e4) by **Siegel
  (finite INTEGER points on genus-1) ⇒ a finite "saturation" cap**. WRONG: a
  near-miss is a RATIONAL point (t=b/a ∈ (0,1), w=√N_P/a² ∈ Q), not an integer
  point, so Siegel does not apply; and since rank(C_P)≥1 (below), C_P(Q) is
  INFINITE. Correct reading (PROVISIONAL): near-miss count grows slowly, ~log^rank
  B (canonical-height counting), so the flatness over [2e4,5e4] (log-factor ~1.29)
  is consistent with slow growth, not a cap. PROVISIONAL: 2 B-points, few fibers,
  rank(C_P)/generator height not computed (Sage rank abandoned as red herring).
- rank(C_P)=0 elimination: REJECTED (≈20 distinct points ⇒ rank≥1, since Mazur
  bounds torsion ≤16). No new elimination route from C_P. The elimination program
  stays on the E_uV quotient (C11).

## Search consequence (what this DID buy)
1. Correct geometry of the witness hunt: a cuboid is an ISOLATED point on a rank≥1
   genus-1 curve where a second quartic also squares — not something a rank
   argument will find; only direct search does.
2. Justifies steering AWAY from blind B-scaling on m≤100 (marginal near-miss yield
   is low AND logarithmic in B) → the W4/W5 pivot to the post-Matson region (high
   a·m / m>100) is the efficient deep-edge axis (edge ~B²m²).
3. `near_ab` logging in the engine (this session) now records the actual (a,b) of
   each near-miss for future §29 analysis.

## Next implication
- W4 (6 fibers, a·m≥5e6, a≤2e5) and W5 (890 fibers m=101..120, a·m≥5e6, a≤1e5,
  opp_only) are the live witness runs; both LIVE on Z840.
- Open (PROVISIONAL flag): if a future run shows the near-miss count on a fiber
  growing FASTER than ~(log B)^{r/2} (e.g. polynomial in B), the slow-growth
  reading is wrong — re-examine (would be interesting in itself).

## ask-math consultant audit (2026-08-22 ~13:58–16:45 UTC; dispatched per user
## directive; response PARTIAL — session cut by my 560 s timeout before its final
## message; only the intermediate message at trace line 1182 exists)
**Both corrections it made were independently VERIFIED before acceptance (§23):**
1. **Height exponent r/2, not r** (VERIFIED, hand + numeric): canonical height is
   a positive-definite quadratic form on the rank-r Mordell-Weil lattice ⇒
   #{P : Ĥ ≤ H} ~ H^{r/2}; naive height ~ b ⇒ count to b ≤ B ~ (log B)^{r/2}.
   For r=1 (√log): 19 × √log(5e4)/√log(2e4) = 19 × 1.0452 = 19.86 ≈ 20 observed.
   My "log^rank B" was WRONG.
2. **2-isogenous model / quartic j-formula** (VERIFIED via F_p point counting,
   37 good primes, bad set {2,3,5,7,11,13,17,19,47,2281} factorized from both
   discriminants): my E′ (2aX², (a²−4b)X) is NOT isogenous to C_P (16/37
   mismatches, e.g. p=43: 48 vs 40). The VERIFIED model is
   **E : Y² = X³ + 4aX² + 16bX** — matches #C_P(F_p) at ALL 37 good primes; for
   (35,22): Y² = X³ − (636719/148225)X² + 16X. My j-agreement "sanity check" was
   circular (self-consistent quartic formula vs my own E′; and isogenous curves
   have DIFFERENT j — equal a_p is the correct test). Sage on the verified model:
   torsion Z/4, rank_bounds (3,3) — PROVISIONAL (degraded API, single run),
   consistent with r ≥ 1.
**UNANSWERED by the consultant** (session cut): items 4 (Mazur airtightness),
6 (m-axis vs B-scaling verdict), 8 (hidden assumptions / P-floor). My standing
position: (4) sound as written in the brief; (6)+(8) steering rests on the
edge-cost argument (per-fiber cost ~E/m² at fixed edge-reach, edge~(a·m)²), not
the growth heuristic — items 6/8 are the natural completion re-dispatch (do NOT
re-dispatch with cosmetic rewording; first record new W5 near-miss data if any
accrues). **Consultation files:** `consultations/openai-math/cp_curve_audit_brief.md`,
`consultations/openai-math/20260822T135805Z-1886892-{request.md,trace.log}`
(NO response.md — timeout). Durable conclusion recorded in CLAIMS.md C16(d).
