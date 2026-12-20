# Eliminating rotations and testing a largest perfect cuboid

15 December 2026 · Research result and scope of verification

**Follow-up on forcing a success.** The [companion sieve and common-prime theorem](cuboid_companion_sieve.md) prove that any three signed radicands have gcd one. This gives a sufficient condition for a larger point. Whether every primitive box has such a point remains open.

**Emptiness remains unresolved.** The two results here have different hypotheses. The cofactor scan is independent of any upper bound. The largest-point argument uses only existence of a common bound. The two quantitative interval tests can use the [conditional explicit cutoff](cuboid_explicit_cutoff.md).

| Result | What it eliminates |
|---|---|
| Computed cofactor exclusion | Every primitive body \(D=m p^e\) for \(m\le 100\,000\,000\), any prime \(p\) and any \(e\ge1\). No upper limit on \(p\) or \(e\) is used in the scan. |
| Four integral transformations | Impossible throughout \(D^2\ge B\) if \(B\) bounds all primitive bodies. |
| At least three integral transformations | Impossible throughout \(D^5\ge B^3\). |
| At least two integral transformations | Impossible at the largest primitive body, if any exists. |

In particular, a counterexample to nonexistence with maximal primitive body must have **at least three nonsquare values** among the four integers in (1) below. A residue example at 83 explains why proving two squares from algebraic identities alone is problematic.

## Using a maximum without expanding the bound

Use positive edges \(x_j\), opposite faces \(f_j\), and \(N=\sum x_j^2\). Initially the faces and edges form a primitive Euler brick. They satisfy \(f_j^2+x_j^2=N\). For a perfect box \(N=D^2\). Take the four sign patterns \(+++,-++,+-+,++-\), as overall reversal has no effect. Put \(e_j=\pm x_j\), \(W_j=f_j+i e_j\),
\[
 T=\sum e_j f_j,\qquad L=\sum W_j^2=N+2iT,\qquad
 \boxed{R_T=N^2+4T^2}. \tag{1}
\]
The product of the four signed sums \(T\) is \(4(x_1x_2x_3)^2N>0\), by the dual-face product in [CuboidSignedFaces.lean](../CuboidSignedFaces.lean). In particular none of them vanishes.

The second rotation sends \(W_j\) to \(\bar L W_j\). Its edge and opposite face, before taking absolute values, are
\[
 e'_j=N e_j-2T f_j,\qquad f'_j=N f_j+2T e_j .
\]
Direct expansion gives \((e'_j)^2+(f'_j)^2=N R_T\) and \(\sum(e'_j)^2=N R_T\). The equations of an Euler brick still hold. Let \(g_T\) be the positive gcd of all six transformed coordinates. It equals the gcd of the transformed edges, since the square of any common edge divisor divides every face square. If the original box is perfect and \(R_T=n_T^2\), the new primitive body is
\[
 D'_T=D n_T/g_T>D^3/g_T . \tag{2}
\]
Integrality follows by the same square divisibility. The argument below rules out a zero edge in this situation.

### Why a square image cannot be degenerate

Suppose a transformed edge vanishes and \(R_T\) is a square. Divide the transformed lengths by their common hypotenuse to obtain rational unit vectors. The reverse rotation is also rational on the unit circle, since it is proportional to \(L\) and \(|L|\) is a nonzero integer. After permutation the degenerate edge triple is \((0,r,s)\) with \(r^2+s^2=1\). The corresponding faces are, up to signs, \((1,s,r)\).

A common rotation of a unit brick by \(u+iv\), \(u^2+v^2=1\), preserves the sphere condition exactly when
\[
 v(v+2T_0u)=0,\qquad T_0=\sum e_j f_j
\]
in these normalized coordinates. The branch \(v=0\) cannot restore three nonzero edges. Thus \(T_0\ne0\), so \(T_0=\pm2rs\). Put \(t=2rs\). Then \(t\ne0\), \(1-t^2=(r^2-s^2)^2\ne0\), and \(1+4t^2=1/u^2\) is a square. Write these squares as \(s_0^2,w^2\). This gives the rational point
\[
 (X,Y)=(-4t^2,4t s_0 w),\qquad Y^2=X(X-1)(X+4),\qquad -4<X<0.
\]

Here is a short rank and torsion check. For a [2-isogeny descent](https://www.imsc.res.in/~anupdixit/rankproblem.pdf#page=2) on \(Y^2=X^3+3X^2-4X\), the first image has possible square classes \(\{\pm1,\pm2\}\) and contains \(-1\) from \((0,0)\). Class 2 would give \(z^2=2u^4+3u^2v^2-2v^4\) with \(u,v\) relatively prime. This is impossible modulo 8, as verified in Lean. The subgroup therefore has order two. The isogenous curve has coefficients \(-6,25\). Its nonzero abscissas are positive since \(X^2-6X+25>0\). Its image is contained in \(\{1,5\}\), and \((5,10)\) realizes 5. The two image sizes multiply to \(2^{2+\mathrm{rank}}\), giving rank zero. The curve has good reduction with four points at both 3 and 7. Injectivity on prime-to-residue-characteristic torsion bounds rational torsion by four. The three roots and infinity already give those four points, a contradiction. PARI on the Z840 independently reported rank zero and the same torsion.

### Exact product of the four scale factors

For **any** primitive Euler brick, even with nonsquare \(N\), one has
\[
 \boxed{\prod_T g_T=N^2}. \tag{3}
\]
This is the arithmetic behind the growth test. A primitive brick has exactly one odd edge by the face equations modulo four and primitivity. Thus \(N\) is odd. A prime \(3\bmod4\) dividing \(N\) would divide every edge by the three norm equations. If a rational prime does not divide \(N\), each \(W_j\) is a unit modulo that prime in the Gaussian ring. Divisibility of all \(\bar L W_j\) by the prime would imply divisibility of \(\bar L\), whose real part is \(N\). Thus only split primes dividing \(N\) contribute.

Fix \(p^f\parallel N\), \(p=\pi\bar\pi\). The valuations of \(W_j\) above \(p\) are \(k_j\) and \(f-k_j\). At most one row can have \(0<k_j<f\). Two such rows would make two edges divisible by \(p\), and the sphere equation would force the third. Reversing an edge sign interchanges the valuations. For each orientation put
\[
 t=\min_j k_j+\min_j(f-k_j).
\]
If necessary exchange the names of the primes so that \(\min k_j=t\), \(\min(f-k_j)=0\). Write \(l=v_\pi(L), r=v_{\bar\pi}(L)\). The exponent of \(p\) in \(g_T\) is \(\min(t+r,l)\).

* If \(t=0\), both extremes occur. At least one occurs just once among three rows, giving a unique unit term at one prime. Since \(L+\bar L=2N\), both valuations are zero.
* If \(0<t<f\), two rows have \(k_j=f\) and the third has \(k_j=t\). The unique lowest term gives \(l=2t\). The trace gives \(r\ge\min(f,2t)\).
* If \(t=f\), then \(l\ge 2f\) and \(r=f\).

In all cases \(v_p(g_T)=2t\). Across the four orientations the minima \(t\) are \(0,0,d,f-d\) in some order, where \(d\) is the smaller valuation of the third row, including zero in the all-extreme case. The sum of the content exponents is \(2f\), proving (3). Each \(g_T\) is itself a square.

### Consequences over entire height intervals

For a perfect cuboid the product in (3) is \(D^4\). If \(k\) radicands are square and every primitive body is at most \(B\), multiplying (2) for those indices gives
\[
 D^{3k}<B^k\!\!\!\prod_{\text{chosen }T}\!\!g_T\ \le B^k D^4.
\]
For \(k=4\) this gives \(D^2<B\), and for \(k=3\) it gives \(D^5<B^3\). If a solution exists and the set of primitive bodies is bounded, take \(B\) to be the actual maximum and apply the inequality there. Already \(k=2\) would imply \(B^2<B^2\). Equivalently, two successful transformations at any point force at least one strictly larger primitive point. This uses no prior knowledge of the numerical maximum.

**The obstacle.** The equations alone over local fields cannot force two squares. Modulo 83 take edges \((17,15,20)\), opposite faces \((25,5,4)\) and body 1. All equations hold and the four values (1), in the order of signs above, reduce to \(5,22,71,18\), all nonsquares. This lifts to an 83-adic example by keeping the edges fixed and lifting the three faces and body by Hensel's lemma. All four square roots are units and the nonsquare residues persist. This is no global counterexample. It rules out an automatic implication valid over every such field. A proof that every rational box has two successful companions, or a different expanding transformation covering the exceptions, is still missing.

## Why longer paths help, and a limit on any fixed list of rotations

The [rotation walk analysis](cuboid_rotation_walk.md) gives a necessary condition on every return word and a height bound using its required directions. Two different steps can never connect perfect endpoints through an imperfect brick.

One can ask a stronger question than whether (1) is square. Can a series of these transformations, passing through imperfect Euler bricks, be forced to reach a larger perfect cuboid?

Keep signs and labels throughout. For a pattern \(\sigma\) with entries \(\pm1\), define a rational transformation \(F_\sigma\) on the projective surface of Euler bricks by
\[
 x'_j=N x_j-2\sigma_j T f_j,\qquad
 f'_j=N f_j+2\sigma_j T x_j,\qquad T=\sum \sigma_j x_j f_j .
\]
The change from the earlier display restores the chosen signs after the rotation. Opposite patterns give the same map. Direct expansion gives \(T'=-T R_T\), \(N'=N R_T\) before reduction. Applying the same transformation again multiplies every coordinate by \(R_T^2\). Thus the four maps are involutions projectively.

**Growth lemma.** At three consecutive primitive bricks with squared bodies \(U,N,V\), assume the middle one is nondegenerate and the incoming and outgoing transformations are different. Let their contents, both measured at the middle brick, be \(g,h\). Then (3) gives \(gh\le N^2\). The two strict inequalities \(g^2 U>N^3\) and \(h^2 V>N^3\) follow from \(T\ne0\), with no square-body assumption. Multiplication yields
\[
                         N^2<UV .
\]
Thus the ratio of successive squared bodies strictly increases. The Lean lemma path_growth checks this deduction. In particular an increasing path that never immediately reverses keeps increasing.

There is no degenerate endpoint on an increasing step from a nondegenerate brick. To see this in reverse, a primitive degenerate brick which can move has edges \(0,r,s\) and \(r^2+s^2=h_0^2\) with \(\gcd(r,s)=1\). If its signed \(T\) vanishes the transformation fixes the point. Otherwise \(T=\pm2rs\), and \(h_0\) is odd and coprime to \(2rs\). Every prime that could divide all six transformed coordinates must divide \(h_0\), by the unit argument preceding (3). At such a prime the multiplier has nonzero imaginary coordinate and zero real coordinate modulo the prime, so is a unit, and some input coordinate is a unit. The content is therefore 1. Any move from a degenerate brick to a nondegenerate one strictly increases squared body.

Consequently, at a largest hypothetical primitive perfect cuboid at least three first steps begin infinite increasing branches. **Every nonempty path along any of those branches without immediate reversal must have nonsquare body sum.** One square return along even one such branch would contradict maximality.

### No fixed nontrivial word automatically returns the generic point

The following is a mathematical argument using the geometry of the surface. It is separate from the Lean code. It limits arguments based on rational formulas and local tests. It does not settle the arithmetic of the exceptional rational points.

1. The four involutions generate the free product of four groups of order two on the Euler-brick surface. For any nonempty word with no neighboring repeated letter, start with the primitive brick \((44,117,240)\) and faces \((267,244,125)\) in opposite order. At most one of its four neighbors fails to increase, by (3). Changing individual edge signs permutes the four directions transitively, so arrange that the prescribed first letter increases. All later steps increase by the growth lemma. The resulting projective point is different since primitive height has changed. Thus no such word can give the identity rational map. The formulas are defined along this real orbit.
2. Over \(\mathbb C\), let \(K\) be the function field of the Euler-brick surface and \(n=N/f_1^2\), using a nonzero chart denominator. The perfect-cuboid surface has function field \(K(\sqrt n)\). The projection forgetting the body is generically two-to-one. Geometric integrality of the latter surface and the general type of its resolution follow from [Stoll and Testa, §2](https://arxiv.org/pdf/1009.0388#page=4). The projection is surjective over \(\mathbb C\), so the Euler-brick surface is irreducible as well.
3. A word \(w\) has \(w^*n\) square in \(K(\sqrt n)\) exactly when \(w^*n/n\) is a square in \(K\). Indeed \(w^*n\) itself is nonsquare in \(K\), and the mixed coefficient upon squaring \(a+b\sqrt n\) must vanish. The subgroup stabilizing the square class of \(n\) lifts to birational self-maps of the perfect-cuboid surface, each with two choices of the sign of the square root. This subgroup is finite by [finiteness of the birational automorphism group in general type](https://annals.math.princeton.edu/2013/177-3/p06).
4. That finite subgroup is invariant under conjugation by edge-sign changes because these preserve \(n\). It must be trivial. A nonidentity torsion element of this free product is conjugate to one letter. This follows by cancelling matching first and last letters until the word is cyclically reduced, since a cyclically reduced word of length at least two has powers of unbounded length. Parity of the four letter counts for a torsion element is therefore a single basis vector. A sign change can move it to a different basis vector. Multiplication gives an element with two odd counts, hence infinite order, contradicting finiteness.

Therefore no nonempty reduced word has a body that is a rational square **as a function on the perfect-cuboid surface**. A finite menu of words cannot cover the generic point by identities. A proof about individual rational points could still work.

There is a corresponding local limitation. For each word restrict the perfect-cuboid surface to a smooth nonempty open where the word, the original coordinates and final body ratio are defined and nonzero. Adjoining a square root of that ratio gives a geometrically integral étale double cover, by step 4. For all sufficiently large primes, [Lang–Weil, Theorem 7.7.1](https://math.mit.edu/~poonen/papers/Qpoints.pdf#page=236) gives \(p^2+O(p^{3/2})\) points on each of the open and its cover after good reduction. If every base point split, the cover would have twice as many points. Thus some smooth residue point has nonsquare final ratio, and lifts to a local point by smoothness. Given any **finite** list of nonempty reduced words, one can choose a different large prime for each and impose these local conditions simultaneously on separate completions. This does not produce a single global rational point or exclude a genuinely global proof.

For a concrete stronger small-depth example, one prime suffices for all 16 nonempty reduced words of length at most two. Modulo 991 use edges \((158,330,336)\) and opposite faces \((163,280,216)\), with \(N=1\). The [audit](cuboid_rotation_audit.py) checks the inputs, the four reversals and all sixteen nonsquare outputs. These local examples are arithmetic tests, never proposed integral cuboids.

## Removing an unrestricted prime power in one step

This computation is separate from the height theorem. For a primitive candidate \(D=m p^e\), take the full power so \(\gcd(m,p)=1\). Removing extra powers of \(p\) from an initially given \(m\) can only decrease it. All body primes are \(1\bmod4\) by parity and the norm equations. Fix a split prime \(p=\pi\bar\pi\) and choose \(\pi\) with odd real part. The exponents in any row of norm \(D^2\) sum to \(2e\). At least two rows are extreme, as in (3). Conjugate the rows independently so those two have \(\pi\)-exponent \(2e\) and the other has \(\pi\)-exponent \(2e-d\), \(0\le d\le e\). This only changes signs of the edges. Therefore, up to permutation and signs, the three rows are
\[
 H Q X,\qquad H Q Y,\qquad H q Z,\qquad
 H=\pi^{2(e-d)},\quad Q=\pi^{2d},\quad q=p^d ,
\]
with \(X,Y,Z\) Gaussian integers of radius \(m\), meaning norm \(m^2\). Exactly two have odd real part and the other has odd imaginary part. The labels come from distributing the two conjugate factors of each prime in \(m^2\), with a unit fixing parity, up to sign. The case \(d=e\) includes \(H=1\).

**All primes and exponents in the common factor \(H\) will be eliminated together.** The calculation allows any nonzero Gaussian \(H\) of square norm, a superset of the required possibilities. It does not loop over \(p,e\) or possible bodies.

### Positive gaps can be listed before the third label is known

If \(d>0\), the trace of the three squared rows equals \(2D^2\) after adding its conjugate. Reducing modulo \(\bar\pi^{2d}\) kills the third term and every conjugate term. Since \(HQ\) is coprime to \(\bar\pi\), we obtain
\[
 \bar\pi^{2d}\mid X^2+Y^2=(X+iY)(X-iY).
\]
At most one factor can contain \(\bar\pi\), since \(p\) is odd and \(p\nmid m\). The same linear factor acquires \(\pi^{2d}\) as well. In fact if \(U=\pm iY\), equal norms give \(X\overline{(X-U)}=-\bar U(X-U)\). Conjugate the first divisibility and cancel \(\bar U\), a unit at \(\pi\). Hence **\(q^2\) divides both coordinates of one of \(X+iY,X-iY\)**. This is the equal-norm lemma from [GaussianCoupling.lean](../GaussianCoupling.lean). In particular \(q^2\mid X^2+Y^2\) in the Gaussian integers.

Write \(s_\pm\) for the gcd of the two coordinates of \(X\pm iY\). Both are nonzero for a genuine box. Orthogonal labels would leave the third edge zero and parallel labels would force equal absolute edge lengths. Each gcd is at most \(2m\). The program forms the largest integer with only split prime divisors whose square divides each gcd, and loops over the divisors of the product of the two integers. It keeps only \(q>1\) coprime to \(m\) and all primitive Gaussian labels \(Q\) of radius \(q\). This also covers composite groups of whole prime powers with the same extreme pair and consistent directions, even when different primes choose different signs in the linear factors. The claim about an arbitrary single prime power requires no direction hypothesis.

For \(q=1\) the two odd-real labels can always be selected as the pair. For \(q>1\) the special row can have either parity. The code uses unordered pairs of distinct odd-real labels \(X_0,Y_0\), tries \((X_0,Y_0)\) with an odd-imaginary third label, and tries both \((X_0,iY_0)\) and \((Y_0,iX_0)\) with an odd-real third label. Negating a whole row has no effect on the test. Skipping identical base labels discards only parallel or orthogonal pairs.

### The quadratic that replaces the full rotation search

Write
\[
 J=Q^2\frac{X^2+Y^2}{q^2}+Z^2,\qquad
 A=(m^2-\Re J)/2,\quad b=\Im J/2,\quad C=m^2-A.
\]
All coefficients are integral, by the gap argument and parity. With \(H=u+iv\), the sum of the three imaginary-coordinate squares must equal \((mq)^2(u^2+v^2)\). Subtract and divide by \(q^2\). The condition is precisely
\[
 A u^2+2buv+C v^2=0,\qquad u^2+v^2\text{ a nonzero square}.
\]
No variable hypotenuse remains in the coefficients. The discriminant \(\Delta=b^2-AC\) must be a square \(k^2\). For \(C\ne0\), the two possible projective directions are \((C,-b\pm k)\). For \(C=0\), use \((-b\pm k,A)\), valid since \(A+C=m^2>0\). The algebra and integrality of \(k\) are checked by the Lean theorems binary_equation and two_pivots. Remove the gcd in either direction, test the three edges for nonvanishing and require square length. Dividing by a common integer preserves the square test here. Conversely a passing direction gives the three edges as absolute imaginary coordinates, the opposite faces as absolute real coordinates and an integral body. It would be a genuine witness, whether or not the recovered rotation comes from a single prime.

### Z840 result and cross-checks

The [scanner](cuboid_rotation_scan.cpp) uses integer arithmetic, with a floating estimate only to start an integer square root. Two exact correction loops and an integer equality make the decision. The bound \(m\le10^8\) gives \(q\le2m\), \(|J|\le3m^2\), \(|A|,|C|\le2m^2\) and \(|b|\le 3m^2/2\). Since \(4\Delta=|J|^2-m^4\), each root coordinate before gcd reduction is bounded by \(3m^2\). The discriminant, norm test and projected coordinates use signed 128-bit intermediates. The products involving \(Q^2\) use the exactly divided coefficient \((X^2+Y^2)/q^2\) first, keeping the products bounded by \(2m^2\). The scanner checks the two linear relations for a root to avoid forming any cubic-size intermediate.

| Count | Result |
|---|---:|
| Admissible cofactors through \(10^8\) | 7,618,316 |
| Zero-gap triples | 162,617,733,033 |
| Positive-gap triples | 25,266,836,552 |
| Square discriminants | 389,505,218 |
| Roots with three nonzero edges, including repetitions | 395,822,066 |
| Perfect witnesses | 0 |

The prior [cofactor record](gaussian_power_search_1280.json) went through 1,280. For an illustration of the new coverage, \(48\,612\,265\,p^e\) is excluded for **every** prime and positive exponent, including \(p=100\,000\,000\,000\,097\) and \(e=1\), giving \(D=4\,861\,226\,500\,004\,715\,389\,705\). This is a scattered set of excluded heights. No claim is made that all bodies below the example have been searched.

The [independent Python audit](cuboid_rotation_audit.py) generates circles by direct integer square tests. It lists gaps by trying \(q^2\) as divisors of \(|\Re(X\bar Y)|\), which follows from \(X^2+Y^2=2XY\Re(X\bar Y)/m^2\). For primes not dividing \(2m\) this test is equivalent to the signed gap test. It uses the unscaled quadratic and the other pivot, then reconstructs every edge and face. All tracked counts agreed through 10,000. It also checked the product (3) across 6,496 maps on 1,624 distinct primitive Euler bricks. There were 1,593 degenerate images of these imperfect bricks. The positive control \((44,117,240)\) is recovered from \(m=5\), and its body sum \(73\,225\) fails the square test. The undefined-behavior sanitizer run through 100,000 passed.

### Reproduction and limits

[Z840 receipt](cuboid_rotation_receipt.txt) · [Lean proofs](../CuboidRotations.lean)

~~~sh
lake build
g++ -std=c++17 -O3 -fopenmp research/cuboid_rotation_scan.cpp -o rot
OMP_NUM_THREADS=24 ./rot 100000000
OMP_NUM_THREADS=4 python research/cuboid_rotation_audit.py ./rot
~~~

The complete project build passed. Lean checks the rotation and root identities, the numerical step in the valuation argument, the modular tests at 8 and 83, the two interval inequalities, and the implication from a height bound and a pair of qualifying companions to nonexistence. The Gaussian factorizations, the proof connecting actual contents to (3), the elliptic-curve descent and the correctness of the program are mathematical or computational checks outside the Lean kernel. The scan is independent of the recent height preprints. The largest-point argument needs a bound, and the [earlier height calculation](cuboid_explicit_cutoff.md) still depends on its stated geometric inputs.

**What remains.** Every surviving primitive \(D\) would satisfy \(D/p^{v_p(D)}>10^8\) for each prime divisor. This is compatible with the upper cutoff. At a maximal witness at least three of (1) must be nonsquares. The next unresolved question is whether the rational cuboid equations force some larger perfect point even in this case. The finite-field check prevents treating that assertion as a consequence of the four square equations over arbitrary local fields.
