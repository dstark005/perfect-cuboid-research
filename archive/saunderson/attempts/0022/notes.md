# Attempt 0022 — The explicit E_uV quartic↔Weierstrass isomorphism (Track F's
# key tool), derived and identity-verified, with a negative first lift test on
# the (5,2) generator orbit

## Hypothesis
Track F (the 608 w=−1 fibers, C13 — the ONLY route that can eliminate them, since
C12 killed Chabauty and the L-ratio method is impossible on them) requires a
Mordell-Weil sieve on H over its elliptic quotient E_uV. The sieve needs, in
EXACT form, the map from the Weierstrass model (where generators/torsion live,
computed by `ellrank`/`elltors`) to the quartic model (where the 0020 lifting
criterion u²−4 ∈ Q² lives). Attempt 0021 cleared the false discrepancy (the
Weierstrass model from `ellfromeqn` IS the correct one — 16/16-prime point-count
agreement — so the quartic↔Weierstrass correspondence is well-defined). This
attempt derives that correspondence explicitly.

## Reason / Method
1. **Pole structure.** On the quartic C: v²=F(u) with F(u)=c4u⁴+c2u²+c0, the
   leading coefficient is c4 = (V2·W2)², **always a perfect square** in this
   family (V2=2mn, W2=m²+n²). So C has two rational points at infinity
   P∞⁺=(v=+V2W2·u²) and P∞⁻=(v=−V2W2·u²). The even-symmetry (u,v)→(−u,v) is [−1]
   (fixes P∞⁺, order 2), so O=P∞⁺ and the 2-torsion is {O, P∞⁻} (order 2) —
   confirmed independently by PARI `elltors` = [8,[8],…] (cyclic Z/8, one rational
   2-torsion point). The affine roots ±2V2/W2 of F (v=0) are a [±1] pair, NOT
   2-torsion (0021).
2. **u as a Weierstrass function.** u has simple poles at both C-infinity points
   (P∞⁺=O and P∞⁻=the 2-torsion), so u is a degree-2 function on the Weierstrass
   curve: u ∈ L(O+T2) = span{1, Y/(X−d)}, where T2=(d,0) is the Weierstrass
   2-torsion (d = its x-coordinate, the single rational root of the Weierstrass
   cubic). Since u(−P)=−u(P) (odd, from the quartic's even symmetry), the constant
   term vanishes: **u = B·Y/(X−d)**.
3. **Calibrate B.** Read an order-4 torsion point G4 from PARI `elltors`, and its
   quartic u-value u4 (the v=0 point, u4=±2V2/W2, sign from the ratio). Then
   B = u4 / (Y(G4)/(X(G4)−d)). For (5,2): G4=(1280000,−1244678400), u4=−40/29,
   ratio=−1600 ⟹ **B = 1/1160**.
4. **The isomorphism (5,2):**
   **u(X,Y) = Y / (1160·(X − 502076))**
   **v(X,Y) = S(X) / (1160²·(X − 502076)²)**, where
   S(X) = 580X³ − 873612240X² + 87623604140160X + 102819920716595200000.
5. **Verification (exact).** The certificate that u is a valid quartic coordinate:
   M(X) := 1160⁴(X−502076)⁴·F(u) = S(X)², a degree-6 **perfect square in Q[X]**
   (M(k) a perfect-square integer for all k∈[−5,5]; S²=M by interpolation). The
   v-coordinate satisfies v(P)²=F(u(P)) exactly: v(G8)=−1764 with u(G8)=2
   (F(2)=1764²), v(G4)=0 with u(G4)=−40/29 (F(−40/29)=0), T2→infinity. All
   8 torsion points map to the 8 quartic torsion points (4 at u=±2, 2 at
   u=±40/29, 2 at ∞) — the full Z/8 torsion is accounted for.

## Result
**(A) The explicit isomorphism is derived and identity-verified (5,2).** This is
the exact quartic↔Weierstrass correspondence any Track-F sieve needs, and the
derivation is a **general recipe for the whole family** (c4=(V2W2)² always a
square ⟹ 2 infinity points; u=B·Y/(X−d) with d the Weierstrass 2-torsion x, B
calibrated from one order-4 point). `code/quartic_isom.py` carries the derivation;
`code/verify_iso_identity.py` / the integer-square check carry the certificate.

**(B) First lift test on the (5,2) generator orbit — NEGATIVE (encouraging, not
conclusive).** The (5,2) Weierstrass rank-1 generator G=(13452805/9,
43271170145/27) and its multiples 1G,2G,3G,4G map to quartic u-coordinates:
1G→u≈1.3918, 2G→u≈5.7195, 3G→u≈−1.4976, 4G→u≈−2.9306. For each, **u²−4 ∉ Q²**
(exact `Fraction` + `isqrt` test): u²−4 ≈ −2.063, +28.713, −1.757, +4.588 —
none a rational square, none zero. So **none of 1G..4G lifts to H(5,2)(Q)** under
the 0020 criterion. (The 8 torsion points all lift, giving exactly the 8 trivial
Euler points, consistent with C11.)

## Verification
- Isomorphism: S²=M(X) verified at 11 integer points (degree-6 identity); v(P)²
  =F(u(P)) exact on all 3 torsion orbits (G8, G4, T2); all 8 torsion points map
  bijectively to the 8 quartic torsion points. The 16/16-prime point-count
  agreement (0021) is the independent confirmation that the Weierstrass model is
  the correct one for this quartic.
- Lift test: exact rational arithmetic (`Fraction`, `math.isqrt`, square test
  r²=N) on the u²−4 values for 1G..4G — no floating point.

## Classification
**NEW RIGOROUS RESULT** (Track F key tool) + **PROMISING** (first (5,2)
application). The explicit, identity-verified E_uV quartic↔Weierstrass
isomorphism — with a general family recipe — is the enabling result for the
Mordell-Weil sieve on all 608 w=−1 fibers (C13). The (5,2) generator-orbit lift
test is negative on 1G..4G, strongly encouraging that (5,2) may be the first
Track-F elimination.

**IMPORTANT HONESTY NOTE — (5,2) is NOT yet eliminated.** The negative test on
1G..4G is only a first sample of the INFINITE generator orbit. A full (5,2)
elimination requires a genuine Mordell-Weil sieve: prove that NO point of
E_uV(Q)=Z/8 ⊕ Z·G lifts, i.e. sieve the orbit n·G (n∈Z) over a set of primes
showing u²−4 is non-square at every prime for every possible n. That is the
subject of attempt 0023. Claiming (5,2) eliminated from 4 orbit samples would
violate the charter's falsification discipline.

## Next consequence
- The isomorphism tool (`code/quartic_isom.py`) is ready for the 608 w=−1 fibers.
  Per fiber: `elltors` gives the torsion + d (the 2-torsion x); one order-4 point
  calibrates B; then the sieve runs in the quartic model.
- **Attempt 0023 (the real (5,2) elimination attempt):** build the Mordell-Weil
  sieve on the (5,2) orbit. For a prime p of good reduction, a point n·G lifts
  only if u(n·G)²−4 is a square mod p; collect enough p to force a contradiction
  for every n mod the local torsion. If the sieve closes, (5,2) is eliminated by a
  direct Mordell-Weil argument — the first Track-F elimination and a named stress
  test of the whole program.
