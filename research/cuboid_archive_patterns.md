# The exact prime obstruction and a limit on forcing by local tests

15 December 2026 · [Archive review](cuboid_archive_bridge.md) · [Lean](../CuboidArchiveBridge.lean) · [Z840 receipt](cuboid_archive_receipt.txt)

**Two conclusions.** The prime question OQ5 in the original Saunderson archive has a complete answer. More importantly for the rational-half question, even on actual integer Euler bricks, any fixed finite set of primes can simultaneously see a square body and four successful rotations while all five quantities are independent nonsquares over the rationals. A global argument must use information beyond these local square tests. This does not describe a perfect box with failed rotations.

## The local classification

Let \(p\) be an odd prime. Require the three face and one body equations over \(\mathbb F_p\), with zero counted as a square. A prime **forces** a zero here only if every solution has the specified type of zero.

* The primes forcing at least one edge to vanish are exactly \(3,5,7,11,19\).
* The primes forcing at least one of all seven lengths to vanish are exactly \(3,5,7,11,13,17,19,29,37\).

The necessary divisors themselves occur in [earlier work on the product of the seven lengths](https://math.colgate.edu/~integers/r3/r3.pdf). The converse and the rotation patterns below are separate checks. The distinction between edges and all seven lengths matters. For example at 13 there are solutions with three unit edges and zero body. For 13, 17, 29 and 37, respectively, the edge triples \((1,4,3),(1,7,1),(1,14,8),(1,15,12)\) give a zero body with three nonzero faces modulo the prime. They lift with all three edges units over \(\mathbb Q_p\). Prescribe body \(p\), adjust the first edge by Hensel's lemma and then lift the three unit faces.

With all seven lengths and all four tests **nonzero** in the field, the exact possibilities are as follows. A failure means a nonsquare unit. In each row every placement of the indicated number of failures is possible.

| Odd prime | Possible numbers of failures |
|---|---|
| \(3,5,7,11,13,17,19,29,37\) | No such box |
| \(23,41,43\) | 2, 3 |
| \(31\) | 1, 3 |
| \(47,59\) | 0, 1, 2, 3 |
| \(53\) | 0, 1 |
| \(61\) | 0, 2, 3 |
| \(67\) | 1, 2, 3 |
| \(71,73,79,97,109,163\) | 1, 2, 3, 4 |
| Every other odd prime, including every prime at least 167 | 0, 1, 2, 3, 4 |

Indeed the four direction labels are sign triples modulo simultaneous reversal. Flipping the signs of the edges acts regularly by the four translations and permuting the three axes gives the stabilizer of the all-plus label. Together these realize all 24 permutations. Each nonzero pattern lifts to \(\mathbb Q_p\) with the same tests, by lifting the four unit diagonals with the edges fixed. For finitely many distinct primes, local choices combine at arbitrary finite precision by the Chinese remainder theorem. No rational realization follows from that.

**Primes up to 600,000.** The [C++ witness generator](cuboid_prime_patterns.cpp) tries two fixed edges 3 and 4, then uses the body-one chart exhaustively when necessary. The [independent verification](cuboid_archive_check.py) uses modular exponentiation on every witness and enumerates the small exceptions again by setting the first edge to 1. That chart also tests the old edge-only question, allowing zero diagonals. The Z840 checked 49,097 odd primes and 245,413 witnesses. The file hash and exact exceptions are in the receipt. The finite part is a reproducible computation outside Lean.

## Why a single curve works for the entire remaining tail

Fix nonzero unequal positive rational legs \(b,c\) of a right triangle with rational hypotenuse \(h\). Vary the third edge \(x\). Use
\[
 B=b^2,\quad C=c^2,\quad s=x^2,\quad n=s+B+C,\quad
         f^2=s+C,\quad g^2=s+B .
\]
The four radicands are \(R_i=n^2+4(\pm xh\pm bf\pm cg)^2\), taking signs up to overall reversal. This is the moving-edge model behind the older fixed-triangle searches. The new [reciprocal formulation](cuboid_reciprocal_frame.md) tests exactly their square classes.

Put \(e=sB+sC+BC\). There is a low-degree factor left after removing the body contribution,
\[
 \boxed{\prod_{i=0}^3 R_i=n^3 H(s),\qquad
 H(s)=n(n^2+16e)^2+128sBC(16e-n^2).} \tag{1}
\]
Lean checks this identity after eliminating the three row products. The [symbolic calculation](cuboid_archive_check.py) gives the exact discriminant of this monic quintic in \(s\),
\[
 -2^{48}B^2C^2(B-C)^4(B+C)^2
 (B^2+12BC+4C^2)^2(4B^2+12BC+C^2)^2(25B^2+293BC+25C^2).
\]
It never vanishes for these positive unequal legs. The four special values at \(s=0,-B,-C,-B-C\) are
\[
 (B+C)(B^2+18BC+C^2)^2,\quad
 C(48B^2+C^2)^2,\quad B(B^2+48C^2)^2,\quad
 2048BC(B+C)(B^2+BC+C^2).
\]
They are all nonzero. For \(b=3,c=4\), all primes dividing the discriminant, these special values or \(BC(B-C)(B+C)\) are at most 2,833.

Work first over the algebraic closure, in characteristic zero or in good odd characteristic. The smooth complete model of
\[
 f^2=x^2+C,\quad g^2=x^2+B,\quad D^2=x^2+B+C
\]
has genus 5. Its map to the \(x\)-line has degree eight since the three square roots have disjoint pairs of simple branch points. At the six finite branch points there are four points of index two apiece. Infinity is unramified, so Riemann–Hurwitz gives \(2g-2=-16+24=8\).

There are ten simple \(x\)-roots of \(H(x^2)\). Each has eight preimages on this curve. Equation (1) makes precisely one \(R_i\) vanish simply at each of these 80 points, because all four factors are regular and \(n\) is nonzero there. The sign changes of \(f,g\) permute the four factors transitively, so **each has 20 such zeros of its own**. No nonempty product of them is a square in the geometric function field.

At \(n=0\) none of \(xh,bf,cg\) is zero. At most one of the four signed sums can vanish, since two different vanishing sums force one summand to vanish. Hence the unique vanishing \(R_i\) there has order six by (1), as \(n=D^2\). At infinity the \(R_i\) have poles of order four. Thus adjoining all four square roots gives a connected degree-16 cover ramified at just the 80 simple zeros, with eight points of index two above each. Its smooth complete model has genus
\[
                        1+(16\cdot8+8\cdot80)/2=385.
\]

For \(p>600000\) choose \(b=3,c=4\). To prescribe the four square characters, use the cover with each \(R_i\) multiplied by the desired square or nonsquare constant. It remains geometrically connected of genus 385. The [Hasse–Weil inequality](https://www.math.uni-sb.de/ag/schreyer/images/PDFs/teaching/ws1617ag/book.pdf#page=407) supplies at least \(p+1-770\sqrt p\) points. Discard the points above \(x=0,\infty\), the six branch values of the original cover and the 80 simple zeros. This costs at most
\[
                   16(8+8+24)+8\cdot80=1280 .
\]
The lower bound is strictly larger, since \(\sqrt p>774\). The remaining point realizes the chosen pattern with all seven lengths and tests nonzero. This proves the unbounded tail and, together with the finite check, the table. Only the factor identity, special-value identities and numerical inequality are in Lean. The discriminant, curve argument and finite check are independent of those proofs.

## A stronger obstruction on actual Euler bricks

**Theorem.** Fix any finite prime set \(S\), any nonempty open region of positive edge ratios, and any finite subgroup \(G\) of \(\mathbb Q^\times/\mathbb Q^{\times2}\). There are infinitely many primitive positive integer Euler bricks in that region for which

1. \(n,R_0,R_1,R_2,R_3\) are all squares locally at every prime of \(S\).
2. All five square classes are independent modulo \(G\). Equivalently no nonempty product of them has class in \(G\).
3. The body sum is coprime to each of the six known lengths and square locally at each prime dividing those lengths.

This statement is about the actual three face equations and all four rotations. The body sum deliberately remains nonsquare over \(\mathbb Q\).

**Proof on each fixed triangle.** Omit \(D\) and consider just the two covers \(f,g\) above. This smooth complete curve has genus one by the same calculation, now with degree four and four branch values. Each of the ten \(x\)-roots gives four points, and the four \(R_i\)'s again have disjoint sets of simple zeros, ten per direction. The function \(n\) has eight simple zeros, disjoint from those 40 points. Thus for every nonempty subset of \(n,R_0,\dots,R_3\), its product \(F\) has a simple zero. When it contains a rotation factor, use a zero of that factor away from \(n=0\). Otherwise use a zero of \(n\).

For every nonzero rational constant \(d\) the cover \(y^2=dF\) is geometrically connected and ramified. Riemann–Hurwitz over the genus-one base gives genus at least two. [Faltings' theorem](https://www-math.mit.edu/~poonen/papers/curves.pdf) therefore leaves only finitely many rational points. Taking representatives of the finitely many classes of \(G\) and the 31 products excludes only finitely many base points. This works for **every** fixed positive unequal rational Pythagorean pair.

**Supplying infinitely many base points with the local conditions.** Apply the [two successive moving-edge constructions](cuboid_local_density.md#moving-one-edge). The first supplies a suitable fixed pair, and the second supplies infinitely many rational third edges \(x\) in the requested real interval, with \(x\) arbitrarily large in the \(p\)-adic absolute value at the finitely many selected places. As \(1/x\to0\) there, \(n/x^2\to1\) and \(R_i/x^4\to1\) for every sign choice. Indeed \(f/x,g/x\) are units near this limit, so every signed sum has size at most a fixed constant times \(|x|_p\). Choose the neighborhood small enough for all five quotients to be squares, including at 2. The coprimality conclusion of the earlier argument still holds. Discarding the finite exceptional sets proved above leaves infinitely many choices. Scaling to primitive integers multiplies \(n\) and the \(R_i\)'s by squares and fourth powers respectively.

For a small independence check alone, the Euler brick \((85,132,720)\) with opposite faces \((732,725,157)\) gives
\[
 (543049,\ 588579502801,\ 380774658001,\ 320221390801,\ 302959074001).
\]
The Python audit checks all 31 products by integer square roots. It is not claimed to meet an arbitrary prescribed set of local conditions.

**Implication for the proof search.** This rules out a forcing argument that uses exact face equations, open real shape restrictions and only finitely many local tests of global squareness. It does not rule out using the exact rational body, the four simultaneous square numerators of the reciprocal frame, or a prime chosen from the particular candidate. In particular Faltings applied to each fixed triangle does not prove that its finite exceptional set contains no perfect box.
