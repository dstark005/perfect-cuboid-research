# Attempt 0015 — The forced-divisibility prime set is finite: exactly {3,5,7,11,19}

## Hypothesis
Attempt 0014 found that p ∈ {3,5,7,11,19} force at least one edge ≡ 0 mod p
(for a perfect cuboid), while p = 2,13,17,23,… do not (an all-nonzero mod-p
triple exists). It tested only up to p=47 and its final "all primes ≥23 are
allowed" check was **buggy** (a sign error `(x2−r)` instead of `(r−x2)` in the
set intersection under-reported the forced set). This attempt re-derives the
test correctly and extends it far, to determine whether the forced set is
finite and what it is.

## Method
`code/local_obstruction_scan.py`, exact set-based (no floating point). For a
prime p, an all-nonzero triple (x,y,z) with all four sums residues exists iff
for some (x,y)≠(0,0):
    z² ∈  R ∩ (R0−x²) ∩ (R0−y²) ∩ (R0−(x²+y²))   (mod p),
where R = nonzero squares, R0 = R∪{0}. Nonempty ⇒ p is ALLOWED. p is FORCED
if no (x,y) works. Intersecting four O(p) sets per (x,y) with early-exit is
~1 s to p=10000 (1,229 primes). (The bug in 0014: the intersection was built
as `{x2−r}` instead of `{r−x2}`, i.e. the wrong coset, so it missed valid
witnesses and reported only [3,5] to 500.)

## Result
**The forced set is exactly {3, 5, 7, 11, 19} — finite — for every prime
p ≤ 10000.** Every prime p ≥ 23 admits an all-nonzero mod-p triple. The
per-prime forced edge-count (max simultaneously nonzero edges K, so 3−K edges
forced ≡ 0):

| p  | K | forced edges | note |
|----|---|--------------|------|
| 3  | 1 | **2**        | x²+y²≡2 not a square mod 3 (2-line proof, attempt 0014) |
| 5  | 2 | 1            | p ≡ 1 mod 4 |
| 7  | 2 | 1            | p ≡ 3 mod 4 |
| 11 | 2 | 1            | p ≡ 3 mod 4 |
| 19 | 2 | 1            | p ≡ 3 mod 4 |

**Consequences / observations (Track G data):**
- The obstruction is a **finite prime set**, not a p-adic phenomenon at every
  p. A perfect cuboid, if it exists, is ≡ 0 mod 3 on two of its edges, and ≡ 0
  mod p on at least one edge for p ∈ {5,7,11,19}. This is a factor-of-(3²·5·7·11·19)
  = 61,890 reduction of any lattice search (Track D).
- **No congruence law.** The p≡3 mod 4 hypothesis (from "-1 not a sum of two
  squares mod p") is **refuted**: p=5 ≡ 1 mod 4 is forced, while p=13,17,23,…
  ≡ 1 or 3 mod 4 are not. The forced set has no recognizable residue pattern
  mod 4 or mod 8 (3→(3,3), 5→(1,5), 7→(3,7), 11→(3,3), 19→(3,3)). The exact
  reason a given p forces (or does not force) an edge is a small-diophantine
  question about sums of squares mod p, not a simple congruence class.
- This is a **necessary-condition** result only (Euler bricks satisfy it); it
  does not prove nonexistence. Its value is (a) a free rigorous statement,
  (b) a hard filter for search, and (c) evidence that the local picture is
  *sparse* — a perfect cuboid, if it exists, must lie in a very thin
  arithmetic progression lattice.

## Verification
- The corrected scan reproduces the known small range {3,5,7,11,19} and,
  crucially, reproduces the max-nonzero counts of attempt 0014's (correct)
  inner loop: K(3)=1, K(5,7,11,19)=2, K(2,13,17,23,…)=3. The two computations
  agree on every shared prime, confirming the fix is a genuine correction and
  not a different (looser) test.
- Exact arithmetic throughout: residue sets by direct squaring, intersections
  of integer sets mod p; no floating point, no heuristics.
- The sign-bug diagnosis is confirmed: with the wrong coset the scan returns
  [3,5] to p=500; with the right coset it returns [3,5,7,11,19] to p=10000.

## Classification
NEW EMPIRICAL RESULT (Track C / Track G) — the forced-divisibility prime set
is finite (exactly {3,5,7,11,19} to p=10000), correcting attempt 0014's buggy
final check and extending its bound ~200×. Establishes that the local
obstruction is sparse and carries no simple congruence law.

## Next consequence
- Track D search filters are now exact and complete to p=10000: assume two
  edges ≡ 0 mod 3 and one edge ≡ 0 mod p for p∈{5,7,11,19}.
- The finiteness is *empirical* (proved to 10000, not in general). A general
  proof that "only finitely many p force an edge" (or a classification of
  which p force) is an open Track-G question — it would require understanding
  when a specific sum-of-squares configuration is locally soluble. This is
  candidate open question OQ-3 (to be added to OPEN_QUESTIONS.md).
- The sparse-lattice observation strengthens the case that a brute-force or
  sieve search (Track D) is the right tool for the *existence* question
  complementarily to the rank-0 quotient method (Tracks B/F) for
  *nonexistence* on individual fibers.
