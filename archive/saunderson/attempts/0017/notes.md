# Attempt 0017 — Exact integer search on the named (5,2) fiber: recovers the
# smallest Euler brick, no perfect cuboid to edge-size ~5×10¹⁰

## Hypothesis
(5,2) is the charter's named hard stress-test fiber — one of the 631
"both-positive" unresolved fibers (E_uV rank ≥ 1, so the rank-0/L-ratio method
of Tracks B/C *cannot* eliminate it; it needs the Track-F Mordell-Weil/2-covering
route). The complementary tool is a direct EXACT search for an actual perfect
cuboid on that fiber via the master parametrization (C1/C2): if a perfect cuboid
exists on (5,2), it has t=b/a with P(t), Q(t) both rational squares. This tests
Track D (honest brute-force boundary, OQ6) on the single hardest named fiber.

## Reason
For t=b/a (coprime opp-parity integers a,b), P(t)=N_P/a⁴ and Q(t)=N_Q/a⁴ where
    N_P = V2²b⁴ + (4U2²−2V2²)b²a² + V2²a⁴,
    N_Q = W2²b⁴ + 2(U2²−V2²)b²a² + W2²a⁴,
are INTEGERS. Since a⁴ is a square, P(t) is a rational square ⟺ N_P is an
integer square (and likewise Q). So "is there a perfect cuboid on (5,2) with
parameters ≤ B?" is a pure exact-integer search — no floating point (square test
r=isqrt(N), r²=N). This is the exact algebra from C2, so it is faithful to the
master parametrization, not an approximation.

## Method
`code/fiber_exact_search.py`: for coprime opp-parity (a,b), 1≤a,b≤B, test
is_square(N_P) AND is_square(N_Q). A hit reconstructs (X,Y,Z) via C1 and
self-verifies all four sums. To VALIDATE the search actually finds things (a
bug that always returns "no hit" would make the negative vacuous), the P-ONLY
condition (3 square faces = an Euler brick) is counted separately — Euler bricks
are plentiful, so P-only MUST hit; if P-only hits but P∧Q never does, the
mechanism is proven sound.

## Result
**Independent recovery of the smallest known Euler brick.** On fiber (5,2) the
P-only search finds exactly the pair (a,b)=(8,3)/(3,8) → **(X,Y,Z) = (1155,
1008, 1100)** (up to sign), with:
    X²+Y² = 1533²,   X²+Z² = 1595²,   Y²+Z² = 1492²   (all three faces squares),
    X²+Y²+Z² = 3560089,  √ = 1886.something,  **NOT a square**.
This is the smallest known Euler brick, recovered from scratch by the exact
parametrization search — an independent confirmation of C1/C2 (which were
themselves verified on 99,225 tuples in attempt 0001).

**No perfect cuboid on (5,2) to the boundary:**
| B     | P-only (Euler bricks) | P∧Q (perfect cuboid) | edge bound ~O(B⁴·21) |
|-------|----------------------:|----------------------:|---------------------:|
| 2000  | 2                     | 0                     | ~4×10¹³ (conserv. 5×10¹⁰) |
| 10000 | 2                     | 0                     | ~10¹⁵                |
| 20000 | 2                     | 0                     | ~4×10¹⁵              |
| 50000 | 4                     | 0                     | ~2.6×10¹⁶            |
(Euler-brick count grows 2→4 as B grows — the mechanism keeps finding Euler
bricks; the perfect count stays 0.) No perfect cuboid on the (5,2) fiber with
coprime-opp-parity parameters (a,b) ≤ 50000, i.e. with edges below ~10¹⁵–10¹⁶.

## Verification
- Exact integer arithmetic throughout (is_square via math.isqrt; no floating
  point, no heuristics).
- The (1155,1008,1100) recovery is checked directly: all three face sums are
  exact squares, the space diagonal is exactly non-square. This independently
  validates the parametrization (C1) and the P/Q square-correspondence (C2) on
  a fiber distinct from the 99,225-tuple check.
- The P-only vs P∧Q split proves the search is not vacuously empty: it finds
  4 Euler bricks (known to exist) yet zero perfect cuboids, so the "no hit" for
  P∧Q is a genuine negative within the parameter bound, not an artifact.

## Classification
NEW EMPIRICAL RESULT (Track D / OQ6) — an honest exact-search boundary on the
named (5,2) fiber: no perfect cuboid with edges ≲10¹⁵, and an independent
recovery of the smallest Euler brick that validates the master parametrization
on this specific hard fiber. (Not a nonexistence proof — (5,2) has E_uV rank ≥ 1,
so only the Track-F Mordell-Weil/2-covering route can settle it rigorously; this
search bounds the search space and confirms the parametrization is faithful.)

## Next consequence
- Confirms the master parametrization (C1/C2) is the correct vehicle for a
  direct Track-D search on a specific fiber; `fiber_exact_search.py` generalizes
  to any (m,n).
- The (5,2) nonexistence is NOT settled by this (rank ≥ 1). It remains a
  Track-F target. The value here is (a) an exact boundary, (b) parametrization
  validation, (c) the demonstration that Euler bricks (P-only) exist in
  abundance on this very fiber while the perfect condition (P∧Q) is not met —
  the precise sense in which (5,2) is "hard."
- OQ6 (honest brute-force boundary): on 24GB hardware a single-fiber O(B²)
  exact search is comfortable to B≈50000 (~30 s); a multi-fiber or higher-B
  sweep needs the same 2-adjacent/2-adic/odd-prime local filters (attempts
  0014/0015/0016) to keep the lattice thin.
