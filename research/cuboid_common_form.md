# A common divisor test for the upper part of the cuboid range

The [tangent derivation argument](cuboid_tangent.md) gives a proposed quadratic degree bound on the radical of the common divisor, using only the order-one part of this test. It changes the permitted choices of elimination.

17 December 2026 (Central time) · [Lean](../CuboidCommonForm.lean) · [Toy controls](cuboid_common_form.py) · [Runner](cuboid_common_form_run.sh) · [Z840 receipt](cuboid_common_form_receipt.txt)

**Proposed further reduction, conditional and for audit.** Keep the notation and hypotheses of the [relative-equation cover](cuboid_witt_cover.md). The issue here is whether a box with \(D\ge T_4(386000000000000000)\) can exist. There is a stronger test than requiring one small equation per box. This argument needs the underlying arithmetic construction, including the partial-row adaptation in §2 below. The numerical height bound alone cannot imply it.

Write \(L=2^{33554432},\ k=2^{48},\ \chi=L^{-6000}\). For arbitrarily large primes \(p\equiv1\bmod4\), consider the elimination polynomials of [Asiryan §§5.4–5.5, version 2](https://arxiv.org/html/2612.17510v2#S5.SS5) with derivative weight at most \(3sP\), \(s=12,\ P=p^{s-1}\). Include the choices of allowable sections in his Proposition 6. Each polynomial is nonzero and homogeneous in three variables, of degree at most \(L\).

Under the stated conditions, if **any** box exists in this upper range, there must be one fixed irreducible rational form \(G\) of degree \(>k\) such that, at every sufficiently large such prime, **every** one of these elimination polynomials is divisible by \((G\bmod p)^{37}\). The same conclusion applies separately to all the distinct \(G\)'s forced by the large boxes. In particular
\[
              37\sum_{\text{distinct }G}\deg G\le L.                  \tag{1}
\]
For example, a construction at arbitrarily large primes for which the common divisor of two permissible eliminations has degree below \(37(k+1)\) would exclude this whole upper range. This is a sufficient test. I have not obtained the required eliminations. A check at finitely many small primes would not prove it. Even success would leave the lower range to be addressed.

## 1. The small equations through a point have just one necessary factor

Fix one such primitive box, write \(h=\ln D,\ X=(x^2,y^2,z^2)\), and choose the factor \(G\) of [§3 of the cover](cuboid_witt_cover.md#3-a-factor-of-degree-greater-than-the-auxiliary-degree). It is primitive, irreducible over \(\mathbb Q\), homogeneous, has degree greater than \(k\) and at most \(L\), and \(\ln\|G\|_1\le5\chi h\).

Every homogeneous integral form \(F\) of degree at most \(L\), vanishing on \(X\) with \(\ln\|F\|_\infty\le8\chi h\), is divisible by \(G\). Indeed \(\ln\|F\|_1\le9\chi h\) by the lower bound on \(h\). Suppose a nonzero such \(F\) is coprime to \(G\). Dehomogenize with the third coordinate equal to 1. Resultants in the two variables are nonzero and vanish at \(x^2/z^2,y^2/z^2\), respectively. For two polynomials in the same variable only, coprimality itself excludes a common point. Removing a power of the third coordinate from \(F\) is harmless. The Sylvester matrices give coefficient sum norms with logarithm at most
\[
                  W=2L\big(\ln(2L)+9\chi h\big).
\]
The rational root theorem bounds both reduced heights by \(e^W\). The least common multiple of their denominators is \(z^2\) by primitivity. Hence \(z^2\le e^{2W}\) and \(D^2\le3 e^{3W}\), impossible since \(h>2L^{10^{17}}\) and \(54L\chi<1/2\). This also proves uniqueness up to sign among the primitive irreducible factors obtained from the small equations. Here the resultant proof concerns actual coordinates of a single box, regardless of which small equation produced \(G\).

## 2. A partial span of rows

The following is the additional argument to check against [the short-row construction and representatives](https://arxiv.org/html/2612.17510v2#S5.SS6). Put \(l=\binom{L+3}{3}\) and \(t_0=\theta^{K L^2}\) with \(\theta=\lceil e^{h/K}\rceil\) in the parameters of the cover. Choose the scalar \(1\le\mu\le e^{h/10^{12}}\) as follows. Of the integral polynomials of total degree at most \(L\) and coefficient maximum at most \(e^{8\chi h}\), avoid zeros of those that are **not identically zero** on the line \(\mu X\). This is possible by the scalar count in §2 of the cover, using \(8\chi L^3<1/(2\cdot10^{12})\). Polynomials identically zero there are allowed. Put \(m=((\mu X)^\beta)_{|\beta|\le L}\).

In \(\Lambda=\mathbb Z m+t_0\mathbb Z^l\) let \(\lambda_i,\nu_i\) be successive Euclidean minima of this lattice and its dual. The [paired-minima argument in §5.6](https://arxiv.org/html/2612.17510v2#S5.SS6) gives \(1\le\lambda_i\nu_{l+1-i}\) and \(\prod_i\lambda_i\nu_{l+1-i}\le l^l\). Each individual product is therefore at most \(l^l\).

**Choose a gap before selecting rows.** Set \(A=2l^l\). Of the \(l+1\) disjoint intervals
\[
        (T_j,A T_j],\qquad
        T_j=t_0 e^{-6\chi h}/A^{j+1},\quad 0\le j\le l ,
\]
at least one contains no minimum \(\lambda_i\). Choose that \(T=T_j\). We have \(t_0 e^{-7\chi h}<T<t_0 e^{-6\chi h}\), since \((l+1)\ln A<\chi h\) by (2) of the cover. Take independent lattice rows of norm at most \(T\) spanning all such vectors. Write \(S\) for their rational span and \(r=\dim S\). These rows satisfy (15) of the paper. With coefficient vectors identified with polynomials I claim
\[
                S^\perp=(G)_{\le L},                         \tag{2}
\]
where the right side consists of multiples of \(G\) of total degree at most \(L\).

For one inclusion, pair a short row with the coefficient vector of any monomial multiple of \(G\) of degree at most \(L\). Its evaluation at \(\mu X\) is zero, so the pairing is divisible by \(t_0\). Its magnitude is at most \(T\|G\|_1<t_0 e^{-\chi h}\), so it vanishes exactly. This proves \((G)_{\le L}\subseteq S^\perp\), in particular \(r<l\).

For the reverse inclusion, \(\lambda_{r+1}>A T\) gives \(\nu_{l-r}<1/(2T)\). The corresponding \(l-r\) independent dual vectors annihilate all chosen rows since their pairings are integers of magnitude less than one.

The dual is \(t_0^{-1}\{w\in\mathbb Z^l:w\cdot m=0\bmod t_0\}\). The \(l-r\) numerator vectors just obtained have norm \(<e^{8\chi h}\) and span \(S^\perp\). Their integer evaluations have magnitude below \(t_0\) since \(l e^{(3L+8\chi)h}<t_0\). They therefore vanish at \(\mu X\). By the scalar choice, each homogeneous component vanishes at \(X\). Section 1 gives divisibility of each component by \(G\), proving (2). In particular the rank defect is exactly \(\binom{L-\deg G+3}{3}\). The use of \(8\chi\) here only enlarges the family controlled by the scalar choice for this argument. It does not replace \(4\chi\) in the hypothesis that produced \(G\). No reduction modulo a prime has been made at this step.

## 3. Which obstruction hypothesis is required

Here is the precise additional implication used. Fix the integer and rational data above including a choice of independent short rows. For all sufficiently large \(p\equiv1\bmod4\), every admissible elimination with the degree and energy allowances of equation (14) of [Asiryan §5.5](https://arxiv.org/html/2612.17510v2#S5.SS5), including derivative weights up to \(6sP\), must have coefficient vector annihilated by these rows modulo \(p\). We need this only for the original eliminations and the differentiated identities in §4.

The proposed justification uses the contradiction construction of [§§5.7–5.8](https://arxiv.org/html/2612.17510v2#S5.SS7). The original full rank is used to find a row that pairs nontrivially with the elimination coefficient vector. If such a pairing already exists, use that row directly. One may pad the list of rows with zeros using \(u=0,\ w'_\beta=0\) in (15). Only the equalities of the label construction, the row bounds, and the existence of one successful pairing are needed there. If one of the allowed derivatives is already nonzero at the target, the first alternative in the representatives construction does not need a pairing. Otherwise use the second alternative with \(V_0=\sum\lambda_\beta v_\beta\). The label and row data precede \(p\), while the pairing coefficients, section and certificate may vary with \(p\). The same dimension and height upper bounds apply.

If this were successful for arbitrarily large such primes, the four conditions of [OpenAI Theorem 3.1, especially (iv), pinned 11 December version](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf) would hold with fixed target and helpers, contradicting the obstruction. This explains the quantifier “every sufficiently large prime”. This partial-row use of the obstruction is a proposed adaptation, not a theorem quoted from the paper. If it fails, the common divisor conclusion here does not follow. The separate search count in the cover does not use this adaptation.

## 4. The spare derivative order

Track the construction of (14) before the final relaxation. The simultaneous elimination at length \(s\) gives a nonzero homogeneous \(B_{\rm el}\) in the three \(P\)-th powers of the base coordinates. Its right side uses invariant derivatives of \(f_p\) through weight **\(3sP\)**. In the denominator restoration the coefficients extracted from multiplication by the third Witt vector have exactly the weight of the increment being extracted. Multiplication by the base-slot clearing power does not change the order of the derivative of \(f_p\). The allowance used for the translated contact estimates is **\(6sP\)**. See [§5.5, Frobenius descent and restoration](https://arxiv.org/html/2612.17510v2#S5.SS5).

Translate the polynomial identity by Witt increments and extract the coefficient with exponent \(P I\) in the base increments and zero in all other slots, for every three-index \(I\) of total order at most \(3s=36\). On the left the base addition law and Frobenius give
\[
                  (\partial^{[I]}B_{\rm el})(X_0^P)
\]
with the ordinary Hasse derivative. On the right the product rule and associativity of Witt addition use derivatives of \(f_p\) through weight at most \(3sP+|I|P\le6sP\). The multiplier degrees do not increase by weighted homogeneity. For energy, assigning the usual slot weights times slot depth, the substitution for slot \(i\) uses only slots of depth at most \(i\) and has total weight \(p^i\). Extracting increments cannot increase the multiplier energy in the retained variables. Thus the same representative allowances apply. A zero left polynomial requires no argument.

By §3 all these coefficient vectors annihilate \(S\) modulo \(p\). For all but finitely many primes a fixed integral basis matrix for \(S\) has its characteristic-zero rank. Likewise the rational containment (2) persists over \(\overline{\mathbb F}_p\), by clearing the denominators of the basis change and retaining a nonzero maximal minor. Hence \(G\bmod p\) divides each of the derivatives including order zero.

The reduction of \(G\) is squarefree for all sufficiently large primes. One elementary way to see this is to make an integral invertible linear change so the coefficient of the pure top power of one variable is a nonzero integer. Over the field of fractions of the other two variables its resultant with its derivative is nonzero in characteristic zero. Avoiding the primes that annihilate this resultant polynomial or that top coefficient proves the assertion. On each geometric irreducible factor of \(G\bmod p\), choose a partial derivative of the factor not identically zero there. If its multiplicity in \(B_{\rm el}\) were \(m\le36\), the order \(m\) Hasse derivative in that direction would be nonzero at its generic point, a contradiction. Thus the multiplicity is at least 37.

For any finite collection of such boxes the same large primes work simultaneously, since the union of finitely many exceptional sets is finite. Their distinct primitive irreducible factors remain pairwise coprime for large primes by the same leading-coefficient and resultant argument. A single allowable \(f_p\) from [Proposition 6](https://arxiv.org/html/2612.17510v2#S4.SS3) and its simultaneous elimination are independent of the box. Their degree bound therefore proves (1) first for every finite subcollection and then for the whole set.

## 5. A larger multiplicity if the translation range is extended

This variant needs an additional check beyond the order-37 argument. In [§5.4](https://arxiv.org/html/2612.17510v2#S5.SS4) put \(R=70\,000\,000\,000\) and allow the derivatives of \(f_p\) through \((36+R)P\). The independent discrepancy expansion still stops at \(P\). The combined cost after rescaling and then undoing the scaling is at most
\[
  (s+2)(36+R+1)P=980\,000\,000\,518P<10^{12}P=tP .
\]
This keeps each prescribed divisibility \(b_{\nu j}=2rk_{\nu j}-t\) of that paper, with \(r=64\cdot10^{15}\) in its notation. The original elimination still uses at most \(36P\). We apply the additional derivatives after it.

In [§5.7](https://arxiv.org/html/2612.17510v2#S5.SS7) the energy bounds on differentiated \(f_p\) and on the multipliers, as well as the separate degree bounds, use that invariant differentiation does not increase them. This holds regardless of the order, by the same increment argument as in §4. The \(35rP\) degree estimate before digit substitution uses the degree \(<7rP\) and substitutions of ordinary degree at most five. The discrepancy terms beyond weight \(P\) still vanish on the required jets. Thus (17) and the rest of the representative estimates appear unchanged. The number of summands in the representation does not enter the degree or energy. Subject to this extension of the translation and representative arguments, the common multiplicity in (1) rises from \(37\) to \(R+1=70\,000\,000\,001\). This still leaves a large gap to \(L\). None of the candidate counts use this extension or the partial span argument.

## 6. What to try and what was checked

The next target is the common high-multiplicity part of the admissible elimination polynomials. Vary the independent minors in the last-slot elimination, the Frobenius components retained at the next step, and the initial sections. A common component that is forced only by denominator clearing is a coordinate line, too small to be \(G\). It would suffice to show that no other common component has enough degree and multiplicity. The choices may depend on the prime, and success at arbitrarily large primes is essential.

The [Lean module](../CuboidCommonForm.lean) proves individual minimum product bounds, a dual inequality, the determinant implication from a nonzero modular kernel including an extension field, vanishing of a fixed square minor from unbounded primes, the exact vanishing of one row pairing given the size and evaluation hypotheses, and order and degree arithmetic for both versions. These are supporting facts. It does not formalize the threshold selection, geometric argument, partial-row obstruction, or Hasse extraction on Witt vectors. The [Z840 tests](cuboid_common_form_receipt.txt) checked two simultaneous contact orders on two toy curves over the rationals and four finite fields. They also checked 703 bivariate Hasse derivatives through order 36 on a multiple of a 37th power, with a failing 36th-power control. No actual Witt section at the required scale was computed. The tests at order 36 do not simulate order \(R\).
