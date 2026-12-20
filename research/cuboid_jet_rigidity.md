# When a persistent jet component has to be a Witt lift

The [continuation on the lifted curve](cuboid_jet_branches.md#4-a-common-pole-bound-on-a-lifted-component) proposes uniform bounds on the pole divisor, genus, ramification and size of the removed set, assuming the local graph conclusion here.

17 December 2026 · [Lean](../CuboidJetCount.lean) · [Examples](cuboid_jet_count.py) · [Z840](cuboid_jet_count_receipt.txt)

**Proposed local rigidity theorem for independent review.** In the [multiplicity argument](cuboid_jet_count.md), a component that occurs at two consecutive levels and projects onto a base curve is much more restricted than a bad flag in the [earlier argument](cuboid_flag.md). Generically it should be the space of **all lifts of the first vector on an actual lifted curve**, through some length \(k\), with both vectors unrestricted thereafter. The curve may first need a finite separable cover, and the lift is only over the truncated Witt ring on an open set. This does not give a characteristic-zero lift, a bound on its poles at the omitted points or the nonexistence of a cuboid.

A first consequence needs only §§1–3 below. In §4 of the multiplicity note the exceptional degree below \(2^{759}\) improves to **below \(2^{400}\)**, or from \(2^{1432}\) to **below \(2^{750}\)** at length twelve. The coefficient problem remains. Sections 4–5 here concern what it would take to exclude those curves.

## 1. An exchange test for two kinds of variables

Work on two length-\(s\) Witt vectors over an algebraically closed field \(K\) of characteristic \(p\), \(N=2s,\ P=p^{s-1}\). Take a nonzero scalar polynomial \(F\) of weight at most \(uP\) and a positive codimension \(c\). Throughout take \(p>sN!u^N\), increasing this lower limit for the ordinary elimination in the degree application as necessary. Suppose an irreducible reduced \(W\) is a component of both \(V(b)\) and \(V(b+P)\), where \(V(b)\) tests all invariant derivatives through weight \(b\). For \(H\) ranging over the derivatives through \(b\), translations of \(H\) through weight \(P\) vanish identically on \(W\). This is the only property of the two tests used below, besides being an actual component of the first. All assertions about functions on \(W\) are generic.

Let \(w_j\) be the coordinate weights. Use two index sets that need not be complementary.

* \(I\) indexes \(N-c\) ordinary coordinates algebraically independent on \(W\).
* \(J\) indexes \(c\) **invariant increment directions** that are a basis modulo the ordinary tangent space of \(W\). At a smooth point these directions are the columns of the increment differential of Witt translation, not the ordinary coordinate vectors.

Write \(w(A)=\prod_{i\in A}w_i\), and \(I^c\) for the complementary set. Then
\[
                      h\, w(I^c)\ \le\ c!u^c\, w(J),                    \tag{1}
\]
where \(h\) is the local length on \(W\) of the general fiber cut by the \(I\) coordinates at a general intersection point. In particular \(w(I^c)\le w(J)\). A strict reversal would cost at least a factor \(p\).

Here is the extra local argument beyond [§2 of the count](cuboid_jet_count.md#2-the-slice-and-its-multiplicity). At a general point, use formal coordinates given by moving on \(W\) then translating in the \(J\) directions. The invertible tangent map suffices for this. In these coordinates the ideal of the \(H\)'s is contained in the monomial ideal of weights \(>P\) in the \(c\) normal increments \(v\). The ideal of \(W\) is \((v)\). Now cut by the ordinary coordinates in \(I\), whether or not transverse. This slice is regular of dimension \(c\). Its formal ring is finite free over \(K[[v]]\) of rank \(h\). Indeed the restricted \(v\)'s form a system of parameters since \(W\) meets the slice in isolated points. In a power series ring this is a regular sequence. Lifting a residue basis gives finite generation by completeness, and regularity gives freeness. One can prove freeness by induction on the parameters, reducing a relation by the last parameter and using its injectivity to divide repeatedly. Hence the local length on the slice of the \(H\)-system is at least
\[
                          h\,P^c/(c!\,w(J)).
\]
The weighted Bézout bound on the same slice is \((uP)^c/w(I^c)\), proving (1). This avoids any assumption that the initial algebraic projection is separable.

A second form we will use fixes all but one of the chosen free coordinates, leaving an extra coordinate of weight \(w\), then cuts with an ordinary polynomial of weight at most \(q\). Assume the original complementary coordinates are \(J\) and the original projection is étale on \(W\). If the new slice is isolated on \(W\) at the point, its local length \(h\) on \(W\) satisfies
\[
                               h\,w\le c!u^c q .                         \tag{2}
\]
Indeed apply the same argument in \(c+1\) variables. The last cut gives a hypersurface of dimension \(c\) and is Cohen–Macaulay, which still suffices for the freeness argument. In the upper bound keep that equation of weight \(q\) and take \(c\) generic combinations of the original equations on the hypersurface. The result is \(q(uP)^c/(w\,w(J))\). Only a local isolated intersection with the component is needed, since we work away from all other components of \(V(b)\). The cut need not be reduced.

## 2. Consequences of the exchange test

Take \(I_0\) by the differential scan in order of increasing weight, and put \(J_0=I_0^c\). Both sets qualify by the triangular argument of the count. The following two consequences of (1) are useful.

1. At every depth \(j\), the transcendence degree of the coordinates through slot \(j\) equals the rank of their ordinary differentials on \(W\). Otherwise an additional algebraically independent coordinate at that depth can replace a strictly higher one of \(I_0\) by basis exchange. With \(J=J_0\) this violates (1). Equivalently one may compare the greedy algebraic basis to the greedy differential basis. Algebraic rank dominates differential rank on every prefix, so a strict gap at a depth boundary would strictly lower the product of weights in the algebraic basis.
2. If a linear combination of invariant directions through depth \(j\) projects, through that depth, to a tangent vector of \(W\), the **entire invariant vector** is tangent. Indeed the \(J_0\) columns at depths at most \(j\) form a basis of the normal quotient at the truncated level, by the same triangular argument. In the full normal quotient the combination therefore uses only \(J_0\) columns of greater depth. If its class is nonzero, some direction through \(j\) can replace one of these higher columns, strictly lowering \(w(J)\) with \(I=I_0\). This contradicts (1).

These tests hold after any constant invertible Witt-linear change, since the vanishing tests are preserved. They compare powers of \(p\), not dimensions alone.

Write \(D_{X,i}, D_{Y,i}\) for the invariant first derivatives in slot \(i\). The identities \(D_{X,i}^{p}=D_{X,i+1}\) for \(i<s-1\) follow on the **whole** group. The iterate is invariant and lowers weight by \(p^{i+1}\), so at the identity only that next coordinate can have a nonzero value. Restricting to the two relevant slots gives the field \(\partial_t-t^{p-1}\partial_U\) and value \(-(p-1)!=1\). The same holds on \(Y\).

If the base image has dimension two, both base directions are tangent by the two tests. Their iterates then give every invariant direction, impossible in positive codimension. If the base image is a curve, choose \(X_0=x\) separating on it, write \(Y_0=y\) and \(\gamma=dy/dx\). The base directions in the tangent space project to the line \((1,\gamma)\). Thus
\[
                         D=D_{X,0}+\gamma D_{Y,0}
\]
is tangent. It suffices to extend the slope rationally from the base curve on an open set. Its restriction gives a derivation on \(K(W)\). On the \(X\) coordinates its \(p^j\)-th iterate acts as \(D_{X,j}\), since \(D\) differentiates functions of \(X\) alone as \(D_{X,0}\). These iterates are derivations on \(W\) and the matrix of their values on the \(X\) slots is triangular with diagonal one. Consequently **the whole first vector is generic** on \(W\), even though the initial hypothesis concerned just the base projection.

At each level there is therefore at least one new differential, that of \(X_j\). If there are two at some level \(j\), the invariant direction \(D_{Y,j}\) is tangent by test 2, since vectors with zero lower slots and arbitrary two entries at level \(j\) occur in the tangent projection. Its iterates supply independent second directions at every later level as well. The ranks thus increase by one at levels \(0,\ldots,k-1\) and by two thereafter, for some \(1\le k\le s\). In particular \(c=k\).

Test 1 now proves that \(W\) is a cylinder over its first \(k\) slots in each vector. The image closure in those slots has dimension \(k\), and its product with the remaining unconstrained space has the same dimension as \(W\). The projection of the length-\(k\) part onto \(X\) is generically finite separable. At each depth \(i<k\), \(Y_i\) is algebraic over \(X_0,\ldots,X_i\). We can take \(I_0\) to consist of all the \(X\) slots and the \(Y\) slots of depths at least \(k\), and \(J_0\) to be precisely the lower \(k\) slots of \(Y\).

## 3. Consequence for simultaneous equations

In the proof for two full vectors in [§3 of the count](cuboid_jet_count.md#3-projection-onto-the-base-of-two-witt-vectors), start at \(a=3(s-1)P\) as before. For \(s=11,12\) this is at least \(2sP\). Each stationary component projecting to a curve has a generic first vector after a common linear change preserving degree on every curve. The ordinary elimination at the starting order bounds the sum of the candidate degrees in advance, so the common projection may again be chosen over \(\mathbb F_p\). For every branch over the new generic first base coordinate, the other \(X\) slots remain independent over the branch field by algebraicity of the latter over the first base coordinate. Apply the **single-vector** bound in the count at this same generic first vector. Thus the curve sum drops from \(B_{2s-1}(u)\) to \(B_s(u)\). We keep \(B_{2s}\) for the number of point contributions.

| \(s\) | \(u\) | Curve sum below | Point count below | Added degree sufficient for points | Whole degree below |
|---:|---:|---:|---:|---:|---:|
| 11 | \(2^{33}\) | \(2^{389}\) | \(2^{796}\) | \(2^{399}\) | \(2^{400}\) |
| 12 | \(2^{59}\) | \(2^{737}\) | \(2^{1496}\) | \(2^{749}\) | \(2^{750}\) |

Use the same finite-subset and rank argument as in [§4 of the count](cuboid_jet_count.md#4-a-simultaneous-equation-without-the-flag-certificate). No new hypotheses on the arithmetic are used. This improves the degree of the equation through all sufficiently large boxes. It does not bound the size of its coefficients or improve a height comparison by itself.

## 4. The graph preserves weighted order

This and the next section are the more speculative part of the argument. They are not needed in §3. Work on the length-\(k\) part, with function field \(E\) finite separable over \(K(X_0,\ldots,X_{k-1})\). On a general formal branch write \(Y=\psi(X)\). All differences of vectors below are Witt differences. I claim the \(i\)-th slot of
\[
                    C(X,\xi)=\psi(X+\xi)-\psi(X)
\]
has no terms of increment weight below \(p^i\). The statement is at the generic point. The substitution of \(X+\xi\) into algebraic functions uses the unique étale formal lift of the branch, so it respects composition. The claim is automatic for \(i=0\).

Suppose \(i\) is the first failure and \(d<p^i\) the smallest positive weight occurring at that slot. The weight-\(d\) part is additive on the Witt group of increments. Indeed
\[
              C(X,\xi+\eta)=C(X,\xi)+C(X+\xi,\eta).
\]
On the right the lower-slot carries have weight at least \(p^i\) by induction. In the weight-\(d\) term of the last summand the change to the center only changes coefficients in higher weight. Hence this first nonzero homogeneous polynomial is an additive character. It factors through \(\xi_0\). To see this over the algebraic closure, it kills the image of multiplication by \(p\), which is precisely the vectors with zero base, by Verschiebung and Frobenius. Consequently the polynomial has the form \(b\xi_0^d\), with \(b\ne0\) and \(d\) a power of \(p\) by the binomial theorem. In particular \(d\le p^{i-1}\).

Fix the free coordinates at a general point of \(W\). In their ordinary complementary slice consider a different parameterization of the \(Y\) slots below \(k\). Move the center to the branch over \(X-[t]\), where \([t]=(t,0,\ldots,0)\), and translate by \(([t],\eta)\) with \(\eta_i=0\) and the other \(k-1\) lower slots of \(\eta\) independent. Set all higher increments to zero. When \(k<s\), adjust the unrestricted higher \(Y\) slots of the center recursively to keep their outputs fixed, which is possible by triangularity and the cylinder property. The \(X\) outputs are already fixed.

The preimage of the original point in this formal map has length \(d\). Indeed the required equality on the lower \(Y\) slots is exactly
\[
                          \eta=C(X-[t],[t]).
\]
The right side in slot \(i\) has order \(d\) in \(t\) since its leading coefficient is nonzero at a general center. All the other \(\eta\)'s are determined. These generate the fiber ideal after taking Witt differences, an invertible triangular coordinate change. The map of formal \(k\)-spaces is therefore finite free of rank \(d\), by the parameter argument of §1.

Let \(\ell\) be the local length of the original equations on the complementary slice. After pullback the length is \(d\ell\). The translation test applies with increments of weights \(1\) for \(t\) and \(p^j\) for \(j\ne i\). Moving the center cannot create terms of lower weight. Hence
\[
 \frac{p^i P^k}{k!\,w(J_0)}\ \le\ d\ell\ \le\
                              \frac{d(uP)^k}{w(J_0)} .
\]
This gives \(p\le p^i/d\le k!u^k\), a contradiction. The argument uses the **whole** increment law in proving additivity, before specializing to \([t]\). That one-parameter line need not itself be a subgroup.

## 5. Recovering the lifted curve

Let \(E_0\) be the relative algebraic closure of \(K(x)\) in \(E\). It is finite separable over \(K(x)\) and contains \(y\). Indeed the higher \(X\) slots are algebraically independent over the algebraic subextension, whose degree is bounded by the finite degree of \(E/K(X)\). Separability follows by base change to the purely transcendental extension. On a smaller open take the corresponding smooth curve \(U\) étale over the \(x\)-line. By choosing a primitive element, lifting its separable equation and inverting the derivative and the required denominators, take a smooth étale lift \(\widetilde U\) over the length-\(k\) Witt ring of \(K\). Shrinking again is allowed.

There is a generic map from the graph to the space of Witt points of this lifted curve. The base point is given by \(E_0\) and the first vector by \(X\). Étaleness gives existence and uniqueness above the base over the nilpotent kernel of the Witt projection. For a regular function lifted on \(\widetilde U\) its Witt value on this map has two useful properties.

* With \(x\) fixed and a base branch chosen, slot \(i\) is polynomial of weight at most \(i p^i\) in the positive slots of \(X\).
* Under \(X\mapsto X+\xi\) its Witt difference has order at least \(p^i\) in slot \(i\).

For the first, assign the positive slot \(j\) the **energy** \(jp^j\) and give fixed bases and constants zero energy. Addition respects the energy bound \(ip^i\) by weight homogeneity and since only indices \(\le i\) occur. For products, write a vector as the Witt sum of the one-slot vectors \(V^a[z_a]\), where \(V\) is Verschiebung. Over characteristic \(p\), the product of two such terms is zero when \(a+b\ge k\), and otherwise has just slot \(a+b\) with value \(z_a^{p^b}w_b^{p^a}\). This follows, for example, by embedding in a perfect field where \(V^a[z_a]=p^a[z_a^{1/p^a}]\). Its energy is at most \((a+b)p^{a+b}\). Using plain weight \(p^j\) separately on both factors would fail for two positive indices. Now solve the primitive equation slot by slot. The coefficient of the next unknown is the derivative at the base raised to \(p^i\). The remaining terms satisfy the energy bound, which also works for inverted units. Since energy dominates weight on the positive slots this gives the assertion.

For the second, the series with slot orders at least \(p^i\) form an ideal of the Witt ring over the increment series. Addition uses homogeneity, and a product uses homogeneity in the increment vector separately. This ideal is contained in the Jacobson radical since every base entry there has zero constant term. The two points of \(\widetilde U\) agree modulo this ideal by the invertible derivative of the lifted primitive equation, factoring the difference of its values. Thus their function values agree as well. Only finitely many shrinkings are needed for the regular functions used below.

### Lifting one more coefficient

Start with any lift \(f\) of \(y\) on \(\widetilde U\). Suppose the Witt difference \(Y-f(X)\) has slots below \(i\) zero on the graph, \(1\le i<k\), and denote its slot \(i\) by \(a_i\in E\). We write \(f(X)\) for evaluating on the unique lifted point above the chosen branch. By §4 and the second property,
\[
                 a_i(X+\xi)-a_i(X)\quad\text{has order at least }p^i.   \tag{4}
\]
Here the difference is ordinary, since the preceding slots of the residual vector vanish on both branches.

First \(a_i=b_i^{p^i}\) in \(E\). In fact vanishing of the linear coefficient in \(\xi_0\) implies that the invariant base derivation on the first vector kills \(a_i\). Its iterates through \(p^{k-1}\) give the other invariant directions, by separability and uniqueness of the extension of derivations to \(E\). They form a basis, so the differential is zero and \(a_i\in E^p\) since the constants are perfect. Take the root in (4). The difference of that root has order at least \(p^{i-1}\) by Frobenius. Iterating proves the assertion.

Next \(b_i\in E_0\). If \(a_i\) were transcendental over \(K(x)\), replace one positive \(X_j,\ 1\le j<k\), by \(a_i\) in the transcendence basis beginning with \(x\). This gives a generically finite projection, possibly inseparable. Fix a general point of \(W\), and on the free slice fix all variables other than \(X_j\), including \(x\). The lifted base branch is locally constant with \(x\) fixed by étaleness. Hence the equation fixing \(a_i\) on this slice is a polynomial equation in the remaining ambient slots of weight at most \(ip^i\) by the first property and the energy bound for subtraction. On the formal curve in \(W\) remaining after those free coordinates were fixed, this is a nonzero equation since the replacement is a transcendence basis. Its local length is at least \(p^i\), since \(a_i=b_i^{p^i}\). But (2) gives
\[
                         p^i p^j\le k!u^k\,i p^i ,
\]
impossible for the chosen \(p\). Thus \(a_i\), and then \(b_i\), are algebraic over \(K(x)\).

Lift \(b_i\) arbitrarily as a regular function on the same étale lift after shrinking, and add \(p^i\widetilde b_i\) to \(f\). This changes slot \(i\) by \(b_i^{p^i}\) and fixes the preceding slots. The induction hence terminates with \(Y=f(X)\) through length \(k\). Generically the field \(E\) is now \(E_0(X_1,\ldots,X_{k-1})\) because all the dependent slots are given by these lifted evaluations. This proves the proposed description.

### What the conclusion does and does not force

A persistent component over a curve would force vanishing along **every** Witt lift in that open chart of the lifted curve, for the specified length, with the remaining slots arbitrary. The height application in §3 needs only the generic first vector, not this last conclusion. The next issue is extension across the removed points. The argument allows poles on an unknown finite cover. It also allows Witt lifts that change with the characteristic. For example, a component given by the graph \(Y=X^2\) really carries a full lift and is a legitimate persistent component for high powers of the last slot of \(Y-X^2\). Any exclusion has to use more than the degree of the input polynomial, for example the requirement that the input be a global section with the seven specified contacts.

## 6. Applying rigidity to the common-factor test

There is a link to the [height argument](cuboid_jet_count.md#6-consequences-with-the-extra-arithmetic-and-certificate-hypotheses) that does not require a large collection of rational boxes on the same curve.

* Suppose an irreducible \(g\) is forced in the output of **every** admissible elimination. Use the inverse coefficientwise Frobenius conjugate if necessary. The [certificate implication](cuboid_flag.md#6-from-the-generic-curve-to-the-polynomial-ring), if valid, gives a bad flag over the generic point of \(g\), with order \(24P\).
* Apply the component chain from the multiplicity argument, now starting at \(b_0=(24-2s)P\) and using \(2s\) steps, \(s\le12\) the current Witt length. The closure of the flag point is irreducible, so it lies in one stationary component \(W\), by choosing the nested components through its generic point. Section 2 forbids a dominant base projection. The image closure cannot be a point, since it contains the generic point of \(g\). Hence it is exactly the curve \(g=0\).
* The conclusion of §§4–5 would force a genuine lifted branch of some length \(1\le k\le s\) over \(g\). It carries all lifts in that branch with arbitrary higher slots, at order at least \(b_0+kP\), since its codimension is \(k\). Here \(s=10\) after the preliminary shortenings of the new conditional calculation, giving at least \((4+k)P\). In the direct length-eleven argument \(s=11\), giving at least \((2+k)P\).
* The branch degree over the separating base coordinate \(x\) is at most \(k!\,u^k\). Indeed the projection with coordinates \(I_0\) is generically finite separable. On a general fiber every point costs at least the volume in (2) of the multiplicity note, and the same weighted Bézout argument bounds the number of points by \(k!u^k\). The field of the graph on its first \(k\) levels is \(E_0(X_1,\ldots,X_{k-1})\), and all higher slots are free. In particular if \(\deg g>j!u^j\) when the separating projection preserves its degree, then \(k>j\).

The local component argument also works with a finite list of input sections, using all their derivatives for \(V\). For a **common** forced curve the certificate implication needs to hold for the ideal generated by all the listed derivatives, not just for each of their separate ideals. The induction in §§4–6 of the flag note uses only existence of one nonzero derivative at a terminal flag, linear combinations, multiplication and differentiating the identities. Thus one may take the terminal derivative from any member, and the independent ordinary identity in its last step from any one nonzero input. For the arithmetic use, one must likewise allow the representative sum in [§5.7 of the preprint](https://arxiv.org/html/2612.17510v2#S5.SS7) to range over the combined list. This uses the same degree and energy bounds on each summand. At the unshortened length this gives a test on the base locus of a family of sections. At the shortened length it is a test on the resulting shortened polynomials. A lifted branch for a shortened polynomial is not automatically a lifted branch for the input before shortening.

By contrast the simultaneous-equation argument requires no extension of the certificate implication to families. It only uses vanishing at the actual integer centers. For any fixed finite family the same direct tests at those centers already apply simultaneously.

## 7. Checks and next questions

The priority checks are the arbitrary-slice length estimate (1), the exchange of a normal column with a lower one, the use of the changing center in §4, and the polynomial weight of the final cut with the base branch fixed. For the last two sections the open issue for application is global control of the permitted lifts, especially at branch points and nodes. The argument does not guarantee a pole-free lift of the entire projective curve.

[Lean](../CuboidJetCount.lean) checks the exchange inequality from the stated length bounds, the strict loss of a power of \(p\), the two exclusion inequalities in §§4–5, the positive-slot energy identity, vanishing under iterates and the simultaneous degree arithmetic. It does not formalize the geometric rigidity theorem. [Sage](cuboid_jet_count_receipt.txt) tested a true length-three residual \(pX+p^2(X^2+X)\), a defective residual with the correct first derivative but a missing higher carry, and an example where the last coefficient has a root depending on a positive slot. It also tested nine nontransverse slice lengths. These are component checks and negative controls.
