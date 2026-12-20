# A conditional one-sixteenth search at the revised cuboid ceiling

**Follow-up.** The [seven-length method](cuboid_length_lattice.md) uses all six square roots on the affine chart to reduce the small-lattice dimension to 168. It gives an alternative with 248 coordinates and trial exponent 0.0494. Its component height estimate is a separate application of the plane input.

For smaller proposed ceilings see the [length-eleven calculation](cuboid_eleven.md#8-candidate-bounds-over-a-supplied-interval) and [new factor-degree argument](cuboid_tangent.md#7-consequence-and-checks). Each has further hypotheses.

A [separate common divisor test](cuboid_common_form.md) explores eliminating the upper part of the interval. It requires additional hypotheses and is not needed for the count here.

17 December 2026 (Central time) · [Lean](../CuboidWittCover.lean) · [Sage controls](cuboid_witt_cover.py) · [Runner](cuboid_witt_cover_run.sh) · [Z840 receipt](cuboid_witt_cover_receipt.txt)

**Proposed theorem for review.** Write \(T_0(t)=t,\ T_{i+1}(t)=2^{T_i(t)}\). Subject to the two inputs specified below, for **every integer**
\[
                  H\ge T_4(390000000000000000)
\]
there is a finite procedure covering all primitive perfect cuboids with body diagonal \(D\le H\), with the following bound on candidate trials, including a factor of three for row projections,
\[
                  \boxed{\#\mathrm{trials}\le H^{3/2^{43}}<H^{1/16}} . \tag{1}
\]
This applies at the [revised proposed ceiling](cuboid_witt_bound.md) \(T_4(4\cdot10^{17})\), at the more conservative \(T_4(31\cdot10^{21})\), and at \(T_5(80)\). To conclude that one of these searches covers **all heights**, the corresponding global height argument has to be accepted separately. The stronger modification of the obstruction lemma used to propose the smallest ceiling is unnecessary for the interval theorem here.

This is a new conditional search, not a proof that one cosine pair is dependent. Nor does (1) follow by comparing two ceilings. For the upper portion of **the same interval** we give an explicit equation list and an algorithm for bounding the number of candidate coordinates on each equation. The algorithm allows all three pairs to be independent. The [unconditional interval count](cuboid_next_coeff.md) applies without these external inputs, with a much larger exponent.

**Practical consequence.** The exponent in (1) is approximately \(3.41\cdot10^{-13}\). The height still has four nested exponentiations. Even after taking this power, the resulting bound has the same number of levels. The displayed method in §5 uses lattices of dimension \(39\,614\,081\,257\,132\,591\,009\,237\,041\,153\). Merely storing one bit per coordinate of one such vector would take about \(4.95\cdot10^{27}\) bytes. Section 7 gives a second version with dimension 33,153 that still beats one sixteenth. Its integers and loop bounds remain far beyond the Z840. Neither dimension is a lower bound for other approaches. No full enumeration, emptiness proof or witness is claimed.

## 1. The two inputs

Keep the following two uses of [Asiryan, version 2, 15 December 2026](https://arxiv.org/html/2612.17510v2) separate. Set
\[
    b=2^{25}=33554432,\quad L=2^b,\quad
    n_0=6000,\quad \chi=L^{-6000},\quad k=2^{48},\quad
    N_0=386000000000000000.
\]

* **Relative equation.** For \(D\ge T_4(N_0)\) we require a nonzero integral homogeneous form \(F\) of degree at most \(L\), vanishing at the three **squared** edges, with \(\ln\|F\|_\infty\le4\chi\ln D\). Section 2 gives the proposed parameter change to the proof of [Proposition 7](https://arxiv.org/html/2612.17510v2#S5.SS2). The published proposition as stated does **not** supply this lower threshold. This is the main additional point to audit. It depends on the Witt construction, the arithmetic assumptions in [§2.2](https://arxiv.org/html/2612.17510v2#S2.SS2), and the validity of that proof with the change. The conditional implication from this relative equation can also be read independently of its derivation.
* **Small-degree plane estimate.** Apply [Proposition 2, inequality (4)](https://arxiv.org/html/2612.17510v2#S3) with the parameter \(k\), only to equations of degree at most \(2k\) on the cuboid surface. This uses the low-genus classification and the plane height statement specified in [§2.1](https://arxiv.org/html/2612.17510v2#S2.SS1). I treat those inputs and their application as hypotheses.

The idea is to relax the coefficient requirement in the arithmetic transfer. For a height proof one wants to exclude every resulting degree through \(L\), which called for a much smaller coefficient ratio. For a **count** it suffices to exclude the low degrees and search curves of the remaining degrees. The gap between \(k\) and \(L\) is intentional.

## 2. Parameter check for the relative equation

Write \(h=\ln D\) in this section. The elimination degree, surface construction, contact inequalities and length \(s=12\) are unchanged from [Asiryan §§4–5](https://arxiv.org/html/2612.17510v2#S4). Keep his \(L=T_2(25)\) exactly. Change \(n_0\) from \(5\cdot10^9\) to 6000 and rebuild the parameters of (9) with that exponent. In particular, with \(W_0=364\),
\[
 M_{\rm thr}=L^{6300\cdot364},\qquad B=M_{\rm thr}^{1001}=2^j,
 \quad K=2^{B^5}=2^{2^u},\quad Q=K^2,\quad n=K^{20},\quad X=nB.
\]
The integers are
\[
        j=77023970485862400,\quad u=5j=385119852429312000.
\]
Here \(j\le u\) and \(u+9<N_0\), so
\[
       X^3=2^{60\cdot2^u+3j},\qquad X^3+2\le T_2(N_0),\qquad
       h>2^{X^3}\ge 2L^{10^{17}}.                                    \tag{2}
\]
The last comparison uses \(b+60\le u\). In particular \(K>L^{630000}\) and \(h>K^{100}\).

Here is the check of the dependencies on the changed exponent, using the unmodified thresholds of [OpenAI, Theorem 3.1 and Lemma 5.4, pinned 11 December PDF](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf). The Z840 copy has SHA-256 b99aba8023154463ba36b3dbecee71ec1e15b29153bfe9ed57015be5e3622e7a.

1. The inequalities using the original body threshold after (9) follow from (2). In [§§5.3–5.5](https://arxiv.org/html/2612.17510v2#S5.SS3), the fixed contact and elimination bounds do not require the previous value of \(n_0\). In particular the elimination bound \(2^{128\cdot3^{11}}<L\) still holds. The choice of sufficiently large certificate primes **after** fixing the data of the obstruction is unchanged.
2. For the scalar and dual minima in [§5.6](https://arxiv.org/html/2612.17510v2#S5.SS6), \(4\chi L^3=4L^{-5997}<1/(2\cdot10^{12})\). Thus the logarithm of the scalar exclusions is bounded by \(\ln L+L^3\ln3+4L^3\chi h<h/10^{12}-\ln2\). If \(l\) is the number of monomials, \(l\ln l\le3L^3\ln L<2\chi h\). The value bound for the chosen polynomial at the scaled input still uses \(3L+4\chi\) below the same padding degree. The rounding margins follow from \(h>K^{100}\).
3. For [§5.7](https://arxiv.org/html/2612.17510v2#S5.SS7) take \(\delta=\chi/2,\ C=L^{100}\) as there. We have \(K\chi/2>2L+2\) and \(K(1-\chi/2)>L^3\), sufficient for the two degree losses. The bounds in powers of \(L\) for the row and label constructions remain unchanged.
4. In [§5.8](https://arxiv.org/html/2612.17510v2#S5.SS8) take \(\rho=\zeta=\chi L^{-110}\). With \(\gamma^{-1}\le L^{110}\), the inverse transfer parameter is at most \(L^{6221}\). The dimension constant is at most \(L^{6222\cdot364}\), and the other numerical constants in the threshold list are at most \(L^{6250}\), below \(M_{\rm thr}\). Thus \(B>M_{\rm thr}^{1000}\), \(K>2^{B^4}\), \(n>K,\ Q^2\mid n\) and \(H_{\rm obs}=(C+1)h>2^{X^2}\). These are the stated thresholds of Lemma 5.4. No reduction of its dimension constant is used.
5. The final polynomial and matrix estimates retain \(2\rho C<\chi/4\) and \(\chi/4-3\rho D_0-2/K>(C+1)\zeta\) using \(D_0\le C\) in the notation of that section. The label dimension ratio uses \(K^2\ln(3K^2/\rho)+\ln2<K^{20}\). The rounding and simulation margins still have \(h>2^{X^3}\). The remaining jet comparisons use the same \(\rho\) on the two sides.

These comparisons explain the proposed extension of the **relative** conclusion of Proposition 7. They do not establish its geometric or arithmetic ingredients. In particular one cannot substitute \(n_0=6000\) into the final height contradiction in that paper. The next steps use a different argument.

## 3. A factor of degree greater than the auxiliary degree

For any primitive box in the upper range choose a primitive integral irreducible factor \(G\) of \(F\) vanishing at the squared edges. If \(e=\deg G\), then \(g(X,Y)=G(X,Y,1)\) has degree \(e\) and is irreducible over \(\mathbb Q\). Indeed \(G\) cannot be the third coordinate or divisible by it. Both coefficient norms are unchanged by dehomogenizing a homogeneous form.

Apply the [univariate factor estimate from the proof of Proposition 2](https://arxiv.org/html/2612.17510v2#S3) after substituting \(X=t,\ Y=t^{L+1}\). Distinct monomials stay distinct through degree \(L\), and the degree after substitution is at most \(L(L+1)\). The integral factors have Mahler measure at least one. Hence
\[
  \ln\|g\|_1\le L(L+1)\ln 2+3\ln L+4\chi\ln D\le 5\chi\ln D,           \tag{3}
\]
by (2). The same inequality holds for \(G\).

If \(e\le k\), use \(G\) of the squared edges as an equation of degree at most \(2k\) on the surface. It cuts the surface properly since the squared-edge map is surjective over the algebraic closure. Substitution of squares preserves the coefficient sum norm. By the small-degree plane input,
\[
          \ln D < k^{10^{17}}+5 k^{4\cdot10^9}\chi \ln D .
\]
But \(48\cdot4\cdot10^9+4<b\cdot6000\), so \(10k^{4\cdot10^9}\le L^{6000}\). The coefficient of \(\ln D\) is at most one half, contrary to (2). Therefore
\[
                              \boxed{k<e\le L.}                        \tag{4}
\]
There is no height estimate on the remaining curves in this step. All we need for the search is that their irreducible equations cannot divide a nonzero polynomial of degree at most \(k\).

## 4. The list for a single supplied bound

Given the integer \(H\) of (1), set
\[
                 Y=\lfloor H^{1/2^{46}}\rfloor .
\]
It is obtained by 46 successive integer square roots. The gap \(N_0+47\le390000000000000000\) gives \(T_4(N_0)^{2^{46}}\le H\), so \(Y\ge T_4(N_0)\). Also
\[
        Y^{2^{46}}\le H < (Y+1)^{2^{46}}\le Y^{2^{47}},
        \qquad H^2\le Y^k.                                          \tag{5}
\]
Enumerate all positive edge triples through \(Y\), covering \(D\le Y\) in \(Y^3\) trials. For \(D>Y\) use §§2–3.

Enumerate the coefficient arrays of every nonzero integral polynomial \(g\) of total degree strictly between \(k\) and \(L+1\), bounded coefficientwise by \(\lfloor H^{5\chi}\rfloor\). The array count is at most
\[
                 (3H^{5\chi})^{(L+1)^2}\le Y.
\]
Indeed \(\ln3<2\chi\ln H\), \(28L^3\chi<1\), and \(\ln H/L\le\ln Y\) by (5). This includes the required \(g\) by (3). One can keep reducible entries. Discard intersections having a common polynomial factor over \(\mathbb Q\) in the steps below. Such a discard cannot remove a necessary intersection for the required irreducible array.

For each array intersect with each nonzero first partial derivative, counting the two resulting lists toward the total. This covers singular rational points of the required \(g\). For the smooth points choose \(J=L^2+1\) distinct primes in \((Y^8,Y^9]\) as in [the earlier lattice construction](cuboid_curve_cover.md#3-a-list-of-equations-and-primes-independent-of-the-box), one in each consecutive doubling interval starting at \(Y^8\). Here \(2^J\le Y\). All arrays may share this list.

For a target box put \(u=x^2/z^2,\ v=y^2/z^2\), with positive edges \(x,y,z\). For a nonzero derivative value \(g_i(u,v)\) the integer
\[
          n=z^{2e}g_i(u,v)\ne0,\qquad
          |n|\le L(L+1)^2 H^{5\chi} H^{2e}\le Y^{2+ke}<Y^{8J}
\]
is divisible by \(z^2\). At least one prime on the list avoids \(n\), so the denominator and that derivative are both units. This also covers rational targets lost at other primes through a bad denominator or a singular reduction.

## 5. One fixed lattice size for all remaining degrees

For every selected prime \(p\) enumerate the \(p^2\) affine pairs modulo \(p\). At smooth zeros use either coordinate order so that the derivative in the second coordinate is a unit. Let \((\alpha,\beta)\) be the residue and
\[
                      m=\binom{k+2}{2}.
\]
Construct the [truncated local series and congruence lattice](cuboid_curve_cover.md#4-a-polynomial-for-a-residue-class-before-knowing-any-rational-lift) using **degree \(k\)** throughout, independently of \(e\). Here are the details needed for this change.

In \((\mathbb Z/p^m)[T]/(T^m)\) solve \(g(\alpha+T,\psi(T))=0\) with \(\psi(0)\equiv\beta\bmod p\). Lift the constant term by the unit derivative, then solve one coefficient at a time by the same unit. For every lift in the disk, \(v=\psi(u-\alpha)\bmod p^m\) by the unit divided difference. For the \(m\) coefficients of a polynomial \(A\) of degree at most \(k\), impose
\[
     [T^j] A(\alpha+T,\psi(T))=0\bmod p^{m-j},\qquad 0\le j<m .
\]
These congruences have index at most \(p^{m(m+1)/2}\) in \(\mathbb Z^m\). They can be imposed by successively choosing a pivot of minimal truncated valuation, eliminating the other residues and scaling the pivot by the image order. The data of the residue and the equation suffice. No rational lift is used to choose the lattice.

By [LLL reduction, Theorem 3](https://cseweb.ucsd.edu/classes/wi24/cse206A-a/LecLLL.pdf#page=3) take a nonzero \(A\) with maximum coefficient \(B_*\) satisfying \(B_*^4\le 2^m p^{2(m+1)}\). The integer \(z^{2k}A(u,v)\) is divisible by \(p^m\). Its magnitude is at most
\[
                 m B_* H^{2k}\le m B_* Y^{k^2}<p^m.                   \tag{6}
\]
For the last inequality take fourth powers. Since \(4k^2\le8m,\ p\ge Y^8\), the fourth power is at most \(2^{5m} p^{2(m+1)+m}\). Here \(p\ge2^{16}\) and \(5m<16(m-2)\), giving the claim. Thus \(A\) vanishes exactly. By (4) it is coprime to the required \(g\). The earlier Lean lemma “exact_zero” applies with its degree argument equal to \(k+1\), using the larger allowance \(Y^{k(k+1)}\) in place of \(Y^{k^2}\).

For each retained intersection use both univariate Sylvester resultants. Each is nonzero and of degree at most \(2L^2\), with constant equations or two equations in just the same variable handled separately by coprimality. The Sylvester identity implies vanishing on every common finite point even when leading coefficients specialize to zero. Take rational roots and test their Cartesian product, at most \(4L^4\) coordinate pairs. These operations and the singular intersections are the same as in [the earlier enumeration](cuboid_curve_cover.md#5-enumeration-and-count).

Require positive \(u,v\). The three squared edge-to-body ratios are exactly
\[
                        (u,v,1)/(1+u+v).
\]
For a decision test require the three positive rational square roots and the roots of all three pair sums. Clear denominators, normalize to primitive edges and check the body bound and all diagonals. Alternatively take the [row projections](cuboid_seven_cover.md#a-sieve-stated-in-the-earlier-units) before final checking. The cost below includes three projections per trial.

## 6. Counting and limitations

| Quantity | Upper bound |
|---|---:|
| Small edge triples | \(Y^3\) |
| Coefficient arrays | \(Y\) |
| Singular trials per array | \(8L^4\le Y\) |
| Primes per array | \(L^2+1\le Y\) |
| Residue pairs per prime | \(Y^{18}\) |
| Lattice reductions per smooth residue | 2 |
| Coordinate trials per lattice | \(4L^4\le Y\) |

Consequently there are at most \(2Y^{20}\) lattice calls and at most
\[
           3\big(Y^3+Y(Y+2Y\cdot Y^{18}\cdot Y)\big)
            \le Y^{24}\le H^{24/2^{46}}=H^{3/2^{43}}
\]
projected candidate trials. This counts even the Cartesian products before the joint zero tests. It does not count every unmodified sieve survivor. The lattice, polynomial and root operations have enormous bit costs. The prime generation is finite even by trial division through \(Y^9\). No hardware feasibility estimate follows from the candidate count.

The calculation of (1) uses the interval parameter \(H\) throughout. The large-height part requires the **relative equation** with a smaller transfer threshold, not merely the numerical claim \(D\le H\). The [old six-level cover](cuboid_curve_cover.md) used a different exceptional-locus hypothesis. Its equation list was not transferred to this height.

## 7. A smaller lattice if the objective is one sixteenth

The absence of factors through degree \(2^{48}\) in §3 means we can choose a **much smaller** auxiliary degree. Here is a second count with the same two hypotheses, using more residue work and far fewer coordinates per lattice.

Set \(Z=\lfloor H^{1/512}\rfloor\). Then \(Z\ge Y\) and \(H<(Z+1)^{512}\le Z^{513}\), the last by \(Z+1\le2Z,\ Z\ge2^{512}\). Cover \(D\le Z\) by at most \(Z^3\) triples. The coefficient arrays and singular trials per array are still bounded by \(Z\). Take the same number \(J=L^2+1\le Z\) of primes, now in \((Z^{20},Z^{21}]\) by doubling. Their product exceeds the derivative numerator bound \(Z^{2+1026e}\). Thus a smooth target has an admissible prime.

For each prime keep only smooth residues. An array identically zero modulo \(p\) has none. A nonzero bivariate polynomial of total degree \(e\) has at most \(2ep\) affine zeros. Choose a nonzero coefficient in the second variable as a polynomial in the first. At most \(e\) first-coordinate values kill that coefficient, and every other specialization has at most \(e\) roots. Enumerate the \(p\) first-coordinate values and the roots of the specialized polynomials over the finite field, allowing all values for zero specializations. Thus there are at most \(2Lp\le Z^{22}\) residues to process.

Use the same local construction with auxiliary degree \(256\), giving \(m=33153\). Every necessary factor has strictly higher degree. The analogue of (6) follows from
\[
     |z^{512}A(u,v)|\le m B_* Z^{262656},\qquad
        5m+4\cdot262656<20(2m-2).
\]
Indeed after taking fourth powers it suffices to show \(2^{5m} Z^{4\cdot262656}<p^{2m-2}\). The count is now
\[
        3\big(Z^3+Z(Z+2 Z\cdot Z^{22}\cdot Z)\big)
            \le Z^{29}\le H^{29/512}< H^{1/16}.
\]
In particular the one-sixteenth objective does not require the dimension from §5. It still requires handling enormous coefficients and an enormous number of primes and residues. At these heights even a single prime in this construction cannot be stored on the Z840.

## 8. Scope of the checks

The [Lean module](../CuboidWittCover.lean) verifies the new obstruction exponents, the implication from the two explicit hypotheses “RelativeFactor” and “LowPlane” to (4), the height and floor-root inequalities, the array budget and the final \(2^{41}\)-th and sixteenth power comparisons from the item bounds. It also checks the smaller dimension, strict evaluation comparison and count in §7. “RelativeFactor” includes passage to an irreducible factor and the bound (3). The earlier imported module supplies the local substitution and integer vanishing lemmas. Lean does not prove the existence of the relative equation, the plane hypothesis, extraction of the factor, construction and reduction of the lattices or completeness of this entire algorithm.

The [Z840 replay](cuboid_witt_cover_receipt.txt) checked 72 floor examples and 268 small lattices. In 183 cases the curve degree exceeded the auxiliary degree by at least two. Exhaustive residue tests on six curves recovered all 20 bounded rational points found by separate direct enumeration. Twelve additional tests recovered squared ratios from archived two-face boxes and correctly rejected the missing square. These are tests on small inputs, not evidence that a perfect cuboid exists or that the external hypotheses are true. The arithmetic tests took 2.41 seconds wall time, 12.89 user CPU seconds and 210,948 KiB peak resident memory excluding the Lean build.

The principal review question is the change of \(n_0\) in §2. Failure of that adaptation would leave the implication from the stated relative equation and the low-degree plane estimate intact, but would remove the proposed derivation at the revised ceiling. Neither the unconditional dependence problem nor the existence problem is settled.
