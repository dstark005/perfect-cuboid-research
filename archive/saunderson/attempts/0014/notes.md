# Attempt 0014 — Local (mod p) obstructions force edges to be divisible by 3, 5, 7, 11, 19

## Hypothesis
A perfect cuboid (X,Y,Z with X²+Y², X²+Z², Y²+Z², X²+Y²+Z² all squares) must
satisfy local conditions mod p for every prime p. Some primes may FORCE certain
edges to be 0 mod p — a necessary condition that (a) is a free rigorous result
and (b) prunes any direct search. This is Track C.

## Method
For each prime p, enumerate all (x,y,z) ∈ (Z/p)³ with all four sums
(x²+y², x²+z², y²+z², x²+y²+z²) quadratic residues mod p (exact, no floating
point). A perfect cuboid reduces mod p to such a triple. Then count the
maximum number of coordinates that can be simultaneously NONZERO: if the max is
K < 3, then **at least 3−K edges of every perfect cuboid are divisible by p**.
(Not the minimum-nonzero count — the all-zero triple always exists, so that
metric is always 0 and says nothing.)

## Result
| p  | max nonzero edges | forced conclusion for ANY perfect cuboid |
|----|-------------------|------------------------------------------|
| 2  | 3                 | none                                     |
| 3  | **1**             | **at least 2 edges divisible by 3**      |
| 5  | 2                 | at least 1 edge divisible by 5           |
| 7  | 2                 | at least 1 edge divisible by 7           |
| 11 | 2                 | at least 1 edge divisible by 11          |
| 13 | 3                 | none                                     |
| 17 | 3                 | none                                     |
| 19 | 2                 | at least 1 edge divisible by 19          |
| 23,29,31,37,41,43,47 | 3 | none                       |

**The p=3 case is the strongest and has a clean proof:** mod 3 the only
quadratic residues are {0,1}, so with x,y ≠ 0 we have x²+y² ≡ 1+1 ≡ 2, which is
NOT a residue. Hence for every pair among (X,Y,Z) at least one member is 0 mod 3;
equivalently **at most one edge is nonzero mod 3, so at least two edges are
divisible by 3.** (This is a 2-line proof, not just the computation.)

**Sporadic, not universal.** The obstruction holds for p ∈ {3,5,7,11,19} but
FAILS for p = 2,13,17,23,29,31,37,41,43,47 (an all-nonzero triple mod p exists).
So there is no single prime dividing all edges, and the forced-divisibility is a
specific finite list, not a p-adic phenomenon at every p. This is consistent
with the known fact that Euler bricks (3 square faces, no space diagonal) exist
in abundance — the local conditions are necessary, not sufficient.

## Verification
- Exact finite-field enumeration (residue sets computed by direct squaring;
  `a² mod p`), no floating point, no heuristics. The p=3 conclusion is
  independently a 2-line proof (x²+y²≡2 mod 3 impossible).
- Cross-checked: the max-nonzero count is the correct invariant (the
  min-nonzero count is identically 0 because (0,0,0) is always allowed — this
  subtlety was caught and corrected during the computation).
- All four sums (3 faces + space diagonal) are required to be residues, matching
  the perfect-cuboid condition exactly.

## Classification
NEW RIGOROUS RESULT (Track C) — a set of necessary local conditions on any
perfect cuboid. The p=3 "at least 2 edges ≡ 0 mod 3" is the cleanest (2-line
proof) and the strongest.

## Next consequence
- These conditions prune any brute-force / exact search (Track D): edges can be
  assumed divisible by 3 (two of them), 5, 7, 11, 19 (one of them each) — a
  factor-of-(3²·5·7·11·19) reduction of the search lattice.
- The sporadic pattern (which primes force what) is itself data for Track G:
  whether a *uniform* description of the forced set exists (related to
  -1 being a sum of two squares mod p, i.e. p ≡ 3 mod 4 behavior, etc.).
- These are NECESSARY conditions; they do not prove nonexistence (Euler bricks
  satisfy them). The sufficiency gap is exactly what the genus-3 / rank-0
  method (Tracks B/F) attacks.
