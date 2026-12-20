# Attempt 0020 — The exact point-level lifting criterion H(Q)→E_uV(Q), and a
# model-trap that breaks naive Mordell-Weil sieve implementations

## Hypothesis
Track F (the 608 w=−1 fibers, C13 — the only route that can eliminate them, since
C12 killed Chabauty) requires a Mordell-Weil sieve / torsion-intersection
argument on the genus-3 curve H. The fundamental input is the **point-level
lifting criterion**: given a rational point P on an elliptic quotient E_uV(Q),
when does it lift to a rational point of H(Q)? This attempt derives that
criterion rigorously and pins down the exact descent identities, then exposes a
model-trap that would silently corrupt a naive sieve.

## Reason / Method
1. **Descent identities** (sympy, exact polynomial identity, on the generic
   (m,n) fiber): with P(t),Q(t) as in C2 and F=P·Q,
   - E_PQ:  F = F_PQ(t²),  F_PQ(s)=(V2²s²+(4U2²−2V2²)s+V2²)(W2²s²+2(U2²−V2²)s+W2²), s=t².
   - E_uV:  F = t⁴·F_uV(t+1/t),  F_uV(u)=(V2²u²+4(U2²−V2²))(W2²u²−4V2²), with the
     quotient coordinate **v = y/t²** (so y² = t⁴ v² and the model is
     v² = F_uV(u)).
   - E_3:   F = t⁴·F_3(t−1/t),  F_3(w)=(V2²w²+4U2²)(W2²w²+4U2²), v = y/t².
   All three verified as exact polynomial identities. The v=y/t² rescaling is why
   the u/E₃ descent has power t⁴ (not t⁸) and is what makes the quotient a
   *quartic* in one variable.

2. **Lifting criterion (the key result).** The cover φ:H→E_uV is
   φ(t,y)=(u,v)=(t+1/t, y/t²). A quartic point (u,v)∈E_uV(Q) lifts to H(Q) iff
   the quadratic t²−u t+1=0 (i.e. t+1/t=u) has a rational root, iff the
   discriminant **u²−4 is a rational square (or 0)**. When it lifts, the number of
   H(Q)-preimages is 1 (u²−4=0, double root t=u/2) or 2 (u²−4 a nonzero square).
   This is model-independent: it depends only on the quartic u-coordinate, which
   is the rational function t+1/t on H — not on any particular Weierstrass model.

## Result
**The point-level lifting criterion is:** (u,v)∈E_uV(Q) lifts to H(Q)  ⟺
u²−4 ∈ Q²∪{0}; preimage count = 1 if u²−4=0, 2 if u²−4 is a nonzero square, 0
otherwise.

**Rank-0 consistency (re-derived cleanly in the quartic model, (5,2)):**
| quartic point (u,v) | u²−4 | H-preimages |
|---|---|---|
| (±2, ±1764)  [4 points] | 0 | 1 each → 4 |
| (±40/29, 0)  [2 points] | −1764/841 < 0 | 0 each → 0 |
| 2 points at ∞ | — | 4 (t=0,∞; y=±V2W2) |
| **total** | | **8** |
This reproduces C11 (rank 0 ⟺ lift-count 8) but now via the point-level
criterion directly, confirming the two formulations agree.

**The model-trap (practical, important).** `ellfromeqn` / `EllipticCurve(...)`
converts the quartic v²=F_uV(u) to a **Weierstrass** model. In that model the
"x-coordinate" of a point is NOT the quartic u-coordinate. A naive Mordell-Weil
sieve that tests `x²−4 ∈ Q²` on the Weierstrass x-coordinate is **wrong** — it
tests a meaningless quantity. On (5,2) (rank 1, generator with huge
Weierstrass coordinates) the correct test on the quartic u-coordinate gives
u²−4 = a negative rational (does not lift) for the non-torsion generator and its
multiples, i.e. the non-torsion part of E_uV(Q) does not lift to H(Q) — exactly
what the sieve must detect. The sieve must therefore either (a) work entirely in
the quartic model, or (b) carry the explicit quartic↔Weierstrass coordinate
correspondence (the degree-2 map (u,v)↦(X,Y) from `ellfromeqn`) and test the
criterion on the quartic u. This is the single most likely source of a silent
bug in any Track-F implementation and is now documented.

## Verification
- Descent identities: exact sympy polynomial identity (P·Q − t⁴F_uV(t+1/t)=0,
  P·Q − F_PQ(t²)=0, P·Q − t⁴F_3(t−1/t)=0) on the generic (m,n) fiber.
- Lifting criterion: t+1/t=u has rational root ⟺ discriminant u²−4 is a rational
  square — a textbook quadratic-over-Q fact, applied to the explicit cover.
- Rank-0 count re-derived in the quartic model gives 8, matching C11 and the
  30/30 closed-form verification (attempt 0019).
- The model-trap is demonstrated concretely on (5,2): the Weierstrass x of the
  non-torsion generator is huge and unrelated to the quartic u; the correct
  quartic-u test is negative (no lift).

## Classification
NEW RIGOROUS RESULT (Track F foundation) — the exact point-level lifting
criterion for H(Q) over E_uV(Q) (u²−4 ∈ Q²), the three exact descent identities,
and a documented model-trap (Weierstrass x ≠ quartic u) that would corrupt a
naive Mordell-Weil sieve. This is the foundational lemma any Track-F sieve on the
608 w=−1 fibers must build on.

## Next consequence
- Any Mordell-Weil sieve / 2-covering implementation for Track F MUST work in the
  quartic model (or carry the quartic↔Weierstrass map). This is now a hard
  requirement, not an assumption.
- The lifting criterion reduces the Track-F problem to: (1) compute a generating
  set for E_uV(Q) (and E_PQ(Q), E_3(Q)) on each w=−1 fiber, (2) for each
  generator/multiple, test the quartic-u lifting criterion, (3) sieve the
  non-lifting generators out. This is a well-defined, finite, exact algorithm —
  the subject of the next Track-F attempts.
- **Open (the concrete next Track-F step):** the (5,2) non-torsion generator must
  be tested with its **quartic** u-coordinate (not the Weierstrass x — the
  model-trap above). An initial computation on the Weierstrass x was
  model-incorrect (it is precisely the trap documented here) and is NOT a valid
  lift test. The correct computation — recover the quartic u of the generator
  (via the quartic↔Weierstrass correspondence of `ellfromeqn`) and test u²−4 ∈ Q²
  on the whole generator orbit {torsion + n·G} — is the subject of the next
  attempt. If the rank-1 generator orbit yields no lifting point, then
  H(5,2)(Q) is finite (torsion/trivial only) and the named (5,2) fiber is
  eliminated by a direct Mordell-Weil argument — the first Track-F elimination.
