# Two independent pairs and a rank-three test across the rows

**Latest result.** The [height determinant argument](cuboid_height_gap.md) rules out rank one on each first curve at every height. It also gives an upper bound for one special pattern on the second curves. The all-scale exclusions in the table here already used the first-rank threshold and a direct check at the one remaining scale.

**Follow-up.** The [two-edge rank theorem and four-parameter sieve](cuboid_rank_fork.md) close the possibility of just one edge requiring rank two across the first two curves. The three first ranks sum to at least five. A separate calculation excludes two rank-one first curves when the more even denominator is at most \(10^{16}\).

15 December 2026 · [Lean algebra and group arguments](../CuboidTwinRanks.lean) · [Z840 log](cuboid_twin_receipt.txt) · [Rank bounds](cuboid_twin_ranks_100000.txt) · [Previous row argument](cuboid_joint_ranks.md)

**The first curve now gives a useful test.** It always has a point of infinite order from a flat configuration. A nondegenerate cuboid with any common prime between an edge and the body must give **two independent points on each of two curves** for that edge. At least one row with minimum reduced denominator always requires ranks at least \(2,2,1\) on the three curves. When all three edge-body gcds are nonsquares, at least one first curve must have rank at least **three**.

**Global restriction.** If a first curve has rank one, a different edge must have a square reduced denominator. Every prime of that denominator occurs at least cubed in the body. Thus a cube-free body requires all three first curves to have rank at least two. The last two arguments in §3 also extend the rank-three test to whole prime powers.

The test rules out 1,317 more of the previously remaining 4,885 ratios through denominator 100,000 at every scale. There are 3,568 unresolved ratios in that range. The three-row computation below tests a bounded region which already had no solutions. Neither the rank thresholds nor the counts bound the whole remaining search.

The [conditional global ceiling](cuboid_explicit_cutoff.md) still has six nested powers of two, with the starting number reduced from \(10^{21}+1\) to \(590490000000000000001\). Those are coordinate ceilings, not counts. The [30-day Z840 comparison](cuboid_joint_ranks.md#work-budget-and-unresolved-gap) is roughly \(10^9\) similar rank rows or \(9\cdot10^{15}\) small-integer leg combinations at the measured rates. No estimate of the number of globally surviving rows follows from this sample.

## 1. The same abscissas on the first two curves

Use primitive integral edges \(x,y,z\), opposite faces \(f,g,h\) and positive body \(D\). Write \(u_x=\gcd(x,D)\). Use the integral models
\[
 E_x^-:\ V^2=U(U-x^2)(U+D^2),\qquad
 E_x^+:\ V^2=U(U+x^2)(U+D^2).
\]
These are respectively the first and second curves of the [original row calculation](cuboid_row_ranks.md). Divide abscissas by \(u_x^2\) and ordinates by \(u_x^3\) to use the reduced row \(A/B=x/D\). The third curve from there still has to have positive rank.

Write \(C=gh+yz\), permitting a change of sign of \(z\). On the second curve the points above \(\pm C\) use the sums and differences \(g\pm h\). On the first curve the *same* abscissas work with \(y\pm z\):
\[
    P=(C,C(y+z)),\qquad Q=(-C,-C(y-z)).
\]
Expansion using \((gh+yz)(gh-yz)=x^2D^2\) proves this. The chord has slope \(y\), so \(U(P+Q)=-z^2\) and \(U(P-Q)=-y^2\). Neither \(P,Q\) nor their sum is a double, since their abscissas are nonsquares. Indeed \(C>0\) and \(c=C/D^2\) lies strictly between zero and one with \(1-c^2\) square. The strict inequality follows from the determinant of the two unit rows, since equal absolute edges would be impossible. If \(c=s^2\), the triangle with legs \(2s^2,1-s^4\) and hypotenuse \(1+s^4\) has nonzero square area, contrary to [Fermat's theorem](https://kconrad.math.uconn.edu/ross2007/congnumber.pdf#page=3). This also proves \(xD\) nonsquare by using \(x/D\) in place of \(c\).

**Shared prime.** If \(p\mid u_x\), both \(y,z\) are units there. Choose the sign so \(p\nmid C\), possible since the two choices differ by \(2yz\). On the reduced model \(P,Q\) have negative abscissa valuation and lie in the reduction kernel. That subgroup has no nonzero two-torsion since the roots are integral. The [independence criterion](../CuboidJointRanks.lean) gives independence exactly as for the second curve. This is why a rank upper bound of one for either curve now leaves only the scale \(D=B\), previously checked for all sampled ratios.

**Unshared prime.** If a prime \(p\mid D\) divides no edge, the first curve requires rank at least two for **every** row. Choose \(C\) a unit there again. Let \(M\) denote the rational points with nonsingular reduction. The reduction is \(V^2=U^2(U-x^2)\), so \(P,Q\) lie in \(M\), and \(T=(x^2,0)\) is its only nonzero two-torsion. We use the [reduction subgroups including at bad primes](https://math.mit.edu/classes/18.782/2023sp/LectureNotes24.pdf#page=5). The point \(T\) is not a double: otherwise \(x^2+D^2\) is square by translating the root \(-D^2\) to zero in the duplication formula. Since \(D^2-x^2=f^2\), the sum and difference of \(\sqrt{D^2+x^2}\) and \(f\) would give a rational right triangle of area \(x^2\) with hypotenuse \(2D\).

Thus \(2M\) has no nonzero two-torsion. Moreover \(2P,2Q,2(P+Q)\) are not doubles in \(2M\). Otherwise one of \(P,Q,P+Q\) would be \(2W\) or \(2W+T\) for \(W\in M\). Both have square abscissas whenever finite. For the translate, if \(U(2W)=t^2\ne0\) and \(V(2W)=v\), the first coordinate after translation is
\[
    x^2+\frac{x^2(x^2+D^2)}{t^2-x^2}
       =\left(\frac{xv}{t(t^2-x^2)}\right)^2.
\]
The case \(2W=O\) gives \(T\), and the finite roots other than \(T\) do not belong to \(M\). Apply the criterion in \(2M\). In combination with the [second curve result](cuboid_joint_ranks.md#3-a-prime-of-the-body-that-divides-no-edge), this gives both ranks at least two for a minimum-denominator row even when every \(u_i=1\).

## 2. Three square classes on the first curve

Use positive rational square classes, with multiplication as the group operation. Passing to the class of the absolute abscissa on \(E_x^-\) gives a homomorphism, with the conventional value \([|-x^2D^2|]=1\) at the origin \((0,0)\) and value 1 at infinity. This is the first coordinate of [split two-descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) with signs discarded. Equivalently intersect the cubic with a chord or tangent and use the squared intercept for the product of the three abscissas. There is no rational point of order four: only \(T\) among the three nonzero two-torsion points can be a real double by the three shifted square tests, and §1 excludes it rationally. All torsion maps trivially since the target has exponent two and all rational two-torsion has trivial absolute class. Therefore the dimension of the image is at most the rank.

For the row \(x\), form
\[
 d_y=\gcd(xD,y)\,\epsilon_{xy},\qquad
 d_z=\gcd(xD,z)\,\epsilon_{xz},
\]
where \(\epsilon_{xy}=2\) exactly when \(x,y\) are even and \(v_2(x)>v_2(y)\), and it is 1 otherwise. Define \(\epsilon_{xz}\) in the same way. Then
\[
 \boxed{\operatorname{rank} E_x^-\ \ge\
 \dim_{\mathbb F_2}\langle [xD],[d_y],[d_z]\rangle,\qquad [C]=[d_y d_z].} \tag{1}
\]
Here the dimension can be computed with integer square tests on the seven nonempty subset products.

For the first class use \((xD,xDf)\) on the curve. To see the second, let \(a=xD/y,\ b=xg/y,\ t=Dh/y\). Then \(a^2-b^2=x^2,\ t^2-a^2=D^2\), giving the point with coordinates
\[
 U=(a+b)(a+t)=xD(D+g)(x+h)/y^2,\qquad V=U(b+t).
\]
This is a half of a point with abscissa \(a^2\). Swap \(y,z\) for the third class.

To read off the gcds, for an odd prime and \(l^2=m^2+n^2\), the valuation of \(l+m\) has the parity of \(\min(v_p(m),v_p(n))\). Remove the common power and use \((l+m)(l-m)=n^2\), since both factors cannot be divisible after removal. At 2 add one to that parity precisely when \(v_2(n)>v_2(m)\). In that case both factors after removal are even and the smaller valuation is one. Apply this to \(D+g\) using \(D^2=g^2+y^2\), and to \(x+h\) using \(h^2=x^2+y^2\). In the first triangle \(D\) is odd, so \(D+g\) has odd valuation at 2 exactly when \(y\) is even. At odd primes one may replace \(\gcd(g,y)\) by \(\gcd(D,y)\); prime by prime they agree. No prime divides \(x,D,y\) together. The two corrections give exactly \(\epsilon_{xy}\). This proves \([(D+g)(x+h)]=[d_y]\).

Finally,
\[
 [(D+g)(D+h)]=[2(D^2+C)],\qquad
 [(x+g)(x+h)]=[2(x^2+C)] .
\]
Squaring \((D+g)(D+h)+yz\) and \((x+g)(x+h)+yz\) proves these identities. Since \((C+D^2)(C+x^2)=C(g+h)^2\), multiplication gives the last part of (1).

## 3. A rank-three consequence that needs all three rows

**If all three \(u_i=\gcd(x_i,D)\) are nonsquares, some \(E_i^-\) has rank at least three.** Suppose instead that all first ranks are at most two. For each \(i\) take a prime \(p_i\) of odd valuation in \(u_i\). These primes are distinct, since the three scales are pairwise coprime. For each row \(x\), the two classes \([d_y],[d_z]\) are independent, as their restrictions to the valuations at \(p_y,p_z\) are respectively \((1,0),(0,1)\). Here and below valuations in class vectors are modulo two. By (1), \([xD]\) belongs to their span. At \(p_x\) neither \(d_y\) nor \(d_z\) has any support, so \(v_{p_x}(x)+v_{p_x}(D)\) is even. Their minimum is odd, forcing **both** valuations odd. Do this in all three rows.

Now \([xD]\) has vector \((1,1)\) at \(p_y,p_z\), since both primes are absent from \(x\) and occur to odd exponent in \(D\). Thus \([xD]=[d_y d_z]\) in each row. Multiply all three equalities. Each of the six gcds between pairs of \(x,y,z,D\) occurs twice on the right, and there is exactly one correction factor 2. The result is \([xyzD]=[2]\). But
\[
                      (xD)^2+(yz)^2=(gh)^2 .
\]
Its area \(xyzD/2\) cannot be a square. This contradiction proves the claim. This is the same area that occurs in the [Paulsen–West calculation](../CuboidCongruent.lean).

### A restriction even if a scale is square

For any one of \(x,y,z,D\), let \(w_i\) be that number divided by the product of its three gcds with the others. These are integers since no prime divides three of the four numbers. The \(w_i\) are pairwise coprime: a prime survives only at the unique strict maximum of its four valuations. Formula (1) gives
\[
    [xD/C]=[w_x w_D\epsilon_{xy}\epsilon_{xz}].
\]
If the first curve of a row has rank one, then \([xD]=[C]\) since both are nontrivial and belong to a one-dimensional space. In particular \(w_D\) must be square, since it is odd and coprime to \(w_x\). A nonsquare \(w_D\) thus forces all three first ranks to be at least two.

**At least one even edge requires rank two or higher on its first or second curve.** Suppose both even-edge first ranks are one. Name the less even edge \(x\), the more even one \(y\), and the odd edge \(z\). Then \(w_D,w_x,2w_y\) are all squares. The area identity above implies \(w_z\) is nonsquare, since \(xyzD/2\) has class \([w_x w_y w_z w_D/2]\). Choose an odd prime \(q\mid w_z\). It satisfies
\[
 v_q(z)>v_q(x)+v_q(y)+v_q(D)
\]
since at most one of the three terms on the right is positive.

On \(E_x^+\) take the [translated points](cuboid_joint_ranks.md#3-a-prime-of-the-body-that-divides-no-edge) \(R,S\) with abscissas \((xz/y)^2,(Dz/y)^2\). At 2, \(R\) has positive depth \(j=v_2(y)-v_2(x)\), and \(S\) has strictly larger depth. Thus \(R\) and \(R+S\) are outside the next level \(L\), while both doubles lie in it. At \(q\), translating both by \((0,0)\) gives abscissas \((Dy/z)^2,(xy/z)^2\), so both translates belong to the reduction kernel \(M\). Thus \(R+S\) and \(2S\) belong to \(M\), but \(S\) does not. Every double in the subgroup generated by \(R,S\) lies in \(L\cap M\), whereas \(R,S,R+S\) all lie outside the intersection. The kernel at 2 has no nonzero two-torsion on this model. The independence argument now applies. At the odd prime \(q\) only the formal kernel at infinity of the integral equation is needed, including if \(q=3\).

This last conclusion excludes the possibility that the odd edge alone supplies every rank-two curve among the first two families. It does not force rank two on both curves for the same even edge.

### The reduction subgroups give extra coordinates

Let \(F=(xD,xDf)\) be the flat point, and let \(H_y,H_z\) be the two points constructed using \(a,b,t\) in §2. Work in the subgroup \(G\) generated by these three points. Use the ordered generators
\[
               F,\qquad F+H_y,\qquad F+H_z .
\]
The absolute abscissa classes of these are \([xD],[d_y],[d_z]\). The ordinary valuation bits of those three integers are linear functionals on \(G\) killing torsion and doubles. We can add the following rows to their binary matrix. They need only be defined on \(G\).

Take a prime \(p\) dividing exactly one of \(x,D\) and put \(a=v_p(xD)\). Let \(M\) be the subgroup of nonsingular reduction on this integral model, \(T_0=(0,0)\). The reduction has its only singular point at \((0,0)\), including at 2 if \(x\) is even. One can work on the given equation directly. The formal subgroup at infinity and the nonsingular locus of the reduced cubic supply the usual reduction map. For the primes here the colliding roots leave a unit difference to the third root at odd primes. At 2 with \(x\) even the reduced equation is \(V^2=U^2(U+1)\).

For \(t=f,y,z\), the doubles of \(F,H_y,H_z\), respectively, have abscissas \((xD/t)^2\). This follows from the duplication formula with numerator \((U^2+x^2D^2)^2\). Translating each double by \(T_0\) gives abscissa \(-t^2\). In particular \(f\) is a unit. Whenever \(t\) is a unit, that double represents \(T_0+M\) in the quotient, since its translate has unit abscissa. Whenever \(v_p(t)\ge a\), the double is already in \(M\), by unit or negative abscissa valuation.

In the following cases the map \(W\mapsto 2W+M\) on \(G\) lands in the order-two group generated by \(T_0+M\). It kills torsion because twice a torsion point has odd order on this curve, as shown in §2. It gives these rows in the displayed generator order.

| Condition | Row |
|---|---|
| \(p\nmid yz\) | \((1,0,0)\) |
| \(v_p(y)\ge a\) | \((1,1,0)\) |
| \(v_p(z)\ge a\) | \((1,0,1)\) |

The other leg is a unit in the last two lines. No row from this argument is asserted for a partially shared prime. The rank of the combined binary matrix is at most the rank of \(G\), hence at most the rank of the curve. Restriction to the generated subgroup matters here. The map need not have order-two image on all rational points.

**Improved rank-three test.** Suppose each edge either has nonsquare \(u_i\) or contains a whole prime power \(p^{v_p(D)}\) of the body. Then some first curve has rank at least three. Indeed, suppose all ranks are at most two. For a whole prime power on \(y\) the row for \(x\) receives \((1,1,0)\) directly. Otherwise select a prime of odd valuation in \(u_y\). If its body valuation were even, the row for \(y\) would receive \((1,0,0)\) by ordinary valuation, since \(v_p(y)\) is then odd. It also gets two independent rows projecting onto the other two coordinates from the hypotheses on the other two edges, a contradiction. Hence the selected body valuation is odd, giving \((1,1,0)\) in the row for \(x\) again. The same reasoning gives \((1,0,1)\) there from \(z\). These two vectors span the even-parity plane. Every valuation row must lie in that plane, giving \([xD]=[d_y d_z]\). Cycling the edges gives the same impossible square area as before.

### A rank-one row forces a square denominator on a different edge

Suppose the first curve for \(x\) has rank one. Then \(u_x=1\) by §1. Since \([xD]\) and \([d_y d_z]\) are nontrivial, after interchanging \(y,z\) there is exactly one possibility
\[
 [d_y]=[xD],\qquad [d_z]=1 .
\]
Every nonzero row of the enlarged matrix must be \((1,1,0)\). At each prime dividing \(D\), write \(a=v_p(D)\). It follows that

* If \(p\mid y\), then \(a-\min(a,v_p(y))\) is even.
* Otherwise \(p\mid z\), with \(0<v_p(z)<a\) and **both** \(v_p(z)\) and \(a\) even. The reduction test excludes both an unshared prime and a whole power on \(z\). The two class equalities give the parities.

Thus the other denominator \(B_y=D/u_y\) is a **square greater than one**. Every prime of \(B_y\) occurs to exponent at least three in \(D\). In the first case its positive residual exponent is even and \(p\mid y\). In the second case \(p^4\mid D\). Also \(u_z\) is square, with every prime divisor occurring at least to exponent four in \(B_y\). In particular

* For **every cube-free body**, all three first curves must have rank at least two.
* If the body has no fourth-power prime divisor and one first rank is one, every body prime divides the same other edge \(y\).
* If no edge has a square reduced denominator, all three first ranks are at least two.

The same projection argument works at odd primes of \(x\), as \(u_x=1\). In fact \([x]=[\gcd(x,y)\epsilon_{xy}]\) by separating the body part of \([d_y]=[xD]\). These are uniform restrictions, with no limit on \(D\). They still allow arbitrary large squares \(B_y\).

## 4. Z840 tests and verification boundary

The [driver](cuboid_twin_ranks.py) read the existing two tables. It computed only the 4,497 missing first-curve bounds among the old survivors, in about 15 seconds with 24 PARI workers. The full-denominator cases \(D=B\) were [previously checked directly](cuboid_joint_ranks.md#5-what-the-z840-actually-did). Thus the new first-curve upper bounds below two give exclusions at arbitrary scale.

| Reduced denominator limit | Prior survivors | Further exclusions | Still open | Lower rank bounds reach 2,2,1 |
|---:|---:|---:|---:|---:|
| 10,000 | 388 | 115 | 273 | 70 |
| 100,000 | 4,885 | 1,317 | 3,568 | 391 |

The first remaining row is \(84/205\). A positive lower bound on each rank is insufficient to put the linked points on the curves. The [independent join](cuboid_twin_join.py) uses each pair of smaller denominators and divisors of their gcd to recover a possible third denominator. The 4,570 compatible triples agree with the previous algorithm applied to the new table on the branch with all scales greater than one. Formula (1) can first be projected to the prime divisors of the three scales, then to the body primes, then tested in full. At body primes the two gcd labels of a row reduce to the other two scales.

| Remaining triples through 100,000 | Count |
|---|---:|
| Compatible denominators and individual rank bounds | 4,570 |
| After class dimensions restricted to scale primes | 3,025 |
| After class dimensions restricted to body primes | 2,380 |
| After parity | 631 |
| After all three exact square classes per row | 51 |
| After the added reduction maps for body primes | 38 |
| After the added reduction maps for the other primes | 38 |
| After body equation | 0 |

Parity alone leaves 1,177 of 4,570. In a separate overlap count, 4,132 triples have three nonsquare scales. For 1,189 of them all three first-curve upper bounds are below three, so §3 already rules them out. These counts are **not additive**. This bounded region was already excluded by easier tests. It does not establish a practical global reduction.

The improved rank-three hypothesis holds on 4,527 triples, including 1,293 with all three first upper bounds below three. Among all 31,838 original labels, 100 have square denominators. The all-scales tests leave 19 of them, on 15 distinct denominators, starting with 161/289. This last count concerns the *other* edge required by a rank-one first curve if its denominator is at most 100,000. It does not require every box to have a rank-one row.

The [controls](cuboid_twin_controls.py) applied the first-curve identities to the earlier 98 integer examples missing the opposite face. The necessary signs were chosen afresh. The 98 opposite pairs, 196 half points, translated abscissas and prime-parity formulas passed. Every rank upper bound was at least two. PARI found lower bounds at least two in 87 cases. The [numerical height determinants](cuboid_twin_controls_500000.txt) are positive throughout and are diagnostic only. Those controls do not test statements requiring the missing face.

The [Lean module](../CuboidTwinRanks.lean) verifies the new points and chords, translation formula, half-point construction, two product identities, the abstract subgroup arguments, the prime-parity implication, the two-bit projection argument, cancellation of the classes and the area identity. The reduction theory, two-descent homomorphism, ordinary prime-valuation proof, connection of the group hypotheses to the curves, Fermat theorem and machine enumeration remain external. In particular this is not an end-to-end formal nonexistence proof.

~~~sh
lake build
cd research
python cuboid_twin_ranks.py 24
python cuboid_twin_join.py
python cuboid_twin_controls.py
~~~

**Next question.** The lower bound (1) uses only the first coordinate of the descent map. The positive points on the first and second curves actually have the same two descent coordinates \(([C],[C+D^2])\) when the common roots 0 and \(-D^2\) are used. Compare the two images, include the class from the flat point and the half points above, and couple the allowed classes across all three rows. The unsolved problem is to turn those simultaneous constraints into a size-independent obstruction or an affordable upper bound.
