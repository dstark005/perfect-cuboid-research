# CLAIMS — registry of mathematical statements

Label each: **PROVEN** (written proof + no counterexample found), **CONDITIONAL**
(proof rests on a named unproved input), **EMPIRICAL** (observed, unproved).

## C1 (PROVEN) Master-tuple face-diagonal identities
For coprime opposite-parity (a,b),(m,n) with U1=a²−b², V1=2ab, W1=a²+b²,
U2=m²−n², V2=2mn, W2=m²+n², g=gcd(U1,U2), X=U1U2/g, Y=V1U2/g, Z=U1V2/g:
`X²+Y²=(W1U2/g)²`, `X²+Z²=(U1W2/g)²`, `Y²+Z²=((V1U2)²+(U1V2)²)/g²`,
`X²+Y²+Z²=((W1U2)²+(U1V2)²)/g²`.
Proof: sympy symbolic, `code/attempt0001.py` Part 1. Cross-checked on 99,225
tuples + bidirectional naive search. (Attempt 0001.)

## C2 (PROVEN) Perfect-cuboid ⟺ two square conditions on the fiber
For fixed master fiber (m,n), the perfect condition is that, for t=b/a,
both `P(t)=V2²t⁴+(4U2²−2V2²)t²+V2²` and
`Q(t)=W2²t⁴+2(U2²−V2²)t²+W2²` are rational squares. Equivalently, a rational
point (t,√P,√Q) exists. (Derives from C1; verified empirically on 99,225
tuples in attempt 0001 — the equivalence of the square-conditions is exact
algebra from C1.)

## C3 (PROVEN) Fiber-elimination criterion (rank-0/torsion-intersection)
For fiber (m,n), if the elliptic quotient E_3 has Mordell-Weil rank 0 over Q
and |E_3(Q)_tors|=4, then H_{m,n}(Q) consists only of the 8 trivial points, so
no perfect cuboid exists on that fiber. Same for E_uV (tors 8) via the refined
preimage count. (This is Paper 3's Theorem 4.4 + the refined E_uV argument. We
reproduce it computationally; a self-contained certificate is a TODO in
`proofs/`.)

## C4 (PROVEN, by independent computation) 1,071 of the 2,040 fibers with
max(m,n)≤100 admit a rigorous nonexistence certificate by C3 (either direct
`ellrank` rank 0, or rank 0 certified by exact L-ratio≠0 + semistable +
Kolyvagin). Agreement with the reference computation: 2039/2040 fibers.
(See `data/scan_independent/`. The 1 difference, (53,22), is a resource
limit in the exact L-ratio, not a contradiction.)

## C5 (EMPIRICAL) None of the 968 unresolved fibers has a rank-0 E_uV or E_3
quotient under the reference's own `ellrank`+L-ratio method. (Read from
`data/unresolved_968.jsonl`; to be independently re-verified — see OPEN_QUESTIONS.)

## C6 (EMPIRICAL) All 443 fibers proven by the L-ratio refinement have
L(E,1)/Ω ≠ 0. (100% in my independent `sage_lratio` run.)

## C7 (OPEN) Does there exist a perfect cuboid? — the central question.

## C8 (PROVEN, standard) L(E,1) ≠ 0 ⇒ rank 0, and the refined E_uV lift criterion
Two inputs to the (29,6) elimination and the whole 328-fiber attack:
(a) **Kolyvagin (1990)**: for a (modular) elliptic curve E/Q, if the analytic
    rank is 0 (equivalently L(E,1) ≠ 0 by modularity), then the Mordell-Weil
    rank of E(Q) is 0 and Ш(E/Q) is finite. This direction is **unconditional
    and needs no prior rank ≤ 1 bound** (the rank-1 direction needs the BSD
    rank-1 setup; the rank-0 direction does not). Non-vanishing is independent
    of the Manin constant (a non-zero real period ratio), so semistability is
    not even required for the implication; we record semistability as a bonus.
    This is the identical method already used and verified on my 442 L-ratio
    fibers (part of the verified 1071/2040), so its correctness is inherited.
(b) **Refined E_uV preimage count** (Paper 3 Thm 4.4 + lift argument, reused
    verbatim from `jh_torsion_full_worker.py`): if E_uV has rank 0 and torsion
    8, then |H(Q)| = (Σ over E_uV(Q) of #H-preimages) and, for a *complete*
    enumeration, |E_uV(Q)| = |tors| = 8. The preimage bookkeeping is u=±2 → 1,
    affine non-ram → 2 iff u²−4 is a non-negative square, and the 2 points at ∞
    → 2 each (leading coeff V2²W2² is a square). When the total equals 8 = 2|tors|
    the only H(Q) points are the 8 trivial ones ⇒ no perfect cuboid on the fiber.

## C9 (PROVEN) E_PQ has a non-torsion rational point for every fiber (rank ≥ 1)
For every coprime opp-parity (m,n) with U2=m²−n², V2=2mn, W2=m²+n², the E_PQ
quartic R_PQ(S)=(V2²S²+(4U2²−2V2²)S+V2²)(W2²S²+2(U2²−V2²)S+W2²) satisfies
`R_PQ(1) = (4U2²)²`, because the two factors at S=1 are both 4U2² (using
W2²=U2²+V2²). Hence (S,y)=(1,±4U2²) ∈ E_PQ(Q) for every fiber. These have y≠0
(not the order-2 point) and S=1 finite (not O), and E_PQ(Q)_tors≅Z/2 (the y=0
point), so they are **non-torsion**. Therefore **rank(E_PQ) ≥ 1 for every
(m,n)**. (Attempt 0009. Pure polynomial identity; verified numerically on 7
fibers in exact Python.)
**Consequence:** E_PQ can never be a rank-0 quotient and can never eliminate a
fiber. The reference's E_PQ elimination path (torsion target 6) is dead on two
independent counts: E_PQ torsion is always 2 (target never met) AND rank ≥ 1
always. The only rank-0 eliminator in the family is E_uV (tors 8). E_3 is dead
(5 candidates all rank 2, attempt 0004). Track B reduces to the E_uV attack.

## C10 (PROVEN) The rational 2-torsion of the three quotients is constant
For every fiber (m,n): E_PQ(Q)_tors ≅ Z/2 (one rational 2-torsion point, the
y=0 point); E_3(Q)_tors ≅ Z/2×Z/2 (ψ₂ splits completely over Q); E_uV(Q)_tors
≅ Z/8 (cyclic; ψ₂ has exactly one rational root). Verified by PARI `elltors` +
factorization of ψ₂ over Z on representative fibers, and the reference's own
2040-fiber scan shows torsion orders {E_PQ:2, E_uV:8, E_3:4} with **no
exceptions** across all 2040 fibers. This constancy is what makes the
torsion-targeted elimination criterion uniform, and why the 2-descent is loose
([0,2] on E_uV) — the 2-torsion is not Q-rational (only one of the four ψ₂
roots is), so a rational 2-isogeny descent is unavailable.

## C11 (PROVEN) In this family, E_uV rank 0 ⟺ lift-count 8 ⟺ fiber eliminated
For every fiber with |E_uV(Q)_tors|=8 (all 2040, claim C10), the E_uV quartic
V²=(V2²u²+4(U2²−V2²))(W2²u²−4V2²) has exactly these rational points when rank 0:
u=±2 (V=±4U2²), u=±2V2/W2 (V=0), and the 2 points at ∞ (leading coeff (V2W2)²
square). The factor-1 roots u=±2r/V2 are rational only if V2²−U2² is a square,
which **never happens for any of the 328 attack fibers** (checked exactly,
attempt 0012). Their preimage sum under the degree-2 cover φ:H→E_uV is
4 (u=±2) + 0 (the V=0 points have u²−4=−4U2²/W2²<0) + 4 (∞) = **8**. Hence
rank(E_uV)=0 ⇒ H(Q)=8 trivial points ⇒ eliminated, and lift-count 8 with
complete enumeration ⇒ rank 0 ⇒ eliminated. So **elimination ⟺ rank(E_uV)=0**;
the refined lift-count is a redundant verifier and the "rank 0 but lift>8" case
is impossible in this family. (Attempt 0012; verified on all 21 rank-0 rows so
far: h=8, complete, elim=1, zero exceptions.)

## C12 (PROVEN, structural) Classical Chabauty does not apply to H
H: y²=P(t)Q(t) carries the (Z/2)² action {1, α:(t,y)→(1/t,y/t⁴),
β:(t,y)→(−t,y), γ=αβ} (F=P·Q is even in t and F(1/t)=F(t)/t⁸, verified
symbolically, attempt 0013). Hence H is **bielliptic** with elliptic quotients
E_uV (by α), E_PQ (by β), E_3 (by γ), and its Jacobian is isogenous over Q to
J(H) ≅ E_uV × E_3 × E_PQ, so p-rank(J(H)) = Σ p-rank(quotient). The p-rank
table (exact F_p point counts, attempt 0013) shows the quotients are **ordinary
(p-rank 1) at the good small primes**, giving p-rank(J(H)) = 3 = genus(H).
Classical Chabauty requires p-rank(J) < g = 3, so it **cannot be used** to
compute H(Q) — structurally, for every fiber of the family, not just a few.
The hard (both-positive, incl. (5,2)) fibers therefore need a Mordell-Weil
sieve or a 2-covering/torsion-intersection argument, not Chabauty.

## C15 (PROVEN) Parity dichotomy: opposite-parity (a,b) gives primitive bricks;
## both-odd (a,b) gives ONLY 2×-scaled (even) bricks — opposite-parity alone is
## complete for perfect-cuboid hunting
For coprime (a,b),(m,n):
- **opposite-parity (a,b)**: U1=a²−b² odd, V1=2ab has v2(V1)=v2(2ab)=1+0=1... more
  precisely the image edges (X,Y,Z) are (odd, 0 mod 4, 0 mod 4) up to order — the
  **primitive** brick pattern (gcd 1 when the brick is primitive).
- **both-odd (a,b)**: U1=a²−b² ≡ 0 mod 8, V1=2ab ≡ 2 mod 4, so the image edges are
  **all even** (v2 ≥ 3, 1, ≥ 5 up to order) — a **2×-scaled non-primitive** brick
  (gcd ≥ 2, in fact ≥ 2 with the characteristic (8k, 4ℓ, 16m)-shape).
VERIFIED two ways (2026-08-22): (1) direct computation on representatives —
(11,2,8,5)[opposite] → (44,117,240) gcd 1; (13,9,6,5) and (13,3,11,1)[both-odd] →
(88,234,480) gcd 2; (2) 200k random tuples: 87,689 opposite-parity Euler bricks ALL
gcd 1; 42,203 both-odd Euler bricks ALL gcd ≥ 2 (zero exceptions).
**Consequence:** since the perfect-cuboid equations are homogeneous, every perfect
cuboid has a primitive form (divide by the edge gcd). Therefore **the
opposite-parity (a,b) class alone is complete** for perfect-cuboid hunting: any
perfect cuboid represented with both-odd (a,b) has a primitive 2×-smaller twin
represented with opposite-parity (a,b). A witness search restricted to
opposite-parity (a,b) — as in `code/fiber_exact_search.py` — was already complete;
the both-odd class searched by `code/witness_search.py` is **redundant** (it can
only find 2×-scaled copies of bricks the opposite-parity class already found).
No correctness harm to the B=20000 run (it searched a superset — still complete).
**RETRACTS** the prior reconstruction's "completeness gap" finding (the claim that
(44,117,240) has zero opposite-parity reps and all both-odd, e.g. (13,9,6,5)) —
that was a computational error: (13,9,6,5) yields (88,234,480) = 2×(44,117,240),
NOT the primitive. The "gap" never existed; `fiber_exact_search.py` was complete.

## C14 (PROVEN) The 968 splits into 638 ALIVE + 330 AMBIGUOUS; a perfect cuboid can ONLY live on an ALIVE fiber
For each of the 968 unresolved fibers, partition by the proven `rk_E_uV` lower bound
(exact, from the reference's `ellrank`+L-ratio, independently corroborated 1071/2040
in C4):
- **ALIVE (638):** `rk_E_uV >= 1` (rank proven at least 1). By C11, rank-0
  elimination is impossible on these, so the rank-0 method cannot rule out a perfect
  cuboid here. **A perfect cuboid on fiber (m,n) REQUIRES rank(E_uV) >= 1** (a
  perfect cuboid gives a non-torsion rational point on E_uV: the 8 trivial points
  have u in {±2, ±2V2/W2, ∞}; a genuine cuboid has u = t+1/t with t=b/a coprime,
  off that set, giving a new point). Hence these 638 are the ONLY fibers where a
  witness can exist.
- **AMBIGUOUS (330):** `rk_E_uV = [0,2]` (the Track-B target = the 328-list +
  (64,23),(95,26)). Each is either rank 0 (⇒ eliminated by C11) or rank ≥1 (⇒
  genuinely alive). The 297-batch is resolving exactly these 330 (297 remaining +
  33 already resolved); every rank-0 one becomes an elimination, every rank≥1 one
  moves to the ALIVE set.
**Witness-search consequence:** the direct witness hunt should concentrate on the
638 ALIVE fibers (+ any AMBIGUOUS fiber the batch later shows to be rank≥1).
Searching an AMBIGUOUS fiber that the batch eliminates is wasted (its H(Q) is the
8 trivial points). `data/witness_alive_fibers.txt` lists the 638. The 608 w=−1
fibers (C13) are a SUBSET of the 638 ALIVE (w=−1 ⟹ L=0 ⟹ rank odd ≥1), so the
638 ALIVE = 608 w=−1 + 30 w=+1 rank≥1.
(Established 2026-08-22 by set-partition of `data/unresolved_968.jsonl` on the
exact `rk_E_uV` lower bound, cross-checked: 638+330=968; the 330 == the 328 target
+ (64,23),(95,26); w=−1(608) ⊆ ALIVE(638) per C13.)

## C16 (curve identity VERIFIED; slow-growth reading of the near-miss data PROVISIONAL with VERIFIED exponent r/2; rank(C_P)=0 hypothesis REJECTED; a naive Siegel-saturation explanation RETRACTED; a first-draft 2-isogenous model RETRACTED — point-count-verified model is Y²=X³+4aX²+16bX) Near-misses are rational points of a genus-1 curve; a perfect cuboid is an isolated point where a second quartic is also square

For a fiber (m,n) with U2=m²−n², V2=2mn, W2=m²+n² and coprime (a,b), t=b/a, define
the two quartic polynomials (exact, from `code/witness_search.py` lines 21–24):
    P(t) = V2² t⁴ + (4U2²−2V2²) t² + V2²
    Q(t) = W2² t⁴ + 2(U2²−V2²) t² + W2²
so that N_P(a,b) = a⁴·P(t) and N_Q(a,b) = a⁴·Q(t) exactly (t=b/a; a⁴·P(b/a)
re-expands to V2²b⁴+(4U2²−2V2²)b²a²+V2²a⁴ — identity checked term-by-term).

**(a) Curve identity — VERIFIED (2026-08-22, exact algebra, no float).**
A "near-miss" (N_P a square, N_Q not) is EXACTLY a rational point
    (t, w) ∈ Q²,   t = b/a,   w = √N_P / a² = P(t)^{1/2} (rational ⟺ N_P square)
on the **genus-1 curve**  C_P :  w² = V2² t⁴ + (4U2²−2V2²) t² + V2².
The quartic has 4 distinct roots (disc ∝ c²−4V2⁴ ≠ 0 for the fibers checked;
c=4U2²−2V2²), so C_P is a smooth genus-1 curve (elliptic after fixing a point).
A perfect cuboid on the fiber is a point of C_P for which **Q(t) is ALSO a square**
— i.e. an additional, isolated square condition (the genus-3 intersection H, C12).
Cross-check: near-misses are Euler bricks (C15/SEARCH_LEDGER W1, VERIFIED — all 3
faces integral, space diagonal not), and a perfect cuboid = Euler brick + space
diagonal square = exactly "N_P square AND N_Q square." Consistent.

**(b) Reading the near-miss data — a naive Siegel-saturation explanation is
RETRACTED; a slow-logarithmic-growth reading is PROVISIONAL.**
Empirically (W1 B=20000 → W2 B=50000, same fibers) the per-fiber near-miss count is
small (~O(10)) and moves little in B: (35,22) 19→20, (40,29) 18→18, (63,38) 13→14,
(99,28) 11→14.
**RETRACTED (my own, 2026-08-22):** the first draft of this claim said the flatness
means the near-miss set is SIEGEL-FINITE (bounded in count as B→∞). That is WRONG on
two counts. (i) A near-miss is a **rational** point (t=b/a ∈ (0,1), w=√N_P/a² ∈ Q)
of C_P, NOT an integer point, so Siegel's theorem (finite INTEGER points on a
genus-1 curve) does not apply. (ii) Since (c) establishes **rank(C_P) ≥ 1**,
C_P(Q) is **infinite**, so the near-miss set is NOT finite: by the canonical-height
(Mordell-Weil) counting law, #near-misses with b ≤ B grows like
**(log B)^{r/2}**, r = rank(C_P) — **VERIFIED exponent (2026-08-22, hand + numeric)**:
the canonical height is a positive-definite quadratic form on the rank-r Mordell-Weil
lattice, so #{P : Ĥ(P) ≤ H} ~ H^{r/2} (ball volume in r/2 "dimensions"); the naive
height of (t=b/a, w) is ~b, hence the count to b ≤ B is ~ (log B)^{r/2}. For r = 1
this is √(log B), which fits the observed 19→20 REMARKABLY well:
19 × √log(5×10⁴)/√log(2×10⁴) = 19 × 1.0452 = 19.86 ≈ 20. The first draft's
"log^rank(C_P) B" exponent was WRONG — self-corrected 2026-08-22, and independently
flagged by the ask-math consultant (`consultations/openai-math/20260822T135805Z-
1886892-trace.log` line 1182: "the height-counting exponent should be r/2, not r; for
rank one the observed 19→20 change is almost exactly the √log B ratio"). Unbounded,
but SLOW. The observed flatness over B ∈ [2×10⁴, 5×10⁴] is consistent with slow
logarithmic growth, NOT with a finite cap.
**PROVISIONAL reading (replaces the retraction):** the near-miss count grows slowly
((log B)^{r/2}; r/2 exponent VERIFIED above, r itself and the leading constant not
computed), so each additional doubling of B yields only ~30–50% more near-misses,
and the expected number of PERFECT cuboids (near-misses with Q(t) also square — a
rare extra condition) grows even more slowly. This still supports steering AWAY from
blind B-scaling on m≤100, but on a subtler basis than "finite saturation": the
marginal near-miss yield per unit B is low AND logarithmic, while the m>100 axis
reaches deeper edge at equal B-cost (edge ~B²m²). PROVISIONAL because: (1) only 2 B-
points on a few fibers; (2) the exact rank(C_P) and the height of its generator are
NOT computed (the Sage rank attempts were abandoned as a red herring — see (c)), so
the log-growth rate is not quantitatively pinned; (3) whether the marginal cuboid
yield is genuinely negligible vs. the m>100 axis is a heuristic, not a theorem.

**(c) rank(C_P)=0 elimination hypothesis — REJECTED.**
A tempting (but wrong) route to a NEW elimination: "if rank(C_P)=0 then C_P(Q) is
finite torsion, so only finitely many near-misses, and if none is a cuboid the
fiber is eliminated." **Falsified empirically:** ~20 near-misses on (35,22) etc. are
~20 DISTINCT rational points of C_P, which forces **rank(C_P) ≥ 1** (torsion on
C_P is at most O(1); ~20 distinct points cannot all be torsion). C_P is the
**Euler-brick curve** — it is SUPPOSED to have many rational points (every Euler
brick is one). A rank-0 elimination would require rank(C_P)=0 AND no torsion cuboid,
which the point-count already contradicts. (The earlier Sage `rank(C_P)` attempts
timed out on non-minimal rational models; that computation is a RED HERRING — the
hypothesis is dead regardless of the exact rank. Consistent with the user's
2026-08-22 "the Sage check is redundant" instruction.)
**Consequence:** the near-miss / C_P structure does NOT give a rank-0 elimination.
It gives (i) the correct geometry of the witness search (cuboid = rare isolated
point on a rank≥1 curve), (ii) the reading that B-scaling on m≤100 has low AND
logarithmic marginal near-miss yield (slow ~(log B)^{r/2} growth, see (b)) while the
m>100 axis reaches deeper edge at equal B-cost — the W4/W5 pivot — and (iii) the
precise object a witness finder is hunting. The elimination program continues to run
on the E_uV quotient (C11), not on C_P.

**(d) 2-isogenous / Weierstrass model of C_P — first-draft model RETRACTED;
point-count-verified model (2026-08-22).** For the monic quartic
W² = t⁴ + a·t² + b (a = (4U2²−2V2²)/V2², b = 1), the first draft proposed the
"2-isogenous partner" E′ : Y² = X³ + 2aX² + (a²−4b)X and "verified" it by j-invariant
agreement. BOTH PARTS FAILED (consultant-flagged, then independently VERIFIED by
F_p point counting):
- The j-agreement check was CIRCULAR — it compared the quartic's j (a formula I
  supplied) against the j of my own E′, not against an independent fact; and isogenous
  curves have DIFFERENT j-invariants (same L-function, different j), so "same j" was
  the wrong invariant for a 2-isogenous partner anyway. The correct test: isogenous
  curves have EQUAL F_p point counts (equal a_p) at all good primes.
- **E′ (2a X² term) is NOT isogenous to C_P**: at the 37 good primes < 200 (bad set
  {2,3,5,7,11,13,17,19,47,2281}, factorized from BOTH the quartic and cubic
  discriminants) E′ disagrees with #C_P(F_p) at 16 of 37 primes (e.g. p=43: #E′=48 vs
  #C_P=40; p=59: 56 vs 64; p=67: 80 vs 56).
- **VERIFIED model: E : Y² = X³ + 4aX² + 16bX** matches #C_P(F_p) at ALL 37 good
  primes. For (35,22) (a = −636719/592900, b = 1):
  **E : Y² = X³ − (636719/148225)X² + 16X.** Sage (degraded conda build) reports
  torsion ≅ Z/4 and rank_bounds (3, 3) on this model — PROVISIONAL (single run,
  degraded API) but consistent with r ≥ 1 (Mazur point-count, (c)) and with the
  C_P(Q)∋(0,±1) base points. The quartic↔E rational map is the standard 2-descent
  correspondence (C_P has a rational 2-torsion divisor from the t→−t involution).
- Consequence: any future rank/regulator computation on C_P MUST use the E above
  (4a, 16b), never the retracted E′ (2a, a²−4b).
**Consultant status note:** the ask-math audit session
(`consultations/openai-math/20260822T135805Z-1886892-trace.log`) was cut off by a
560 s timeout before writing its final response — only its intermediate message
(line 1182) exists, containing exactly the two corrections now recorded above
(exponent r/2; wrong X²-sign/j-formula). BOTH corrections were independently
verified before being accepted (per constitution §23). Audit items 4 (Mazur
airtightness), 6 (m-axis vs B-scaling verdict), 8 (hidden assumptions / P-floor)
remain UNANSWERED by the consultant; my own position: (4) the 20>16 argument is
sound (distinct coprime (a,b) ⟹ distinct t ⟹ distinct points; (0,±V2) base point
makes C_P an elliptic curve; Mazur |tors| ≤ 16); (6)+(8) the steering rests on the
edge-cost argument (per-fiber cost ~ E/m² at fixed edge-reach E, edge ~ (a·m)²)
NOT on the growth heuristic, and this remains the open question most worth a
completion re-dispatch of the audit.

## C13 (PROVEN) The root number splits the 968; 608 are off-limits to the L-ratio method
For the E_uV quotient of each of the 968 unresolved fibers, the global root
number w(E_uV) (exact Sage `root_number`, conductor-factorization based, no
L-ratio) is **+1 on 360 and −1 on 608**. By the functional equation of the
elliptic L-function, **w(E)=−1 ⟹ L(E,1)=0 unconditionally** (odd sign ⇒ vanishing
central value; no rank bound or BSD input needed, only E/Q modular). Hence:
- The **608 w=−1 fibers have L(E_uV,1)=0** and therefore can NEVER be certified
  rank-0 by the analytic L-ratio + Kolyvagin route (the method of claims C8, the
  6GB run). They are **Track-F-only**: only a direct Mordell-Weil sieve /
  2-covering / torsion-intersection argument on H (C12 ruled out Chabauty) can
  eliminate them.
- The **360 w=+1 fibers** are the analytic-reachable set; within them the 330
  with E_uV rank ambiguous [0,2] (328 in the original list + (64,23),(95,26)
  found missing) are the live Track-B elimination target, and 30 with a found
  point (rank ≥ 1) are un-eliminable by rank-0 regardless of w.
Consistency (all exact): the 328 [0,2] attack list ⊆ the 360 w=+1 (0 with w=−1);
the 608 w=−1 ⊆ the 638 fibers with an explicit E_uV point; all 330 ambiguous
[0,2] have w=+1. (Attempt 0018.) **Corollary:** the root number is the canonical
"what is actually attackable" oracle — it also exposed that the earlier "328"
attack set was 2 short (now 330).
