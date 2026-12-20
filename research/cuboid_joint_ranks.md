# A rank-two condition linking the three edge ratios

**Follow-up.** The [second independent pair and rank-three test](cuboid_twin_ranks.md) add a rank requirement on the first curve and use the reductions of three doubled points together. A rank-one first curve forces a square denominator on a different edge and a prime cube in the body.

15 December 2026 · [Lean](../CuboidJointRanks.lean) · [Rank test](cuboid_joint_ranks.py) · [Three-row search](cuboid_joint_join.py) · [Z840 record](cuboid_joint_receipt.txt)

**Uniform result.** At least one edge of every primitive perfect cuboid must give a rational elliptic curve of rank at least two. This applies to an edge of **minimum reduced denominator**. If the body has a prime dividing none of the edges, the odd edge and the less divisible by two of the other edges both require rank at least two. Every edge sharing a prime with the body requires it too. In the only remaining scenario where just one row could have rank at least two, all body primes divide that one edge.

The estimates below exclude 26,953 of 31,838 reduced edge ratios with denominator through 100,000 **at every scale**, using arithmetic arguments and the Z840 rank and triangle computations. They give no upper bound on the remaining ratios. The overall search is still impractical.

## 1. Two points at opposite abscissas

Use positive integer edges \(x,y,z\), opposite faces \(f,g,h\), and positive body \(D\) with \(\gcd(x,y,z)=1\). One may change edge signs in the identities. Write
\[
  u=\gcd(x,D),\quad A=x/u,\quad B=D/u,\qquad
  E_x:\quad V^2=U(U+A^2)(U+B^2).
\]
This is the second curve of the [linked-ratio test](cuboid_row_ranks.md), after scaling and translation. Its third curve is still required to have positive rank. Put \(C=gh+yz\). The following rational points use both other rows:
\[
  P=(C/u^2,C(g+h)/u^3),\qquad
  Q=(-C/u^2,-C(g-h)/u^3).
\]
The equations follow from \(C(gh-yz)=D^2x^2\) and \(g^2+h^2=x^2+D^2\). The chord through them has slope \(g/u\), so \(U(P+Q)=-h^2/u^2\). Switching the sign of the ordinate of \(Q\) gives \(U(P-Q)=-g^2/u^2\).

**None of \(P,Q,P+Q\) is a rational double.** A finite double on this model has square first coordinate by the [duplication identity](../CuboidRowRanks.lean). Two of these coordinates are negative. For the positive one, \(c=C/D^2\) is strictly between zero and one, and \(1-c^2=((yh-zg)/D^2)^2\). A square \(C/u^2\) would give \(c=s^2\) and \(1-s^4=w^2\). The right triangle with legs \(2s^2,w^2\) and hypotenuse \(1+s^4\) would have nonzero square area \((sw)^2\), contradicting [Fermat's right-triangle theorem](https://kconrad.math.uconn.edu/ross2007/congnumber.pdf#page=3). Equality \(c=1\) would require equal absolute edges, impossible for a positive rational face triangle.

Here is the group argument used twice. In an abelian group \(K\) with no nonzero element killed by two, if \(P,Q,P+Q\) are not doubles **in \(K\)** then \(P,Q\) are independent. A relation with at least one odd coefficient would make one of those three elements a double. If both coefficients are even, halve the relation using the hypothesis on \(K\) and repeat. This is the Lean theorem independence.

## 2. Any edge sharing a body prime requires rank at least two

Take a prime \(p\mid u\). It is odd and divides neither \(y\) nor \(z\), by the body equation and primitivity. At least one of \(gh+yz,gh-yz\) is a unit there, since their difference is \(2yz\). Change the sign of \(z\) if necessary. Now **both** \(P,Q\) have negative first-coordinate valuation. They lie in the kernel of reduction \(E_1(\mathbb Q_p)\) of this integral model. No nonzero point of order two lies in that kernel, since the three roots \(0,-A^2,-B^2\) are integral. Apply the group argument inside its intersection with the rational points. This proves independence.

In particular if the rank upper bound for \(E_x\) is one, only the single scale \(D=B\) is possible for the reduced row \(A/B\). Take \(x=A\) and enumerate all integer legs \(y,z\) with hypotenuse \(\sqrt{B^2-A^2}\), including multiples of primitive triples. This decides the entire row. When the rank upper bound is zero the earlier positive-rank argument suffices.

## 3. A prime of the body that divides no edge

Suppose \(p\mid D\) and \(p\nmid xyz\). A primitive box has one odd edge, and the even edges have distinct 2-adic valuations by their face equation. Call the more divisible even edge \(y\). Take either other edge for \(x\), and call the last edge \(z\). With \(\nu=v_2\) one has
\[
      j=\nu(y)-\nu(x)-\nu(z)>0.
\]
Use the integral curve with \(x,D\) in place of \(A,B\), rationally isomorphic to \(E_x\). Use its points \(H,K\) of abscissas \(-h^2,-g^2\) and ordinates \(yzh,yzg\) respectively, and its two-torsion points \(T_x=(-x^2,0)\), \(T_D=(-D^2,0)\). Translation gives
\[
   R=H+T_x,\quad S=K+T_D,\qquad
   U(R)=(xz/y)^2,\qquad U(S)=(Dz/y)^2.
\]

* At 2, both points are in the reduction kernel. The first has depth \(j\), the second has depth \(\nu(y)-\nu(z)\ge j\). Thus \(R\) is outside \(L=E_{j+1}(\mathbb Q_2)\), while \(2R,2S\) belong to \(L\).
* At \(p\), the reduction is \(V^2=U^2(U+x^2)\), singular only at \((0,0)\). Both \(H,K\) have nonsingular reduction since their first coordinates are units modulo \(p\). The same holds for \(T_x\), whereas \(T_D\) reduces to the singular point. Thus \(R\) belongs to the subgroup \(M\) of nonsingular reduction, \(S\) is outside it, and \(2S\) belongs to it.

Every double in the subgroup generated by \(R,S\) belongs to \(L\cap M\). None of \(R,S,R+S\) belongs to that intersection. Their subgroup lies in the reduction kernel at 2, which again contains no nonzero two-torsion. Independence follows. This proves rank at least two for **both choices of \(x\)**.

The local inputs in §§2–3 are the usual [reduction filtration, Theorem 24.14 and Remark 24.15](https://math.mit.edu/classes/18.782/2023sp/LectureNotes24.pdf#page=5). On an integral model a negative abscissa valuation \(-2j\) gives depth \(j\) at infinity. The successive quotients at 2 are killed by two. Equivalently the parameter \(-U/V\) has valuation \(j\) and its addition law starts with ordinary addition. The subgroup of points with nonsingular reduction is used also at bad primes. The quadratic term can be removed by an integral translation locally at these primes, since 3 divides no primitive body. No good reduction of the whole curve is being assumed.

If some edge shares a body prime, a row of smallest denominator \(D/u\) has \(u>1\) and §2 applies to it. Otherwise all three denominators are \(D\) and §3 gives two eligible rows of that minimum size. If exactly one row has rank at least two, §3 rules out every unshared body prime, and §2 puts every body prime on that one edge. In particular a squarefree body would then divide that edge, which is impossible. This argument needs no global height theorem.

## 4. Joining all three denominators

Let \(a,b,c_0\) be the gcds of the three edges with \(D\). They are pairwise coprime, since a prime dividing the body and two edges divides the third. For a positive integer \(k\) we therefore have
\[
 D=k a b c_0,\quad
 B_x=k b c_0,\quad B_y=k a c_0,\quad B_z=k a b.
\]
Every pair of denominators has lcm exactly \(D\), and \(B_x B_y B_z=k D^2\). Repeated denominators are possible only for scales one. The case of any scale one and all denominators \(\le H\) is covered by the separate \(D\le H\) check in §2, regardless of rank.

For scales greater than one impose \(a>b>c_0>1\). Enumerate the factorizations of the smallest denominator \(kbc_0\), then \(b<a\le H/(kb)\). This generates only compatible denominator triples. For numerator labels \(X,Y,Z\) on those denominators the edges must be \(aX,bY,c_0 Z\). Check their sum of squares against \(D^2\). A first-face check needs only \((aX)^2+(bY)^2\) square.

For a variable bound \(H\), there are \(O(H^{3/2})\) scale patterns even without restrictions on prime supports. Indeed sum \(H/(kb)\) possible \(a\)'s over at most \(b\) choices of \(c_0\), over \(b\le\sqrt{H/k}\), then over \(k\), using convergence of \(\sum k^{-3/2}\). The number of numerator choices per denominator is \(O_\epsilon(H^\epsilon)\) by the divisor bound for sums of two squares. This is a bound on combinations. It gives no such cost guarantee for computing ranks. Earlier body enumeration can also be near linear in a **body** bound. Those are different size parameters.

### Applying the existing lcm computation without assuming the signed-sum denominator theorem

For each chosen edge set \(u=\gcd(x,D)\), \(B=D/u\). Write \(u=u_+u_-\) by allocating each whole prime power of \(u\) to the sign of \(gh\pm yz\) divisible by its prime. There is exactly one such sign because \((gh+yz)(gh-yz)=D^2x^2\) and the difference is a unit at each of these primes. Thus \(u_\pm^2\mid gh\pm yz\).

Each sign supplies an integer radius \(l_\pm=D/u_\pm\). At that radius the integers \(X=x/u_\pm,F=f/u_\pm,C=(gh\pm yz)/u_\pm^2\) satisfy the tests in the [lcm scan](cuboid_lcm.md), including the exact scale identity. Indeed \(f^2=D^2-x^2\) gives the asserted divisibility, and the two remaining sine or leg quantities are rational numbers with integral squares. The proof of the scale identity uses the primitive equations directly, without requiring the radius to be minimal. A primitive body has only split prime factors. At any odd nonsplit prime dividing \(D\), the three sum-of-two-squares equations would force all three edges divisible. The radius cannot be one since both first legs are positive.

Both radii must therefore exceed the completed scan limit \(L=3,000,000,000\), giving
\[
              L^2 < l_+ l_-=D B
                 \qquad\text{for every edge.}
\]
If two denominators are at most \(H\), then \(D\le H^2\), so \(L^2<H^3\). If all three are at most \(H\), then \(D^2\le H^3\), so \(L^4<H^5\). Consequently for ordered denominators \(B_{(1)}\le B_{(2)}\le B_{(3)}\) the exact restrictions are
\[
      B_{(2)}>2,080,083,\qquad B_{(3)}>38,167,789 .
\]
These are lower bounds on a hypothetical witness. They do not lower the global upper ceiling. They also show that the simultaneous sample below is a test of the method in a range already eliminated by the lcm calculation. The individual ratio exclusions at arbitrary scale have a different scope.

## 5. What the Z840 actually did

[Row file](cuboid_joint_ranks_100000.txt) · [Control cases](cuboid_joint_controls_500000.txt) · [Control generator](cuboid_joint_controls.py)

The original table of 3,186 rows through 10,000 left 1,459 after testing rank zero. Applying §2 and checking the one possible remaining scale removes another 1,071 of them, leaving 388. The larger run reused the old rank data and added 28,652 new rows. On the Z840, 32 PARI workers took 72.73 seconds for those new rows. The direct single-scale check used 72,888 pairs of remaining legs across all 31,838 rows. None gave a box. The smallest denominator left by the test is 137, at \(105/137\). The ranks give these all-scale results through \(B=100,000\).

| Outcome | Rows |
|---|---:|
| Second curve has rank upper bound below two, with the full-denominator case checked | 25,570 |
| Third curve rules out a further row by rank upper bound zero | 1,383 |
| Remaining | 4,885 |
| Of the remaining, lower bounds reach both required ranks | 1,220 |

An upper bound of two with a lower bound of zero is allowed through. The file uses \(-1,-1\) for a skipped third curve. PARI's [ellrank](https://pari.math.u-bordeaux1.fr/dochtml/html/Elliptic_curves.html#ellrank) computations are external inputs.

| All three denominators through 100,000 | Without ranks | With ranks |
|---|---:|---:|
| Unordered label triples before joining | 5,378,301,710,236 | 19,416,712,370 |
| Compatible triples with all three scales greater than one | 7,504,832 | 11,428 |
| First face square among those triples | 296 | 0 |
| Body equation among those triples, tested independently | 0 | 0 |
| Time for the join alone | 2.25 s | 0.053 s |

This is a factor of about \(4.7\cdot10^8\) from raw triples to the remaining triples on the multiple-scale branch. The rank test contributed a factor of about 657 after denominator compatibility. The single-scale branch was handled separately. Raw triples overcount candidates, and rank costs exceeded the time saved by the join at this size. The same multiple-scale count with ranks went from 112 at 10,000 to 11,428 at 100,000. No claim of a constant survivor fraction or a global speedup follows.

An independent brute-force comparison at 625 used all unordered triples and the three pairwise lcms. The positive control \((119,1092,120;1105)\) passed the body equation with three distinct common factors and failed the face check as intended. A separate enumeration of integer boxes with two integral faces and integral body through 500,000 found 98 test cases satisfying the hypotheses used in one of the rank arguments. All point, chord, translation and valuation checks passed, 16 for §2 and 82 for §3. Numerical height determinants were positive throughout. These are controls missing the face opposite \(x\), not perfect boxes. The determinant check is diagnostic only.

### Work budget and unresolved gap

The [explicit global ceiling](cuboid_explicit_cutoff.md) remains \(T_6(590490000000000000001)\) as a sufficient bound, where \(T_0(n)=n\) and \(T_{j+1}(n)=2^{T_j(n)}\), subject to the stated geometric and height inputs. It bounds an integer coordinate, not the exact number of surviving shapes. Even the first level has about \(1.78\cdot10^{20}\) decimal digits. No valid global survivor count is known here.

For a planning comparison only, take 30 days of continuous CPU use. The [lcm run](cuboid_lcm_receipt.txt) considered 1,341,049,667,624 leg combinations in 386.62 seconds. The same rate would give about \(9.0\cdot10^{15}\) such combinations in 30 days. The larger rank run measured roughly 394 rows per second, or \(1.0\cdot10^9\) similar rows in the same period. These are different work units. Larger heights change the cost, and the lcm executable needs wider arithmetic above its tested limit. A proven uniform bound bringing the maximum row denominator into the completed range, or a global obstruction to all the remaining high-rank rows, would suffice. The tower does not provide that reduction.

### Reproduction

~~~sh
lake build
cd research
python cuboid_joint_ranks.py 100000 32 cuboid_joint_ranks_100000.txt
python cuboid_joint_join.py cuboid_joint_ranks_100000.txt
python cuboid_joint_controls.py 500000 cuboid_joint_controls_500000.txt
~~~

The Lean module verifies the opposite-point and chord identities, the square-area construction, sign selection, the translated abscissas, both abstract independence arguments, the denominator product and the numerical inequalities. The elliptic group law, reduction-filtration hypotheses, classical right-triangle theorem, prime allocation, rank bounds and machine enumerations are separate mathematical or computational inputs. This is not a full Lean proof of the application.

**Next target.** For a minimum-denominator row, the two points at opposite abscissas must link to the third curve at the negative square abscissa. On rank exactly two, use the dependence of their images modulo doubles on the rational two-torsion and the constraints on their common denominator. In parallel the sole possible one-high-rank pattern forces all body primes onto one edge. One can try to exclude that pattern or bound the remaining factors without enumerating every denominator.
