# Attempt 0023 — Mordell-Weil sieve on the (5,2) E_uV orbit: the sieve is
# built, corrected, and verified; ±G4 cosets are locally eliminated; the naive
# sieve does NOT close ⇒ (5,2) is NOT eliminated (USEFUL NEGATIVE RESULT) +
# structural resolution of why (NEW RIGOROUS RESULT)

Truth labels used below: VERIFIED / PROVISIONAL / RETRACTED.

## Hypothesis
Eliminate the named hard stress-test fiber (5,2) (w=−1, Track F) by a direct
Mordell-Weil argument: H(5,2)(Q) = { P ∈ E_uV(Q) : R(X(P)) ∈ Q² } where
R(X) = (X−d)(X−e)(X−ep) (the 0020/0022 lift criterion in Weierstrass
coordinates, VERIFIED: u²−4 = R(X)/(1160(X−d))², exact). E_uV(Q) = Z/8 ⊕ Z·G.
Sieve the cosets n·G + k·T8 (k=0..7) over primes of good reduction until the
CRT survivor set is empty for every non-torsion (n≠0).

## Method
- `code/mw_sieve_preview.py`: exact mod-p group law on E_uV (y³-formula fixed
  against PARI `ellmul`: y3 = lam·(x1−x3) − y1), Legendre-symbol survival test
  R(X(n·G+k·T8)) mod p, CRT accumulation per coset.
- Ground-truth cross-check: Sage point enumeration for #E(F_p) and the mod-p
  order of G (diverse: 12,16,14,28,88,96,104,216,5,31,17 for
  p=47,59,101,103,151,191,211,397,491,503,569 — an infinite-order point
  behaves correctly; an earlier "order | 120 for 400 primes" anomaly was MY
  Legendre-symbol bug, RETRACTED).
- Whole-curve local-density control (Sage, all of E(F_p)): fraction of points
  with R(X) a square mod p → 0.50 (22/48, 26/64, …, 2438/4976 at p=5003).
  So R∈Q² is a genuine ~50% per-prime filter.
- Exact bounded search (pure Python, isqrt, no floats): n·G+k·T8 for
  0<|n|≤60, all 8 cosets: **0 lifts**. Torsion: exactly t0,t1,t3,t4,t5,t7 lift
  (the 8 trivial Euler points of C11, counting multiplicity over the 8 torsion
  points: t0..t7 give 4 at u=±2 and the two ∞ points; t2,t6 (±G4, X=1280000)
  do NOT lift).

## Result
1. **±G4 cosets eliminated (VERIFIED, exact).** At p=83, 107, 127 the survivor
   sets for cosets t2 = 2T8+… and t6 = 6T8+… are EMPTY. No point 2T8+nG or
   6T8+nG (any n ∈ Z) lifts to H(5,2)(Q).
2. **Naive sieve does NOT close (VERIFIED by computation).** After 40 primes
   (43…241), M=5,765,760, the other 6 cosets retain ~24 survivor classes each.
   No contradiction for every n.
3. **Structural resolution of "why" (VERIFIED in exact arithmetic).** The naive
   "rank-0 elimination" misidentified the lift curve. Correct picture:
   - H ≅ C″ := { Y²=(X−d)(X²+a), s²=(X−d)(X−e)(X−ep) } as function fields:
     Q(C″) = Q(u,√F(u),√(u²−4)) with u the X-function on E_uV — since √R =
     1160(X−d)·√(u²−4) ∈ Q(H), the two function fields coincide. C″ is a
     **double cover of E_uV (genus 1) branched at exactly 4 points**, computed
     by valuations of R=(X−d)(X−e)(X−ep) on E_uV:
       • above X=e: pts (e,±9826044480), v=1 (odd) ⇒ BRANCHED (f(e)=9826044480²);
       • above X=ep: pts (ep,±331490880), v=1 (odd) ⇒ BRANCHED
         (f(ep)=331490880²);
       • at (d,0) (the 2-torsion): v_{(d,0)}(X−d)=2 (ramified fiber) ⇒
         v_{(d,0)}(R)=2 (EVEN) ⇒ UNBRANCHED;
       • at O: v_O(R)=−6 (even) ⇒ unbranched.
     So the branch locus = {(e,±9826044480),(ep,±331490880)} = **exactly the 4
     points with u=±2** (u=Y/(1160(X−d))=±2 there — the lift points where
     u²−4=0). Riemann–Hurwitz: 2g−2 = 2·(2·1−2) + 4 = 4 ⇒ **g(C″)=3 =
     genus(H)** (genus(H)=3 independently VERIFIED via Sage
     `AffineSpace.curve(y²−F8).genus()`; the naive P³ (3,3) model is non-
     integral — it contains the whole line at infinity X0=X1=0, so its
     `genus()`=2 is the arithmetic genus of that degree-9 non-integral scheme,
     NOT g(C″)).
   - H's three elliptic QUOTIENTS are E_uV, E_3, **E_PQ** — per C12/0013
     (H is bielliptic, (Z/2)² action, J(H)≅E_uV×E_3×E_PQ, VERIFIED). E_uV
     rank 1 (Z/8), E_3 rank ≥1 (0003), E_PQ rank ≥1 always (C9).
   - **E0 (the lift-curve V4 diagonal) IS Q-isomorphic to E_PQ (VERIFIED,
     4 independent exact checks).** E0 := W²=(X²+a)(X−e)(X−ep) is the "diagonal"
     quadratic subfield Q(X,√(f·R)) of the (Z/2)²-cover C″ — i.e. the lift
     curve's third bielliptic quotient. It is **Q-isomorphic** (not just
     isogenous) to E_PQ, the third quotient of H per C12. This is a strong
     INDEPENDENT cross-verification of the whole Track-F structure (C12) from a
     different construction. Evidence (`data/attempt_0023/e0_vs_epq_conductor.txt`,
     `code/e0_epq_isogeny.py`):
     (1) a_p(E0)=a_p(E_PQ) at ALL good primes (20/20, p≥11; only bad primes
         {2,3,5,7,29} differ) — via model-independent quartic F_p point counts;
     (2) j(E0)=j(E_PQ)=313309705912559/38768430845025 (exact, valid `ellfromeqn`
         models); (3) conductor(E0)=conductor(E_PQ)=68880; (4) tors both Z/2,
         rank both 2 (E0 rank 2 proven by PARI `ellrank` [2,2,0,…]).
     `Sage: E0.is_isomorphic(E_PQ) = True`.
     **ERROR LOG (kept, per charter — a false retraction that was retracted):**
     mid-session I retracted this claim on the basis of a bogus conductor
     mismatch (33 vs 22 digits). That check used an INVALID quartic→Weierstrass
     transform (the `[0,c2,0,c1,c0]` recipe applied to NON-MONIC quartics WITH an
     x³ term), producing garbage conductors. A second invalid variant (manual
     cubic-removal shift) gave 80/91 digits — also garbage. The valid method
     (PARI `ellfromeqn`) gives conductor 68880 for both. Same error class as the
     0021 a2/a4 sign-flip: an invalid model masquerading as a real computation.
   - Consequence (why the naive sieve cannot close, now precise): the naive
     residue sieve sieves E_uV(Q) (one known rank-1 generator + Z/8 torsion)
     with the local conditions "R(X) a square mod p". By CRT these local
     conditions intersect to a SINGLE residue class of n mod M (M = lcm of the
     orders of G mod p) for each torsion coset — always NONEMPTY in Z. So an
     unbounded residue sieve can never close; it can only shrink the surviving
     class mod M, which is exactly the ~24 classes/coset seen at 40 primes.
     Closing requires either (i) the HEIGHT-BOUNDED sieve (Zhang–Smart):
     Faltings/0-cycle bound on the canonical height of E_uV gives |n| < N,
     then exact enumeration of the finitely many surviving classes up to N;
     the bound is large because the controlling group is J(H)(Q) ≅ E_uV×E_3×
     E_PQ with rank ≥ 1+1+2 = 4 (E_PQ=E0 rank 2), not just E_uV(Q); or (ii) a
     2-descent on the double cover H→E_uV (view H as a 2-covering / (Z/2)-
     isogenous fiber; if its 2-Selmer over Q is trivial then H(Q) is the 8
     known torsion lifts and (5,2) is eliminated).
4. **RETRACTED (recorded per directive):** any earlier statement that the
   (5,2) "lift curve" is the genus-1 quartic E_uV, or that rank(E_uV)=1
   obstructs H(Q). The lift locus lives on H (genus 3); E_uV is its
   elliptic QUOTIENT (map H→E_uV: (X,Y)↦(X,Y), degree 2, branched at the 4
   points {(e,±9826044480),(ep,±331490880)} — the u=±2 points — VERIFIED
   exact: f(e)=9826044480², f(ep)=331490880²).

## Verification
- All square tests exact (isqrt, r²=N); no floating point.
- Sieve group law asserted against PARI `ellmul` torsion orbit (4T8=(d,0)
  assertion; y3 formula).
- Local density 0.50 matches the heuristic for a nontrivial quadratic twist
  condition (independent Sage enumeration).
- Genus facts: Sage `AffineSpace.curve(y²−H8).genus() = 3`; RH hand-computation
  cross-checked in sympy (expand/factor, exact).
- f(e), f(ep) exact squares; R factorization exact.

## Classification
**USEFUL NEGATIVE RESULT** (5,2 NOT eliminated — the honest status) +
**NEW RIGOROUS RESULT** (structure: H≅C″ genus 3 with the three elliptic
quotients and their ranks; ±G4 coset local elimination; bounded exact
non-lift for 0<|n|≤60).

**HONESTY NOTE (kept, strengthened):** claiming (5,2) eliminated now would be
false. What IS proved: no torsion coset ±G4 lifts; no point of height
≤ h(60G) lifts; the remaining 6 cosets have nonempty local survivor sets.

## Next consequence
- (a) Height-bounded MW sieve: use the 0022 isomorphism to compute canonical
  heights, bound |n| via Faltings + 0-cycle on E_uV (Zhang–Smart), then exact
  enumeration up to the bound (likely too large for pure Python — move to
  Sage on the Z840).
- (b) 2-descent on the double cover H → E_uV: identify H as a fiber of a
  (Z/2)-isogeny on an explicit 2-cover of E_uV; compute its 2-Selmer; if
  Selmer = 0 over Q, H(Q) is the 8 trivial points and (5,2) is eliminated.
- (c) The quartic_isom family recipe + this sieve template now apply to all
  608 w=−1 fibers: run the cheap coset-sieve first (it eliminates ±G4-type
  cosets generically) — Track F batch attempt 0024+.
