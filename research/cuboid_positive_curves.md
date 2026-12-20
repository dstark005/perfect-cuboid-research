# Curves of genus at most one in the positive cuboid locus

Let \(\bar S\subset\mathbb P^6\) be the projective cuboid surface. Here a positive rational cuboid means a point with all three edges and all four diagonals positive and rational. An irreducible algebraic curve on \(\bar S\) of geometric genus at most one contains only finitely many such points. In fact a geometrically irreducible curve defined over \(\mathbb R\) of this genus contains no positive rational cuboid in its smooth locus. This is the property needed to deal with the low-genus part of a possible exceptional set in the [quartic-cover height argument](quartic_cover_cutoff.md).

## The ball quotient and its canonical divisor

Squaring the seven projective coordinates gives a finite map \(\phi:\bar S\to\mathbb P^2\) with base coordinates \(X=x^2,Y=y^2,Z=z^2\). The four lines

\[
 X=0,\quad Y=0,\quad Z=0,\quad X+Y+Z=0
\]

have weight four in Uludağ's ball orbifold \(C_2(4,4,4,4;2,2,2)\). Its three other lines \(X+Y=0,X+Z=0,Y+Z=0\) have weight two. Each of the six pairwise intersections of the first four lines is a triple point with weights \((4,4,2)\), hence a cusp. The remaining line intersections are ordinary double points of two weight-two lines. [Uludağ, Section 3.2 and proof of Theorem 1](https://arxiv.org/pdf/math/0304412#page=14)

The six ratios of distinct branch line equations to a seventh are independent squareclasses by their valuations at the six numerator lines. Thus \(\phi\) is the degree-64 cover by square roots of these ratios, with local ramification index two along each branch line. Away from the cusps this is an orbifold covering, including at a double point of weight-two lines where the two local square roots are independent. The orbifold on \(S_0=\bar S\setminus\phi^{-1}(\mathrm{cusps})\) has order two along the reduced divisor \(L=\{xyzD=0\}\), and is otherwise unweighted. The components of \(L\) are smooth and disjoint on \(S_0\). Over each cusp, the local cover is a quadratic node: the squares of the three vanishing coordinates satisfy one linear relation with nonzero coefficients. There are eight nodes over each cusp. The ball quotient on \(S_0\) has \(\bar S\) as its Baily–Borel compactification, by extension of the finite cover to the compactifications and uniqueness of normalization. [Stoll and Testa, Section 2](https://www.mathe2.uni-bayreuth.de/stoll/papers/Cuboidi.pdf)

Set \(H=\mathcal O_{\bar S}(1)\). Adjunction for the complete intersection of four quadrics gives \(K_{\bar S}\sim H\), and \(L\sim 4H\). Let \(\rho:S\to\bar S\) resolve the nodes, with reduced exceptional divisor \(E\) and strict transform \(\widetilde L\). At a node exactly two of the four coordinate sections in \(L\) vanish, each to order one along its exceptional conic. Consequently

\[
 \rho^*L=\widetilde L+2E,\qquad E+\tfrac12\widetilde L\sim_{\mathbb Q}2\rho^*H.
\]

Take a finite-index neat subgroup of the arithmetic ball lattice of \(S_0\). Its ball quotient has a smooth toroidal compactification \(Y\) with boundary \(T\) consisting of disjoint elliptic curves of negative self-intersection. There is a map \(f:Y\to\bar S\) contracting the components of \(T\) to the cusps and restricting to the finite orbifold cover on \(Y\setminus T\). This cover has ordinary ramification index two along \(L\cap S_0\). The ramification formula makes \(K_Y+T-f^*(K_{\bar S}+L/2)\) rationally equivalent to a divisor supported on \(T\). Its intersection with each component of \(T\) is zero by elliptic adjunction and contraction. Since the components are disjoint with negative self-intersection, each coefficient is zero. Thus \(K_Y+T\sim_{\mathbb Q}3f^*H\). [Di Cerbo and Stover, introduction and Section 2.1](https://pure.mpg.de/pubman/item/item_3118172_3/component/file_3118173/Di%2BCerbo_Bielliptic%2Bball_2017.pdf#page=3)

## The genus inequality and its equality case

Take an irreducible complex curve \(B_0\) on \(\bar S\) outside \(L\), and let \(B\) be its normalization. Normalize a component of its preimage in \(Y\) dominating it to obtain \(B'\to B\) of degree \(d\), and write \(s'\) for the number of points on \(B'\) over the cusps. The pullback of the ball metric, normalized to holomorphic sectional curvature \(-1\), has area on the punctured \(B'\) given by

\[
 \mathrm{Area}=\tfrac{4\pi}3\deg\bigl((K_Y+T)|_{B'}\bigr)=4\pi d(H\cdot B_0).
\]

Indeed the first Chern form of the ball canonical bundle is \(3/(4\pi)\) times its Kähler form. At a cusp, write the Siegel-domain height as \(\eta=\operatorname{Im}w-|z|^2\) and the toroidal coordinate as \(q=\exp(ciw)\) for \(c>0\). The squared norm of the log canonical frame \(dz\wedge dq/q\) is proportional to \(\eta^3\), by taking the determinant of the metric with potential proportional to \(-\log\eta\). Along a branch through the toroidal boundary, \(q=t^m\) times a unit, so \(\eta\) is a positive multiple of \(-\log|t|\) plus a bounded smooth term. The boundary integrals of the logarithmic derivative of the metric tend to zero as \(t\to0\), giving the degree of the extended log canonical bundle.

The punctured \(B'\) must be hyperbolic. Otherwise its universal cover would be \(\mathbb P^1\) or \(\mathbb C\) and its holomorphic lift to the ball would be constant. Schwarz–Pick bounds the area by \(2\pi(2g(B')-2+s')\), with equality only if the lifted curve is complex totally geodesic. This follows from the ball Schwarz lemma on the universal disk, where equality of the differential at a point gives a complex geodesic disk. Riemann–Hurwitz with the cusp points removed gives

\[
 \frac{2g(B')-2+s'}{d}\le 2g(B)-2 + (E+\tfrac12\widetilde L)\cdot\widetilde B_0
 =2g(B)-2+2(H\cdot B_0),
\]

where \(\widetilde B_0\) is the strict transform on \(S\). Each branch of \(B\) over a cusp contributes one, at most its intersection multiplicity with \(E\). Away from cusps the cover pulls back locally by extracting the square root of a local equation for the mirror. A branch of intersection order \(m\) contributes \(1/2\) if \(m\) is odd and zero if \(m\) is even, at most \(m/2\). Equality for a branch meeting the mirror away from cusps requires \(m=1\).

Comparing the bounds gives \(g(B)\ge1\). If \(g(B)=1\), the lifts of the curve are complex geodesics and every branch that meets a mirror away from a cusp crosses it with multiplicity one. The same genus inequality occurs in [Sato, Proposition 4.1](https://hexagonmath.org/pdf/2612.00964v1). The following argument uses just the positive real locus and dispenses with a full enumeration of the geodesics.

## The positive chamber is an ideal triangle

The chamber \(X,Y,Z>0\) in real projective space is simply connected and lies in the regular locus of the base orbifold. Lift it to the ball. Complex conjugation lifts uniquely after requiring it to fix a chosen lift of an interior point. The lift is an antiholomorphic involution, and its fixed plane is a real hyperbolic plane. The entire chamber lift is in that plane by uniqueness of lifts. Each open side develops to a geodesic in the plane. Locally the orbifold quotient takes the fourth power of a complex normal coordinate to a mirror, and the real side itself lifts into the mirror. This gives continuation to every point of the open side.

The two sides adjacent to a vertex end at the same ideal point of the plane. In fact the vertex is a cusp. The chamber intersected with a sufficiently small disk about the vertex is a connected wedge, and hence lifts into a single component of the preimage of any chosen cusp neighborhood containing that wedge. The components are horoballs. Shrinking cusp neighborhoods yields nested horoballs with the same center, so both adjacent sides approach that center. Centers for different vertices are distinct because the lifted neighborhoods can be chosen disjoint. Each developed side then extends between its two ideal endpoints. Any finite boundary limit projects to the chamber or an open side, where the local covering description already accounts for the limit. The lifted chamber is therefore the ideal triangle with those three sides.

Suppose \(B_0\) is defined over \(\mathbb R\), has genus one, and has a smooth point above the positive chamber. Its real arc there lifts to a real geodesic in the ideal triangle, by the equality case above. Along the entire complex geodesic containing the arc, the projection to \(S_0\) lies in \(B_0\) by analytic continuation. When the real geodesic meets an open side of the triangle, it crosses perpendicularly. To see this, use centered ball coordinates \((r,w)\) where the mirror is \(w=0\), and quotient coordinates \((r,w^2)\) on the cuboid surface. A transverse geodesic through the origin is a complex line. If this line has both tangent and normal components, its projected branch has intersection order two with the mirror. The equality case requires order one, hence the line is normal to the mirror. Orthogonality here restricts to orthogonality in the real plane.

Any two sides of the triangle share an ideal endpoint and cannot both be perpendicular to the same geodesic. In upper-half-plane coordinates with the shared endpoint at infinity, the sides are distinct vertical lines, and a geodesic perpendicular to either is a semicircle with center on that line. A geodesic between two ideal vertices is itself a side. It follows that the only geodesic through the interior with the required crossings is an altitude from one ideal vertex to the opposite side. For the vertex \([0:0:1]\), the interchange of \(X\) and \(Y\) preserves the orbifold and chamber. Lift the interchange so that it fixes a point above \(X=Y\) in the chamber. It restricts to the reflection of the ideal triangle exchanging the two sides at that vertex. The altitude is its fixed geodesic and projects to \(X=Y\). The other two vertices give the permuted equalities.

An equality such as \(X=Y\) at a positive rational point gives \(x=y\) and a face diagonal with square \(2x^2\), impossible over \(\mathbb Q\). This excludes smooth positive rational cuboids on real genus-one curves. Curves contained in \(L\) have no positive cuboids. A curve not defined over \(\mathbb R\) and its distinct complex conjugate intersect in only finitely many points, and the singular locus of each curve is finite. This proves the stated finiteness property.
