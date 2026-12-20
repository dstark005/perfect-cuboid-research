# A conditional search smaller than the dependent-pair target

**Newer conditional range.** The [length-twelve construction](cuboid_witt_bound.md) gives a smaller overall search even by crude triple enumeration. The equation list below uses the earlier geometric hypotheses and does not automatically transfer to that smaller ceiling.

16 December 2026 · [Lean](../CuboidCurveCover.lean) · [Local search in Sage](cuboid_curve_cover.py) · [Runner](cuboid_curve_run.sh) · [Z840 record](cuboid_curve_receipt.txt) · [Height argument](cuboid_explicit_cutoff.md)

**Result for review.** Assume the geometric and height inputs of the [explicit cutoff argument](cuboid_explicit_cutoff.md), including the surface exception statement with its degree and coefficient limits. Use exactly its integers \(L=T_5(590490000000000000000)\) and \(U\), where \(T_0(n)=n,\ T_{i+1}(n)=2^{T_i(n)}\). There is a search covering every primitive perfect cuboid, including those with three independent cosine pairs, with at most
\[
             \boxed{Y^{24}=U^{24/L}< U^{1/29}}
\]
candidate trials, even allowing three row projections per trial. Here \(Y^L=U\) exactly. A trial is a small integer edge triple or a pair of rational coordinates proposed by two univariate resultants. The count includes false positives, repeated trials and coordinate pairs tested before imposing the two equations together. The construction also bounds the number of lattice reductions by \(2Y^{20}\). It needs no elliptic rank computations.

This is a **conditional replacement search**. The mere inequality \(D\le U\) would not justify it. It uses the small equations supplied in the proof of that inequality and keeps the degree of the relevant factor when applying the plane height estimate. It does not establish that one pair is dependent. The [unconditional interval count](cuboid_moment_cover.md) remains available at arbitrary body limit \(H\). The [dependent-pair count](cuboid_norm_descent.md) remains \(48H^{1/29}\) at any \(H\) under its own hypothesis.

**Practical limit.** \(Y\) still has six levels of exponentiation. Already \(\log_2 Y\ge L^{4\cdot10^{16}-1}\). Even a single prime used below is too large for the Z840 to store. No search of the full range was run. There is no existence or nonexistence conclusion.

## 1. Keep the degree of one factor

Use positive integral edges \(a,b,d\), body \(D\), and \(r^2=a^2+b^2\). Write
\[
                  u=a/r,\qquad v=d/r .
\]
They are the two independent coordinates of the first chart in the height note. Every positive box belongs to the intersection of its three charts. As in the [surface argument](cuboid_explicit_cutoff.md#size-and-height-checks), either
\[
         \ln D\le 32L^2
         \quad\text{or}\quad
         F(u,v)=0,\qquad 0\ne F\in\mathbb Z[X,Z],\quad
         \deg F\le L,\quad \|F\|_1\le 2^L.                                \tag{1}
\]
This is the precise extra input about the exceptional locus. It is the form of hypothesis V described in [Sarsam, §2.2](https://hexagonmath.org/pdf/2612.01758v1#page=3), applied with the local six-generator charts. The mathematical application of the geometric results is outside this project's Lean proof.

In the second case take a primitive rational irreducible factor \(G\) through the point. Write \(e=\deg G\), so \(1\le e\le L\). Use the original \(R,W\) of the [height note](cuboid_explicit_cutoff.md#exact-integer-to-be-used-as-the-inclusive-ceiling), unchanged even for small factors. Define
\[
\begin{aligned}
 M_e&=(240e)^{2\cdot10^9}(1+W)+(240e)^{4\cdot10^{16}},\\
 H_e&=\max\{W,M_e,2R(W+6R+10)\},\\
 J_e&=\max\{64L^2,3H_e\}.
\end{aligned}
\]

**Key refinement.** Each of the three reduced edge denominators has logarithm at most \(H_e\) in the exceptional case. To verify this, homogenize \(F\) and \(G\) with \(r\). The section by \(G\) on the degree-16 surface is a proper curve section, since \(u,v\) are algebraically independent. Its geometric components have degree at most \(16e\), by the degree of the complete intersection. Choose a component through the lifted point. It is also a component of the section by \(F\), since the latter is pure of dimension one and contains the former.

For a given edge use the separating projection and the elimination matrix for the **full** \(F\). This retains the coefficient bound \(W\), including when \(G\) has coefficients larger than those of \(F\). Apply [Sarsam, Lemmas 6–8 and Proposition 9](https://hexagonmath.org/pdf/2612.01758v1#page=9) to the chosen component.

* If the projected edge is constant, the rational height bound is \(W\). If the rational irreducible image factor splits geometrically, the rational point is a common zero of that factor and its derivative in the second coordinate. The resultant bound is \(2R(W+6R+10)\), including degree drops.
* In the remaining case, the absolutely irreducible factor is the equation of the image of the chosen component. The projection has no base point, and a generic line in the target pulls back to a hyperplane. Consequently its image has degree at most \(16e\). Birationality of the projection on this component and the low-genus exclusion S give genus at least two. The plane height input [M, equation (3)](https://hexagonmath.org/pdf/2612.01758v1#page=3) therefore gives \(M_e\), including at a singular image point.

This uses the projection only to bound height. The algorithm below operates on \(G(u,v)=0\) directly. It does not have to compute a separating projection.

For the three denominators \(q_i\), the [old primitive scale proof](../CuboidExplicitCutoff.lean) gives \(D^2\mid q_1q_2q_3\). Thus \(D^2\le 3^{J_e}\). This is also true with \(e=1\) in the small alternative of (1).

## 2. The same scale works for every degree

The [Lean proof](../CuboidCurveCover.lean) gives
\[
      L J_e\le 3eM_L,\qquad J_L=3M_L,\qquad 2L\mid 3M_L.                \tag{2}
\]
Indeed \(Le^n\le eL^n\) for \(n\ge1\). This controls the two powers of \(M_e\). The other terms, even after multiplying by \(L\), fit below \(3M_L\) by \(R\le L^{12}\) and the first power in \(M_L\). For the last divisibility each power of \(240L\) has a factor \(2L\).

Set \(Y=3^{3M_L/(2L)}\). The square root and floor in the original definition of \(U\) are now exact. From (2),
\[
                U=Y^L,\qquad \boxed{D\le Y^e}.                          \tag{3}
\]
Since \(M_L\ge L^{4\cdot10^{16}}\), \(Y\ge2^{L^{4\cdot10^{16}-1}}\). Only much weaker inequalities such as \(2^{L^7}\le Y\) will be needed.

Enumerate triples \(1\le a,b,d\le Y\) once for the small alternative and for every linear factor. That costs at most \(Y^3\) trials. It leaves \(2\le e\le L\).

## 3. A list of equations and primes independent of the box

We can enumerate a superset of all \(G\) without factoring even one \(F\). Substitute \(X=t,\ Z=t^{L+1}\). The exponents of the monomials are distinct for total degree at most \(L\), and divisibility holds over the integers by Gauss's lemma. The resulting polynomial from \(F\) has degree at most \(L(L+2)\), leading coefficient of magnitude at most \(2^L\) and roots bounded by \(1+2^L\). Expanding its integral divisor using those roots gives
\[
              \|G\|_\infty\le 2^L(2+2^L)^{L(L+2)}\le 2^{L^4}.
\]
Enumerate all integer polynomials of degrees 2 through \(L\) with this coefficient bound. Even including the unwanted entries there are at most \(2^{(L^4+2)(L+1)^2}\le Y\) arrays. Discard a proposed intersection whenever the two polynomials have a common component. For a required irreducible \(G\) this cannot discard its intersection with a nonzero polynomial of lower degree.

For each \(G\), first intersect with each nonzero partial derivative, subject to that discard rule. This covers all singular rational points on the required \(G\). At least one partial derivative is nonzero in characteristic zero.

Choose \(J=L^2+1\) distinct primes in \((Y^8,Y^9]\). For instance take one by Bertrand's postulate between \(2^iY^8\) and \(2^{i+1}Y^8\) for \(0\le i<J\). Here \(2^J\le Y\). The same list works for every polynomial. A smooth rational target \((a/r,d/r)\) has some nonzero partial derivative \(G_i\) there. The integer
\[
         n=r^e G_i(a/r,d/r)\ne0,\qquad
         |n|\le L(L+1)^2 2^{L^4} D^e\le Y^{1+e^2}<Y^{8J}
\]
is divisible by \(r\), because \(\deg G_i\le e-1\). The product of all selected primes is larger than \(|n|\). Thus at least one gives a unit denominator and a nonzero partial derivative modulo that prime. This reasoning also handles bad reduction at individual primes and arbitrarily large denominators.

## 4. A polynomial for a residue class, before knowing any rational lift

For each chosen prime \(p\), loop over the \(p^2\) possible affine residue pairs. Keep smooth zeros of \(G\). Interchange the coordinates if necessary so \(G_Z(\alpha,\beta)\ne0\bmod p\). Allow two chart choices in the count. Put
\[
           k=e-1,\qquad m=\binom{k+2}{2}=e(e+1)/2.
\]
The idea is to impose high divisibility on a polynomial in the \(m\) monomials of degree at most \(k\). This is a constructive use of the local expansion behind the [determinant method](https://arxiv.org/abs/math/0405392). The coefficient vector is obtained from the residue and equation alone.

In \((\mathbb Z/p^m)[T]/(T^m)\), construct \(\psi(T)\) with
\[
           G(\alpha+T,\psi(T))=0,\qquad \psi(0)=\beta\bmod p.
\]
First lift the constant term one power of \(p\) at a time. Having filled degrees below \(j\), the coefficient of \(T^j\) depends linearly on the new coefficient with multiplier \(G_Z(\alpha,\psi(0))\), a unit. This determines the polynomial recursively. For a rational lift in the residue disk, put \(t=u-\alpha\) modulo \(p^m\). As \(p\mid t\), one has \(t^m=0\) there. Now \(v=\psi(t)\) modulo \(p^m\). Indeed the divided difference in \(Z\) between these roots reduces to the nonzero derivative, so their difference vanishes.

For any integer polynomial \(A\) of degree at most \(k\), require
\[
       [T^j]A(\alpha+T,\psi(T))=0\bmod p^{m-j},\qquad 0\le j<m.         \tag{4}
\]
These are linear congruences on its \(m\) coefficients. Their solution lattice contains \(p^m\mathbb Z^m\) and has index at most \(p^{m(m+1)/2}\) by the size of the target group. One can impose each congruence on a current basis by pivoting on a coefficient of minimum truncated valuation, eliminating the other entries modulo the prescribed power, and multiplying the pivot row by the order of that image. The [implementation](cuboid_curve_cover.py) checks both the resulting determinant and all congruences.

By [LLL basis reduction, Theorem 3](https://cseweb.ucsd.edu/classes/wi24/cse206A-a/LecLLL.pdf#page=3) with parameter \(3/4\), obtain a nonzero polynomial \(A\) with maximum coefficient magnitude \(B\) satisfying
\[
           B\le 2^{(m-1)/4}p^{(m+1)/2}.
\]
The implementation checks the slightly weaker \(B^4\le 2^m p^{2(m+1)}\) exactly. The evaluation \(r^k A(a/r,d/r)\) is an integer divisible by \(p^m\) by (4), since the denominator is a unit at \(p\). Its magnitude is at most
\[
       mB D^k\le mB Y^{e(e-1)} < p^m.                                 \tag{5}
\]
For the strict inequality take fourth powers. As \(4e(e-1)\le8m\) and \(Y^8\le p\), the fourth power is at most \(2^{5m}p^{2(m+1)+m}\), using \(m\le2^m\). Because \(m\ge3\) and \(p\ge2^{16}\), \(2^{5m}<p^{m-2}\). Thus the evaluation is zero over the integers. All rational lifts of the stated height in this disk belong to \(G=A=0\). No global good-reduction or rank condition has been used.

## 5. Enumeration and count

For each retained intersection of \(G\) with \(A\) or a partial derivative, eliminate each variable separately by the Sylvester resultant. If one polynomial is a nonzero constant there are no points. If both polynomials depend only on the same one variable, coprimality excludes all common roots. Otherwise the corresponding resultants are nonzero by coprimality. Each has degree at most \(2L^2\), since the matrix has at most \(2L\) rows and entries of degree at most \(L\). An actual common finite zero annihilates each resultant even if degrees drop there. This also follows by evaluating the Sylvester linear combinations at that zero. Compute the rational roots and try their Cartesian product, at most \(4L^4\) pairs. Check both original equations on each trial.

A pair determines the remaining positive lengths divided by \(r\) through the squares
\[
        1-u^2,\qquad 1+v^2,\qquad u^2+v^2,\qquad 1-u^2+v^2
\]
for \(b,D\) and the other two faces. Require \(0<u<1,\ v>0\) and rational positive roots. Clearing denominators and dividing by the edge gcd gives a unique primitive ordered box. These are all four original conditions. The [normalization proof](../CuboidFiniteness.lean) gives uniqueness of the primitive scale.

For a sieve in the earlier units one may stop before checking all four squares. For each low triple or candidate \((u,v)\), form the three squared edge-to-body ratios. In the latter case they are \(u^2,1-u^2,v^2\) divided by \(1+v^2\). Apply the [three-row projection](cuboid_seven_cover.md#a-sieve-stated-in-the-earlier-units) to these values and intersect with any earlier necessary tests. Thus the factor of three covers the projected reduced ratio and square-class triples as well. Extracting a squarefree representative is optional for the decision algorithm. The count of projected triples does not estimate the bit cost of integer factorization.

| Part of the enumeration | Upper bound |
|---|---:|
| Low edge triples | \(Y^3\) |
| Coefficient arrays | \(Y\) |
| Singular trials per array, both derivatives | \(8L^4\le Y\) |
| Primes per array | \(L^2+1\le Y\) |
| Residue pairs per prime | \(Y^{18}\) |
| Lattices per smooth pair | 2 |
| Coordinate trials per lattice | \(4L^4\le Y\) |

Hence the number of projected records, including trials later rejected, is bounded by
\[
        3\big[Y^3+Y(Y+2Y\cdot Y^{18}\cdot Y)\big]\le Y^{24}.
\]
For \(L>696=24\cdot29\), this is less than \(U^{1/29}\). It covers a different set of records from the elliptic-pair searches, with the same objective of covering every genuine solution. It places no new bound on false positives of an earlier program run without the new condition.

All loops are finite and specified without prior knowledge of a box. Even trial division for prime generation across integers through \(Y^9\) takes at most \(Y^{18}\) divisibility tests. There are at most \(2Y^{20}\) lattice calls, with dimension at most \(L(L+1)/2\), and each can be processed separately. The congruence basis has polynomial bit length in \(L,\log Y\). Each of at most \(m\) pivot steps adds at most \(O(m\log p)\) bits to an entry. Exact lattice reduction, resultant computation and univariate rational root extraction can use polynomial-time algorithms in the corresponding input lengths. This is not a wall-clock, disk or peak-memory estimate for a full calculation. In particular, the huge integers and matrix dimensions defeat direct execution even if no candidate list is stored.

## 6. Verification and open issues

The [Lean module](../CuboidCurveCover.lean) imports the old cutoff definitions. It proves (2), exact extraction of the \(L\)-th root of the old integer bound, and the body estimate from the explicit per-point height hypothesis. It checks unit cancellation, divisibility after truncated substitution, the strict size gap and integer vanishing given a substitution certificate and short-vector bound. It also proves a good-prime lemma, uniqueness of the positive chart roots, the final count inequality from the item bounds and the exponent comparison. The geometry, the production of a factor through the point, series and lattice construction, LLL theorem, elimination and assembly of the global search remain written mathematics. No end-to-end Lean proof of the cover or of the height hypotheses is claimed.

The [Z840 record](cuboid_curve_receipt.txt) reports exact tests on five small plane curves, including smooth curves, a cusp and a node. The full affine residue enumeration recovered the same 37 bounded rational points as independent direct loops over common-denominator triples, summed over the five curves. Two further tests use primes that lose a rational point through a bad denominator or a zero gradient, then recover it at a good prime. Twelve graph curves were constructed through data from separate two-face controls to test recovery up to degree six. All 98 archived two-face boxes failed full decoding as expected. These are controls for the algorithm. None is a known exceptional curve containing a positive perfect cuboid.

In all there were 373 lattice reductions, maximum dimension 21. The Sage tests took 4.45 seconds elapsed, 14.88 seconds user CPU and 210,388 KiB peak resident memory, excluding the Lean build. The small runs checked (5) directly on each retained disk, allowing small primes. They do not extrapolate to the tower. Reproduce with the [runner](cuboid_curve_run.sh) in the Z840 project. No completed rank or denominator interval was repeated.

The immediate review points are the use of a component of the small factor inside the full projection, the assumption (1), and the guarantee that the lattice can be constructed without access to any rational lift. The largest cost remaining in the exponent is \(M_L/L\). Further reductions should target the height input itself or prove that the exceptional equations capable of meeting a strict box have much smaller degree. The three-pair dependence question and the existence problem remain open.
