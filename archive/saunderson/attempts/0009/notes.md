# Attempt 0009 — E_PQ can never eliminate a fiber (rigorous structural result)

## Hypothesis
The reference's elimination machinery has three elliptic quotients of the
genus-3 fiber H: E_PQ, E_uV, E_3, with torsion targets {E_PQ:6, E_uV:8, E_3:4}.
I had assumed only E_uV (the 328 attack) and E_3 (the dead 5) were the live
rank-0 channels. This checks whether **E_PQ** is a *third* attack channel that
the reference under-uses.

## Reason
A fiber is eliminable iff some quotient has rank 0 AND the torsion/lift
interpolation recovers exactly the trivial H(Q) points. If E_PQ is *always*
positive rank, it is structurally useless as an eliminator, and the reference's
E_PQ path (tors target 6, never met since E_PQ tors is always 2) is dead on
arrival. This settles a whole Track-B branch for zero computation.

## Method
1. E_PQ map. H: y²=P(t)Q(t) with P(t)=V2²(t²−1)²+4U2²t², Q(t)=U2²(t²+1)²+
   V2²(t²−1)². Both P and Q are even polynomials in t, so P(t)Q(t) is a
   polynomial in s=t²:
     R_PQ(s) = (V2²s²+(4U2²−2V2²)s+V2²)·(W2²s²+2(U2²−V2²)s+W2²),
   and P(t)Q(t) = R_PQ(t²). (Verified symbolically with sympy on (29,6),(2,1),
   (70,29),(33,32).) Hence E_PQ: Y²=R_PQ(S) is the quotient H → E_PQ given by
   (t,y) → (t², y), degree 2.
2. Torsion. For all 2040 fibers the reference's own scan gives E_PQ torsion
   order 2 (distribution {2:2040}, no exceptions). The single rational 2-torsion
   point is the y=0 point (one rational root of ψ₂, verified for (29,6),(2,1),
   (70,29)). So E_PQ(Q)_tors ≅ Z/2.
3. **The killer point.** Evaluate R_PQ at S=1:
     R_PQ(1) = (V2²+4U2²−2V2²+V2²)·(W2²+2U2²−2V2²+W2²)
             = (4U2²)·(W2²+2U2²−2V2²+W2²).
   Since W2²=U2²+V2²:  W2²+2U2²−2V2²+W2² = 2W2²+2U2²−2V2² = 2(U2²+V2²)+2U2²−2V2²
   = 4U2².  Therefore R_PQ(1) = (4U2²)(4U2²) = 16 U2⁴ = (4U2²)².
   So (S,y)=(1, ±4U2²) are rational points on E_PQ for EVERY fiber. They have
   y≠0, so they are not the order-2 point, and S=1 is finite, so they are not
   the point at infinity. Hence they are **non-torsion** rational points
   (tors is only Z/2). Verified numerically in exact Python for (29,6),(2,1),
   (70,29),(14,13),(100,89),(5,2),(33,32): R_PQ(1)=16U2⁴ exactly, sqrt=4U2²,
   4U2²≠0.

## Result
**E_PQ has a non-torsion rational point for every fiber (m,n), so rank(E_PQ)≥1
always.** E_PQ is therefore never a rank-0 quotient and **can never eliminate a
fiber**. Consequences:
- The reference's E_PQ elimination path (torsion target 6) is dead: E_PQ tors
  is always 2, so the target is never met, independently of rank.
- The 34 unresolved fibers that a *fast* scan flagged as "E_PQ lb=0" are not an
  E_PQ attack surface at all. A deeper `ellrank` on a 33-fiber subset shows 27
  of the 34 actually have lb=2 (a nontrivial point was found); the 7 remaining
  lb=0/root+1 are still positive rank by the theorem above. None are eliminable
  via E_PQ.
- The ONLY rank-0 eliminator in this family is **E_uV** (tors 8). E_3 is dead
  (attempt 0004: all 5 candidates rank 2). So the entire Track-B frontier
  reduces to the E_uV 328-fiber L-ratio run currently in progress.

## Verification
- The identity R_PQ(1)=(4U2²)² is a pure polynomial consequence of
  W2²=U2²+V2²; no computation, no point search, no floating point.
- E_PQ map (t,y)→(t²,y) verified symbolically (sympy, 4 fibers).
- Torsion=2 and the y=0 2-torsion point verified by PARI `elltors`+ψ₂ factor.
- Numerical confirmation of R_PQ(1)=16U2⁴ on 7 fibers in exact Python
  (`math.isqrt`).

## Classification
NEW RIGOROUS RESULT — closes the E_PQ branch of Track B with a one-line
theorem; explains a latent dead path in the reference's elimination code.

## Next consequence
Track B is now provably *only* the E_uV 328 run. No further E_PQ or E_3
computation is worth doing. Focus on: (a) the live 328 E_uV L-ratio run,
(b) the 8 GB retry for the 4 GB stack-overflow fibers, (c) the 636
both-positive fibers (which need a genuinely genus-3 argument, Track F).
