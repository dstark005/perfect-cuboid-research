# Attempt 0016 — A 2-adic obstruction the mod-p scan cannot see: the two even
# edges are divisible by 4

## Hypothesis
The mod-p scan (attempts 0014/0015, `code/local_obstruction_scan.py`) sees only
REDUCTION MOD p, i.e. the residue field F_p. At p=2 that is the ring Z/2, where
the all-odd triple (1,1,1) gives all four sums = 2 = 0 (a residue), so the F_2
scan reports "none forced" at p=2 (attempt 0015's table, row p=2: K=3). But
reduction mod 2 is the *coarsest* possible 2-adic information. The 2-adic
integers Z_2 carry depth (Z/2^k, k≥2), and that depth may force an obstruction
the F_2 scan **structurally misses**. This is exactly the open sub-question
OQ5d ("does 2-adic analysis force anything the F_p scan misses?").

## Method
`code/adic2_obstruction.py`: exact enumeration of (Z/2^k)³ with all four sums
(x²+y², x²+z², y²+z², x²+y²+z²) squares mod 2^k, for k=1..10 (mod 2 .. mod
1024). For each k record (a) the max number of simultaneously ODD coordinates,
and (b) the achievable sorted (v₂x, v₂y, v₂z) valuation patterns, hence the
second-smallest v₂ over all patterns. Pure integer arithmetic (sets of
residues by direct squaring, `v2` by exact division), no floating point.
Lightweight — run with the 6GB worker active (no interference).

## Result
| k | mod 2^k | max odd | second-smallest v₂ |
|---|---------|---------|--------------------|
| 1 | 2       | **3**   | 0                  |
| 2 | 4       | **1**   | 1                  |
| 3 | 8       | 1       | 1                  |
| 4 | 16      | 1       | **2**              |
| 5..10 | 32..1024 | 1     | 2 (stable)         |

**Theorem (2-adic necessary condition).** For any perfect cuboid (X,Y,Z) —
i.e. X²+Y², X²+Z², Y²+Z², X²+Y²+Z² all squares — **at most one of X,Y,Z has
v₂ ≤ 1** (is odd or exactly 2·odd); the other two satisfy v₂ ≥ 2, i.e. **both
even edges are divisible by 4**. Equivalently, the second-smallest of
(v₂X, v₂Y, v₂Z) is ≥ 2.

**Proof (3 cases, mod 8 and a valuation argument).** Suppose two edges had
v₂ ≤ 1.
1. **Both odd** (v₂=0): x², y² ≡ 1 mod 4 ⇒ x²+y² ≡ 2 mod 4, not a square mod 4. ✗
2. **One odd (x), one = 2·odd (y=2b, b odd):** x² ≡ 1 mod 8, y² = 4b² ≡ 4 mod 8
   ⇒ x²+y² ≡ 5 mod 8, not a square mod 8. ✗
3. **Both = 2·odd** (x=2a, y=2b, a,b odd): x²+y² = 4(a²+b²) = 4(odd+odd)
   = 8·(odd), so v₂(x²+y²) = 3. A square has even 2-adic valuation, but x²+y²
   must be a square. ✗
All three impossible ⇒ no two edges have v₂ ≤ 1. ∎

The mod-p scan's "p=2: none forced" is the k=1 row (max odd = 3); the theorem
is the k≥2 statement. **The obstruction is a genuine Q_2-local (2-adic depth)
condition that the F_2 / mod-p scan cannot detect**, because F_2 has no
information about v₂≥1.

**Sharpness / consistency.** The bound v₂ ≥ 2 on the two even edges is SHARP:
the known Euler bricks (44,117,240), (85,132,720), (187,1020,1584) have
patterns (0,2,4),(0,2,4),(0,2,4) — one odd edge, and an even edge with EXACTLY
v₂=2. All five known small Euler bricks satisfy the theorem. (Euler bricks have
3 square faces but no space diagonal; the theorem uses only the face sums, so
it applies a fortiori to any perfect cuboid.)

## Verification
- Exact finite-ring enumeration (Z/2^k, residues by direct squaring), no
  floating point, no heuristics; stable k=4..10 (mod 16 .. mod 1024), so the
  conclusion is a Z_2 property, not a mod-16 accident.
- Independent 3-case proof (above) matching the computation exactly.
- Cross-checked against all 5 known small Euler bricks (all satisfy it; bound
  is sharp).

## Classification
NEW RIGOROUS RESULT (Track C, OQ5d) — a 2-adic necessary local condition on
any perfect cuboid, with a clean proof, that is INVISIBLE to the mod-p scan.
Complements attempts 0014/0015 (the odd-prime forced set {3,5,7,11,19}) by
handling the 2-adic direction at depth.

## Next consequence
- **Combined local filter for Track D:** a perfect cuboid has (i) two edges ≡ 0
  mod 3 (attempt 0014), (ii) one edge ≡ 0 mod p for p∈{5,7,11,19} (attempt
  0015), and (iii) at most one edge odd with the other two ≡ 0 mod 4 (this
  attempt). These are independent necessary conditions; together they prune the
  search lattice far beyond any single-prime factor.
- The 2-adic direction is now CLOSED to the point of a sharp theorem. Remaining
  OQ5 sub-questions: odd-prime finiteness beyond 10000 (attempt 0015), composite
  moduli, and 2-adic depth on the *face-diagonal/space-diagonal* values (not
  just the edges) — e.g. are the square face-diagonals themselves constrained
  mod 2^k beyond "even"?
- This reinforces that a perfect cuboid, if it exists, lies in a very thin
  arithmetic lattice: two edges even-to-4, two edges ≡0 mod 3, one edge ≡0 mod
  each of 5,7,11,19.
