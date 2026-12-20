# Which points can the three-root construction supply?

15 December 2026 · [Archive review](cuboid_archive_bridge.md) · [Lean](../CuboidArchiveMaps.lean) · [Exact checks](cuboid_archive_maps.py) · [Z840 receipt](cuboid_archive_receipt.txt)

**Follow-up.** The [cross-direction analysis](cuboid_cross_maps.md) extends the exclusion to the entire ordered signed curve of any other direction and proves a positive-rank test for failures. The [direct pair sieve](cuboid_direct_pair.md) bypasses the need to assume any successful rotation.

**Main result.** Combining the Track F quotient method with the [reciprocal frame](cuboid_reciprocal_frame.md) accounts for all nonconstant maps from the full ordered, signed three-root curve at a fixed cuboid center to its rotation elliptic curve, up to translation. Even over the algebraic closure the only division missing from the three row maps is **one half of their sum**. Over the rationals the existence of that half, for the signs specified below, actually excludes the desired half in the same direction.

**Across all four directions**, the [rotation elliptic curves are pairwise nonisogenous](#the-four-rotation-curves-are-pairwise-nonisogenous). Thus there is no nonconstant map between them even over the algebraic closure.

These results restrict proposed ways of finding a point. They do not force an increasing rotation, prove that every rotation fails, or settle the perfect cuboid problem. Constants, extra points at a special input and constraints joining different centers remain important. The results use no height cutoff.

## The distinction between the two halves

Orient a direction so \(T=xf+yg+zh>0\) using signed edges and the opposite faces. Put
\[
 a=\frac{D^2}{2T},\qquad d=1+1/a^2,\qquad
 E:\quad Y^2=X(X-1)(X-d),\qquad L_0=(d,0).
\]
On a perfect box the [earlier point calculation](cuboid_rotation_forcing.md#the-elliptic-curve-and-an-exact-forcing-criterion) gives the following two tests. Write \(P_x,P_y,P_z\) for its three row points.

* \(L_0\) is twice a rational point exactly when \(1+a^2\) is square. This is the target.
* \(P_x+P_y+P_z\) is twice a rational point exactly when \(2a\) is square. Indeed the row images under full 2-descent are \((1,[TJ_j])\), their product is \((1,[T])\) since \(\prod J_j\) is square, and \([T]=[2a]\) since \(2aT=D^2\).

**These tests cannot both pass over the rationals.** If \(2a=b^2\) and \(1+a^2=c^2\), the right triangle with legs \(b^2,2\) and hypotenuse \(2|c|\) has nonzero square area \(b^2\), contrary to [Fermat's right-triangle theorem](https://math.berkeley.edu/~avizeff/Fermat/Hellegouarch-Schneps.pdf#page=13). Thus a square \(|T|\) certifies failure in its direction. The converse is not established. An extra half from a dependence among row classes is different from the half of \(L_0\) outside the independent subgroup.

## The cyclic curve cannot map to any rotation curve

This part works for every nonzero rational center, with no numerator hypothesis. In the following equations \(y,z,w\) are **row slopes**, not edge lengths. Set
\[
 U=1+y^2,\quad V=1+(2a-y)^2,\quad W=4a^2U-V,\quad L=U-4ay.
\]
The ordered-root curve \(C\) is the smooth completion of \(M^2=VW\). Its points generically order the three roots of
\[
 P(Y)=(S+Y)(Y^2-4aY+1)+8a^2Y,\qquad S=-y-8a^2y/L.
\]
Indeed \(z,w=2a+(4a^2y\pm M)/L\). Its genus is one since \(V,W\) are disjoint separable quadratics on the projective line, counting infinity when \(4a^2=1\). The discriminant of \(W\) is \(4(8a^2-1)\). The cyclic permutation is a rational automorphism of order three by the inverse formula \(M=L(z-w)/2\).

This automorphism has no geometric fixed point. At \(y=\infty\) the sum and product of \(z,w\) are finite, and at finite \(L=0\) the equation \(L(z+w)=4aL+8a^2y\) prevents all three slopes being finite. Otherwise a fixed point has \(y=z=w\), forcing
\[
 (y^2-2)(y^2+1)^2=0,\qquad 4a=3y-y^3,
\]
inconsistent with rational \(a\). Over the algebraic closure an automorphism of a genus-one curve is a translation followed by an origin-preserving automorphism. A nonidentity linear part would give a fixed point since its difference from the identity is surjective. Thus the cycle translates by a nonzero point of order three in the Jacobian. This point is rational because its divisor class \([\sigma(P)-P]\) is independent of \(P\) and the cycle is rational.

**No rotation curve \(E\) with \(d=1+s^2,\ s\in\mathbb Q^\times\), even at a different center, admits a rational cyclic kernel of order three.** Such a kernel would have a rational abscissa \(x\), since its nonzero points are negatives. Duplication would give
\[
 3x^4-4(1+d)x^3+6dx^2-d^2=0,\qquad
 (d+2x^3-3x^2)^2=4(x(x-1))^3.
\]
Here \(x\ne0,1\). Set \(r=(d+2x^3-3x^2)/(2x^2(x-1))\). Then \(x(1-r^2)=1\), and the [Track F calculation](cuboid_archive_bridge.md#the-quotient-by-tmapsto-1t-has-precisely-its-full-2-torsion) gives \(d(1-r)(1+r)^3=1+2r\). This time use \(d-1=s^2\). It gives a point with nonzero ordinate
\[
 \left(2+\frac2r,\frac{2s(1-r)(1+r)^2}{r^3}\right)
 \quad\text{on}\quad Y^2=X(X-1)(X-4).
\]
This fixed curve is 2-isogenous to \(Y^2=X(X+1)(X+9)\), already [proved rank zero](cuboid_archive_bridge.md#proof-of-the-two-fixed-point-lists-used-in-this-note). Reduction at 5 and 7 gives eight points at each prime. No root has a rational half, since one difference is negative at each lower root and \(4-1=3\) is nonsquare. Thus torsion has order four, and the required point does not exist. PARI checked this third curve independently.

A nonconstant rational map \(C\to E\) over \(\mathbb Q\) would induce an isogeny of Jacobians over \(\mathbb Q\). Choose one of least degree. On 3-torsion, a two-dimensional image would transport the rational line, and a one-dimensional image would itself be a rational line. A zero image would factor the isogeny through multiplication by three, decreasing the degree. All cases are impossible. This uses standard [isogeny and quotient facts](https://math.mit.edu/classes/18.783/2022/LectureNotes5.pdf#page=5). It also excludes the unramified double cover obtained by adjoining \(\sqrt V\), whose Jacobian is isogenous to that of \(C\).

## Restoring all three row square roots

Now assume the center has the two properties of a primitive perfect box
\[
 |4a|=m^2/q,\qquad m,q>0,\quad (m,q)=1,\quad m\text{ odd},\qquad 8a^2>1.
\]
The first follows from the Gaussian allocation in the reciprocal frame. For the second use \(T^2\le 2D^4\) by Cauchy–Schwarz. Equality is impossible since \(T/D^2\) is rational.

Write \(X_a\) for the smooth curve obtained from \(C\) by adjoining \(b_i=\sqrt{U(y_i)}\) for the ordered roots \(y_1,y_2,y_3\). All map and isogeny statements below are over \(\overline{\mathbb Q}\) until the descent to \(\mathbb Q\) is specified. With \(D_0=1+(S-2a)^2\), direct evaluation gives
\[
 \prod U(y_i)=16a^2D_0,\qquad \prod V(y_i)=16a^4D_0,\qquad
 \prod L(y_i)=64a^4,\qquad
 L(y_i)^2 U(y_j)U(y_k)=16a^2 U(y_i)V(y_i).
\]
The last identity is from the cubic fiber. Hence the product of the three row classes is \([V(y_i)]\) for each \(i\), nontrivial on \(C\) since \(V,W\) have disjoint simple roots on the line. The three classes are independent. In fact at \(S=2a-\epsilon i\), where \(i^2=-1,\ \epsilon=\pm1\), the polynomial factors as
\[
              (Y-\epsilon i)^2(Y-2a+\epsilon i).
\]
The three placements of the exceptional root give parity vectors \(011,101,110\) for each sign. The two repeated coordinates have simple zeros of their row norms because \(VW\ne0\) at \(\epsilon i\), so projection onto either repeated coordinate is unramified there. These are all odd valuations, as poles have even order. Only the triple product could be a dependence, and it was just excluded. Thus the cover has degree eight, with inertia two at six points. Riemann–Hurwitz gives \(2g-2=24\), so **\(g(X_a)=13\)**.

### The elliptic factors

Denote the Jacobian of \(v^2=F(y)\) by \(J_F\). Up to isogeny
\[
 \operatorname{Jac}(X_a)\sim J_{VW}\times
             (J_{UV}\times J_{UW}\times J_{UVW})^3. \tag{1}
\]
To check this, split differentials according to the eight sign characters of the \(b_i\). The invariant part gives \(C\). The triple product character is unramified and adds no differential. A single row character gives the double cover of \(C\) adjoining \(\sqrt U\). Its two other quotients over the line are the conic for \(U\) and the genus-two curve for \(UVW\). A two-row character is the class of \(UV\) at the omitted row, and its two other quotients give \(UV,UW\). The pullbacks are independent by the different signs under the involutions. Their dimensions sum to \(1+3(1+1+2)=13\), proving (1) by the induced map on Jacobians.

For \(Z^2=UV\) the formulas
\[
 X=\frac{Z+(y-a)^2+1+a^2}{2a^2},\qquad Y=\frac{y-a}{a}(X-1)
\]
identify this quartic birationally with \(E\). Recover \(y\) from the second formula, then \(Z\) from the first. We next exclude every other factor, even geometrically. We use the fact that isogenous elliptic curves have integral \(j\) at exactly the same places, by the [monic modular equation](https://math.mit.edu/classes/18.783/2023/LectureNotes19.pdf). For four branch points of cross ratio \(\lambda\) use \(j=256(1-\lambda+\lambda^2)^3/(\lambda^2(1-\lambda)^2)\).

* **\(UW,VW\).** Some odd prime \(p\) divides \(m^4-2q^2\). Indeed this positive odd integer cannot equal 1. Otherwise \(q^2=(m^2-1)(m^2+1)/2\), with the two factors \(m^2-1,(m^2+1)/2\) coprime since the latter is odd. A positive square \(m^2-1\) is impossible. The prime cannot be 3 since 2 is nonsquare there. At \(p\) we have \(8a^2=1\) in the residue field. The two roots of \(W\) collide, and the two roots of either other quadratic remain distinct from each other and the collision. Indeed \(V,W\) or \(U,W\) sharing a root would force \(U,V\) to share one, requiring \(a=0\) or \(a^2=-1\). The cross ratio can therefore be ordered to reduce to zero, giving a pole of \(j\). But \(d=9\) in the residue field, so \(E\) has integral \(j\).
* **\(UVW\).** Put \(b^2=1+a^2,\ k=a+b\). Under \(y=a+b(1+t)/(1-t)\), the equation becomes, up to scaling, a sextic with roots in \(t^2\) given by \(-k^2,-1/k^2,k^4(k^2-2)/(2k^2-1)\). Taking \(t^2\) and \(1/t^2\) gives the two elliptic quotients. Their pullbacks span the two differential directions \(t\,dt/v,dt/v\) on the sextic. The cross ratios are \(k^4/(2k^2-1)\) and \(-1/(k^2(k^2-2))\). Choose any prime dividing \(m^4+16q^2\). It is odd, different from 3 and divides neither \(m\) nor \(q\). Here \(a^2=-1,\ b=0,\ k^2=-1\) in the residue field. Both ratios reduce to \(-1/3\), so both \(j\)'s are integral. But \(d\) reduces to zero, making \(j(E)\) nonintegral.

The last prime also shows that \(E\) has no complex multiplication, since [CM \(j\)-invariants are algebraic integers](https://math.mit.edu/classes/18.783/2023/LectureNotes20.pdf#page=6). Thus its geometric endomorphism ring is \(\mathbb Z\). Exactly the three \(UV\) factors contribute maps to \(E\).

## The integral group of maps and the one extra half

For each row choose \(Z_j=L(y_j)b_k b_l/(4a)\) with the other two indices \(k,l\), so \(Z_j^2=U(y_j)V(y_j)\). Write \(P_j\) for the corresponding point on \(E\). These are the row maps, up to the branch convention. On a box, \(y_j=f/x\) in the corresponding signed row and \(U=D^2/x^2\). The identity \(T^2 x^2 V=D^2(gh+yz)^2\), with \(y,z\) here again denoting the other two edges, recovers the old abscissas \((T\pm(gh+yz))^2/(Dx)^2\). Reversing \(Z_j\) replaces the point by \((1,0)-P_j\), as is seen by intersecting with the line through \((1,0)\). The original descent computation above fixes the sign convention for physical row points.

Let \(\Lambda\) denote maps \(X_a\to E\) modulo constant translations, with pointwise addition. Equivalently this is \(\operatorname{Hom}(\operatorname{Jac}(X_a),E)\). Then
\[
 \boxed{\Lambda=\mathbb Z P_1+\mathbb Z P_2+\mathbb Z P_3+
                   \mathbb Z\,\frac{P_1+P_2+P_3}{2}.} \tag{2}
\]
The fraction initially denotes a geometric map modulo constants. Here are the checks needed to pass from an isogeny statement to (2).

1. Each map has degree eight, since projection to its \(y_j\) has degree 16 and \(E\) has degree two over that line. Distinct maps are orthogonal for the pairing \(P_{j*}P_k^*\) by their different sign characters. Indeed a sign flip can negate one modulo translation while preserving the other. Each diagonal composition is multiplication by eight. Consequently every map has coefficients in \(\frac18\mathbb Z\) in this basis by composition with \(P_j^*\). Its degree for coefficients \(c_j\) is \(8\sum c_j^2\), by composing with its dual. This uses (1) and \(\operatorname{End}(E)=\mathbb Z\).
2. The [two descent coordinates](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) of \(P_j\) in the function field are \([X_j],[X_j-1]\). The first is trivial since \(X_j=((b_j+Z_j/b_j)/(2a))^2\). For \(i^2=-1\) put \(c(y)=(y+i)(y-2a-i)\). Then
\[
 (c(y_j)+Z_j)^2=4a^2 c(y_j)(X_j-1).
\]
Thus geometrically the second class comes from \(c(y_j)\) on \(C\). Its odd valuations occur just at the two placements where \(y_j=-i\) in the triple for \(S=2a+i\). At \(y_j=2a+i\) projection ramifies because \(V=0\), and poles have even order. A class from \(C\) becoming square upstairs must belong to the span of the three \(U\)'s, by the elementary square-root extension correspondence. Their parity vectors match between the two signs. Hence no one- or two-term sum is divisible by two, even modulo constants. Over the algebraic closure every constant itself has a half.
3. The triple product **does** work geometrically. Evaluating the cubic gives
\[
 \prod c(y_j)=P(-i)P(2a+i)=2a\left(2a(1-i)(S-2a-i)\right)^2.
\]
Both descent coordinates therefore vanish geometrically. No further division is possible. A map with denominator four in lowest terms would have all three numerators odd by doubling and using the preceding test. Its degree would be the sum of three odd squares divided by two, impossible. Denominator eight would yield denominator four by doubling. This proves (2).
4. Over \(\mathbb Q(X_a)\) the second coordinate of the sum is exactly \([2a]\). To see that the square root after dividing by \(2a\) descends, take
\[
 B=\frac{\prod (c(y_j)+Z_j)}
 {(2a)^3\,2a(1-i)(S-2a-i)}.
\]
We have \(B^2=\prod(X_j-1)/(2a)\). Conjugating \(i\) fixes \(B\), since \((c+Z)/(\bar c+Z)=c/Z\) and \(\prod Z_j=16a^3D_0\). Geometric connectedness ensures a constant square in this function field is a rational square. Thus the unshifted sum has a rational half as a map exactly when \(2a\) is square. This agrees with the test on physical row points.

**Scope.** Formula (2) classifies maps on the whole signed curve at one fixed center. It does not classify the rational points of \(E\) at a particular box. A constant map to a half of \(L_0\) would require knowing that half already. The extra geometric map in (2) has degree six and doubles to the row sum up to translation. Its unshifted version over \(\mathbb Q\) cannot supply the target half. The next question is arithmetic, involving a common \(S\), the four square numerators and possible exceptional point relations at the same rational input.

## The four rotation curves are pairwise nonisogenous

**Theorem.** If a perfect cuboid exists, there is no nonconstant algebraic map from any one of its four rotation elliptic curves to any other, even over \(\overline{\mathbb Q}\). This result concerns the rotation curves \(Y^2=X(X-1)(X-d_j)\), not the three families of congruent-number twists in the [rank argument](cuboid_rotation_ranks.md).

Write \(N=D^2\) for a primitive box, so \(d_j=1+4T_j^2/N^2\). Each curve has full rational 2-torsion and no complex multiplication by the pole of \(j\) above. Suppose two were geometrically isogenous. Their group of geometric homomorphisms is free of rank one, since composition with a dual isogeny embeds it in the endomorphisms of the source. A generator has cyclic kernel, as otherwise it factors through multiplication by some prime. It is fixed up to sign by Galois, so its kernel is rational. Let its degree be \(n\). There is thus a rational cyclic isogeny of degree \(n\) to a curve isomorphic to the target over the algebraic closure. This quotient has full rational 2-torsion too, since the isomorphism to the target is fixed up to sign and signs act trivially on 2-torsion.

**Bounding the degree.** Extend the rational isogeny by a 2-isogeny at each end to obtain a rational cyclic isogeny of degree \(4n\). In detail choose an order-two subgroup \(A\) on the source whose image is nonzero and an order-two subgroup \(B\) on the quotient different from that image. Precompose by the dual of the quotient by \(A\), and postcompose by the quotient by \(B\). The dual maps the 2-torsion onto \(A\). The composite therefore does not kill full 2-torsion, so its 2-primary kernel is cyclic. The odd part is unchanged up to isomorphism. By the [Mazur–Kenku classification, Theorem 5.1](https://wrap.warwick.ac.uk/id/eprint/176222/1/WRAP-Mazur%27s-isogeny-theorem-Michaud-Jacobs-2023.pdf#page=16), \(4n\) can only be \(4,8,12,16\). The earlier rational cyclic-kernel argument excludes \(n=3\).

**Degree one.** For a real cubic with three distinct rational roots \(e_1<e_2<e_3\), put \(h=(e_3-e_2)/(e_2-e_1)\). Isomorphic elliptic curves with three real roots have the same \(h\) up to inversion. An isomorphism on the abscissa is affine and sends these three real roots to real roots, so it preserves or reverses their order. Here \(h_j=4T_j^2/N^2\). Two absolute signed sums cannot coincide. After global sign reversal their equality would force a zero row product or equality of two squared row products, impossible since \((xf)^2-(yg)^2=z^2(x^2-y^2)\) and equal edges give an irrational face. The reciprocal possibility requires \(4|T_iT_j|=N^2\), impossible since \(N\) is odd.

**Degrees two and four.** The first 2-isogeny would have to land on a curve with full rational 2-torsion. For degree four the intermediate curve has two distinct rational subgroups of order two, the reverse kernel and the forward kernel, since backtracking kills full 2-torsion. This proves the assertion about the intermediate curve in that case as well.

A quotient at a root \(e\) has full rational 2-torsion precisely when the product of its two differences from the other roots is square. Indeed shifting that root to zero gives \(X(X^2+AX+B)\), and the quotient has other roots \(A\pm2\sqrt B\). For our starting roots \(0,1,d\), the middle root fails by sign, and either remaining choice requires \(d=s^2\). Put \(r=2|T|/N>0\), so \(s>1\) and \(s^2-r^2=1\). Both \(s\) and \(sr\) are nonsquares. Otherwise \(s=b^2\) would give \(b^4-1=r^2\), or \(sr=b^2\) would give \((b/r)^4-1=(1/r)^2\). Either contradicts Fermat's square-area theorem, since \(u^4-1=v^2>0\) gives the right triangle with legs \(u^4-1,2u^2\) and square area \((uv)^2\).

| Kernel root | Ordered roots on the quotient | Consecutive gaps |
|---|---|---|
| \(0\) | \(-(s+1)^2,-(s-1)^2,0\) | \(4s,(s-1)^2\) |
| \(d\) | \(0,(s-r)^2,(s+r)^2\) | \((s-r)^2,4sr\) |

In either row the ratio of gaps is nonsquare, whereas every rotation curve has square ratio. This excludes degree two, including geometric twists. Moreover the total gap is square and exactly one consecutive gap is square. Consequently exactly one root of the quotient allows a further quotient with full rational 2-torsion, namely the reverse kernel. A cyclic path of degree four cannot take that reverse step. This excludes the last degree.

**Consequence for forcing.** The fixed-center maps are accounted for by (2), and one cannot transport their values to a different rotation curve by an elliptic isogeny. This still leaves correspondences with additional covers, relations on the shared rational input and arithmetic constraints on exceptional specializations. Pairwise nonisogeny supplies no independence theorem for the four square tests.

## Verification

For the cross-direction result Lean checks the short degree list given the classification, the quotient factorizations, both fourth-power reductions and the parity obstruction. The Mazur–Kenku classification, the isogeny argument and Fermat's theorem are external inputs.

The [Lean file](../CuboidArchiveMaps.lean) checks the rational cyclic-kernel obstruction given the fixed point list, the exclusion \(m^4-2q^2\ne1\), the row map and squared abscissa, the polynomial identities for descent and splitting, and the triangle implication given Fermat's theorem. The group, divisor, character, isogeny and descent arguments are mathematical proofs outside Lean. The [PARI controls](cuboid_archive_rank.gp) check the three fixed point lists via rank and torsion. The [Python audit](cuboid_archive_maps.py) checks the resultants, cross ratios and parity counts symbolically. It also checked 112,600 signed triples over 38 finite fields. All four local outcomes for the two halves occurred, including simultaneous success. The rational incompatibility really uses the square-area theorem. None of these finite-field controls is a rational perfect cuboid.

Reproduce with `lake build`, `python research/cuboid_archive_maps.py` and `gp -fq research/cuboid_archive_rank.gp`.
