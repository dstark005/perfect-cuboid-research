# When the lifted equation is forced by the integral points

**Follow-up.** [Intersecting the simultaneous equation with the small factors](cuboid_length_lattice.md#7-a-second-consequence-without-an-upper-endpoint) gives a conditional absolute count of high boxes. The same note uses separate hypotheses for an enumerable interval search with 168 to 456 lattice coordinates.

18 December 2026 · [Lean](../CuboidNaturalLifts.lean) · [Sage controls](cuboid_natural_lifts.py) · [runner](cuboid_natural_lifts_run.sh) · [Z840 receipt](cuboid_natural_lifts_receipt.txt)

**Conditional reduction for review.** Work with positive primitive perfect cuboids including the possibility that all three cosine pairs are independent. Write \(T_0(t)=t,\ T_{j+1}(t)=2^{T_j(t)}\). For the length-twelve version put \(H_0=T_4(462654832650)\), or \(T_4(5713929)\) under the additional modification of the obstruction lemma. Call a box high when its body \(D\ge H_0\). These are **starting thresholds**. No upper cutoff on the body is used.

1. Under the integer-center and geometric hypotheses below, one rational plane equation of degree \(<2^{261}\) contains the squared-edge points of every high box. This improves the [earlier degree](cuboid_jet_branches.md#3-budgets-and-the-simultaneous-equation). The proof provides no bound on the coefficients independent of the points.
2. After fewer than \(2^{521}\) exceptional high boxes, curves of total degree \(<2^{259}\) suffice. Each retained curve passes a new test. At arbitrarily large certificate primes **the original integer equation of that curve**, evaluated with Witt arithmetic, forces the vanishing of every admissible section and its invariant derivatives through weight \(2^{34}p^{11}\) on the entire smooth family of lifts. Unknown covers and deformations can be removed in this application. There are still exceptional points.
3. For integer \(H\ge H_0^{64}\), fewer than \(H^{1/16}\) genuine boxes through \(H\), even counting three rows per box, lie outside a more restricted collection. Every remaining curve has degree \(2\le e\le64\), contains two adjacent vertices of the four core lines, and satisfies \(e2^r\le64\) for the geometric square-class dimension of §5. Odd degrees are at most 15. The numerical and incidence restrictions alone need only the simultaneous equation.

The third statement counts actual solutions. We do not have the equations, a way of listing all the possible inputs at this cost, or a bound of this size on the [earlier sieve output](cuboid_full_quotient.md). The two counting arguments in §§5–6 apply independently to any given absolute plane curve of the indicated degree.

## 1. Inputs and two budgets

Let \(x,y,z\) be the ordered edges. The projective squared point is \((X:Y:Z)=(x^2:y^2:z^2)\). It determines the primitive positive ordered triple. Use the chart \(Z=1\), normalizing by the third coordinate with Witt division. At each sufficiently large \(p\equiv1\bmod4\) work over \(K=\overline{\mathbb F}_p\) with length \(s\), top weight \(P=p^{s-1}\). Use the following inputs, each a separate review obligation.

* The [integer-center transfer](cuboid_jet_count.md#41-a-test-at-just-the-integer-center) with the [increased contact budgets](cuboid_jet_branches.md#3-budgets-and-the-simultaneous-equation) is assumed. For any **fixed finite** list of high boxes, at all sufficiently large such primes the actual normalized Witt centers pass all invariant derivative tests through weight \(RP\) for all admissible sections. The section polynomials have weight at most \(uP\) and at least one is nonzero. The word admissible refers to sections meeting the seven contact and degree conditions there. Arbitrary polynomials of that weight would not work.
* Use the [stationary component and weighted slice estimates](cuboid_jet_branches.md#1-remove-a-factorial-by-taking-powers-on-a-slice) §§1–2. In particular the second slice bound counts **length**, including inseparable multiplicity. A stationary component here means an irreducible component at two consecutive derivative levels.
* Section 3 gives a direct argument using the preceding slice and tangent inputs. Section 3A gives another route if the [generic graph conclusion](cuboid_jet_rigidity.md#4-the-graph-preserves-weighted-order) §§4–5 and the [pole estimates](cuboid_jet_branches.md#4-a-common-pole-bound-on-a-lifted-component) are accepted. Neither proof requires a regular lifted graph at omitted points.

Take the **joint** loci of the tests for all sections. The same slice arguments use a finite list since the space of polynomials of bounded weight is finite dimensional for each prime. Each generator at the lower level has the required increment vanishing on the higher locus. Generic combinations of the generators still have it. The codimension crossing and graph arguments use just these facts, the common weights and the same isolation on the slice. There is no arithmetic assumption on a generic combination over \(K\).

Use the schedules [inc11 and inc12](../CuboidNaturalLifts.lean), denoted by \(g_1,\ldots,g_{2s}\). Put \(a_j=a_0+\sum_{i\le j}g_i,\ a_{2s}=R\) and
\[
 M_j=\lceil u/g_j\rceil^j,\qquad A=\sum_{j=1}^s M_j,\qquad
 B=\sum_{j=1}^{2s}\binom{2s}j M_j.
\]

| Length | \(u\) | \(a_0\) | \(R\) | \(A<\) | \(B<\) | \(2B+2A^2<\) |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 6999950000 | 16 | 928 | \(2^{271}\) | \(2^{543}\) | \(2^{544}\) |
| 12 | 447968000000000000 | \(2^{34}\) | \(2^{39}\) | \(2^{259}\) | \(2^{519}\) | \(2^{521}\) |

The length-eleven alternative also uses [the extra conics](cuboid_eleven.md), with \(T_4\) index 363514511370 or 5713929 respectively. Sections 5–6 below use length twelve.

Starting at \(a_0P\) leaves the first locus proper. For any center surviving the last test, take a nested chain of components containing it. Their codimensions start at least one and end at most \(2s\), so for some \(k\) the component has codimension \(k\) at both levels \(a_{k-1}P,a_kP\). The two components then coincide. At most \(B\) base points come from components with point image. The other components project to curves of total degree at most \(A\) and have \(k\le s\).

## 2. First choose the equation in characteristic zero

For a finite set of high points, at most \(B\) rows can be discarded so that degree-\(A\) homogeneous evaluation has a nonzero kernel modulo every sufficiently large certificate prime, with the choice of discards allowed to vary. Pass to an infinite subset with identical discards. Every maximal column minor is then zero over the integers. If there are fewer rows than columns the kernel is automatic.

The same discard bound holds on the entire set. Failure with zero deletions has a finite witness by a basis of rows. For failure with \(b>0\) deletions take such a basis and adjoin, for each basis element, a finite witness for failure with \(b-1\) deletions after removing that element. Any successful deletion has to remove some basis element. This proves the induction, as in [the earlier rank argument](cuboid_jet_count.md#42-from-reductions-to-characteristic-zero).

Thus there is a primitive squarefree homogeneous integer polynomial \(F\) of degree \(d\le A\) containing all but at most \(B\) high points. Take its squarefree part after finding the kernel. A constant is allowed if nothing remains. A second form through the discarded points can be taken of degree \(2^{260}\) by counting coefficients. Multiplication gives the claimed \(2^{261}\) bound. For length eleven replace 260 and 261 by 272 and 273. We keep \(F\) alone in the next argument.

## 3. The first discrepancy against a fixed equation

Fix \(p\) large enough for all previous conclusions and good reduction of the finitely many components of \(F\), with distinct factors still distinct and geometrically reduced. Make one generic shear on the two Witt vectors as in [the two-vector argument](cuboid_jet_branches.md#2-unequal-increments-and-the-two-kinds-of-projection). Write \(t\) for the free base coordinate. Throughout, the equation is evaluated with its **integer coefficients modulo \(p^s\)**, composed with the inverse Witt shear. Lifting the residue coefficients individually by Teichmüller representatives would change the test.

We first give an argument **directly in the slots of the fixed form**. It avoids reconstructing a regular lifted graph. Write \(F_j\) for the Witt slots of the dehomogenized evaluation. By Witt homogeneity \(F_j\) has ambient weight at most \(dp^j\).

For each stationary component \(W\) over a base curve at codimension \(k\), the projection and tangent inputs in §1 give a cylinder over the first \(k\) slots of both vectors. The first vector is free and the second is locally an étale branch over it through length \(k\). More precisely the truncated function field \(E\) is finite separable over \(K(X_0,\ldots,X_{k-1})\), with \(t=X_0\). We use this finite projection, allowing any number of sheets. Suppose \(i<k\) is the first slot with \(a=F_i|_W\ne0\). We will prove
\[
        a=b^{p^i}\quad\text{in }E,\qquad b\text{ algebraic over } K(t).      \tag{D}
\]
For \(i=0\) this follows from the base image. For \(i>0\) that image is a component of \(F_0=0\). The shear and good reduction make the base partial in the second coordinate nonzero at its generic point.

**An omitted increment.** If the first claim fails, write \(a=b^{p^h}\) with \(h<i,\ b\notin E^p\). The invariant derivative \(D_{X,0}\) extended to \(E\) does not kill \(b\). Otherwise its successive \(p\)-power iterates would also kill it. They extend the other invariant first derivatives uniquely by separability and form a basis of derivations, which would imply \(b\in E^p\). Thus along \(X\mapsto X-[T]\) on this branch the ordinary change in \(a\) has exact order \(p^h\) at a general point.

Fix the free coordinates on the usual normal slice at this point. Move the center along that branch to \(X-[T]\), using a Teichmüller vector \([T]\). Return its first vector by this increment. Prescribe the **Witt difference of the values of \(F\)** from the moving center to the output through length \(k\), with independent increments \(\zeta_j\) of weights \(p^j\) except \(\zeta_i=0\). This uniquely solves formally for the actual second-vector increment through length \(k\). In slot zero use the invertible partial and in each later slot its Frobenius power. As the component is a cylinder, the moving center's unrestricted higher second slots can be chosen to keep the outputs fixed there with zero higher increments.

The actual increments so solved have no terms below weight \(p^j\) in slot \(j\). In the Witt ring over the power series ring in \(T,\zeta\), vectors with these order bounds form an ideal by addition homogeneity and multiplication bihomogeneity. The change arising from \([T]\) alone belongs to this ideal. With the first vector now fixed, the change in \(F\) is the second-vector difference times a unit by polynomial factorization and the invertible base partial. This proves the order assertion without any assertion about the order of increments on the graph itself.

The formal map to the complementary \(k\)-space has fiber length \(p^h\) at the starting point. Indeed to return to that point the prescribed differences must equal the original \(F\) minus its moving value in the Witt ring. The slots below \(i\) on both are zero, so the omitted equation is precisely the ordinary change in \(a\). The other parameters are determined. These equations give the fiber ideal by the same formal invertibility. Thus the substitution is finite free of rank \(p^h\) by the regular system-of-parameters argument on the slice.

Let \(\ell_0\) be the length of the lower tests on the original ordinary slice, using generic combinations as in §1. With \(w=\prod_{j<k}p^j\), weighted Bézout gives \(\ell_0 w\le(uP)^k\). After this substitution the order test applies at the moving center on \(W\). The parameter weights now have product \(w/p^i\), since \(T\) has weight one. Counting monomials through weight \(P\) gives
\[
               p^i P^k\le k!\,w\,p^h\ell_0\le k!\,p^h(uP)^k.
\]
This is impossible for \(p>k!u^k\). Here one only needs the elementary simplex inequality, since this step rules out a loss of a full factor of \(p\).

**Dependence on the base.** If \(a\) is transcendental over \(K(t)\), exchange it with a positive free \(X_j,\ 1\le j<k\), in a transcendence basis beginning with \(t\). Fix the other free slots at a general point. The equation setting \(F_i\) to its value there cuts the resulting formal curve on \(W\) in isolated length at least \(p^i\), because \(a=b^{p^i}\) and \(b\) is regular at a general point. Apply the extra-equation slice estimate with weight \(dp^i\) and the extra variable of weight \(p^j\). It gives \(p^ip^j\le M_k d p^i\), impossible for sufficiently large \(p\). This proves (D).

**One common slice for every possible first discrepancy.** At each \(k\) fix the free slots except \(t\) to general constants simultaneously on all such \(W\). Each \(W\) with a nonconstant discrepancy \(a\) has a resulting curve dominating the \(t\)-line and generically in the good open, by the common generically étale projection. Choose one such curve per \(W\) and take its smooth completion. The function \(b\) restricts there, choosing constants so its expression is generically defined. The image of this complete curve by \((t,Y_0,F_i)\) in \((\mathbb P^1)^3\) contains the image of **all** of \(W\). In fact the latter has irreducible closure of dimension one by (D), and the slice has dense image in it by the nonconstant \(t\). Consequently at most \(\deg_\infty b\) distinct base values on \(W\) support a point with \(F_i=0\), including points outside the open. A nonzero constant discrepancy contributes none.

Use a single general linear combination
\[
                       J=\sum_{j<k} c_j F_j^{P/p^j}
\]
of weight at most \(dP\). On each chosen complete curve its polar degree is at least \(P\deg_\infty b\), by the term \(b^P\) and simultaneous avoidance of finitely many leading cancellations. A common general fiber misses the omitted points, intersections and failures of étaleness for the original free projection. Apply the second slice bound of §1, which includes inseparability in these lengths. It gives
\[
                    \sum_{W\text{ at } k}P\deg_\infty b\le M_k dP
\]
over the nonconstant discrepancies. Summing gives at most \(dA\) failed base values. For components with no discrepancy, use the agreement paragraph below. Thus this route does not require the general weighted continuity, regular lift, ramification or genus claims in the earlier notes.

## 3A. Alternative proof using a regular lifted graph

For a stationary \(W\) of codimension \(k\) projecting to a curve, the common free projection uses the first vector and all second-vector slots from \(k\) onward. On the generic graph the first \(k\) slots of the second vector are evaluations of one regular function on an étale lift over the \(t\)-line of an open of a smooth complete curve \(C_W\). The positive free slots of the first vector are independent. This is where the graph hypothesis enters.

**Aggregate pole budget.** Specialize the free slots other than \(t\) to general constants simultaneously for all these components at the given \(k\). Write \(y_i\) for the resulting second-vector values on \(C_W\). At a place with normalized order \(v\) set
\[
  {\cal R}_{W,v}=\max(0,-v(t),\max_{i<k}-v(y_i)/p^i).
\]
We can sum the pole estimate over \(W\) before spending the degree allowance,
\[
                    \sum_{W\text{ at }k}\deg{\cal R}_W\le M_k.       \tag{1}
\]
Indeed each specialized slice contains a dense open birational to \(C_W\). The graph coordinates recover a primitive generator by a rational expression whose denominator remains generically nonzero at general constants. Choose the constants also so the generic points avoid all other components of the lower locus. This is possible by dominance of the common projection and the product description on the open. A **single** general linear combination of \(t^P,y_i^{P/p^i}\) has pole divisor \(P{\cal R}_W\) on each curve. A common general fiber avoids the finitely many missing points, intersections and failures of the free étale projection on these opens. The sum of its local lengths is \(\sum_W P\deg{\cal R}_W\), also for inseparable maps. Apply [the second slice bound (2)](cuboid_jet_branches.md#1-remove-a-factorial-by-taking-powers-on-a-slice) with this one additional equation of weight \(P\) and extra variable of weight one. The isolated lengths sum to at most \(P(u/g_k)^k\). This gives (1).

**Dichotomy.** Evaluate the first \(k\) slots of \(F\) at the generic graph. If some slot is nonzero, the first such slot \(i\) equals
\[
                       b^{p^i},\qquad 0\ne b\in K(C_W).                \tag{2}
\]
In particular it is independent of every positive free slot. To see this work in the coordinate ring of the étale lift on a smaller affine open. The evaluation comes from a regular element of that ring. Vanishing of its reduction implies divisibility there by \(p\). Inductively, for an element \(p^j h\) the first \(j\) Witt slots vanish and slot \(j\) is \(\bar h^{p^j}\), by multiplication by \(p\) over a characteristic-\(p\) algebra. If it vanishes generically, the reduction is zero on the reduced open, so one can divide again. This proves (2). No choice of a root of an arbitrary slot was made.

By Witt homogeneity the polynomial giving slot \(i\) of the evaluated form has weight at most \(dp^i\). This follows by giving every input vector its own slot grading, using bihomogeneity of multiplication, and treating coefficient vectors and the last coordinate as constants. After the general specialization, (2) gives \(\operatorname{div}_\infty b\le d{\cal R}_W\). Thus \(b\) has at most \(d\deg{\cal R}_W\) distinct zeros.

This last bound covers **all** projected base values of points of \(W\) with the exact Witt equation \(F=0\), including points outside the open. In fact the map of \(W\) given by \(t,Y_0,F_i\), where \(F_i\) denotes the slot polynomial, takes values in the closed image of
\[
                  C_W\longrightarrow(\mathbb P^1)^3,\qquad
                  (t,y_0,b^{p^i}).
\]
It does so generically by (2), hence everywhere by properness of the complete curve and regularity of the three coordinates on \(W\). Every base value counted has an actual zero of \(b\) over it. This avoids any assumption of regularity of the lifted graph at its missing points.

**Agreement.** In the other case all \(k\) slots vanish. The image curve is a component of \(F\bmod p\). Generically the other factors are units, and a separating partial derivative of the component is nonzero. On a smooth open, each successive positive slot of the second vector is determined uniquely by a triangular equation, with linear coefficient the corresponding \(p^j\)-th power of the partial. The first vector's positive slots are free, as are both vectors from slot \(k\) on. This gives an irreducible locus of dimension \(1+(k-1)+2(s-k)=2s-k\). Its closure equals \(W\) by containment and dimension.

For a rational absolutely irreducible factor \(G\) of \(F\), the corresponding locus is the **natural lift of \(G\) through length \(k\)**, with higher slots arbitrary. The equality initially holds away from other factors. The closure includes every such lift on the smooth part of \(G\bmod p\) in the chart, since the two triangular descriptions with either partial nonzero are bundles over opens of the same irreducible smooth curve. In particular all full length-\(s\) lifts there pass every section test through \(a_kP\). The higher contacts asserted here are invariant derivatives in the ambient vectors.

## 4. Simultaneous choice and number of exceptions

At a given large prime, distinct reduced sample points on \(F\) that are not on any agreeing curve cost at most
\[
                              B+dA                                      \tag{3}
\]
by the fixed images and §3, or by (1)–(2) in §3A. The Witt equation holds exactly at the sampled centers because their characteristic-zero points are on \(F\). This is stronger than knowing the first slot is on \(F\bmod p\).

Discard singular points of \(F\), at most \(d^2\) by intersection with a general first partial combination in characteristic zero. This also handles rational points on non-rational absolute components since their conjugates contain those points too. For each rational absolute component retain a finite sample of up to \(B+dA+1\) of its remaining high points, taking them all if fewer. At all sufficiently large primes the reductions stay distinct and on just their own components. Apply the arithmetic test to this one finite sample.

Among an unbounded set of primes, fix the subset of these components with agreement and one successful \(k\) on each, by finite pigeonholing. On the omitted components the **entire** population has size at most (3). Otherwise even the capped samples would violate (3). The total number of high exceptions is at most
\[
                       B+d^2+B+dA\le2B+2A^2.
\]
For a single fixed rational absolute curve of degree \(e\) containing more than \(B+eA\) distinct smooth high points, the argument with its own equation forces agreement at **every sufficiently large** certificate prime, with \(k\) allowed to vary. The simultaneous assertion above only requires an unbounded subset of primes. Neither assertion infers infinitely many boxes on a given curve.

## 5. Counting on a curve by keeping independent square roots

Now take \(s=12,\ H\ge H_0^{64}\). In this section \(L=\ln H,\ \ell=\ln L\). In particular \(\ell>2^{100}\). Use the absolute rational components in §4, or just those of §2 if omitting the lift test. Singular points can be charged once as in §4. No component among the seven branch lines contributes a positive point. For every other component \(G\) of degree \(e\) define \(r\) as the dimension over \(\mathbb F_2\) spanned by
\[
              X,\ Y,\ X+Y,\ X+1,\ Y+1,\ X+Y+1
\]
in \(\overline{\mathbb Q}(G)^*/\overline{\mathbb Q}(G)^{*2}\) on \(Z=1\). This geometric rank has no connection assumed with the Mordell–Weil rank.

**Heights needed only for the count.** Suppose there are more than \(e^2\) distinct boxed points through \(H\) on this component. Its own primitive polynomial satisfies \(\|G\|_1\le H^{2^{800}}\), and \(\|G\|_1\le H^{2^{22}}\) for \(e\le64\). Indeed the kernel of evaluation in degree \(e\) is exactly its span by Bézout. For \(n=\binom{e+2}2\le2^{520}\) take \(n-1\) independent rows. The vector of signed maximal minors has sum norm at most \(n!H^{2e(n-1)}\) since the squared coordinates are bounded by \(H^2\). Divide by its content. For the smaller degrees use \(n\le2145\). Components with at most \(e^2\) points together cost at most \(A^2\).

Suppose \(e2^r\ge65\). Take \(k=2^{280}\) in this section. Choose \(r\) independent forms and a monomial basis of homogeneous degree \(k\) modulo \(G\), dehomogenized at \(Z=1\). Multiply this basis by all squarefree products of the chosen square roots. The resulting
\[
                  m=2^r\left(\binom{k+2}2-\binom{k-e+2}2\right)
                   =2^r e\big(k+(3-e)/2\big)
\]
columns are linearly independent as functions on the multiquadratic cover, by the sign characters. At a genuine boxed point choose the positive rational roots, which are the corresponding lengths divided by \(z\). Clearing each row by \(z^{2k+r}\) gives integer entries of absolute value at most \(H^{2k+r}\).

Use auxiliary primes in \([H^{0.062},H^{0.0621}]\), independently of the certificate primes. At each smooth point exclude prime divisors of the seven lengths and of one nonzero affine partial of \(G\) evaluated there and cleared by \(z^{2(e-1)}\). The product tested is a nonzero integer of magnitude \(\le H^{2^{801}}\) by the preceding bound. Fewer than \(2^{808}\) primes in the interval are bad for this point. Choose one common list of \(2^{810}\) primes by successive doubling and Bertrand's postulate, possible since \(0.0001\log_2 H>2^{810}+2\). Assign each point to a good prime \(q\).

At most \(64eq\) residue tuples occur per prime. A nonzero affine polynomial of degree \(e\) has at most \(eq\) zeros in the affine plane over the residue field by the elementary polynomial root count. Each selected root has at most two signs. At any tuple with an assigned point the curve is smooth and the selected roots are units. The implicit equations give integral \(q\)-adic power series in one local parameter for all columns. One may center at an actual lift and take the change in the free coordinate as parameter. Every lift in the tuple has parameter divisible by \(q\) and belongs to this branch by uniqueness in the residue disk.

Every determinant of \(m\) assigned rows in that tuple is divisible by \(q^{m(m-1)/2}\). Expand the series in the columns, observing that repeated parameter exponents give zero and that distinct nonnegative exponents cost at least \(0+\cdots+(m-1)\). Row clearings are units. On the other hand the absolute determinant is at most \(m! H^{(2k+r)m}\). The [column inequality](../CuboidNaturalLifts.lean) gives
\[
        m\le2^{546}<H,\qquad 0.031(m-1)>2k+r+1.
\]
So all these determinants are zero. With fewer than \(m\) rows the same rank conclusion is automatic.

A nonzero rational column relation vanishes at all assigned points of the tuple. Its product over the \(2^r\) sign choices is a polynomial of degree at most \(2^r(k+r)\), nonzero modulo \(G\) by the independence of the functions and the field norm. Thus at most \(e2^r(k+r)\) distinct base points are assigned there. Even allowing \(2^{259}\) components and using the individual maximum for \(e\), the contribution is at most
\[
               2^{810}\,64\,2^{259}\,H^{0.0621}
                 \cdot 2^{259}64(k+6)\cdot 2^{259}
                   <2^{2400}H^{0.0621}.                              \tag{4}
\]
No coefficient bound on the original simultaneous form has entered this calculation.

## 6. A vertex restriction from the three elliptic pairs

For \(e2^r\le64\), consider the four lines
\[
                 X=0,\quad Y=0,\quad Z=0,\quad X+Y+Z=0
\]
labeled \(x,y,z,D\) in this order. Write \(V_{ij}\) for their six pairwise intersections with primitive entries \(0,\pm1\). At a box on \(G\),
\[
                           \gcd(i,j)^2\mid G(V_{ij}).                  \tag{5}
\]
Indeed the squared point is a unit times this vertex modulo the full gcd squared. For two edges the third coordinate is a unit by primitivity. For an edge and the body the other two squared coordinates are units and are negatives of each other. Homogeneity proves (5).

Suppose the vertices on \(G\) are contained in one opposite pair, say \(V_{iD},V_{jk}\) for a permutation \(i,j,k\) of the edges. This includes zero or one vertex. By the [six-gcd identity (2)](cuboid_opposite.md#1-an-exact-identity-on-the-shared-curve), the squarefree cosine label \(m_i\) divides twice the product of the **other four** gcds. Hence every label on this row divides the fixed nonzero integer
\[
                 2\left|\prod_{ab\ne iD,jk}G(V_{ab})\right|
                      \le H^{2^{26}}.
\]
Its divisor count is at most \(\exp(2^{30} L/\ell)\). For primes up to \(\sqrt L\) bound the log of the contribution by \(\sqrt L\ln(1+2^{26}L/\ln 2)\). Larger primes have at most \(2^{27}L/\ell\) factors with multiplicity, each costing at most \(\ln 2\).

For a fixed such label use [the packing argument of §4](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) with cap \(H^2\) to allow every \(m_i\le H^2\). Both normalized cosine abscissas have numerator and denominator at most \(H^2\) before reduction, since they are \((f_jf_k\pm jk)/D^2\) with \(f_j,f_k\) opposite faces. Their ordered pairs cost at most \(\exp(1036L/\ell)\). Their product gives \(i^2/D^2\), and one quarter of the squared difference gives \(j^2k^2/D^4\). The sum of the other two squared edge ratios is now fixed, so there are at most two ordered primitive triples per pair for the chosen row. This uses the split descent and height inputs in that note. Even with the row choices the contribution per such curve is \(<2^{44} H^{0.001}\).

It follows that any remaining curve contains **two adjacent vertices**, meaning that their labels share a core length. A line through two such vertices is one of the four lines, impossible for a positive box. Further, when \(e\) is odd we must have \(r\ge2\). On the normalization take the parity vector of orders of the seven line sections at each point in a common local trivialization of the pulled-back line bundle. Each vector is supported on at most three coordinates by the incidence of those lines in characteristic zero. Their sum is the all-ones vector since each section has degree \(e\). Passing to the six ratios with denominator \(Z\) quotients out the all-ones direction. The resulting row rank is at most \(r\), by taking orders modulo two of functions. If \(r\le1\), at most two original vectors span all the original vectors, and their supports together miss at least one coordinate. This contradicts their sum. Thus an odd remaining degree is at most 15.

Finally \(D<H_0\) gives at most \(H_0^3\le H^{3/64}\) triples. Sum this, the exceptions in §4, the \(A^2\) sparse contribution, (4), and the vertex estimate. The result including three rows per box is bounded above by
\[
                        2^{2410}H^{0.0621}<H^{1/16}.
\]
This leaves the curves in the following table. All must satisfy the adjacent-vertex condition, and the natural lift test.

| Geometric rank \(r\) | Remaining degrees, before any further exclusions |
|---:|---|
| 0 | even 2 through 64 |
| 1 | even 2 through 32 |
| 2 | 2 through 16 |
| 3 | 2 through 8 |
| 4 | 2 through 4 |
| 5 | 2 |
| 6 | none |

## 7. Verification and limits

[Lean](../CuboidNaturalLifts.lean) checks both schedules, the divisibility induction given the leading slot formula, uniqueness in a triangular equation, a summation and sample-capping implication, the exception arithmetic, cancellation of the unit at a vertex, the label divisibility implication, and the determinant and final numerical margins. The charge lemma takes integral masses, for instance after clearing divisors by \(P\). These lemmas do not formalize the geometric slice or graph inputs, the omitted-increment substitution, the arithmetic transfer, the valuation argument on a complete curve, the determinant expansion, or elliptic packing.

The [Z840 run](cuboid_natural_lifts_receipt.txt) built the modules with Lean 4.29.1 and reran the local product and full quotient controls. The new Sage 10.6 checks used quadratic unramified test rings of length five, with 270 first residuals including 30 cancellations, and 54 exact agreements. They verified 36 determinant valuations on a parabola with a chosen root and 1,764 vertex divisibilities on 98 archived **two-face** records. The new checks used 1.44 s wall, 10.23 s user CPU, 0.16 s system CPU and 200,984 KiB peak RSS. The build took 6.68 s wall and 2,907,676 KiB peak RSS. These resource figures concern the checks only. No ratio interval or rank campaign was repeated.

[A subsequent split cubic argument](cuboid_split_count.md) removes all the conics from this table for the solution count. The next target is a section that fails the natural lift test for the remaining degrees 3–64, or a further count on those curves. The mixed square-class test here uses **all seven lengths**. Applying it to raw projected records would count the wrong set. The proposed global ceiling stays conditional, the degree results do not locate the curves, and neither universal dependence nor nonexistence follows.
