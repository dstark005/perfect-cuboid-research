# ask-math brief — independent audit of the genus-1 near-miss curve C_P and the W4/W5 search-steering conclusion

## PROBLEM
Independently audit a set of claims about a genus-1 curve C_P attached to each
fiber of the Perfect Cuboid master-tuple parametrization. The claims drive the
steering of our active witness search (runs W4/W5). I have already self-retracted
one error (a Siegel-saturation argument). Please audit the REMAINING claims,
stress-test the search-steering conclusion, and flag any hidden assumption.
This is abstract Diophantine / elliptic-curve arithmetic; no code correctness is
at issue (a separate software review will cover implementation).

## SETUP (exact)
Perfect cuboid: positive integers x,y,z,a,b,c,d with x²+y²=a², x²+z²=b²,
y²+z²=c², x²+y²+z²=d².

Master-tuple fiber (m,n): coprime, m>n, opposite parity. Define
    U2 = m²−n²,  V2 = 2mn,  W2 = m²+n².
For coprime integers (A,B) [I use capital to avoid clashing with the cuboid
diagonals], t = B/A, the fiber produces a (candidate) brick whose 3 face
diagonals are integral iff
    N_P(A,B) = V2² B⁴ + (4U2²−2V2²) B²A² + V2² A⁴
is a square, and it is a PERFECT cuboid iff additionally
    N_Q(A,B) = W2² B⁴ + 2(U2²−V2²) B²A² + W2² A⁴
is a square. (Both verified exact polynomial identities in the project.)

A "near-miss" = N_P a square but N_Q not. I have independently reconstructed
the bricks and verified a near-miss is exactly an Euler brick (3 integral faces,
non-integral space diagonal).

## THE 8 ITEMS TO AUDIT

### 1. Derivation of the genus-1 curve C_P from the near-miss condition
Claim: N_P(A,B) = A⁴·P(t) exactly, with t=B/A and
    P(t) = V2² t⁴ + (4U2²−2V2²) t² + V2².
Hence N_P a square ⟺ w := √N_P / A² ∈ Q ⟺ (t,w) lies on
    C_P :  w² = V2² t⁴ + (4U2²−2V2²) t² + V2².
So the near-misses on fiber (m,n) are exactly the rational points of C_P with
t = B/A in (0,1) (since A>B>0).
Question: Is C_P a smooth genus-1 curve for these fibers? The leading and
constant terms are both V2², and the middle coefficient is (4U2²−2V2²). When
does the quartic have 4 distinct roots (so C_P is smooth / genus 1) vs a
degenerate case (double root, conic, or elliptic with a node)? For the concrete
fiber (35,22) below, the quartic as a quadratic in s=t² has negative
discriminant (no real s-roots) — does that make C_P have NO real points at
t≠0, and does that affect smoothness/genus? (I believe smoothness is a property
over C and is independent of the sign of that discriminant, but please confirm:
is C_P genuinely genus 1 over Q for (35,22)?)

### 2. The observed near-misses are rational points on C_P
Claim: each near-miss (A,B) gives a DISTINCT rational point (t=B/A, w=√N_P/A²)
of C_P, because distinct coprime pairs (A,B) give distinct t=B/A.
Question: confirm the distinctness (distinct coprime (A,B) ⟹ distinct t ⟹
distinct point), and confirm C_P(Q) is non-empty (I note the constant term is
V2², a perfect square, so (t,w)=(0,±V2) are RATIONAL points — hence C_P is not
just a genus-1 torsor but an actual elliptic curve over Q). Is (0,±V2) the
right way to see C_P has a rational base point, and are there other obvious
rational points?

### 3. Rejection of the Siegel-saturation argument (my self-retraction)
I FIRST claimed: the per-fiber near-miss count is bounded (~O(10), flat as B goes
20000→50000) because near-misses are INTEGER points of C_P and Siegel's theorem
gives finitely many integer points on a genus-1 curve, so the count "saturates"
to a finite cap.
I RETRACTED this: a near-miss is a RATIONAL point (t=B/A, w rational), not an
integer point, so Siegel (finite INTEGER points) does not apply; and since
rank(C_P)≥1 (item 4), C_P(Q) is infinite, so the count does not hit a finite cap.
Question: is the retraction correct and complete? Is there any corrected version
of a Siegel-type finiteness that WOULD apply to the near-miss set (e.g. via a
height bound on t in (0,1))? I want to be sure I am not now swinging to the
opposite error.

### 4. ~20 distinct rational points ⟹ rank(C_P) ≥ 1 (not merely torsion)
Claim: fiber (35,22) has 20 near-misses at B=30000 (e.g. (A,B) ∈ {(27,25),
(59,33), (71,35), (87,49), (88,7), (115,56), (159,88), (176,85), …} = 20
distinct coprime pairs), hence 20 DISTINCT rational points of C_P(Q). Since
C_P is an elliptic curve over Q, Mazur's theorem bounds |C_P(Q)_tors| ≤ 16, so
20 distinct points cannot all be torsion ⟹ rank(C_P) ≥ 1.
Question: (a) Is Mazur's |E(Q)_tors| ≤ 16 the right tool, and is the "20 > 16"
argument airtight? (b) Do I need C_P to have a rational base point for Mazur to
apply (it does, item 2)? (c) Is there any way the 20 points could fail to be
distinct or could be torsion in a way that defeats the argument? (d) Is rank(C_P)
≥ 1 then a SOLID, unconditional conclusion?

### 5. The ~log^rank(B) rational-point growth heuristic
Claim (PROVISIONAL): the number of near-misses with A ≤ B grows like
(log B)^{rank(C_P)} (Mordell-Weil canonical-height counting: # points of
canonical height ≤ H ~ C·(log H)^{rank}).
Question: (a) Is the exponent and the (log H)^rank form correct for counting
C_P(Q) points of bounded height? (b) The naive height of the point (t=B/A, w) is
~ A (t) but w ~ A², so the relevant height is ~ A² — does that change the count
to (log B²)^rank ~ (log B)^rank, i.e. same form? (c) CRUCIALLY: this is a
LARGE-B asymptotic with an unknown constant C·regulator. At our actual B
(~2×10⁴) the observed count is 19→20 over B:20000→50000, which grows SLOWER than
log B (log(50000)/log(20000) ≈ 1.09, but 20/19 ≈ 1.05). Is this "slower than log"
tension explained by being far below the asymptotic regime (so the heuristic
should NOT be used quantitatively at our B)? Or does it indicate the heuristic
(or the rank≥1 conclusion) is wrong?

### 6. Does the heuristic actually justify preferring the m-axis over B-scaling?
This is the CONSEQUENCE that drives W4/W5. I originally justified steering to
larger m (W5: m=101..120) partly by "near-misses saturate on m≤100 so B-scaling
is low-yield." After the Siegel retraction, please audit the REMAINING
justification. My corrected reasoning is:
  (i) EDGE argument: for a (A,B) on fiber m, the reconstructed brick edge is
      ~ A²m². So to reach a target edge E we need A·m ≳ √E, i.e. A ≳ √E/m.
      The number of coprime (A,B) pairs with A ≤ √E/m is ~ (√E/m)² = E/m², so at
      FIXED edge-reach E, per-fiber search cost ~ E/m²: LARGER m is CHEAPER per
      fiber at the same edge depth.
  (ii) A perfect cuboid is a priori equally likely to live on any (m,n) fiber
      (no known reason it prefers small m), so covering high-m fibers is the
      efficient way to cover deep edge space.
  (iii) The near-miss GROWTH RATE (item 5) is NOT a sound quantitative basis for
      the steering at our B values.
Question: is (i)+(ii) a sound, self-contained justification for m>100 over
further B-scaling on m≤100? Are there reasons a cuboid would actually CONCENTRATE
on small m (e.g., the density of (A,B) making N_P square is higher for small m,
so small-m fibers have more near-misses per unit cost)? I have W1 data that
near-misses concentrate at SMALL (A,B) (small A), which is the small-edge /
Matson region — see item 8.

### 7. The 2-isogenous Weierstrass model (all signs and coefficients)
To compute rank(C_P) I proposed the 2-isogenous partner. For an even quartic
y² = a4 x⁴ + a2 x² + a0, I claimed the 2-isogenous elliptic curve is
    E' :  Y² = X³ + 2(a2/a4) X² + ((a2/a4)² − 4(a0/a4)) X.
(From the monic form y² = x⁴ + a x² + b, the standard 2-descent partner is
Y² = X³ + 2aX² + (a²−4b)X, with a=a2/a4, b=a0/a4.)
Concrete (35,22): U2=741, V2=1540, W2=1709, so a4=V2²=2371600,
a2=4U2²−2V2²=−2546876, a0=V2²=2371600. Dividing w by V2 (=1540, √a4, rational)
gives the monic model W² = t⁴ − (636719/592900) t² + 1. Then I computed
    E' :  Y² = X³ − (636719/296450) X² − (1000710555039/351530410000) X.
Questions: (a) Verify the 2-isogenous formula and the sign/coefficient arithmetic
for (35,22) — is E' correct? (b) Verify E' and C_P have the SAME j-invariant
(isogenous ⟹ same j) as a sanity check. (c) IMPORTANT — I earlier wrote "2-
isogenous curves are isogenous, hence have the SAME rank." Is that right? My
current understanding: isogenous curves over Q have the SAME Hasse-Weil L-
function (unconditional), hence the SAME ANALYTIC rank; the ALGEBRAIC ranks are
equal under BSD, else they can differ by at most 1 (2-isogeny). So the safe
unconditional statement is "rank(C_P)=0 ⟺ rank(E')=0" (via L non-vanishing +
Kolyvagin), NOT "rank(C_P)=rank(E')" in general. Is that the correct framing?

### 8. Hidden assumptions that could invalidate the search-steering conclusion
The BIGGEST one I want stress-tested: W4/W5 use a P-FLOOR, searching only
(A,B) with A·m ≥ 5×10⁶ (to reach post-Matson edge > 2.5×10¹³). But my W1 data
shows near-misses CONCENTRATE at SMALL (A,B) (small A), i.e. in the SMALL-edge
region that Matson (2015) already searched. W5's first 16 fibers (m=101, A·m≥
5×10⁶, A≤10⁵) have found **0 near-misses**. So:
  (a) The post-Matson region we are now searching is exactly where near-miss
      density is LOWEST. Does that undermine the value of W4/W5, or is it
      expected and fine (we're covering the only unsearched region, regardless
      of density)?
  (b) Is there a risk that the P-FLOOR skips a region where a post-Matson cuboid
      could still live (i.e., is A·m ≥ 5×10⁶ a correct necessary condition for
      edge > 2.5×10¹³, or is the edge ~ A²m² bound too loose / in the wrong
      direction)?
  (c) Overall: given all of items 1–7, is the conclusion "steer the witness
      search to the post-Matson, high-m region (W4/W5) rather than B-scale m≤100"
      sound, or is there a more efficient / more likely axis I am missing (e.g.
      a specific (m,n) selection criterion beyond "large m")?

## VERIFIED FACTS (rely on these)
- N_P = A⁴P(t), N_Q = A⁴Q(t) exact (term-checked).
- Near-miss = Euler brick (3 integral faces, space diag not) — independently
  reconstructed for 8 (A,B) on (35,22).
- C_P has rational points (0,±V2); constant term V2² is a square.
- (35,22): 20 distinct near-misses at B=30000 (distinct coprime (A,B)).
- E_uV (a DIFFERENT elliptic quotient, the one the elimination program uses) has
  rank 0 on the 30 already-eliminated fibers — but that is E_uV, not C_P. C_P is
  the near-miss / Euler-brick curve. (Do not conflate E_uV with C_P.)

## PROVISIONAL ASSUMPTIONS (may be wrong — audit them)
- C_P is smooth genus 1 for the fibers in question (item 1).
- rank(C_P) ≥ 1 via Mazur (item 4).
- The (log B)^rank growth heuristic (item 5).
- The edge ~ A²m² scaling (items 6, 8).
- E' is the correct 2-isogenous model (item 7).

## WHAT HAS BEEN TRIED
- Sage rank(C_P) via `HyperellipticCurve(poly).jacobian().rank()`: failed
  (non-minimal rational model; 2-descent "lower bound on c too large"; minimal-
  model rank timed out). Abandoned as a red herring (the rank≥1 point-count
  argument makes it unnecessary).
- The Siegel-saturation argument: proposed then self-retracted (item 3).

## EVIDENCE
- W1 (B=20000, 968 m≤100 fibers): 0 perfect-cuboid hits, 1081 near-misses; per-
  fiber near counts mostly 0–20.
- W2 (B=50000, top fibers): near barely moves (35,22:19→20, 40,29:18→18, 63,38:
  13→14, 99,28:11→14).
- W5 (m=101..120, A·m≥5×10⁶, A≤10⁵, just started): first 16 fibers (m=101) have
  0 near-misses.
- (35,22) near (A,B) at B=30000: (27,25)(59,33)(71,35)(87,49)(88,7)(115,56)
  (159,88)(176,85)(…) — 20 total, all distinct.

## CURRENT BLOCKAGE
I need an independent verdict on whether the C_P structural story is right (items
1–5, 7) and, most importantly, whether it CORRECTLY justifies the W4/W5 steering
(items 6, 8) — because I have already made one consequential error (Siegel) and
do not want the steering to rest on a second shaky inference.

## REQUEST
1. Confirm or correct each of items 1–8, citing the relevant theorem/identity.
2. Give the EXACT 2-isogenous model for (35,22) (verify my signs/coefficients in
   item 7) and its j-invariant; state precisely what rank information the
   isogeny gives (equal L-function ⟹ equal analytic rank; algebraic-rank equality
   only under BSD).
3. State whether rank(C_P) ≥ 1 is unconditional (Mazur) or needs extra input.
4. Adjudicate the search-steering (items 6, 8): is "post-Matson high-m region"
   the sound axis, and does the P-floor A·m≥5×10⁶ correctly target edge>2.5×10¹³
   without skipping a viable cuboid region? Point me to the most efficient
   (m,n) selection if "large m" is not optimal.
5. Flag ANY hidden assumption that could invalidate the conclusion.
