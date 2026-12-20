# A rank-zero projection would suffice at every height

**Follow-up.** The [shared congruent-number curve](cuboid_shared_rank.md) uses all three pairs of norms from §1. The new argument requires three independent points whenever the residual body factor is greater than one. It is independent of the torsion analysis below.

16 December 2026 · [Z840 record and hashes](cuboid_projection_receipt.txt) · [Lean identities](../CuboidProjectionRanks.lean) · [Fixed-curve proofs](cuboid_projection_descent.md) · [Earlier bound](cuboid_mixed_quartics.md)

**Computer-assisted argument for review.** If a positive perfect cuboid exists, each of its three reduced edge ratios, with the square classes supplied by the box, requires positive rational rank on all 70 indexed elliptic projections. Some entries are isomorphic. There is no requirement that the 210 ranks or points be independent. The previous bound \(D>103680B^9\) is unnecessary. A single zero upper rank bound on the correct twist would now exclude the assignment, regardless of extra torsion.

The missing step is to force such a zero **independently**, using conditions on candidate data. This argument does not supply that step, a new upper cutoff, or a smaller global candidate count. It uses none of the proposed global height estimates or the previous finite interval exclusions. Lean checks specific algebraic identities. The group theory, case analysis, descent and combination into the assertion are outside Lean.

## 1. The three-row test and a limit on what it can prove

Order the edges as odd, less even and more even. The [linked controls](cuboid_projection_links.py) give three different primitive integer boxes with square body diagonal and exactly the two square face diagonals touching the designated edge. In all three, the edge valuations at 2 are \((0,2,4)\), the three gcds with the body are \((1,1,29)\), and the three gcds between edges in lexicographic order are \((1,21,20)\). Even the separate half classes agree with the [gcd formulas](cuboid_cosine_characters.md). Taking the designated row from each box gives the following data.

| Designated edge | Digits of body | Product class \(m\) | Shift class \(d\) | Non-torsion in either ordering |
|---|---:|---:|---:|---:|
| Odd | 15 | 609 | 58 | 70 of 70 |
| Less even | 21 | 145 | 29 | 70 of 70 |
| More even | 73 | 210 | 1 | 70 of 70 |

Here \(609\cdot145\cdot210=2\cdot3045^2\). All three rows have a mismatch even modulo the class of 2. The script verifies the data directly on the integers, then excludes torsion by §2 for all 420 entries. These rows defeat a deduction of rank zero based solely on the matching gcds, exponents at 2, these half and shift classes, mismatch and the product relation. **They cannot be assembled into a cuboid.** The three values of \(W=D/(u_1u_2u_3)\) even have different square classes. The three edge ratios also fail the unit sum of squares. Neither the Pythagorean condition for each opposite face nor the common body has been implemented by those relaxed tests.

The script computes the 70 rational functions \(j=256(r^2-rs+s^2)^3/(rs(r-s))^2\) from the original determinant root differences. There are 13 distinct functions, and the only constant is 1728 with multiplicity two. Any two edge ratios are algebraically independent on the generic unit sphere, and adjoining the face square roots is algebraic. Thus no equality of two nonconstant functions from *different* rows holds identically on this surface. This observation says nothing against coincidences at particular rational points, constraints on twists or a link through a third curve.

### What survives after matching a body and a third edge

There is an exact way to keep more information than the abscissa classes. Put \(g^2=x^2+z^2,\ f^2=y^2+z^2,\ k^2=x^2+y^2\). In the two rows centered at \(x,y\), order the others with \(z\) last. Write \(u=(D+k)/(x+g), v=(k-D)/(x+g)\) in the first row, replacing \(x,g\) by \(y,f\) in the second. They are the abscissas from the two congruent-number projections divided by the respective twist. Put \(C=(D+k)/z\). In each row
\[
             -u/v=C^2,\qquad u/C=z/(x+g)\quad\text{or}\quad z/(y+f).
\]
In particular the ratio of the two abscissas must match exactly. This still allows false pairs. The archive contains
\[
 (x,\text{other},z;D)=(252,2261,2640;3485),\quad
 (y,\text{other},z;D)=(1771,1428,2640;3485).
\]
Both have \(k=2275,\ C=24/11\), and all 70 non-torsion tests pass in both orders on each row. They are different boxes and neither has the third face.

Write the two values \(u/C\) in lowest terms as \(a/b,c/d\), and put
\[
 H=(ac)^2+(bd)^2,\qquad J=(ad)^2+(bc)^2.
\]
Then \(2abx=(b^2-a^2)z,\ 2cdy=(d^2-c^2)z\). The Lean theorem shared_body_iff proves
\[
             z^2 HJ=(2abcdD)^2\quad\Longleftrightarrow\quad
             x^2+y^2+z^2=D^2.
\]
This is an exact join of two actual rows with the same \(z,D\), because their central edges already come with both required faces containing \(z\), and \(k^2=D^2-z^2\). It gives a necessary test independent of the supplied value of \(D\) as well. In any primitive solution
\[
 \gcd(H,J)=\delta u_xu_y,\qquad
 H=\delta u_xu_y L^2,\quad J=\delta u_xu_y N^2,\quad \gcd(L,N)=1,
 \qquad \delta=1+(z\bmod2),\quad u_i=\gcd(i,D).
\]
Here \(u_i\) denotes a scale, distinct from the abscissa parameter \(u\).

To prove the gcd assertion, put \(g_1=\gcd(x,z)\), \(g_2=\gcd(y,z)\). The primitive parameter formulas give
\[
 (b^2-a^2,2ab,b^2+a^2)=\ell_1 (x,z,g)/g_1,\qquad
 (d^2-c^2,2cd,d^2+c^2)=\ell_2(y,z,f)/g_2
\]
with \(\ell_i=1\) or 2 according as the parameter pair has opposite parity or two odd entries. Thus
\(H+J=\ell_1\ell_2 gf/(g_1g_2)\) and \(H-J=\ell_1\ell_2 xy/(g_1g_2)\).
At an odd prime of \(z\) one of \(ab,cd\) vanishes modulo the prime by primitivity of the box. Then at least one norm is a unit by coprimality of the parameter pairs. At an odd prime away from \(z\), common divisibility requires \(p\mid xy,gf\). If \(p\mid x\), then \(g\) is a unit, so \(p\mid f,D\), and \(y\) is a unit. The common valuation is \(\min(\nu_p(x),\nu_p(f))=\min(\nu_p(x),\nu_p(D))\) from \(x^2+f^2=D^2\). The converse and the case of \(y\) follow by the same equations. At 2, both pairs have odd entries if \(z\) is odd, giving valuation 1 for both norms. Otherwise the odd edge among \(x,y\) gives an opposite-parity pair, and at least one norm is odd. This proves the gcd formula. The product is square, so the coprime quotients are squares separately.

For the false pair the parameters are \(10/11,8/15\). The two norms are 33,625 and 30,244. Their product is nonsquare, excluding the pair even before the exact body comparison. As a positive control the script uses the two faces already present on each archived box, taking their shared edge for \(z\). All 196 ordered substitutions pass the norm, gcd and square tests. These tests do not require the third face when used in this orientation. They do not prove that the exact join fails for arbitrary candidate rows.

## 2. A point on a convenient model

Use the [cosine and rotation identities](cuboid_cosine_sieve.md). Let \(x,y,z\) be primitive positive edges, \(D\) the body, \(g^2=x^2+z^2,\ k^2=x^2+y^2\), and \(x/D=A/B=\rho\) in lowest terms. Then \(0<\rho<1\), \(1-\rho^2\) is square, \(B\) is odd and any even edge is divisible by 4. The area of the triangle with legs \(2\rho,1-\rho^2\) has class \([\rho]\), which cannot be 1 or 2 by the noncongruence of 1 and 2. Also \(M=A^2+B^2\) cannot be square. Otherwise the legs \(\sqrt M\pm\sqrt{B^2-A^2}\) give a right triangle of hypotenuse \(2B\) and area \(A^2\), contrary to Fermat.

Define \(s/t=(D+k)/(x+g)\), \(S=As-Bt,\ T=Bs+At\). The eight linear forms in the original order are
\[
 (s,t,s+t,s-t,S,T,S+T,S-T).
\]
Their two fourfold products have the same square class \(m\). Also \(-stST\) is square since \(S/T=(k-D)/(x+g)\). Thus \(-(s^2-t^2)(S^2-T^2)\) is square. All eight values are nonzero.

Write \(q_i=L_i(-t,s)/L_i(s,t)\). For a chosen four-tuple the [original twist](cuboid_mixed_quartics.md#2-seventy-projections-for-a-single-assignment) has multiplier the class of the product of its four values. Evaluating the binary quartic at \((sZ+t,tZ-s)\) makes its leading coefficient a nonzero square. Removing it gives \(Y^2=\prod(Z-q_i)\) with the box above infinity. In this paragraph let \(r,s',t'\) be the last three directions minus the first \(q\), abbreviated to \(r,s,t\). Set \(X=-rst/(Z-q)\) and \(Y'=rstY/(Z-q)^2\). This gives
\[
 Y'^2=(X+rs)(X+rt)(X+st),\qquad P=(0,rst)
\]
up to the sign of the point. The changes are invertible on open sets, hence give the same genus-one curve. The determinant comparisons in the [audit](cuboid_projection_audit.py) agree on 13,720 substitutions, two orderings of 98 two-face controls.

By [Mazur's classification](https://math.mit.edu/classes/18.783/2025/LectureSlides1.pdf#page=19), full rational two-torsion and the nonzero ordinate leave only orders 3, 4, 6, 8 if \(P\) is torsion. Write
\[
 U=r+s-t,\quad V=r-s+t,\quad W=-r+s+t .
\]
These are the three differences of complementary pair sums, up to signs. The tangent at \(P\) has slope \((r+s+t)/2\). Thus the three distances in abscissa of \(2P\) from the roots are \(U^2/4,V^2/4,W^2/4\).

* Order 4 requires a zero among \(U,V,W\).
* For order 3 or 6, \(2P\) is a flex. Its tangent has triple intersection. Substituting the three distances and factoring gives \(1/U\pm1/V\pm1/W=0\) for some signs.
* For order 8, \(4P\) is a root. The doubling formula at \(2P\) gives \(1/U^2+1/V^2=1/W^2\) up to permutation.

The [Lean file](../CuboidProjectionRanks.lean) checks the distances and the two factorizations. A unique largest finite 2-adic valuation among the three nonzero differences rules out both reciprocal equalities.

## 3. Canonical order at 2

Let \(\nu=v_2,\ C(a)=(a-1)/(a+1),\ F(a)=-1/C(a)\). The directions are two orbits of \(C\), as \(C^2(a)=-1/a\). In each orbit precisely one element has positive valuation. Indeed for a unit one of its sum and difference with 1 has valuation 1 and the other has larger valuation. Relabel in the order
\[
 (a,-1/a,C(a),F(a),b,-1/b,C(b),F(b)).
\]
Here and below strings of four digits refer to these **new** indices. Write \(h=\nu(a),k'=\nu(b), e=\nu(a-b)\), and
\(R=(b-a)/(1+ab)\).
The initial pair \((-t/s,-T/S)\) has rotation ratio \(-B/A\). A common application of \(C\) preserves the rotation ratio, and a relative step applies \(C\) or its inverse. Only the positive-valuation member of the orbit of \(-B/A\) is possible.

* For even \(x\), \(R=\rho\), so \(e\ge2\). The relative step is two. Hence \(ab\) is square by one of the two negative-product identities of §2. Indeed a matched pair is the negative reciprocal substitution in one of the two initial directions or in one of their two \(C\)-transforms. The class of \(f(u)=u(u^2-1)\) acquires a factor \(-1\) at each step of \(C\). Thus \(f(a)f(b)\) and \((1-a^2)(1-b^2)\) are squares. If \(h=k'\), \(a/b\) is an odd 2-adic square, whence \(e\ge h+3\) and \(\nu(a+b)=h+1\).
* For odd \(x\), \(R\) is either \(-(B-A)/(B+A)\) or \((B+A)/(B-A)\). Its absolute value is a square, so \(e\) is positive and even. The relative step is odd and \(-f(a)f(b)\) is square. The class \(m\) is odd since \(m\mid AB\). Consequently \(h,k'\) are even, as each \(f\)-class is \(\pm m\). If they were equal, \(a/b\equiv-1\bmod8\) from the product condition. This would give \(e=h+1\) odd. Thus they differ.

When \(h\ne k'\), their minimum is \(e\ge2\).

## 4. Partition of the 70 choices

| Indices or description | Count | Treatment |
|---|---:|---|
| Exactly one of the poles 1,5 | 40 | Unique least valuation among directions |
| No pole, one even and three units | 8 | Odd pair-sum differences |
| 0234, 0247, 0346, 0467 | 4 | Opposite unit types |
| 0145, 2367 | 2 | Reciprocal pairs |
| 0246, 0347, 1256, 1357 | 4 | Equal twists when \(x\) is even |
| 0125, 0135, 1456, 1457 | 4 | Leg |
| 0156, 0157, 1245, 1345 | 4 | Quadratic |
| 1235, 1567 | 2 | Square |
| 1257, 1356 | 2 | Fourth power |

With exactly one pole, or both poles of unequal depths, all three pair-sum differences have the same valuation, so there is no zero or reciprocal equality. The same holds with one even and three units and no pole. For opposite unit types both differences pairing an even with a unit have valuation 1, since \(C(i)-F(j)\) has valuation 1 for \(i,j\in\{a,b\}\) and \(e\ge2\). The third, \(a+b-C(i)-F(j)\), has strictly greater finite valuation. Indeed \(C(i)+F(i)\) has valuation \(\nu(i)+2\) and \(F(a)-F(b)\) has valuation \(e+1\), both greater than \(\nu(a+b)\).

For 2367 the within-type differences have valuation \(e+1\). Their sum and difference have distinct valuations, one \(e+2\) and the other larger. Neither vanishes since \(C(a)C(b)=\pm1\) would give \(a+b=0\) or \(ab=-1\), both excluded. The remaining pair-sum difference has valuation 2, by comparison with \(2(C(a)-F(a))\). This proves positive rank. For even \(x\), 0145 is isomorphic to 2367 by the table of twists below. For odd \(x\) the two poles in 0145 have unequal depths.

For 0246 and 0347 the two within-type differences have valuations \(e,e+1\), so the pair-sum differences have valuations \(1,e,e\). Denote them by \(U,V,W\) in that order. Then \(\nu(V+W),\nu(V-W)\) are \(e+1,e+2\) in some order. An order-eight equality requires the two terms of equal valuation to cancel after squaring the reciprocals. Even if their signs in the equality agree, the sum of two squares of equal valuation has valuation \(2e+1\), too small compared with \(4e-2\) for \(e\ge2\). With opposite signs one needs \(2e+3=4e-2\), impossible. An order-three or order-six equality needs \(2e-1\) equal to \(e+1\) or \(e+2\), forcing \(e=2\) or 3. This leaves no issue for equal depths. For unequal depths and even \(x\) use the isomorphic two-pole curves 1256 and 1357. For odd \(x\) use the fourth-power lemma of §5, since \(|R|\) is square.

Here is how to verify the isomorphisms and the shapes used next. In the coordinate \(\xi=(Z-a)/(1+aZ)\) the eight roots are \(0,\infty,-1,1,R,-1/R,C(R),F(R)\). Taking the four corresponding binary forms from the audit and multiplying their values at \((1,a)\) gives the twist. In the determinant models of 0145 and 2367 the two root differences are proportional by 4 before twisting. Their twist classes are respectively \([ab]\) and \([(1-a^2)(1-b^2)]\). For 0246, 0347, 1256, 1357 the differences before twisting are always \(R^2-1,2R^2\). The four twist classes are those of \((a+1)(b+1),(a-1)(b-1)\) and these same two products times \(ab\). The asserted equalities for even \(x\) follow. A rank transfer only needs one non-torsion point on the isomorphic model.

## 5. The last twelve indices

These need attention only for equal depths, hence \(x\) even and \(R=\rho\). The determinant computation gives the following Legendre parameters, allowing changes of order of the three roots and arbitrary twists.

| Group | Parameter \(\lambda\) |
|---|---|
| Leg | \(R\) or \(-R\) |
| Quadratic | \(t(1-t)/(1+t)\) for \(t=\pm R\) |
| Square | \((1-R)/(1+R)\) |
| Fourth power | \((1-v^4)/2\) with \(v^2=(1\pm R)/(1\mp R)\) |

**Orders 3 and 6.** A rational 3-torsion point would give a rational abscissa on the corresponding Legendre model, since a quadratic twist preserves the abscissas. Its flex equation is
\[
 3X^4-4(1+\lambda)X^3+6\lambda X^2-\lambda^2=0.
\]
Rearranging gives \((3X^2-2X^3-\lambda)^2=4(X(X-1))^3\). Divide the expression being squared by \(2X^2(X-1)\) to obtain \(t\) with \(t^2=(X-1)/X\). Set \(z=(t+1)/(t-1)\). The Lean identities give
\[
 \lambda=L(z)=\frac{(z-1)^3(z+3)}{16z}.
\]
Here \(z\ne0\), and \(\pm1,\pm3\) yield only 0 or 1. In the square group \(z(z-1)(z+3)\) must be square, and the [fixed elliptic calculation](cuboid_projection_fixed.gp) gives only \(0,\pm1,\pm3\). In the leg and quadratic groups respectively \(1-L^2\) and \(1-6L+L^2\) are squares. The [genus-two calculations](cuboid_projection_descent.md#1-three-genus-two-curves) exclude these. Finally the fourth-power shape gives
\[
                  8zv^4=-z^4+6z^2+3.
\]
The [quadratic-field calculation](cuboid_projection_descent.md#2-the-fourth-power-equation) gives only \(z=1,-3\). This also handles the odd-edge case in §4 with \(\lambda=(1-1/R^2)/2\).

**Orders 4 and 8 in the quadratic and fourth-power groups.** A rational half of a root requires the other two signed differences from that root to be squares, by the doubling formula applied after each translation. Thus at least two of the three absolute root gaps must have square ratio. For the quadratic shape \([|\lambda|]=[R]\) and \(1-\lambda=M/(B(B\pm A))\). The nonsquare odd factor \(M\) is coprime to \(AB(B^2-A^2)\). Hence none of the three ratios is square. For the fourth-power shape the gaps up to common scaling are \((B\pm A)^2,2AB,M\). The same conclusion follows since \([R]\ne[2]\).

**Order 8 in the leg and square groups.** Translate \(4P\) to the root zero. The other roots are \(-d_1,-d_2\), with both \(d_i\) positive squares. The point \(2P\) is a double, so its abscissa and its shifts by both \(d_i\) are squares. Its abscissa is \(\sqrt{d_1d_2}\), by the doubling identity with \(4P\) at zero. Consequently if \(t^2=d_1/d_2\), \(t>0\), then both \(t\) and \(1+t\) are squares, also after interchanging \(d_1,d_2\).

For the leg shape the ratios at either extreme root give, up to inversion, \(R,1\pm R,1+1/R\). The first is nonsquare. For \(t^2=1\pm R\), \(2-t^2\) is square by \(1-R^2\) square. For \(t^2=1+1/R\), \(t^2-2\) is square by \(t^2(t^2-2)=1/R^2-1\). The two fixed curves \(Y^2=(1+t)(2-t^2)\) and its negative have only the affine point \((-1,0)\). For the square shape take \(t^2=\lambda\) or \(1-\lambda\). In the first case \(t\) is a 2-adic unit square, making \(1+t\) nonsquare. In the second \(1-t\) must also be square. The three squares \(1-t,1,1+t\) would be in progression with nonzero square difference \(t\), again contradicting Fermat.

**Order 4 in the leg and square groups.** The two poles have sum of valuation \(1-h\). Switching the orbits and simultaneously negating both parameters when needed reduces the indices to 0125 and 1235, allowing either sign of \(R\). Negation exchanges the two unit types up to sign. The same-side equality of pole sum and other sum is impossible for 1235, as \(C(a)+F(a)\) has valuation \(h+2\). For 0125 it requires \(h=1\). With poles on different sides the condition is \(q_1-q_5=\pm(q_i-q_j)\) for the other two indices. For 0125 the alternative sign leads to \(R=a^2\), already excluded. For 1235 negation interchanges the two signs.

The [symbolic audit](cuboid_projection_audit.py) and Lean give the following substitutions. Write \(\sim\) for equality up to a nonzero rational square. In every case \(f(a)f(b)\sim1\).

1. For 0125 with opposite poles,
   \(b=a(a+1)/G_0\), where
   \(G_0=a^3+2a+1,\ G_1=a^3-a^2+a+1,\ G_2=a^3+a^2+3a+1\).
   Then \((1-a)G_0G_1G_2\sim1\). Consequently \((1-a)G_1\) is square by the resultant argument below. The first fixed quartic allows only \(a=0,1\).
2. For 1235,
   \(b=a(a-1)(a+1)/H_0\), where
   \(H_0=2a^3+a^2+2a-1,\ H_1=a^3+a^2+3a-1,\ H_2=3a^3+a^2+a-1\).
   Then \(-H_0H_1H_2\sim1\), and \(1-R^2\sim-(a+1)(3a-1)\). Thus \(-(a+1)H_2\) is square. The second fixed quartic allows only \(a=0,-1\).
3. For 0125 with poles on the same side,
   \(b=-a(a+1)/J_0,\ R=-a(a+2)\), where
   \(J_0=a^3+2a^2+1,\ J_1=a^3+a^2-a+1,\ J_2=a^3+3a^2+a+1\).
   Then \((a-1)J_0J_1J_2\sim1\), and \(1-2a-a^2\) is square from \(1-R^2\). Here \(3(a-1)J_1\) must be square. The third [genus-two check with this conic](cuboid_projection_descent.md#1-three-genus-two-curves) leaves only \(a=1,-2\), invalid or giving \(R=0\).

For the resultant argument take the factors of each displayed product, including the two linear factors of the extra relation in case 2. All pairwise resultants are nonzero with support in \(\{2,3\}\), checked in the audit. At a prime outside this set where \(a\) is integral, at most one factor vanishes, and its valuation must be even. At a pole the selected linear times cubic has valuation \(4\nu_p(a)\) since the leading coefficients are units. The three selected quartics before the correction by 3 are odd 2-adic units congruent to \(1,1,3\bmod8\), respectively, using \(h=1\) in case 3. Among the remaining classes \(1,-1,3,-3\) this specifies each uniquely. This finishes the cases.

## 6. Verification boundary and next constraint

The [record](cuboid_projection_receipt.txt) contains the exact inputs, versions, hashes and results. Build the project with Lake. Run the four Python programs with assertions enabled, using the Sage environment for the two arithmetic scripts, and feed each GP file to GP on standard input. The algebra and signs are also tested in the separate [partition audit](cuboid_projection_audit.py). The two final auxiliary quartics in the GP file are redundant checks. They are unnecessary in the root-gap argument.

A useful next obstruction must survive the controls in §1. For example the denominator factors have to obey \(B_i=Wu_j u_k\) for one and the same integer \(W\). On the numerator side one needs the same rational coordinates in the three lifts, with \(r_i^2+r_j^2=1-r_k^2\). For each row the two points chosen in the rotation already recover that entire ordered triple. Retaining only the square classes of those points forgets this equality. A rank upper bound that uses the common coordinates, a contradiction between their local images at moving primes, or an effective bound on one mismatch would make further progress. There is no basis yet for multiplying 210 independent probabilities.
