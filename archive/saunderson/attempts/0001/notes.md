# Attempt 0001 — Foundations: derive, implement, and cross-check the master-tuple reduction

## Hypothesis
The master-tuple parametrization given in the brief is correct: for coprime
opposite-parity `(a,b)` and `(m,n)`, the construction

    U1=a²-b², V1=2ab, W1=a²+b² ;  U2=m²-n², V2=2mn, W2=m²+n² ;  g=gcd(U1,U2)
    X = U1U2/g,  Y = V1U2/g,  Z = U1V2/g

gives a brick with two automatic integral face diagonals, the third face
diagonal integral iff `M=(V1U2)²+(U1V2)²` is a square, and the body diagonal
integral iff `F=(W1U2)²+(U1V2)²` is a square. If so, the perfect-cuboid
problem reduces to: find parameters for which `M` and `F` are both squares.

## Reason
This is the standard reduction behind the 2026 fiber work. Before building any
computation on it, the brief requires an independent derivation, verification on
known bricks, and an exhaustive small-parameter cross-check against a naive
search. Getting this wrong would invalidate every later attempt.

## Method
`code/pcuboid.py` (exact int core) + `code/attempt0001.py` (sympy + exact
integer cross-check). Three independent verifications:

1. **Symbolic algebra** (sympy): proved the four identities
   - `X²+Y² = (W1·U2/g)²`   (face 1 automatic)
   - `X²+Z² = (U1·W2/g)²`   (face 2 automatic)
   - `Y²+Z² = M/g²`, `M=(V1U2)²+(U1V2)²`
   - `X²+Y²+Z² = F/g²`, `F=(W1U2)²+(U1V2)²`

2. **Bidirectional cross-check vs naive search** (exact `isqrt` only):
   - Direction A: 2444 parameter tuples (a,b,m,n) ≤ 60 satisfying the Euler
     condition → 284 primitive bricks, **all** verified genuine (all 3 face
     diagonals integral by direct square test).
   - Direction B: naive search over X<Y<Z≤400 found all Euler bricks; **every
     one** is reproduced by the parametrization (missing = 0).
   - The three classical small bricks `(44,117,240)~(13,9,6,5)`,
     `(85,132,720)~(11,6,9,8)`, `(140,480,693)~(4,3,11,9)` are all reproduced.

3. **99,225-tuple mismatch test** (a,b,m,n ≤ 40): `euler_condition` agrees
   with the direct `Y²+Z²` square test on 100% of tuples; `perfect_condition`
   agrees with the direct body-square test on 100%.

## Result
ALL PASS. The reduction is correct and the exact verifier (`verify_cuboid`,
`verify_euler_brick`, `is_square`) is in place and unit-consistent.

## Verification
- Independent of the reference code: written from the formulas in the brief.
- Naive search (Part 2B) uses no parametrization at all — it is a truly
  independent enumeration.
- Symbolic proof (Part 1) is exact over rationals (no numerics).
- No floating point anywhere; squares tested only via `math.isqrt` and `r²==n`.

## Classification
NEW RIGOROUS RESULT  (established foundation; the reduction is now a verified
tool, not an assumption)

## Next consequence
The genus-3 fiber curve for fixed (m,n) is `H: y² = P(t)Q(t)` with
`P=V2²t⁴+(4U2²-2V2²)t²+V2²`, `Q=W2²t²+2(U2²-V2²)t²+W2²`. Perfect ⟺ P and Q
both rational squares. The Klein-4 group of involutions yields three elliptic
quotients (E_PQ, E_uV, E_3). This is the exact structure the reference 2026
computation uses — so the next attempts reproduce that fiber scan (Track A) and
attack the 968 unresolved fibers (Track B). A key subtlety found: a brick's
`(a,b)` may be a NON-primitive Pythagorean pair (e.g. (13,9)), absorbed by
`g=gcd(U1,U2)` — so "opposite parity" is not required of (a,b) for the brick to
exist, though the fiber work restricts to the primitive coprime opposite-parity
`(m,n)` for the master-fiber classification.
