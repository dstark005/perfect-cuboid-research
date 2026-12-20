# Mixed relations on the four cuboid twists

**Follow-up.** The [bound for the shared label](cuboid_shared_abc.md#6-rank-consequence-with-additional-inputs) would remove the short-point exception for these nine points at sufficiently large body, subject to the indicated arithmetic and plane inputs.

**A limitation of local tests.** The [single quadratic example and infinite construction](cuboid_quadratic_control.md) realize nine independent points on four distinct twists with only one irrational face. Global rationality of that face remains essential.

16 December 2026 (Central time) · [Lean](../CuboidMixedSpan.lean) · [Arithmetic checks](cuboid_mixed_span.py) · [Z840 runner](cuboid_mixed_span_run.sh) · [Receipt](cuboid_mixed_span_receipt.txt)

**Result for review.** Take the three cosine pairs and the shared triple, nine points in all. Form the direct sum over the **distinct** positive squarefree labels \(m_x,m_y,m_z,N\), using a single copy of a curve if two labels coincide. If the sum of ranks of these distinct rational curves is at most eight, there is a small search in the sense of the [short-point count](cuboid_short_lattice.md). In the [gcd triangle case](cuboid_dependence.md) the same holds if the sum is at most ten. No upper bounds on the actual ranks are assumed in the unrestricted [grid count](cuboid_grid_cover.md).

More precisely, write \(D\le H,\ T=\log_2 D+1,\ \ell=\ln\ln H\). Assume the classification and plane height inputs of [Asiryan v2, Proposition 2](https://arxiv.org/html/2612.17510v2#S3), including the validity of that proposition. With these two inputs the following statements hold.

* A list of at most \(H^{524/\ell}\) projected records for \(\ell\ge10^{20}\) covers every case of dependence among the nine points. It also covers the triangle case whenever adding the three explicit triangle points raises the generated rank to at most ten. The rank tests in the first paragraph suffice. There is no need to compute the ranks to build this list.
* At the fixed \(J=65\) of the earlier one-sixteenth count, outside the short-point tests and \(\ln D<2(10^{14})^{10^{17}}\), all nine original points are independent. If \(N=m_i\), that single curve must support **five** independent points, even if the two points on it and the three shared points were already known to be internally independent. In the triangle case, outside \(\ln D<2(10^{40})^{10^{17}}\) and the same tests, the enlarged group has rank at least **eleven**.
* These are restrictions on any case still to be handled. They leave the existence of such high-rank configurations open. The proposed global body ceiling is a separate, stronger set of assumptions and is unnecessary for these interval statements.

## 1. Separating the two types of points as functions

Use normalized edges \(x,y,z\) and opposite faces \(f,g,k\) with body 1. The [shared parameters](cuboid_shared_rank.md) \(t=t_x,\ u=t_y,\ w=t_z\) satisfy
\[
 w=(1-tu)/(t+u),\qquad x^2=(1-u^2)(1-w^2)/(4uw),\qquad
 f^2=(u+w)^2(1-t^2)/(4uw)
\]
and cyclic permutations. Thus \(t,u\) are algebraically independent, since all coordinates are recovered up to finitely many choices on a surface. On the normalized elliptic curve \(Y^2=X^3-X\) the shared abscissas are \(-t,-u,-w\). For the \(x\)-row the normalized abscissas are \(1/c_x,1/v_x\), where
\[
       c_x=gk+yz=x/t,\qquad v_x=gk-yz=xt .
\]
These arguments concern algebraic functions over \(\mathbb C\), before specializing to a rational box.

Write \(F=\mathbb C(t,u)\), \(L_s=s(1-s^2)\), and
\[
         F_0=F(\sqrt{L_t},\sqrt{L_u},\sqrt{L_w},\sqrt{tuw}).
\]
The three classes of \(L_t,L_u,L_w\) are independent, as seen at \(t=0,u=0,1-tu=0\) respectively. The extension \(F_0/F\) has exponent two and contains all normalized edges and faces by the displayed formulas. It contains the shared points with both signs. No nonzero integer combination of the shared points is generically torsion. In the field of the first three roots one can flip the sign of each point separately. Subtracting the flipped relation from the original would force a nonzero multiple of one nonconstant point to be torsion. A fixed integer kills only finitely many points of the constant elliptic curve.

For the \(x\)-row put \(r_x=\sqrt{v_x}\). Both row points are defined over \(F_0(r_x)\), since \(\sqrt{c_x}=r_x/t\) and the signed sines are \(yk\mp zg\). Negating \(r_x\) negates both points. The element \(v_x\) is nonsquare in \(F_0\). In fact an involution over \(F\) negates \(x\), since \(x^2\) has class \(L_u L_w\) in \(F\). If \(v_x\) were a square in \(F_0\), that involution would multiply its root by \(i\) or \(-i\), impossible when applied twice. The same proof works for \(v_y\) and for \(v_xv_y\), using respectively the classes \(L_t L_w\) and \(L_u L_t\) of \(y^2,(xy)^2\). Thus any two of the three row roots can be negated independently over \(F_0\).

In a single row \(c_x,v_x\) are algebraically independent by the [two-cosine reconstruction](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules). In particular no nonzero integer combination of its points is generically torsion. A putative identity adding one row combination to a shared combination can be subtracted from its image under \(r_x\mapsto-r_x\). This kills the shared contribution and doubles the row contribution, an impossibility if the latter has nonzero coefficients. This argument works for every choice of signs. No claim that an individual rational box enjoys the same field automorphisms is needed.

## 2. How the differentials are linked

There is an exact relation between the two-dimensional differential forms, despite the preceding separation. Locally write
\[
 \omega_x=dx/f,\quad\omega_y=dy/g,\quad\omega_z=dz/k,\qquad
 A=xf,\quad B=yg,\quad C=zk.
\]
The sphere gives \(A\omega_x+B\omega_y+C\omega_z=0\). Differentiating \(1/t-t=2yz/x\), using \(1/t+t=2gk/x\), gives
\[
       dt=-\frac{t}{x^2}(C\omega_y+B\omega_z)
\]
and cyclically. Eliminating \(\omega_x\) shows
\[
 du\wedge dw=
 \frac{uw}{A^2 y^2 z^2}
  \big[B^2C^2-(A^2-C^2)(A^2-B^2)\big]\,\omega_y\wedge\omega_z
                  =2uw\,\omega_y\wedge\omega_z ,
\]
since \(A^2-B^2-C^2=-2y^2z^2\). With \(\eta=dX/Y\) and consistent signs on the normalized points,
\[
 \boxed{\eta(P_x)\wedge\eta(Q_x)
      =\frac{2}{x}\omega_y\wedge\omega_z
      =2\,\eta(S_y)\wedge\eta(S_z)}.                                   \tag{1}
\]
Here \(\eta(R)\) means the pullback along \(R\). Indeed the row forms are \((\omega_y-\omega_z)/\sqrt{c_x}\) and \((\omega_y+\omega_z)/\sqrt{v_x}\), and \(\sqrt{L_uL_w}=2xuw\) with compatible signs. Arbitrary ordinate signs allow an overall minus sign in (1). This is an identity of differential forms. It supplies no equality of canonical height determinants at a rational point.

**A row and a shared combination.** The differential of \(aP_x+bQ_x\) has direction \((b+at,b-at)\) in the \(\omega_y,\omega_z\) basis. Up to a common factor, \(A,B,C\) equal \(s(t),s(u),s(w)\) respectively, where \(s(v)=2v/(1+v^2)\). The directions of the differentials of \(t,u,w\) are
\[
           (C,B),\quad (-BC,A^2-C^2),\quad(A^2-B^2,-BC).
\]
None agrees identically with the row direction. After substituting \(s(t),s(u),s(w)\) for \(A,B,C\), specialize first and third determinants at \(u=0\) to get \(-(b-at)s(t)\) and \(-(b-at)s(t)^2\). The second at \(u=1/t\) is \((b+at)s(t)^2\). This tests rational identities after clearing the common factors and does not assert the existence of a box at those boundary values.

Any rational linear combination of \(dt,du,dw\) with coefficients in \(F\) has coefficients in the \(\omega_y,\omega_z\) basis equal to a common scalar times elements of \(F\). This follows from the derivative formulas, since \(x^2,y^2,z^2\in F\) and the three normal components have rational ratios. The additional factors \(1/\sqrt{L_t},1/\sqrt{L_u},1/\sqrt{L_w}\) in the shared elliptic differentials have distinct characters over \(F\). They are linearly independent over \(F\). Therefore the wedge of a nonzero row combination and a nonzero shared combination cannot vanish identically.

For different rows \(x,y\), the [two-row calculation](cuboid_short_lattice.md#6-combinations-from-two-different-rows-vary-independently) already shows that any two nonzero row combinations have nonvanishing wedge. The same holds for a nonzero combination from row \(x\) **plus** shared points against a nonzero combination from row \(y\). If the \(x\)-part is nonzero, flip \(r_x\) fixing \(r_y\) and the shared points, then subtract the two wedge identities to contradict the two-row calculation. If the \(x\)-part is absent, use the preceding shared calculation. A nonzero wedge gives algebraic independence of the resulting abscissas in characteristic zero, since passage to abscissas is generically finite and separable.

## 3. Small relations from bounded rank

At a rational box work on the actual curves \(E_m:Y^2=X^3-m^2X\). The three edge labels are distinct. Equality of two would force the third to be 2 by the [product of the three classes](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case), impossible since 2 is not a congruent number. Thus at most one edge curve coincides with the shared curve. Each group of points on the same label has at most five members.

Fix an integer \(J\ge65\). Outside [the short-point tests](cuboid_short_lattice.md#1-counting-labels-from-short-points) every nontorsion point on these curves has canonical height above \(T/J\). All nine points have height at most \(T\) by the earlier exact trace and shared parameter bounds. View canonical height as squared Euclidean length modulo torsion.

If a block of size at most five has a dependence, choose a minimal dependent subset of size \(r+1\), \(1\le r\le4\). Take coordinates in the full rational saturation of its span modulo torsion. This rank-\(r\) lattice has covolume at least \((\sqrt{T/J}/2)^r\). Indeed open cubes centered at the lattice points of side \(\sqrt{T/J}/2\) have disjoint interiors by the minimum norm and \(r\le4\). Each \(r\)-column volume is at most \(T^{r/2}\) by Hadamard. Dividing by the covolume bounds the signed minors of the integer coordinate matrix by \(2^r J^{r/2}\le16J^2\). These minors give a nontrivial relation modulo torsion. Doubling kills [the rational torsion](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf). The absolute coefficients of the exact relation are bounded by \(32J^2\), at most 135,200 for \(J=65\). If the nine points are dependent in the direct sum there is such a relation in at least one label.

## 4. A proper equation for every such relation

We use the [summation polynomial construction](https://eprint.iacr.org/2017/1262.pdf#page=4) in homogeneous abscissa coordinates, including infinity. For two inputs take projective equality. For three use the separately homogenized form
\[
          \Phi_3(X,Y,Z)=(X-Y)^2 Z^2-2(X+Y)(XY-1)Z+(XY+1)^2.
\]
It vanishes exactly when the three abscissas admit ordinate signs summing to the identity. To check the boundary, the image of \((P,Q)\mapsto(X(P),X(Q),X(P+Q))\) is closed in \((\mathbb P^1)^3\) by properness. The chord calculation gives the equation generically. Its discriminant is \(16(X^3-X)(Y^3-Y)\), nonsquare in \(\mathbb C(X,Y)\), and its three coefficient polynomials have no common factor. Homogenization at the actual degree in each variable introduces no boundary component. Hence the irreducible hypersurface is the whole image.

For \(k=4,5,6\), eliminate a common projective abscissa between \(\Phi_{k-1}\) on the first \(k-2\) inputs plus that abscissa and \(\Phi_3\) on it and the last two inputs. Use the homogeneous binary resultant. The criterion is exact by induction, since either sign of the intermediate point is allowed. For fixed other inputs only finitely many intermediate abscissas can occur, so neither polynomial in the elimination is identically zero at a specialization. The degree in each input is \(2^{k-2}\) by the multihomogeneous determinant formula. The base-two logs of coefficient sum norms for arities 3 to 6 are at most \(4,21,68,192\), by expansion of Sylvester matrices of sizes 4, 6 and 10 after the first form.

For a relation discard zero coefficients. In each retained coordinate substitute the normalized abscissa of the corresponding absolute multiple, using the [binary recurrence](cuboid_short_lattice.md#3-a-small-relation-on-the-shared-curve). Degree and log sum norm after substitution of a surface abscissa are at most \(10j^2\) for multiplier \(j>0\), since a normalized input is a ratio of quadratic forms of sum norm at most 2. On the actual nontorsion inputs the recurrence has no indeterminacy. Clear to equal degrees in each fraction. This produces a homogeneous integral equation. It is nonzero on the generic surface by §1, since vanishing would give a signed generic relation.

With at most five entries, the surface degree and log sum norm are at most
\[
            68+400(32J^2)^2\le10^6J^4.
\]
Apply [Proposition 2](https://arxiv.org/html/2612.17510v2#S3) with \(K=10^6J^4\). It gives \(\ln D<2K^{10^{17}}\) on the stated inputs. This covers the label coincidence as well as the pure cases. For \(J=65\) one has \(K<10^{14}\).

## 5. The enlarged rank in the gcd triangle case

Assume the common triangle and coprimality equalities from [the dependence argument](cuboid_dependence.md). Write \(B,C,U\) for its odd leg, even leg and hypotenuse. The row labels have rational points \(W_i\) of reciprocal normalized abscissas \(B/U,C/U,2BC/U^2\), with heights at most \(T\). Suppose the original nine points are independent in the direct sum. If adjoining the three \(W_i\) gives rank at most ten, at least two \(W_i\) belong to the rational spans of the existing points of their respective labels. Indeed their labels are distinct, so every point outside its own label span adds one to the rank.

For each of these two memberships choose a minimal relation involving \(W_i\). The dimension is at most five. Replace the packing cube side in §3 by \(\sqrt{T/J}/3\). After doubling, all absolute coefficients are at most \(2\cdot3^5 J^{5/2}\le M=500J^3\), including a nonzero coefficient on \(W_i\). Only one of the two labels can also contain the shared triple.

Parametrize \(B/U,C/U\) by \(2q/(1+q^2),(1-q^2)/(1+q^2)\). The three reciprocal normalized abscissas are rational functions in \(q\) of degrees at most 4 and coefficient sum norms at most 8. In each relation take the multiform from §4 and substitute all normalized multiples, reducing the fraction for the multiple of \(W_i\) as a rational function in \(q\). Its degree is at most \(20M^2\) and the log norm at most \(40M^2\), using the [univariate factor bound](cuboid_face_genus.md#2-making-the-fixed-index-argument-uniform) after removing polynomial content. Coprime homogeneous coordinates for this fraction have no common projective root. Use the corresponding homogeneous degree in \(q\) throughout.

The resultant of the two equations in \(q\) is nonzero generically. Otherwise a common projective root would express the abscissas of two nonzero signed combinations of the original points as rational functions of that one argument. One combination is a pure row, the other a different row possibly with shared terms, or shared terms alone. All sign choices have algebraically independent abscissas by §2. This also rules out a generic root at infinity. At the actual box the two equations have a common root, so the resultant vanishes. The surface degree is homogeneous since the substituted surface coordinates are homogeneous pairs of equal degree.

Each input equation has degree in \(q\) at most \(320M^2\), and surface degree and log sum norm at most \(1700M^2\). This follows from the arity-six bounds \(16,192\) and at most five surface inputs. The Sylvester matrix has size at most \(640M^2\), whence the resultant degree and log sum norm are bounded by
\[
                  640M^2(1710M^2)<10^{18}J^{12}.
\]
Here \(\log_2(640M^2)\le10M^2\). The same Proposition 2 applies with \(K=10^{18}J^{12}\), which is below \(10^{40}\) for \(J=65\). This proves the eleven-point assertion, including a possible shared and edge label coincidence.

## 6. Count and verification

For \(\ell\ge10^{20}\) take \(J=\lceil\ell\rceil,\ K=10^{18}J^{12}\), large enough for both alternatives. The short-point list takes at most \(78H^{4/J+518/\ell}\) projected records by [the earlier estimate](cuboid_short_lattice.md#1-counting-labels-from-short-points). Outside it, in every low-rank case above, enumerate all ordered triples through \(B_0=2^{4K^{10^{17}}}\). Since \(\ln K\le14\ln\ell\) and \(14\cdot10^{17}\ln\ell\le3\ell/4\), we have \(3B_0^3\le34H^{4/J}\) throughout this range. In particular \(12e^{3\ell/4}<4e^\ell/J\). The sum is at most \(H^{524/\ell}\). This is a replacement list with false positives. The count of eligible abscissas leaves their discovery cost unresolved.

[Lean](../CuboidMixedSpan.lean) checks the sign involution obstruction, separation of group sums, chord discriminant, algebra in the two-form identity, and several size implications for minors, summation forms and resultants. The multiquadratic and differential reasoning, properness and projection arguments, the use of canonical heights and the classification and plane bound are written mathematics for review. There is no complete formal proof of a rank bound for cuboids.

The [Z840 replay](cuboid_mixed_span_receipt.txt) checked the homogeneous elimination against direct addition with every available sign on 123,689 unordered abscissa inputs over eight prime fields, including 29,362 containing infinity. It tested arities two through five on all eight fields and arity six on four of them. It also checked the three mixed specializations symbolically and differentiated the shared parameters independently at eight exact real algebraic examples. These examples check derivatives and are not perfect cuboids. The replay took 9.11 seconds wall time, 9.03 seconds user CPU and 57,404 KiB maximum resident memory, excluding Lean.

The central gap remains. A very large box without a short point would need simultaneous high ranks. No argument here forbids those ranks. Identity (1) supplies a concrete connection between the maps, but a restriction on elliptic heights or prime allocations would still be needed to obtain a complete one-sixteenth count.
