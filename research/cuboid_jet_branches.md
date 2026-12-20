# Quantitative control of a persistent lifted branch

**Follow-up.** The [fixed equation argument](cuboid_natural_lifts.md#3-the-first-discrepancy-against-a-fixed-equation) gives a proposed degree below \(2^{261}\) at length twelve. It also tests the natural Witt lifts of a characteristic-zero equation after fewer than \(2^{521}\) exceptional high points. One route works with the slots of that equation directly.

17 December 2026 · [Lean](../CuboidLocalProduct.lean) · [Exact controls](cuboid_local_product.py) · [Z840 replay](cuboid_local_product_receipt.txt)

**Proposed proof for review.** Here are two improvements to the [count](cuboid_jet_count.md) and [rigidity argument](cuboid_jet_rigidity.md).

* A sharper multiplicity comparison and unequal order increments give one rational equation of degree **below \(2^{266}\)** through the squared-edge points of every primitive positive box above the transfer threshold, using the original length-twelve geometry. This has **no coefficient bound**. The proposed threshold with the modified obstruction is still \(T_4(5713929)\). No classification or plane Mordell estimate is used for this conclusion. The separate [height calculation](cuboid_local_product.md) uses the flag test and additional hypotheses.
* In the proposed description by lifted curves, the degree, genus, ramification and number of points lost in obtaining a regular lift all admit bounds independent of the characteristic. In particular a fixed slot budget does not allow arbitrary covers or an unbounded number of separate new pole locations. This does not prove that there are no such curves. The two results are independent after §2.

## 1. Remove a factorial by taking powers on a slice

Use the notation of the two linked notes over an algebraically closed field \(K\) of sufficiently large characteristic \(p\). The \(N\) ordinary coordinates have weights \(w_j\) which are powers of \(p\) dividing \(P=p^{s-1}\). A nonzero polynomial \(F\) has weight at most \(uP\). Write \(V(b)\) for the common zero set of its invariant derivatives through weight \(b\). Work with a reduced irreducible component \(W\) of both \(V(b)\) and \(V(b+gP)\), of codimension \(c\), where \(g\ge1\) is an integer.

Take the local slice in [rigidity §1](cuboid_jet_rigidity.md#1-an-exchange-test-for-two-kinds-of-variables). Let \(J\) be any basis of normal invariant directions modulo the tangent space, and write \(w(J)=\prod_{j\in J} w_j\). At the selected point the completed slice ring \(A\) is finite free of rank \(h\) over the power series ring of the \(c\) normal parameters \(v\). Here \(h\) is the local length of the slice on \(W\). This includes a slice with one additional polynomial equation which is allowed to be nonreduced. As in the previous proof, the formal coordinates come from moving the center on \(W\) and translating by \(v\). The rank assertion uses that these \(v\)'s form a system of parameters on the Cohen–Macaulay slice.

At a point where the full test system is isolated on the slice, choose \(c\) generic constant combinations of the derivatives through weight \(b\) still having an isolated common zero. Call the ideal **of these combinations** \(I\) and its local length \(\ell\). Every one belongs to the monomial ideal in \(v\) of weights strictly above \(gP\), by the second order test on the entire component. Consequently for every \(m\ge1\)
\[
     \ell\binom{m+c-1}{c}\ \ge\ \mathrm{length}(A/I^m)
               \ \ge\ h\,\frac{(mgP)^c}{c!\,w(J)} .
\]
For the first inequality, \(I^j/I^{j+1}\) is generated over \(A/I\) by at most the number of degree-\(j\) monomials in the \(c\) generators. The second follows by the same simplex count as before after passing to the \(m\)-th power. Dividing out \(m^c/c!\) and taking the limit gives
\[
                          \ell\,w(J)\ge h(gP)^c.                    \tag{1}
\]
The full system may have more than \(c\) generators. Using its length on the left would not justify the first inequality. The generic combinations can be chosen at once at finitely many isolated points on the same slice.

For a fixed ordinary projection \(I_0\) with complement \(J\), weighted Bézout on its fiber bounds the sum of these lengths by \((uP)^c/w(J)\). Thus the sum of the fiber lengths on the components is at most \((u/g)^c\). With different ordinary and invariant bases the exchange inequality becomes
\[
                       h\,w(I_0^c)\le (u/g)^c w(J).
\]
So all strict losses of a factor \(p\) excluded in the previous proof remain excluded. In the slice leaving one more free variable of weight \(w\), impose a polynomial of weight \(q\). With the original complementary normal basis the strengthened version of the second slice inequality, **summed over isolated points**, is
\[
                         \sum h\,w\ \le\ (u/g)^c q .                \tag{2}
\]
Use the extra polynomial itself and \(c\) generic combinations on its hypersurface. In all three comparisons the substitution of ordinary variables by powers multiplies the lengths by the product of the substituted weights. This remains essential in inseparable cases.

## 2. Unequal increments and the two kinds of projection

Take positive integers \(g_1,\ldots,g_N\) and test at successive levels \(P\sum_{i\le j}g_i\), starting at zero. The codimension crossing proof still chooses some \(c\) such that the component has codimension \(c\) and occurs at levels \(c-1,c\). Use (1) with \(g=g_c\).

Here are checks on the structural steps used in the counts. Over a perfect field, the ranks of the coordinate differentials on a smooth open cannot exceed the corresponding transcendence degrees. Greedy choice of these differentials in increasing order of weight gives a separating projection. The complement works for the invariant increments as well because their inverse differential matrix is lower unitriangular. At every boundary between levels, a deficit of the differential rank would decrease the weight of the greedy algebraic basis, violating the exchange inequality. A projected tangent combination of invariant columns at one level must be tangent in full. Otherwise it has a nonzero coefficient on some higher normal column, which can then be replaced by a lower column. These checks apply in either one or two vectors. We use \(D_i^p=D_{i+1}\) for the invariant derivative in a single vector. Its iterate is invariant, and at the identity the only possible entry by weight is the next one, with value \(-(p-1)!=1\) in characteristic \(p\).

**One vector of length \(s\).** The base of every positive-codimension stationary component is fixed. Otherwise the first invariant column is tangent and so are all its iterates. More generally let \(c'\) be the number of initial slots constant on the component. If all are constant this is a point. Otherwise the next slot has nonzero differential by rank equality, so its invariant column and all later columns are tangent. Dimension now forces \(c'=c\) and the component is the full fiber over its first \(c\) slots. This gives one common choice of free coordinates at each \(c\). Thus at most
\[
                     A_s(g)=\sum_{c=1}^s \lceil u/g_c\rceil^c         \tag{3}
\]
distinct first-slot values occur at the final level. There is no charge here for a preliminary elimination.

This applies to the flag test over a generic first vector. Exchange or shear the two vectors so that the same projection of the finite collection of candidate plane curves is separating and degree preserving. Each prescribed flag remains generic in the first vector. At each step the coefficient of its fresh free slot is the appropriate Frobenius power of the nonzero projected tangent coefficient. All the conjugate second base coordinates then occur over the generic first vector by field embeddings. Thus (3) bounds the sum of the degrees of these distinct curves. One can use ordinary elimination independently to bound the candidate list in advance, as in [count §3](cuboid_jet_count.md#3-projection-onto-the-base-of-two-witt-vectors).

**Two vectors of length \(s\).** A component cannot project dominantly to the plane by the two invariant base columns and their iterates. Choose one shear \(X'=X+[a]Y,\ Y'=Y\) over \(K\) for all the finitely many plane image curves of stationary components. Here \([a]\) is the one-slot Teichmüller representative. This homogeneous additive change and its inverse preserve the order tests. Avoid directions giving points at infinity of the closures or an identically zero directional derivative. An irreducible reduced plane equation over a perfect field cannot have both partials zero. Thus no preliminary bound on the number of directions over a *finite* field is needed for this version.

On a component mapping to a curve the tangent vector \(D_{X,0}+\gamma D_{Y,0}\), with \(\gamma=dy/dx\) on the curve in the new coordinates, acts on functions of \(X\) alone as \(D_{X,0}\). Its successive restricted \(p\)-th iterates are derivations supplying independent \(X\) columns. Once two dimensions enter at a level, the pure second direction there and all its iterates are tangent. It follows as in [rigidity §2](cuboid_jet_rigidity.md#2-consequences-of-the-exchange-test) that the common free projection at codimension \(c\) uses every \(X\) and all \(Y\) from slot \(c\) on, with \(c\le s\). The fiber degree is at least the degree of the image curve since the added free coordinates are independent over its field. Therefore (1) bounds the total degree of the distinct image curves again by (3), using the first \(s\) increments only. The remaining components project to single points. Allow every ordinary projection for them, giving at most
\[
                 B_{2s}(g)=\sum_{c=1}^{2s}\binom{2s}c\lceil u/g_c\rceil^c .
                                                                    \tag{4}
\]
In particular the possible isolated points are counted, even though the curve argument does not explain them. The projection statements so far use neither the all-orders graph argument nor a plane height theorem.

## 3. Budgets and the simultaneous equation

Retain the notation of [Asiryan v2 §§5.3–5.7](https://arxiv.org/html/2612.17510v2#S5.SS3). Write the geometric weight after descent and clearing the seven lines as \(uP=(7r-t_*)P\). The order allowed for the initial zero test will be \(RP\), and we reserve another \((4(s-1)+3)P\) for the certificate in the [companion proof](cuboid_local_product.md). Let \(\tau\) be the loss in \(b_{\nu j}=2rk_{\nu j}-\tau\).

| Length | Source | \(r\) | \(t_*\) | \(u\) | \(R\) | \(\tau\) |
|---:|---|---:|---:|---:|---:|---:|
| 11 | [Extra conics](cuboid_eleven.md) | \(10^9\) | 50000 | 6999950000 | 928 | 13000 |
| 12 | [Asiryan §4](https://arxiv.org/html/2612.17510v2#S4) | \(64\cdot10^{15}\) | \(32\cdot10^{12}\) | 447968000000000000 | \(2^{39}\) | \(8\cdot10^{12}\) |

This requires a change to the contact allowance. With the same scalar bound as in the preprint the lower bound on the gap in the degree estimate is
\[
 D_d-\sum_i d_i w_{x_i}
   \ \ge\ 2t_*\frac{\log a_{\max}}{\log D}-7\tau-7r/10^{12}>2.
\]
Here \(D\) is the body, \(a_{\max}\ge D/\sqrt3,\ \log D>100\). The last comparison uses \(\log a_{\max}/\log D>0.99\). This follows by sorting the edge weights, the two partial degree bounds and the product estimate in that §5.3. In §5.7 the gap \(2\) suffices in place of \(40t\), since \(K(D_d-2)+14r\le K(D_d-1)\) for the integer digit parameter \(K\). The upper bound \(D_d\le14r\) persists. The independent discrepancy expansion still costs \(P\), and
\[
             (s+2)(R+4(s-1)+3+1)<\tau<2r.
\]
Thus the same Teichmüller scaling supplies the divisibility. Higher derivative order does not raise the separate degrees or energies of the retained slots, since the addition law is homogeneous in degree and uses no higher slots. These changes affect neither the number nor the type of label entries. They do require the proposed extended use of the arithmetic argument.

For the single vector use the following lists \(G\), indexed from 1. For two vectors concatenate two copies of \(\lceil G/2\rceil\) entrywise rounded up.
\[
  G_{11}=(1,1,2,4,7,14,28,56,112,224,448),\qquad
  G_{12}=(2^{27},2^{28},\ldots,2^{38}).
\]
Both sums in each version are at most \(R\). Direct integer bounds with the ceilings in (3)–(4) give the following strict upper bounds.

| \(s\) | \(A_s(G)\) for flags | Two-vector curve sum | Point count | Simultaneous degree |
|---:|---:|---:|---:|---:|
| 11 | \(2^{263}\) | \(2^{274}\) | \(2^{550}\) | \(2^{276}\) |
| 12 | \(2^{248}\) | \(2^{260}\) | \(2^{530}\) | \(2^{266}\) |

Use the [integer-center argument](cuboid_jet_count.md#41-a-test-at-just-the-integer-center) with the increased tests, \(\mu=1,\ b=1024,\ n_0=10\). The representatives here are just \(t_0 f_\alpha,m_0 L_\alpha\) in the notation of the preprint. The gap and divisor comparisons above cover every derivative under consideration. The remaining label, helper and probe estimates are unchanged. A choice of section and derivative witnessing failure for arbitrarily large certificate primes would contradict the obstruction at that fixed integer target. Thus the tests hold simultaneously for a finite set of boxes after finitely many exceptional primes are removed.

Take the product of the distinct curve equations with one polynomial through the isolated points. For \(s=12\) the extra degree \(2^{265}+2^{264}\) suffices by counting monomials. The same calculation uses \(2^{275}+2^{274}\) at length eleven. Homogenize and take the rank argument on every finite subset over arbitrarily large characteristics as in [count §4.2](cuboid_jet_count.md#42-from-reductions-to-characteristic-zero). This proves the proposed simultaneous equation. In the notation \(T_0(n)=n,\ T_{j+1}(n)=2^{T_j(n)}\), the threshold indices for \(T_4\) are 363514511370 and 462654832650 respectively with the quoted obstruction, or 5713929 in both cases with the [modified estimate](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54). This argument does not control coefficient height, compute the equation, or say how many points on it are boxes.

## 4. A common pole bound on a lifted component

For the rest assume the graph conclusion of [rigidity §§4–5](cuboid_jet_rigidity.md#4-the-graph-preserves-weighted-order). Here we study an actual two-vector stationary component over a curve, at codimension \(k\) with order gap \(gP\). This includes the component through a bad flag, by the two-vector chain of §2 with total order at most \(RP\). A bad flag in this use has to survive the tests at that order.

The preceding proof of the graph condition uses an additive *first* defect of weight \(d<p^i\). In the cocycle the change of the center contributes positive additional weight and earlier carries start at \(p^i\). Additivity kills the image of multiplication by \(p\) on the increment group over the algebraic closure, forcing \(d\le p^{i-1}\). On moving the center by \(-[t]\), all complementary increments except the omitted one are solved by the triangular difference law. The remaining equation has order \(d\). The finite free substitution of this rank contradicts the length bounds. For the lift itself, the residual with lower slots zero has ordinary difference of order at least \(p^i\). The invariant base derivative and its iterates kill it. Taking the \(p\)-th root divides the minimum weight by \(p\), so \(i\) consecutive roots are justified. Transcendence of a residual over the base would exchange it with a positive free slot of weight at least \(p\). At fixed base the defining slice has weight at most \(ip^i\) by the positive-slot energy estimate, yet length at least \(p^i\), contradicting (2). These are the steps needed from the local proof.

Let \(E\) be the relative algebraic closure of \(K(x)\) in the length-\(k\) graph field, \(C\) its smooth complete curve, \(r_0=[E:K(x)]\). Use a separating coordinate \(x=X_0\). The field of the graph through slot \(k-1\) is \(E(X_1,\ldots,X_{k-1})\). Set \(M=\lceil u/g\rceil^k\). The degree comparison of §1 gives \(r_0\le M\). Enlarge \(p\) past all fixed bounds including \(M\).

Fix the positive \(X\) slots and the unrestricted higher slots to general constants. On this slice write \(y_i\in E\) for \(Y_i\), \(0\le i<k\). The remaining curve is generically parameterized birationally by \(C\). Indeed on the open of the étale lift each \(Y_i\) is a polynomial in the positive free slots over \(E\). Conversely a primitive generator of \(E\) is a rational function in the graph coordinates. General constants preserve a nonzero denominator for this equality and avoid the exceptional closed subsets generically, by the product description on the open. They can also be chosen so that at each place of \(E\) the valuation of each \(y_i\) at a pole of a coefficient is the minimum of the coefficient valuations. There are only finitely many such places and the leading polynomial at each is nonzero.

With integer normalized orders define an effective rational divisor on \(C\)
\[
     \mathcal R_v=\max\big(0,-v(x),\max_{i<k}(-v(y_i)/p^i)\big).
\]
Then
\[
                            \deg\mathcal R\le M.                     \tag{5}
\]
In fact a general linear combination of \(x^P\) and the \(y_i^{P/p^i}\) has pole divisor \(P\mathcal R\), by simultaneous avoidance of finitely many cancellations. It is nonconstant since \(x\) has a pole. A general fiber has total length \(P\deg\mathcal R\) on \(C\), including inseparable multiplicities. It misses the finite exceptional subset. The cut has weight \(P\) with the one extra variable \(x\) of weight one, so (2) proves (5). This controls an entire pole divisor at once. Separate degree estimates for different slots would introduce a factor \(k\).

## 5. Bounding the hidden cover by comparing the first differing slots

Let \(L\) be the Galois closure of \(E/K(x)\), \(n=[L:K(x)]\). The group embeds in \(S_{r_0}\), so \(p>r_0\) suffices for tameness even if \(n\) is much larger than \(p\). For two distinct embeddings \(\sigma,\tau:E\hookrightarrow L\) take the first \(i\) where their \(Y_i\)'s differ as polynomials in the positive slots. We may and do specialize as in §4 without killing any of these finitely many differences.

**First differences have roots.** There is a nonzero \(d_{\sigma\tau}\in L\) with
\[
              d_{\sigma\tau}^{\,p^i}=\sigma y_i-\tau y_i .           \tag{6}
\]
Before specialization the difference vector has preceding slots zero. Both conjugate graphs satisfy weighted continuity, so the ordinary difference of their \(i\)-th slot difference under increments has order at least \(p^i\). This uses commutativity of the Witt group to subtract the two increments. The repeated-root proof from rigidity now works on the finite separable extension \(L(X_1,\ldots,X_{k-1})\) of the vector field. The \(p^i\)-th root belongs to that field and is polynomial in the positive slots by integral closedness of the polynomial ring over \(L\). Specialize to obtain (6). In particular this does not require that each \(y_i\) itself have a root.

For the polar degree on the smooth curve of \(L\), (5) gives
\[
                       \deg_\infty d_{\sigma\tau}\le 2Mn/r_0 .       \tag{7}
\]
Indeed pull back the pole bounds along each embedding and divide by \(p^i\). The total absolute valuation sum is twice the polar degree.

**Ramification.** The sum \(R_x=\sum_{v\in C}(e_v-1)\) for \(x:C\to\mathbb P^1\) satisfies
\[
                R_x\le4M(r_0-1),\qquad
                g(C)\le 1-r_0+2M(r_0-1).                             \tag{8}
\]
To see this take a place on the Galois closure over a place of \(K(x)\). The residue field is algebraically closed, so decomposition equals inertia, cyclic of order \(e\) prime to \(p\). Its orbits on the embeddings have sizes \(l\) equal to the ramification indices on \(C\). This follows by intersecting the inertia group with the conjugate of the subgroup fixing \(E\), or from [the Galois ramification description](https://stacks.math.columbia.edu/tag/09E3).

For a distinct pair in one orbit choose \(\delta\) in inertia taking the first embedding to the second. The sum of the translates of \(d_{\sigma\tau}\) over the powers of \(\delta\) is zero. Its \(p^i\)-th power telescopes by (6). If \(d_{\sigma\tau}\) is regular there, its residue is thus zero since the order of \(\delta\) is prime to \(p\). A pole is possible, so it is the **absolute** valuation that is necessarily positive. The common stabilizer in inertia has order \(e/l\) since inertia is cyclic. It fixes (6) and its unique root, so that valuation is a multiple of \(e/l\). Each orbit therefore contributes at least \(l(l-1)e/l=e(l-1)\) to the ordered-pair sum. There are \(n/e\) places upstairs. Summation gives at least \(nR_x\), whereas (7) gives at most \(4Mn(r_0-1)\). Now use [tame Riemann–Hurwitz](https://stacks.math.columbia.edu/tag/0C1B).

**An explicit degree for a primitive element.** Group the embeddings by agreement through the slots strictly below \(i\). For each sheet subtract from its \(i\)-th value the average of the values at this same index on its group, then take the \(p^i\)-th root. This is possible by (6), since each group has size at most \(r_0<p\). For the identity embedding the resulting \(z_i\) belongs to \(E\) by Galois invariance under its stabilizer. These functions distinguish every pair of embeddings at the first differing slot. For \(\pi:C\to\mathbb P^1\) given by \(x\), their poles are all bounded by \(\pi^*\pi_*\mathcal R\). Indeed after pulling back to the Galois closure this bound dominates the pullback of \(\mathcal R\) by every embedding, and the maximum rule for pole orders applies to each average and root. Thus a general constant linear combination \(z\) satisfies
\[
                E=K(x,z),\qquad \deg_\infty z\le r_0 M .
\]
In particular there is an affine plane model with degree in \(z\) at most \(r_0\) and degree in \(x\) at most \(r_0M\), by the two function degrees. For \(r_0=1\) take \(z=0\). This is a representation over the residue field. The coefficients need not stay fixed as the characteristic varies.

## 6. How many points can be omitted

Remove from \(C\) the points over infinity and the ramification points of \(x\). On the remaining open remove also any poles of the \(y_i\). At such an additional pole \(v\), take the first index \(i\) having a pole. Then
\[
                            -v(y_i)\ge p^i.                         \tag{9}
\]
For \(i=0\) this is integral valuation. Otherwise work on an affine étale neighborhood in \(C\) with the lower-slot polynomials regular. They really are regular coefficient by coefficient there by our choice of specialization. Lift the neighborhood étale over the \(x\)-line over the length-\(k\) Witt ring of \(K\), using [invariance of the étale site under nilpotent thickenings](https://stacks.math.columbia.edu/tag/04DY). Take regular lifts of functions on this affine neighborhood.

Start with a regular lift of \(y_0\). At any stage \(j<i\) where lower slots agree, the first residual is \(b_j^{p^j}\) over \(E\) by the local graph argument. The Hensel evaluation uses only regular functions because the base projection is étale. The regular residual implies \(b_j\) is regular there, after shrinking around \(v\) if needed. Add \(p^j\) times a regular lift of \(b_j\). At stage \(i\) the residual still has a \(p^i\)-th root over \(E\), but at the chosen specialization it differs from \(y_i\) by a regular term. Its pole order is a positive multiple of \(p^i\). This proves (9). In this reasoning a different étale model may be used for the local graph argument, since only the two order and energy properties of regular lifts are used.

Every extra point therefore costs at least one in (5). All told, the number removed is at most
\[
             r_0+R_x+M\le r_0+4M(r_0-1)+M\le4M^2.                   \tag{10}
\]
The remaining open is affine. Applying the same induction there gives one regular lift on that open through the required length. The points above the seven branch lines may be removed separately if one wants to work only where all seven forms are units. Unless the curve is contained in one of them, each affine form contributes at most \(M\) zeros by (5) and the line at infinity was already removed. Allowing \(7M\) more points suffices. No assertion that a branch lifts through the nodes is needed.

## 7. What this leaves open

Equations (5)–(10) control the complexity of the **cover** and the set lost on passing to a regular lift. They do not eliminate that cover, force a lift of a prescribed characteristic-zero integral model, or show that every allowed section cannot vanish on it. For instance over \(x=z^e\) with \(e\) prime to \(p\), a deformation containing \(p[z^2]\) and \(p^2[1/(z-1)]\) can first distinguish sheets in two different slots. Brackets here describe values on a Teichmüller input, using ordinary functions on the étale lift for the deformation. There can be an extra pole away from ramification. The [controls](cuboid_local_product.py) check examples of this kind. They do not impose all seven global contacts.

The next obstruction to seek is a bound for the **common** restriction of global sections to these regular lifts, with the contact orders paid at the finitely many excluded points. Any argument using a specific forced coefficient form needs the [polynomial certificate](cuboid_local_product.md) or an independent replacement. A plane equation obtained by (3) and (4) is insufficient.

[Lean](../CuboidLocalProduct.lean) checks the limiting implication from the power inequalities, the orbit charge, cancellation of a regular residue, the numerical genus and omitted-point deductions, both schedules and the arithmetic contact margins. It does not prove the geometric, field-theoretic or transfer inputs. [Sage on the Z840](cuboid_local_product_receipt.txt) checks 36 thickened intersections with transverse and inseparable cuts and 144 ordered conjugate pairs on tame covers, including poles over ramification and a new pole over an unramified value.
