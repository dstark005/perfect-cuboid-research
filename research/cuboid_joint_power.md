# Counting the degree and the multiplicities in the same slices

18 December 2026 · [Lean](CuboidJointPower.lean) · [exact controls](cuboid_joint_power.py) · [runner](cuboid_joint_power_run.sh) · [Z840 receipt](cuboid_joint_power_receipt.txt)

**Proposal for independent checking.** I can replace two large factors in the [global power argument](cuboid_global_power.md) by a single estimate. Each projected curve is charged once per intersection with a generic line, with its own multiplicity. The finite-length upper bound applies to the sum of these charges. On homogenizing the two-vector chart there is also a boundary where one direction cannot be translated. There, ordinary powers of the boundary variable supply the missing factor in the count.

For \(T_0(a)=a,\ T_{j+1}(a)=2^{T_j(a)}\) these are my revised **conditional** bounds for the primitive body diagonal \(D\). The four sets of geometric inputs are those of [the previous parameter table](cuboid_global_power.md#7-cuboid-parameters-and-arithmetic-scope).

| Input | Earlier one-prime bound | Full cone method | Proposed here | Degree bits \(b\) |
|---|---:|---:|---:|---:|
| Length 12, original section | \(T_3(21\,000\,128)\) | \(T_3(7704)\) | \(T_3(3308)\) | 1590 |
| Length 11 with extra conics | \(T_3(3\,900\,128)\) | \(T_3(4208)\) | \(T_3(1856)\) | 864 |
| Length 12, smaller section and sign square | — | \(T_3(3826)\) | \(T_3(1694)\) | 783 |
| Length 11, smaller section, conics and sign square | — | \(T_3(3460)\) | \(T_3(1544)\) | 708 |

The **first row** is the main test. All rows require a section for the prime actually obtained, the two-step arithmetic application and the plane height and curve classification inputs. They are new deductions to check, including the arguments in §§1–5 below. Lean checks several implications, with their hypotheses, as described in §7. No row implies a practical search, nonexistence or the dependence of any cosine pair. Each would cover the case in which all three pairs are independent.

## 1. Homogenizing the chart without translating the denominator

Work over \(k=\overline{\mathbf F}_p\) for the one prime from [the arithmetic argument](cuboid_prime.md). Put \(P=p^{n-1}\). Let \(f\) be the nonzero section of weight \(uP\) on the three length-\(n\) Witt vectors. Use its action by units and the homogeneous translation rules in [Asiryan v2 §§5.4–5.5](https://arxiv.org/html/2612.17510v2#S5.SS5). On the chart of third vector 1 write \(F(X,Y)=f(X,Y,1)\). It is nonzero by the unit action on a dense open. Introduce a single letter \(z\) of weight 1. Work with the homogeneous polynomial
\[
            F^*(X,Y,z)=f(X,Y,[z])=z^{uP} F([z]^{-1}X,[z]^{-1}Y)
\]
where \([z]=(z,0,\ldots,0)\). Both formulas agree on \(z\ne0\), so this is weighted homogenization. Define \(I_a\) by coefficients through weight \(a\) of the translations of \(F^*\) in \(X,Y\) alone. Each coefficient is homogeneous. A generator of \(I_a\) translated through further weight \(d\) gives coefficients in \(I_{a+d}\). The variable \(z\) is fixed throughout.

Take
\[
 N=2n+1,\quad s=N+3,\quad b_0=3nP,\qquad
 b_c=b_0+c(P-1),\qquad
 M_c=\begin{cases}2^{2n}&c\le 2n,\\0&c>2n.\end{cases}
\]
The only initial projection input is that the zero set of \(I_{b_0}\) on \(z=1\) projects into a proper subset of the base plane \((X_0,Y_0)\). The old simultaneous shortening in §5.5 suffices. Its very large degree only enters the condition on \(p\).

Define
\[
 E_0=0,\qquad
 E_c=sE_{c-1}+(1+2M_c)(su)^c+1.                                      \tag{1}
\]
My claim is that there is a nonzero homogeneous form \(H_c(X_0,Y_0,z)\) of degree \(\le E_c\) such that \(H_c^P\in I_{b_c}\) locally at **every prime of height at most \(c\)**. This is automatic at \(c=0\) with \(H_0=1\). At \(c=N\) it gives global polynomial membership, including all points over the zero base.

## 2. Local cost of one more factor

Write \(H=H_{c-1}\), \(I=I_{b_{c-1}}\), \(J'=I_{b_c}\) and let \(\mathfrak p\) have height \(c\). It suffices to consider primes containing \(J'\) where \(H^P\notin I_{\mathfrak p}\). These are among the minimal primes of \((I:H^P)\), because of the preceding induction step. There are only finitely many, all homogeneous. Indeed the ideal is homogeneous and its irreducible components are preserved by the connected group of weighted scalar dilations.

In the local ring \(R\), choose \(h=p^e\) arbitrarily large with \(p\) fixed. Use
\[
 Q_h=R/I^{sh}R,\quad D_h=H^{Psh}Q_h,\qquad B_h=R/(J')^{[h]}R .
\]
The exponent \(sh\) means an ordinary power. The brackets mean the ideal of \(h\)-th powers. At every proper generalization \(H^P\) already belongs to \(I\), so \(D_h\) has finite length. With the choices of free coordinates and transverse set \(J\) of [the global lemma, §§2–4](cuboid_global_power.md#2-the-length-upper-bound-including-embedded-points), the following three facts apply.

1. For a finite set of distinct height-\(c\) primes in the same polynomial ring using the same \(J\), with the same lower ideal \(I\) of generator weights \(\le uP\), the length bound holds **jointly**:
\[
           w_J\sum_i\ell(D_{h,i})\le {sh uP+C+c\choose c}.           \tag{2}
\]
Pass to the common generic fiber on the free coordinates. The primes are distinct there by contraction. Extend the field and choose one point over each, all distinct. Their residue extensions before base change are separable by the choice of free differentials. Substitute the powers \(w_j\) in the remaining coordinates, multiplying all lengths by \(w_J=\prod_{j\in J} w_j\). Homogenize the generators of this one restricted ideal to degree \(uP\). In the proof by the bigraded Rees resolution the skyscraper subsheaves at these points form a direct sum. Thus one space of forms of degree \(sh uP+C\) bounds their **total** length. The intercept can depend on the common slice and the fixed prime, independently of \(h\).
2. The translated map from \(Q_h\) to the ring of increments of weight \(<hP\) over \(B_h\) exists. Fewer than \(h\) factors of a surviving term can have weight at least \(P\), and \((J')^{(s-1)h}\subseteq (J')^{[h]}\) for large \(h\), as proved by reduction of the generator algebra in [§3](cuboid_global_power.md#3-from-ordinary-powers-to-frobenius-powers). This works with any of the smaller ambient dimensions here. Frobenius also detects nonmembership in \(J'\) by survival of the \(h\)-th power modulo \((J')^{[h]}\).
3. Use transverse increments only. Reduction modulo the local maximal ideal surjects onto the truncated ring \(T_h\) over the residue field. The reason is the invertible conormal minor of §4 of the global lemma, followed by lifting through the nilpotent augmentation. Any subset of the transverse columns works as well, since the corresponding minor has full column rank. With all \(c\) directions, \(c!w_J\ell(T_h)\ge(hP)^c\).

Here is the required variant of the layer count. Let \(v=H^{Psh}\) and let \(U\) have constant image under translation and zero residual image in \(T_h\). Both \(v\) and its image are constant in the increments, by Frobenius. If \(vU^j\) survives in \(B_h\) for \(0\le j<m\), then
\[
                            m\ell(T_h)\le\ell(D_h).                     \tag{3}
\]
Indeed each successive quotient of \(vU^j Q_h\) by \(vU^{j+1}Q_h\) surjects onto \(T_h\) by sending \(vU^j x\) to the residual translation of \(x\). A coefficient with nonzero residue is a unit in \(B_h\), so it cannot be killed by the surviving constant \(vU^j\). This proves well-definedness. No relation between the two different multipliers \(v\) and \(U\) is needed.

## 3. Affine primes and the joint cost of curves

For primes with \(z\notin\mathfrak p\), pass to \(z=1\). To see the validity of this passage, invert \(z\), rescale each letter of weight \(w\) by \(z^{-w}\), and use homogeneity. A homogeneous ideal there is extended from its dehomogenization by a Laurent variable. The same holds for the homogeneous prime. Height is preserved and the map on the corresponding local rings is faithfully flat. Proper generalizations of the affine prime also extend to proper generalizations on the cone. The translation coefficients on this chart are precisely those for \(F\).

Let \(W_i\) be the resulting affine varieties, and \(g_i\) an equation of the closure of the base projection if it is a curve, or a line through the image if it is a point. Set \(d_i=\deg g_i\). These are the only possibilities by the projection input. Let \(m_i\) be the first nonnegative integer for which
\[
                         H^{Ps}g_i^{P m_i}\in J'_{\mathfrak p_i}      \tag{4}
\]
in the dehomogenized local ring. Temporarily truncate the first success index at \((su)^c+1\), using this value also if there is no success. Then all smaller exponents fail. I obtain
\[
            \sum_i d_i m_i
            \le \left({2n\choose c}+{2n-1\choose c}\right)(su)^c
            \le 2M_c(su)^c.                                          \tag{5}
\]
In fact the truncation is never reached, as each copy of any single \(m_i\) belongs to a group of total at most \((su)^c\).

For point images use the \(2n\)-dimensional affine space directly, with one copy per prime. For curves choose **one common linear coordinate** \(l\) of the plane, so projection to \(l\) has degree \(d_i\) and is separable for every reduced image curve. Avoid the finitely many directions at infinity and the directions along which the plane equation has identically zero derivative. At least one partial derivative of each irreducible equation is nonzero over the perfect field. The change on base slots can be over \(k\) itself. Keep the other slots untouched and impose zero increment of \(l\). On a fiber the remaining increment differential is lower unitriangular, by conjugating the weight-one identity block and retaining the original higher slots. Only ambient coefficient equations restricted to the fiber are used.

Pass to \(k(l)\), then to its algebraic closure. Each selected \(W_i\) supplies **at least \(d_i\) distinct primes of height \(c\)** in \(2n-1\) variables, one over each of its distinct geometric image points. Indeed localization at the nonzero polynomials in \(l\) preserves height here, and the image curve's function field is a separable extension of degree \(d_i\). After extending scalars its product of fields splits the generic fiber into \(d_i\) nonempty parts. Choose a minimal prime in each part. The extension of the ambient ring is flat and integral, so these primes contract to the original generic prime by going down, and have the same height by going down and incomparability. Distinct original primes remain distinct by contraction. See also [base change of components](https://stacks.math.columbia.edu/tag/04KW) and [faithful flatness of flat local maps](https://stacks.math.columbia.edu/tag/00HR).

Crucially, (4) still fails at every earlier exponent in each of those local rings, by faithful flatness. Proper generalizations contract to proper generalizations by incomparability, so \(D_h\) still has finite length there. The extension from the projected curve to \(W_i\) itself may be inseparable. We choose transverse columns on the reduced component **after** base change and keep the full extended ideals for testing (4). We do not replace those ideals by their radicals.

For points and curves separately group these primes by their new transverse sets \(J\), with at most the two binomial counts in (5). Use \(U=g_i^{Ph}\) in (3), whose translated image is constant since the increments have weight \(<Ph\). Each failure of (4) supplies a surviving multiplier after Frobenius, giving \(m_i\) layers at that prime. In one group (2) and (3) yield
\[
                \left(\sum_{\rm copies}m_i\right)(hP)^c
                          \le (shuP+C+c)^c.
\]
Let \(h=p^e\) tend to infinity, simultaneously for the finite group. The sum is at most \((su)^c\), proving the claim about truncation and (5). This argument uses the large \(h\) only inside the ideal calculation. It does not change the arithmetic prime, section or final degree.

## 4. Primes over the boundary

At a prime containing \(z\) the set \(J\) includes \(z\), since its differential on the prime variety is zero. For the transversal test, first adjoin a formal translation of \(z\) by an independent variable, solely to see the invertible conormal minor. Then omit its column. The \(c-1\) remaining directions still give a surjection as in §2. Since \(w_z=1\),
\[
                   (c-1)! w_J\ell(T_h)\ge (hP)^{c-1}.
\]
For \(c=1\) this is just the residue field. Use \(r_c=(su)^c+1\). I claim
\[
                            H^{Ps} z^{P r_c}\in J'_{\mathfrak p}.       \tag{6}
\]
If this failed, \(H^{Psh} z^{Ph r_c}\) would survive in \(B_h\). Use the **ordinary variable \(U=z\)** in (3). It is untouched by every permitted translation and its residue is zero. This gives \(Ph r_c\) successive layers. With the single-prime version of (2) they imply
\[
                  r_c(hP)^c\le c!w_J\ell(D_h)\le(shuP+C+c)^c,
\]
impossible for sufficiently large \(h\). In particular there is no assumption about orders of derivatives in the homogenizing variable. The fact that it stays fixed is what permits these extra layers.

## 5. Completing the membership and clearing denominators

Homogenize each \(g_i\) in base degree \(d_i\) with \(z\), obtaining \(g_i^*\). Take
\[
                    H_c=H^s z^{r_c}\prod_i(g_i^*)^{m_i}.
\]
It is nonzero, with degree at most (1). At affine primes (4) suffices, at boundary primes (6) suffices, and all other primes of height \(\le c\) were already handled by \(H^P\) or the unit ideal. This proves the induction.

Put \(E=E_N\). Take the homogeneous part of the global membership in degree \(P\deg H_N\) and set \(z=1\). The resulting nonzero polynomial \(H_N(X_0,Y_0,1)^P\) is a sum of derivatives of \(F\) through \(b_N\) with multipliers of weight at most \(EP\). Now denote the actual third vector by \(Z\) and its base by \(w=Z_0\). Substitute \(X=X_1/Z,\ Y=X_2/Z\) using Witt division. Slot \(j\) of a quotient has pole at most \((j+1)p^j\) in \(w\). Indeed the coefficient of the new quotient slot in the product equation is \(w^{p^j}\), and every remaining product term has weight \(p^j\) in lower quotient slots. Induction gives pole at most \(jp^j\) before the division. The quotient slots have homogeneous weight zero under simultaneous scaling of the original three vectors. Thus the multiplier poles are at most \(nEP\).

For the derivative use
\[
  F(X_1/Z+\xi,X_2/Z+\eta)
               =w^{-uP} f(X_1+Z\xi,X_2+Z\eta,Z).
\]
The increments are multiplied by the fixed vector \(Z\). Their weight is preserved in each slot. Extracting a coefficient requires no higher order on \(f\) and costs only the displayed \(w^{-uP}\) in denominators. Multiply the entire equation by \(w^{(nE+u)P}\). The left is a nonzero homogeneous polynomial in the three base \(P\)-th powers of degree \(nE+u\) in those powers. On the right all multipliers are polynomial, of weight at most \((nE+u)P\) by homogeneity. This gives a controlled identity on the full space. The order \(b_N\le(5n+1)P\) is below the earlier allowance of \(8nP\).

## 6. Parameters and the unresolved arithmetic application

Use the four values \(u=447968000000000000,6999950000,83995000,62995700\), in table order, with [the same section and contact parameters](cuboid_global_power.md#7-cuboid-parameters-and-arithmetic-scope). The [smaller sections](cuboid_energy.md#2-a-sharper-comparison-between-the-arrays-and-the-simplex) have additional assumptions. Now \(nE+u<2^b=L\) in each row. The contact budget is unchanged. Continue with [the two arithmetic steps](cuboid_prime.md#1-the-external-arithmetic-rule), including the moment vector fixed before the prime and the single determinant in the exceptional product. Pad the degree to \(L\) by a monomial. Use \(l=2L,\ k=l^{n_0+10}\), with \(n_0=2100000000\) for height and \(40000000\) for the interval. The prime \(p>k\) still clears the sizes for the ordinary shortening at \(3nP\). The ceiling on \(\log_2 J_0\) is still \(2^{2b+124}\) by the same integer log estimates. The arithmetic rule must work with the enlarged alphabets of size \(O(L^2)\), and the geometry must apply at this particular prime.

For \(b\ge700\) we have \(10\cdot2\cdot10^9\le30000000(b+1)\). Thus in the [plane estimate](cuboid_witt_bound.md#2-keeping-the-coefficient-of-the-variable-height-small) the exponent of \(l\) multiplying the variable-height contribution can be taken as \(2030000017<2100000000\). The absorption gives the advertised conditional cutoff \(T_3(2b+128)\). Separately \((b+1)40000000\ge24000000260\), so the [interval comparison](cuboid_prime.md#7-height-and-interval-consequences) with its separate small-component and enumeration inputs still proposes \(H^{0.0174}\) projected trials at supplied \(H\ge T_3(2b+128)\). This counts trials of a different algorithm from the original sieve. It does not prove a bound on that sieve's survivors.

Even the smallest proposed endpoint takes \(1+2^{2^{1544}}\) bits in ordinary binary. No practical exhaustive computation follows. To remove another exponential it would help to replace the moment matrix's \(O(L^2)\) integer letters by a number polynomial in \(\log L\), or to give a substantially different arithmetic criterion. The earlier energy method and full cone method are separate fallbacks if the new geometric argument fails.

## 7. Checks on the Z840

* [Lean 4.29.1](CuboidJointPower.lean) proves **chain** and **charge** for different initial and successive multipliers, **joint** for the grouped length comparison, **infinity** for the missing direction, **iterate**, **clear** for the scalar pole arithmetic, **degrees** for (1) at all four inputs, and **cutoff** and **endpoints** assuming the arithmetic equation and plane estimates. These last implications are separate from the formal two-step linear algebra in [CuboidPrime](CuboidPrime.lean). Lean has not proved the geometric and arithmetic hypotheses together. In particular (2), construction of the translation maps, transport of local nonmembership, proper projection, uniform sections at all eligible primes and use of the pinned arithmetic theorem still require checking.
* [Sage](cuboid_joint_power.py) tested projection curves \(y=x^d+b,\ x=a^p\) with \(d=2,3,4\) on a common line. At five primes the projected degree including the test multiplicities was 16 and the unreduced length was \(16p\). It checked a homogeneous example \(x^{2p}z^{12p+1}+x^{14p+1}\) translated in \(x\) alone. With \(p=19,h=361\) there were 82,669 successive powers of \(z\) charged against the residual length. Slot one of Witt division attains the claimed pole \(2p\) at all three test primes. The script checked the eight arithmetic budgets, sections, degree recurrences and thirteen source hashes. These are tests of specific inputs.
* The [receipt](cuboid_joint_power_receipt.txt) records 6.73 seconds wall for the new Lean module with peak 2,894,668 KiB, 18.62 seconds wall to rebuild its three dependencies, and 1.32 seconds wall with 211,496 KiB peak for Sage. The four rows, test powers and algebraic lengths are not numbers of cuboid candidates. No range of cuboids was enumerated.

For a first audit, check (2) for multiple embedded points, the use of the generic line before selecting any free differentials, faithful flatness at each selected component, the \(Ph\) individual \(z\)-layers per degree, and restoration with no derivative of the third vector. Then verify the one-prime application independently of the degree improvement.
