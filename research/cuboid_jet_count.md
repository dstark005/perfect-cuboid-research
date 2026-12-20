# Counting the projections of Witt jet zeros by multiplicity

The [later calculation](cuboid_jet_branches.md) takes powers of the ideal of generic combinations and uses unequal order increments. A separate [local product of certificates](cuboid_local_product.md) lowers both proposed cutoff indices. Both developments are conditional.

17 December 2026 · [Lean](../CuboidJetCount.lean) · [Exact controls](cuboid_jet_count.py) · [Runner](cuboid_jet_count_run.sh) · [Z840 record](cuboid_jet_count_receipt.txt)

**Research argument for review.** A way to avoid the repeated direction resultants in [the flag argument](cuboid_flag.md) is to count components of a nested sequence of zero sets. There are two different applications.

1. With the length-eleven geometric and arithmetic inputs, **one rational equation of degree below \(2^{759}\)** contains the squared-edge points of all sufficiently large primitive perfect cuboids simultaneously. This version needs neither the partial-row obstruction, the flag certificate construction, Sato's classification nor a plane Mordell bound. Length twelve gives degree below \(2^{1432}\) without the proposed conics. [The stronger version](cuboid_jet_rigidity.md#3-consequence-for-simultaneous-equations) would lower the degrees to below \(2^{400}\) and \(2^{750}\), respectively. These equations come without a coefficient bound. The conclusion alone cannot rule out a single box.
2. For controlling a common factor through one box, a bad flag at length eleven forces degree below \(2^{389}\), previously \(2^{32817}\). With one or two preliminary shortenings, the extra certificate and height inputs instead give a proposed body ceiling \(T_4(76\cdot10^{12})\) at length eleven, or \(T_4(37\cdot10^{13})\) at length twelve. Both figures use the modified numerical obstruction. Versions with the quoted obstruction are in §6. The height changes do not remove an exponential level.

The local estimate in §§1–3 does not involve any height conjecture. All applications to the cuboid surface remain conditional. Here \(T_0(a)=a,\ T_{j+1}(a)=2^{T_j(a)}\).

## 1. A weighted zero estimate

Work over an algebraically closed field of characteristic \(p\). In affine \(N\)-space give coordinate \(i\) weight \(w_i\in\{1,p,\ldots,P\}\) for a power \(P\) of \(p\). Order coordinates by increasing weight. Suppose translation by increments is polynomial, associative with identity zero, preserves the weights, and has the triangular form
\[
         (z+\xi)_i=z_i+\xi_i+C_i(z_{<i},\xi_{<i}).
\]
The same proof applies on a coset of such a group with a fixed starting point. In that case we need translation polynomial of weight **at most** \(w_i\) and a lower triangular increment differential with diagonal one. The group law of the increments must still be homogeneous. These conditions hold for a product of truncated Witt groups, for fixing one whole vector, and for fixing only its base slot and translating by the subgroup with that base increment zero. See the definitions of weight and translation in [Asiryan v2, §§5.4–5.5](https://arxiv.org/html/2612.17510v2#S5.SS5).

Take a nonzero scalar polynomial \(F\) of weight at most \(uP\), \(u\ge1\). Write \(V(a)\) for the reduced set where all invariant translation coefficients of \(F\) through increment weight \(a\), including its value, vanish. For fixed integer \(a\ge0\) let
\[
 V_j=V(a+jP),\quad 0\le j\le N,\qquad
 B_N(u)=\sum_{c=1}^N\binom Nc c!\,u^c .
\]
Then \(V_N\) is covered by **at most \(B_N(u)\) irreducible components of \(V_0,\ldots,V_{N-1}\)**. This counts covering components. It gives no general count of the subvarieties of \(V_N\) inside them. In particular if a coordinate projection has finite image on \(V_0\), its image on \(V_N\) has cardinality at most \(B_N(u)\). If the image closure on \(V_0\) is a plane curve with some isolated points, the bound counts the covering components mapping to points. We will separately control those mapping to curves.

**Where to measure multiplicity.** Through any point of \(V_N\) choose irreducible components nested by inclusion, starting at \(V_N\) and working backwards to \(V_0\). Their codimensions \(c_j\) are nondecreasing in \(j\), with \(1\le c_j\le N\) since \(F\ne0\). At the first \(j\) with \(c_j\le j\), we have \(c_{j-1}=c_j=j\). Thus for some \(1\le c\le N\) the same component \(W\) of codimension \(c\) occurs at both \(V_{c-1}\) and \(V_c\). This choice avoids paying a further factor \(N\).

Let \(H\) be any defining derivative of \(V_{c-1}\). All translation coefficients of \(H\) through weight \(P\) vanish identically on \(W\). Indeed the coefficient of two successive increments is a constant linear combination of single translation coefficients of the sum weight by associativity and homogeneity. We need this for every center on the reduced component. It does not assert stability of its ideal under differentiation.

## 2. The slice and its multiplicity

For each such \(W\), at a general smooth point choose the first possible independent coordinate differentials on its tangent space, scanning the ordered coordinates and keeping a differential whenever it increases the rank. Let \(I\) be the retained indices, of cardinality \(N-c\), and \(J\) the complement. This choice works on a dense open set of \(W\). Projection to \(I\) is dominant and generically étale. The field is perfect and we choose a basis of differentials on the smooth locus, so a purely inseparable coordinate projection has not been assumed separable.

For fixed \(c,I\), take one common generic value of the coordinates in \(I\). Every component with that choice has at least one intersection point on this slice, smooth and transverse, outside all the other components of \(V_{c-1}\). Indeed a dominant generically étale projection of equal-dimensional varieties has nonempty finite fibers over a dense open set, and the excluded subsets of the component have lower-dimensional image. There are only finitely many components. The selected points are distinct isolated zeros of the restricted system.

**Moving the center.** Write \(z\) for one selected point. Let \(A\) be a matrix whose columns span the tangent space of \(W\) there. Write \(L\) for the differential in the increment variable of the translation at \((z,0)\). Its inverse is lower unitriangular. In \(L^{-1}A\), each retained row differs from its original row by a combination of earlier original rows. Those in turn are spanned by the earlier retained rows. Thus the submatrix on \(I\) is still invertible. In particular
\[
                    [\, A\ \ L_{*,J}\,]\quad\text{is invertible}.          \tag{1}
\]
This is the reason for the order of the scan. Holding the free coordinates literally fixed at the **center** can give the wrong jet order.

Use only the increments in \(J\), with parameters \(v_j\). The map from a varying center on \(W\) and these increments to ambient coordinates has differential (1). It is a formal isomorphism at \((z,0)\). Moreover the \(I\)-coordinates of the output have invertible derivative in the center variables alone. We may therefore solve for a center on \(W\), as a formal function of \(v\), making the output lie on the chosen slice. The resulting map in \(v\) is a system of formal coordinates on the slice at \(z\), by the block inverse or the Schur complement. No bound on the weights of the formal center is required.

In these coordinates each \(H\) belongs to the monomial ideal
\[
                     (v^\alpha:\ \sum_{j\in J} w_j\alpha_j>P).
\]
All lower coefficients were identically zero on \(W\) before the center was allowed to move. The formal series substituted for the remaining coefficients have nonnegative orders. Passing to completed local rings preserves the finite length of an isolated intersection. Consequently its length is at least
\[
       \#\{\alpha\in\mathbb N^J:\textstyle\sum w_j\alpha_j\le P\}
                     \ \ge\ \frac{P^c}{c!\prod_{j\in J}w_j}.              \tag{2}
\]
For the inequality, round every coordinate of the real simplex down to the lattice. The resulting unit cubes cover the simplex.

**Opposite bound from degree.** All restricted equations have weight at most \(uP\). Substitute \(z_j=t_j^{w_j}\) for \(j\in J\) on the slice. The map is finite free of rank \(\prod w_j\), with basis given by the residue exponents. It multiplies the sum of local lengths above a point by that rank. In this characteristic there is only one geometric point above each point, and the length factor is essential. The new equations have ordinary degrees at most \(uP\).

Choose \(c\) generic constant linear combinations of these equations that keep each specified isolated point isolated. At each stage avoid vanishing identically on any positive-dimensional component through a selected point. Such a component is not in the original common zero locus, and the choices to avoid form finitely many proper subspaces. The new local lengths are at least the previous ones, since the generated ideal only shrinks. The isolated-point Bézout inequality gives a sum at most \((uP)^c\).

For clarity, the latter inequality also follows by deforming the \(c\) chosen equations \(A_j\) to \(A_j+t\,z_j^{uP}\) over a one-parameter power-series ring, now using \(z_j\) for ordinary coordinates after substitution. At generic \(t\) the top forms have no common point at infinity, by nonvanishing of their resultant at the pure-power end of the parameter line. The generic quotient has dimension \((uP)^c\) by the complete intersection Hilbert series. At each isolated special point the completed local algebra of the deformation is finite over the parameter ring by lifting a basis modulo \(t\) and completeness. The parameter is regular since the equations and \(t\) form a system of parameters in a regular local ring. Thus this algebra is free of rank the special length. The map from the polynomial quotient over the parameter ring to the product of these finitely many completed algebras surjects modulo \(t\) by the Chinese remainder theorem, hence surjects by Nakayama. Comparing generic ranks proves the inequality without a proper-intersection assumption elsewhere.

Combining the two bounds cancels **all** the powers of \(p\). For fixed \(c,I\) the number of components is at most \(c!\,u^c\). Summation proves §1. For arithmetic one can use \(B_0=0,\ B_j=ju(1+B_{j-1})\).

## 3. Projection onto the base of two Witt vectors

Let \(s=m+1,\ P=p^m\). Take a nonzero \(F(X,Y)\) of weight \(\le uP\) on two length-\(s\) vectors, \(u\ge4\), and let \(p\) be sufficiently large depending on \(s,u\).

**First put the projection in a proper subset.** Ordinary simultaneous elimination as in [§5.5 of the preprint](https://arxiv.org/html/2612.17510v2#S5.SS5) gives a nonzero \(A(X_0^P,Y_0^P)\) in the derivative ideal through order \(3mP\), with \(\deg A\le u^{3^m}\). We use only its existence here. For a single length-\(s\) vector over an algebraically closed coefficient field the analogous order can be taken to be \(sP\). At each shortening the top-variable determinant uses at most \(v\) iterates of the penultimate invariant field for current degree factor \(v\), and has degree factor at most \(v(v+1)\). This follows by the stable span argument since the \(p\)-th iterate differentiates the last variable. Extracting the Frobenius residues of one lower vector costs less than one current top weight. After scaling back, the \(m\) extraction steps cost at most \(mP\) and all the determinants together cost \(<P\) for \(p\) above the sum of the finitely many bounds for \(v\). A constant with respect to the top slot simply uses one row.

**All centers.** Put \(a=3mP\). The image closure on the base plane of \(V(a+2sP)\) lies in a union of curves of total degree at most \(B_{2s-1}(u)\) and at most \(B_{2s}(u)\) further points.

Apply §§1–2 on the whole space and keep the stationary components, each with its specified pair of levels \(c-1,c\). The components whose base images are single points contribute at most \(B_{2s}(u)\). For the others take the closures of the base images and keep the distinct curves. A component cannot have a two-dimensional image by the ordinary elimination.

Take a linear projection to one base coordinate, general enough to separate the branches in a generic fiber and preserve the degree. This is possible even in characteristic \(p\) since the reduced plane image lies on the inverse Frobenius conjugate of \(A=0\), of degree less than \(p\). Avoid directions at infinity of these curves and those for which the directional derivative of an irreducible equation vanishes identically. Choose the projection over \(\mathbb F_p\) by taking \(p\) greater than twice the degree bound plus two, and lift to an invertible linear change of Witt vectors. Such an additive change preserves weights and the vanishing tests in both directions by translating the increments as well.

Fix the resulting \(X_0\) to a generic value. Each distinct point of the generic plane fiber comes from at least one of our stationary components \(W\), since its image contains a dense open of its curve. On the slice keep **all ambient derivatives restricted to the slice**, at the same two levels. Each selected \(W\) of codimension \(c\) gives components of codimension \(c\) in the slice at both levels. To see this, remove from \(W\) the other components of either locus and the preimages of intersections with other image curves. The remaining open still maps to a dense open of its curve. Its nonempty fibers over a general first coordinate have dimension \(\dim W-1\), by cutting with a single nonconstant function. Take the reduced components through this open. They are components at both levels, regardless of inseparability of \(X_0\) on \(W\). Distinct values of \(Y_0\) require distinct components. Over a generic first coordinate there are only finitely many possible \(Y_0\) in the initial set.

The multiplicity argument of §2 now applies in \(2s-1\) variables. Indeed the restricted equations at level \(c-1\) have weight at most \(uP\), and their translations through weight \(P\) with \(\xi_{X,0}=0\) vanish on the selected component by the **ambient** order at level \(c\). The coset still has a lower unitriangular increment differential. The tangent basis is chosen afresh on the reduced sliced component. Thus at most \(B_{2s-1}(u)\) distinct plane points occur on this generic line, proving the degree assertion. This does not add any derivative order to the test. The whole charge is \((5s-3)P\le6sP\).

**Generic first vector.** There is a stronger bound if the first vector can be taken generic. Fix all \(X_i\) algebraically independent and work over the algebraic closure of their field. Use only \(Y\)-translations. The one-vector elimination and §1 with \(N=s\) imply that through order \(2sP\) at most \(B_s(u)\) values of \(Y_0\) can occur. This includes centers over further extensions, by base change of the finite image. If the original polynomial over this field is constant in \(Y\), the nonzero value already suffices.

A [bad flag in §1 of the previous note](cuboid_flag.md#1-the-local-question) has exactly this genericity when \(g_y\ne0\). Here \(g\) is an absolutely irreducible plane equation, the base is its generic point and \(X_i=t_i,\ Y_i=\gamma^{p^i}t_i+\nu_i\), with \(\gamma=-g_x/g_y\), each \(t_i\) free over the lower slots and \(\nu_i\). After a change \(X'=aX+bY\) with \(a,b\in\mathbb F_p\) and \(a+b\gamma\ne0\), \(X'_i\) is still free since the coefficient of \(t_i\) is \((a+b\gamma)^{p^i}\). The additional terms use only preceding slots and \(\nu_i\). The new first base coordinate is nonconstant by the nonzero differential. All conjugate second base coordinates over a generic first vector occur by field embeddings. The following sufficient condition allows one projection to handle an entire finite collection.

Take candidate curves of known total degree \(< (p-2)/2\) and bad flags through order \(2sP\) on each. The preceding choice of a single generic projection over \(\mathbb F_p\) then applies to the entire collection, starting from either vector order in the flags. Thus
\[
                   \sum_{g}\deg g\le B_s(u).                            \tag{3}
\]
In the common-factor application the ordinary elimination is an admissible **identity** independently of the bad-flag order, so all candidates divide one polynomial of degree at most \(u^{3^m}\) up to coefficient Frobenius. This ensures the required preliminary bound. For \(s=11,\ u=2^{33}\), the right side of (3) has 389 bits. No part of the proof of (3) uses the repeated direction resultants or replaces an ideal generator by its radical.

## 4. A simultaneous equation without the flag certificate

This application needs the negative Witt section and the arithmetic obstruction. For length twelve use [Asiryan §4](https://arxiv.org/html/2612.17510v2#S4). For length eleven use the [additional geometric proposal](cuboid_eleven.md). Denote the squared-edge point by \(v=(a_1^2,a_2^2,a_3^2)\), the primitive body by \(D\) and its natural log by \(h\). Take \(b=1024,\ L=2^b,\ n_0=10,\ \chi=L^{-n_0}\). Here \(L\) bounds the cost of the **arithmetic labels only**. No elimination of degree \(L\) is requested at this stage.

### 4.1. A test at just the integer center

The following is the particular adaptation of [§§5.3, 5.4, 5.7 and 5.8](https://arxiv.org/html/2612.17510v2#S5.SS7) to check. At every sufficiently large certificate prime \(p\equiv1\bmod4\), every admissible section must have **all** its invariant derivatives through order \(6sP\) zero at the Witt image of \(v\). The exceptional set of primes can depend on the box. The assertion only concerns boxes above the transfer threshold.

To see the proposed implication, use the construction of the point labels with scalar \(\mu=1\) and **no lattice rows**. Work with the same \(M=L^2,\theta=\lceil e^{h/K}\rceil,\ t_0=\theta^{KM}\) as in the preprint. Keep the divisors, Bézout equality and quotient labels (16). If desired, include identically zero rows in (15) by setting all their entries to zero. Neither a rank assertion nor the avoidance of small equations enters the first case of the representatives argument.

In detail, in the notation of (17) every derivative satisfies \(f_\alpha\equiv d_0(U)L_\alpha\) on the label jets. The bound \(92\cdot6r<L\) holds in both versions. The derivative costs in the substitutions are covered by the same contact margins, using the loss \(1562\) in the length-eleven version. With \(\mu=1\) the scalar term in the contact estimate can be dropped. We have \(\deg f_\alpha\le K(D_d-1)P\), energy at most \(7rsP\), and \(\deg L_\alpha\le KL^{20}P\), energy at most \(L^2P\). A nonzero derivative value gives the two representatives
\[
        t_0(U) f_\alpha,\qquad m_0(U)L_\alpha,\qquad m_0=t_0d_0 .
\]
They agree on the required jets, the first is nonzero at the target for \(p\nmid t_0\), and its degree is at most \(K(M+D_d-1)P\). Both meet the degree and energy allowances in (18) with \(C=L^{100},\ \delta=\chi/2\). In particular no multiplier from a large elimination appears here.

Use \(C_*=C+4,\ \rho=\zeta=\chi L^{-110}\) and the same Taylor probe and helper construction. The inequalities \(2^{92}s<L,\ 2^{4s^2}<L,\ K>L^{100(n_0+300)}\) hold. The target saving follows from \(\chi/4-3\rho C-2/K>(C+1)\zeta\). The helper digit bounds only need the labels in (16), with any padded rows zero. The number of coordinates, helper and probe estimates remain upper bounds. They precede the choice of \(p\), whereas the derivative, section and certificate may vary with \(p\). Thus success for arbitrarily large such primes contradicts the one-target obstruction. This use of (17) is separate from the proposed partial-span argument.

For reproducibility, use the [two transfer prescriptions](cuboid_witt_bound.md#3-using-the-obstruction-lemma-as-stated) with \(r_b=b(n_0+300),\ W_0=\binom{s+2}{3}\). In the regular version use \(B=2^{1001W_0 r_b},\ K=2^{2B^4}\), in the modified one use \(B=2^{16 r_b},\ K=2^{2^{18r_b}}\). In both let \(Q=K^2,\ n=K^{20},\ X=nB\). The threshold \(D\ge T_4(\log_2\log_2 K+9)\) gives \(h>2^{X^3}\). The dimension bound is \(L^{(n_0+222)W_0}\) and the other dimension and leakage parameters are covered as in the linked calculation. The modified version depends in addition on the proposed changes to the proof of [Lemma 5.4 of the pinned preprint](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf).

One may fix the same edge ordering for all boxes. The partial-degree inequalities in the contact estimate can be applied after sorting the three weights, without changing the section. When \(p\nmid a_3\), normalizing by the third Witt coordinate preserves vanishing through the stated order. Indeed the unit identity for the section gives the two-vector polynomial by substituting the two normalized vectors and 1. In the reverse substitution, multiplying each increment by that fixed third vector has no terms of increment weight below the weight of the output slot, by bihomogeneity.

### 4.2. From reductions to characteristic zero

Choose any finite subset of boxes above the threshold. There is one admissible section, independent of these boxes, at every sufficiently large certificate prime. Exclude the finite union of bad prime sets and use §4.1 for all the boxes. Apply the all-centers bound of §3 with the nonzero dehomogenized section. Use \(u=2^d\), \(d=33\) or \(59\). The projected curves give one nonzero equation of degree at most \(B_{2s-1}(u)\) in the base plane, taking the product over distinct irreducible curves. The remaining \(B_{2s}(u)\) points lie on a nonzero equation of degree at most
\[
                       q=\lceil\sqrt{2B_{2s}(u)}\rceil
\]
by the number of monomials. Multiply these equations, and homogenize back in three variables. All squared-edge points in the finite subset are on the resulting equation. It can have coefficients in the algebraic closure of \(\mathbb F_p\). This makes no difference to the vanishing of maximal minors over \(\mathbb F_p\).

| \(s\) | Bits of \(B_s\) | Bits of \(B_{2s-1}\) | Bits of \(B_{2s}\) | \(B_{2s-1}+q\) below | Regular threshold index | Modified threshold index |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 389 | 759 | 796 | \(2^{759}\) | 363514511370 | 5713929 |
| 12 | 737 | 1432 | 1496 | \(2^{1432}\) | 462654832650 | 5713929 |

Use the **same degree** \(B_{2s-1}+q\) by padding with powers of the last base coordinate. If the evaluation rows of these monomials over the rationals had full rank on all the boxes, some finite square submatrix would have nonzero integer determinant. For arbitrarily large primes the previous construction would give a kernel vector modulo that prime, contradicting nonvanishing of this determinant away from finitely many primes. Hence there is one homogeneous rational equation for the entire set. There is no assumption of finiteness of that set in this argument.

One can also keep the two bounds separate. There is a rational equation of degree at most \(B_{2s-1}\) through all but at most \(B_{2s}\) boxes, counted as distinct positive primitive projective points. For a finite subset this follows by pigeonholing which rows are discarded on an unbounded set of primes. For an infinite subset, failure with zero discards has a finite witness given by a basis of rows. Induct on the discard allowance. If the claim fails with \(r>0\) discards, take such a basis. For each member of the basis there is a finite witness to failure after deleting it and allowing \(r-1\) discards. The union with the basis is a finite witness since at least one basis member must be deleted. Distinct positive primitive triples give distinct squared-edge points.

**Limits.** The small degree is uniform across all high boxes. The argument has no way to compute the coefficients from the degree bound alone. A single rational point always lies on a line. This explains why the much lower threshold in the table is **not a height cutoff**.

## 5. Audit of the earlier certificate argument

For the second application only, retain the no-bad-flag implication of [§§4–6 and 9.2 of the flag note](cuboid_flag.md#4-extracting-a-polynomial-in-the-next-normal-coordinate). The new multiplicity proof replaces its direction and repeated-Wronskian degree analysis, not its production of a polynomial identity. The following checks separate what is needed.

* A coefficient identity over a prefix is polynomial in the unchosen slots. To remove fractional powers of the **last free** coordinate, all original derivatives already have integral exponents there. At the curve prefix, \(x\) is separating, so \(x^{1/q}\) has degree \(q\) over the curve field and the extension by \(y^{1/q}\) over \(K(x^{1/q})\) is separable. The latter basis change is to powers of \(y\), before splitting the residues of \(x^{1/q}\). At a root of a prefix polynomial use the squarefree part, since on a nonreduced algebra the proposed powers need not be a basis.
* After the first two residue extractions, variation of the preceding coordinate leaves \(T^Q,N^Q\) fixed only through order \(Q-1\). At order \(Q\) the induced derivation on the coefficient field and these two letters has \(p\)-th iterate \(\partial_{T^Q}\) at fixed \(N^Q\). For the curve prefix this uses the implicit series for \(y\), not the linear tangent line as a full arc. In the characteristic-zero coefficient identity for \(y(\tau)^{p-1}y'(\tau)\), the coefficient of order \(p-1\) is \([\tau^p]y(\tau)^p\). Its reduction is \((y'(0))^p\). This yields the claimed iterate by Wilson's identity. The bounded-degree span stabilizes **before** taking \(p\) iterates in the actual certificate. When recovering coefficient polynomials one still needs multiplication by powers of \(-T^Q\). Use a common pivot determinant for those operations.
* The scalar tags belong to the prefix and must be kept when combining identities. For the two denominator powers, if \(B=cA,\ w=av\), the identity is \(a\det(B)A^{-1}v=c\,{\rm adj}(B)w\). The input power is paid once, and the basis powers can be charged to the smaller weight \(P_i=P/Q\) because the relevant steps have \(Q\ge p\). Fractional powers in the lifted coefficients at a root do not count as fractional powers of the free letter \(N\) after lifting. For the base implicit series the denominator bound \(g_y^{2j-1}\) follows from the implicit recursion. With independent successive increments the substituted \(y\)'s are the same series at partial sums, by uniqueness. This matters for the cost of repeated derivatives on the curve.
* At a chosen root the operator in (8) improves the error from \(jL'\) to \((j+1)L'\) at a cost \(L'P_i\). Its product rule is valid in the local ring because the first positive coefficient on an \(L'\)-th power is at order \(L'\). The sum of charges is \((Q-1)P_i\). Error order \(Q\) suffices after taking the power \(b=\deg\beta\) and supplying the factors at other roots by (9). A linear combination avoiding all roots can be taken before the last residue projection. The reduction modulo \(\beta(N)^Q\) is essential to the rectangular span of §9.2. The first certificate for \(\sigma\beta(N)^Q\) is held fixed **only during the truncated two-slot extraction** since its translation modulo the two \(Q\)-th powers is constant. For subsequent preceding-slot jets it must again be charged. This gives \(7P/2\) per step.
* The last passage to the polynomial ring needs the separate ordinary identity to remove the error after lifting modulo \(g^P\). The candidate component is defined over \(\mathbb F_p\) in the arithmetic application. For a general coefficient field use the inverse coefficient Frobenius conjugate in the vanishing test. The smaller bound (3) cannot replace the multiplier budget in (14).

I found no contradiction in these steps in this review. They remain an unformalized certificate argument. In particular the simultaneous equation of §4 above is useful as a separate conclusion if the coefficient or order budgets in the flag argument fail.

## 6. Consequences with the extra arithmetic and certificate hypotheses

Use \(s-10\) preliminary ordinary simultaneous shortenings. Now both cases end at length 10, with \(m=9\) remaining positive slots. Write \(u=2^d\) at this stage. The new value \(k\) with \(B_{10}(u)<2^k\) follows by the integer recurrence in §2. Use (3) through order \(24P\) on the shortened scale, since \(20P\) suffices. For the rest keep the §9.2 costs. After composing with the preceding shortenings the order factor is at most \(27+7m/2+3(s-10)\le6s\). The bound on the log of the restored degree allowance, including the earlier multipliers, is
\[
                 b_{\min}=(3d+40)8^8+200(8^8-1)/7+360d\,3^9+30 .
\]
Indeed in the restoration one may again use \(R_0=4D_m E^{200}\) as in [the flag note](cuboid_flag.md#7-conditional-height-calculation), since the previous multipliers cost at most \((s-10)(u+2)\) in units of the original top weight. Use \(L=2^b,\ \chi=L^{-n_0}\) with the following parameters.

| \(s\) | \(d\) | \(k\) | \(b_{\min}\) | \(b\) | \(n_0\) |
|---:|---:|---:|---:|---:|---:|
| 11 | 99 | 1012 | 6834772942 | 7000000000 | 300 |
| 12 | 531 | 5332 | 31639145038 | 32000000000 | 340 |

This time require the [partial-row obstruction](cuboid_common_form.md#3-which-obstruction-hypothesis-is-required) for all admissible identities, absolute irreducibility as in [the tangent argument](cuboid_tangent.md#6-application-to-a-large-box), and the original arithmetic small-equation transfer at the changed parameters. A sufficiently large box forces a form of log sum at most \(5\chi\ln D\) dividing every admissible identity at all sufficiently large certificate primes. If it has degree at least \(2^k\), its dehomogenized reduction cannot carry a bad flag by (3). The no-bad-flag certificate would then supply an admissible identity avoiding it. This would be a contradiction. In the step before applying (3), a single ordinary elimination of the shortened polynomial already bounds the candidate degree by \(u^{3^9}\) if no identity avoids it. The final power of the third base coordinate and Frobenius powering in the preliminary steps preserve avoidance.

The plane estimate in [Asiryan §§2–3](https://arxiv.org/html/2612.17510v2#S3) before the last rounding now gives the contradiction using
\[
 (k+10)2\cdot10^9+16k+10<bn_0,\qquad
 (k+10)4\cdot10^{16}+10<b\cdot10^{17}.
\]
These require the external curve and height hypotheses in that work. Applying the two index rules \(4W_0\cdot1001 b(n_0+300)+10\) and \(18b(n_0+300)+9\) gives the following conditional bounds.

| \(s\) | Regular index | Modified index | Rounded regular ceiling | Rounded modified ceiling |
|---:|---:|---:|---:|---:|
| 11 | 4809604800000000010 | 75600000000009 | \(T_4(49\cdot10^{17})\) | \(T_4(76\cdot10^{12})\) |
| 12 | 29848698880000000010 | 368640000000009 | \(T_4(3\cdot10^{19})\) | \(T_4(37\cdot10^{13})\) |

For an **interval** \(D\le H\) at least as large as the corresponding rounded bound, revert to ordinary elimination for the relative search. In the notation of [the interval count](cuboid_eleven.md#8-candidate-bounds-over-a-supplied-interval), take auxiliary degree \(2^j\) with the parameters below.

| \(s\) | Search \(b\) | Search \(n_0\) | \(j\) | Regular search index | Modified search index |
|---:|---:|---:|---:|---:|---:|
| 11 | 1950000 | 2000000 | 900 | 4466731509240000010 | 70210530000009 |
| 12 | 10500000 | 1800000 | 4500 | 27550509386400000010 | 340256700000009 |

Every search index plus \(j\) lies below its corresponding rounded index and \(4\cdot10^9j+4<bn_0\). Thus the same algorithm gives at most \(H^{3/2^{j-5}}\) candidate trials, or \(H^{29/512}\) with the smaller lattice of dimension 33153. It covers the three-independent-pairs case without deciding whether that case occurs. Its interval count needs the relative-equation and plane arguments. Only its application to *all* heights needs the extra cutoff argument. None of the thresholds give a practical exhaustive computation.

## 7. Verification scope

The companion [rigidity argument](cuboid_jet_rigidity.md) proposes a further improvement to §4, with a new structural conclusion about the curves that can persist. It is separate from the revised height calculation in §6.

[Lean](../CuboidJetCount.lean) proves the codimension crossing, the greedy tangent implication, the cancellation of weights from the stated length bounds, the counting recurrence, the finite-discard argument and the passage from finite systems over arbitrarily large characteristics to one integral solution for an arbitrary set of rows. The last result, `lift_all`, works by eliminating columns. It also checks the numerical degree and interval comparisons and the four height implications given the low-factor and plane hypotheses. The geometric and arithmetic arguments establishing the needed hypotheses are not formalized.

The [Z840 replay](cuboid_jet_count_receipt.txt) built the Lean module with 4.29.1. [Sage](cuboid_jet_count.py) checked 59279 monotone codimension sequences, 836 weighted simplex counts, 684 greedy tangent slices, Witt graph examples in characteristics 3, 5 and 7, and four extension-field rank examples with an exceptional point. It also checked the companion rigidity examples. Excluding the build, the controls took 1.55 seconds wall time, 11.98 seconds user CPU, 0.23 seconds system CPU and 220792 KiB peak resident memory. These costs have no bearing on exhaustive enumeration at the new bounds. No completed arithmetic searches were restarted.
