# A cutoff using the two lower edge ratios regardless of the third rank

15 December 2026 · [First argument and notation](cuboid_linked_blocks.md) · [Local checks](cuboid_linked_extension.gp) · [Lean](../CuboidLinkedBlocks.lean) · [Z840 receipt](cuboid_linked_receipt.txt)

**Extension.** Write \(T=2^{2^{2^{90}}}\) and use the [rational abc inequality at parameter zero](https://math.mit.edu/~drew/alpoge-anon-claude/project-11/logs/AbcInequalityRationals.lean), with the same qualifications as in [the preceding note](cuboid_linked_blocks.md#7-checks-review-and-the-remaining-problem). For the ranks of the three specified points on the first curve in each row, the argument below gives
\[
             r_o=r_l=2\quad\Longrightarrow\quad D<T^{10^{33}} .
\]
Thus **above this threshold, one of the two lower rows must have three independent specified points**. The edge \(h\) can have either rank. An upper bound on the ambient rational rank of two implies the stated rank-two condition. Extra rational points on the ambient curves need not belong to the subgroup in question.

This is a proposed mathematical argument with partial Lean checks. It extends the earlier three-level bound to the case where every prime of the body divides an edge and the most even row has three independent points. Like that bound, it leaves a large part of the global problem open.

## 1. Where a large scale can hide

The previous [two-equation resultant](cuboid_linked_blocks.md#4-a-nonzero-resultant-using-only-the-two-lower-equations) and the two following sections already handle any unshared body prime. Assume henceforth every prime of \(D\) divides an edge. Set
\[
 u_j=\gcd(j,D),\quad q_j=D/u_j,\qquad L=\log D .
\]
The two lower rows have rank two. By [the unequal-exponent obstruction](cuboid_linked_blocks.md#1-a-simple-root-and-two-points-reducing-to-infinity) every body prime on a lower edge occurs with identical exponents in both. Initially let \(K\ge1\) bound the coefficients of the two primitive relations.

Consider a body prime \(p^a\Vert D\) on \(y\) with \(b=v_p(y)\ge a\), and a different lower edge \(x\). Use \(f_y\) for the opposite face of \(y\), and \(n\) for the coefficient of \(Y\) on row \(x\). The expansion of the translated point in [the shared-prime calculation](cuboid_linked_blocks.md#equal-positive-exponents) yields
\[
 \tau_y^{3n}\equiv1\bmod p^a,\qquad
 \tau_y=\frac{iF-A}{iF+A},\quad F=f_y/u_y,\quad A=y/u_y,\quad F^2+A^2=q_y^2 .       \tag{1}
\]
Indeed the whole power test gives \(m+r\) even and the other two parameters reduce to \(-1\) modulo \(p^a\). If \(n\ne0\), take the Gaussian norm of the difference of the two \(3|n|\)-th powers in (1). This integer is nonzero. A root of unity in \(\mathbf Q(i)\) is one of \(\pm1,\pm i\), which would require \(FA=0\) or equal legs. Therefore
\[
          \log\!\prod_{\substack{p^a\Vert D\\v_p(y)\ge a}}p^a
                         \le\log 4+6|n|\log q_y.                \tag{2}
\]
No condition on the rank of row \(y\) is used here.

For \(y=o\) or \(l\) with \(u_y>1\), take \(x\) to be the other lower row. It sees two targets, \(h\) at 2 and \(y\) at this prime. Hence \(n\) is odd and (2) bounds all of \(u_y\).

Suppose for contradiction \(L\ge10^{33}\log T\). Any lower row with \(\log q_j\ge L/2\) has its relation coefficients bounded by \(10^{30}\), by [the earlier abc and conductor calculation](cuboid_linked_blocks.md#6-from-relation-coefficients-to-an-absolute-ceiling-for-these-cases), using \(q_j\) itself for the discriminant lower bound. For a row with \(\log q_y<L/2\), we have \(u_y>\sqrt D\), and \(q_x\) is a multiple of \(u_y\). So (2) gives \(L/2<2+6\cdot10^{30}\log q_y\). Thus on both lower rows
\[
                         \log q_j\ge L/10^{32}.
\]
With \(Q=\log q_j\) we have \(Q\ge10\log T\). As before, abc applied to the sum of squares of the reduced row numerator and denominator implies \(\log N\ge Q/4\) for the conductor. The integral discriminant is at most \(64q_j^{12}\) so the Szpiro ratio is at most 56. The minimal discriminant has log at least \(4Q\). The same lattice bound now gives
\[
                     K=10^{63},
\]
since \(2\cdot10^{32}\cdot10^{15}\cdot56^6\cdot21^2<10^{63}\).

## 2. The scaled row and the other lower row at the same prime

Take one of \(y=o,l\) with \(u_y>1\). Use the other lower row's nonzero odd coefficient \(n\) in (1) and the coefficient \(m_y\) of the flat point on row \(y\). Here \(m_y\ne0\). The two nonflat points are independent by [the shared-prime argument](cuboid_twin_ranks.md#1-the-same-abscissas-on-the-first-two-curves) on this row. They are the sum and difference of the two independent opposite points there, up to signs.

At \(p^a\Vert u_y\) normalize by the body \(D\), which is a unit change after dividing out \(u_y\). Put \(r=(f_y/D)^2\), \(s=1-r=(y/D)^2\). The equation and point become
\[
                E:\ V^2=X(X-s)(X+1),\qquad P=(-r,\sqrt{rs}) .
\]
Both nonflat points reduce to infinity at depth \(a\), since their abscissas are negatives of squares of unit edges divided by \(D^2\). Thus \([6m_y]P\) lies at depth at least \(a\) by (1) of the preceding note. Set \(M=6|m_y|\). At this prime \(s\) is a unit and so is \(r\). In fact (1) has odd exponent, so \(\tau_y\not\equiv-1\bmod p\), and \(4r\tau_y=(1+\tau_y)^2\).

Set \(X'=9X+3r,\ V'=27V\). The short model has coefficients
\[
 \alpha=81(r-1)-27r^2,\quad \beta=54r^3-243r(r-1),\quad X'(P)=-6r .
\]
Use the [division polynomials and multiplication formula](https://math.mit.edu/classes/18.783/2025/LectureNotes5.pdf#page=10). Let \(d_j(r)\) be \(\psi_j(P)\) for odd \(j\), and \(\psi_j(P)/(2V'(P))\) for even \(j\). These are integer polynomials in \(r\). We have \(d_M(r)\equiv0\bmod p^a\). Indeed the abscissa of \([M]P\) has valuation at most \(-2a\), with integral numerator and denominator \(\psi_M(P)^2\) before cancellation, and \(2V'(P)\) is a unit. The flat point is nontorsion over the rationals. The argument uses the integral formula even where the special fiber is singular.

For \(d_j\) both degree and log base two of the coefficient one-norm are at most \(10j^3\). The first four follow by substitution. For \(2k+1\) the recurrence uses \(d_{k+2}d_k^3\) and \(d_{k-1}d_{k+1}^3\), one multiplied by \((2V')^4=(4\cdot729r(1-r))^2\), with log norm below 26. Take the larger bound and add 27. For \(2k\) the products are \(d_k d_{k+2}d_{k-1}^2,\ d_k d_{k-2}d_{k+1}^2\). Take the larger bound and add one. The resulting four cubic inequalities are checked in Lean.

### Why the resultant cannot vanish in characteristic zero

For \(d=\deg d_M\) take
\[
       H(t)=(4t)^d d_M\left(\frac{(1+t)^2}{4t}\right),\qquad
       J(t)=\frac{t^{3|n|}-1}{t-1}.
\]
At our prime \(t=\tau_y\) is a common root modulo \(p^a\), since \(t-1\) is a unit. At a complex root of \(J\), \(t\) is a nontrivial odd-order root of unity. Thus \(0<r<1\) and \(s=1-r\in(0,1)\). We show \(P\) has infinite order there.

Work over a number field containing the coordinates, at any place above 2 with \(v(2)=1\). A nontrivial root of unity of odd order stays nontrivial after reduction, so \(1\pm t\) are units. Hence \(v(r)=v(s)=-2\). Divide abscissas by \(s\) and ordinates by \(s^{3/2}\), extending the field if necessary. The integral model is \(V_1^2=X_1(X_1-1)(X_1+1/s)\). Translation of \(P\) by the root 1 gives
\[
             X_1(P+(1,0))=1+\frac{1+1/s}{-r/s-1}=-s .
\]
The translated point has formal depth 1. Its double has depth at least 2 and is nonzero, since \(P\) has nonzero ordinate. The formal group at depth greater than 1 is torsion-free. Odd multiples preserve depth and doubling raises it by exactly one there, by comparing the linear term with terms of degree at least two. Thus \(P\) is nontorsion. This also proves \(d_M\) is a nonzero polynomial and \(J,H\) have nonzero resultant.

Consequently \(u_y\) divides the absolute resultant. On the roots of \(J\) its second factor has magnitude at most \(4^d 2^{10M^3}\), since \(|r|\le1\). With fewer than \(3K\) roots, \(M\le6K\), we get for either lower edge
\[
                         \log u_y\le20000K^4 .                  \tag{3}
\]

## 3. The most even edge and the zero coefficients

Now take \(y=h,x=o,z=l\) and denote the two lower-row coefficients by \(m,n,r\) and \(m',n',r'\) as in §5 of the preceding note, with \(n,n'\) the coefficients of the \(h\) points. At least one of \(n,n'\) is nonzero. Otherwise neither lower edge can carry a body prime, since it would give the other two targets. They must also be coprime to each other, since at a common odd prime the smaller or equal exponent sees two targets. Then \(P,Z\) are independent by the [coprime determinant](cuboid_height_gap.md#3-a-positive-determinant-when-1-holds), contradicting \(n=0\). Exchange the two rows if needed so \(n\ne0\).

We need a bound for the product \(W\) of the **full** \(p^a\Vert D\) for which \(0<b=v_p(h)<a\). The previous [partial-power Tate calculation](cuboid_paired_first.md#the-first-curve-comparison) gives
\[
 p^{\min(b,a-b)}\mid(rn')^2+(r'n)^2,\qquad 4aj=24bn
\]
up to sign in the last identity. In particular \(a\le6K\gcd(a,b)\). If the sum of squares is nonzero, \(\log W\le6K\log(2K^4)\). Otherwise \(r'=0\), and \(n'\ne0\) since \(P'\) is nontorsion. Thus \(r=r'=0\).

In this last case \(m,m'\) are even by the tests at 2, so \(n,n'\) are odd. Both \(m,m'\) are nonzero. Indeed \(Y+T_0\) has abscissa \((xD/h)^2\) of negative valuation at 2, and likewise for the other lower edge. If \(m=0\), (1) of the preceding note would kill this nonzero formal point by the odd multiplier \(3n\). Also \(a=2b\) is impossible. The parameter of \(Y\) has valuation \(2b=a\) on the Tate curve of width \(4a\), so its component has order four. Adding two-torsion leaves order four. The flat point is nonsingular.

Keep the notation of the partial-power calculation, with \(P\) translated by the simple root, Tate parameters \(q,q'\), and lifts \(t_Y,t_{Y'}\) of valuation \(2b\). After taking twelfth powers the two relations have right sides \(q^j,(q')^{j'}\). Their cross comparison uses \(jn'=j'n\), allowing local signs. We record the extra precision needed when both other coefficients vanish.

* For \(a<2b\), the previous estimates \(t_{Y'}/t_Y=-1+O(p^{2b})\) and \(q'/q=1+O(p^{2b})\) remove all terms except the two flat lifts modulo \(p^{2b}\). Those lifts are \(1\pm2D/x+O(p^{2a})\) and \(1\pm2D/z+O(p^{2a})\). Divide the comparison by \(24D\) and use \(x^2+z^2\equiv0\bmod p^{2b}\). We obtain
\[
                 p^{2b-a}\mid(mn')^2+(m'n)^2\ne0 .
\]
* For \(a>2b\), put \(w=(h/x)^2,\ \lambda=(D/x)^2\). Inverting the first two terms of \(W(t)=t/(1-t)^2+O(p^{4a-2b})\) on the Tate equation gives
\[
 t_Y=w/4-w^2/8+O(p^{\min(6b,2a)}).
\]
The abscissa shift and scale cost at most the stated precision, since the shift is \(O(p^{2a})\) and the scale \(4+O(p^{2a})\). The primed argument is \(w'=-w/(1+w-\lambda)\). Thus \(t_{Y'}/t_Y=-1+O(p^{\min(4b,2a-2b)})\). On the other hand
\[
             q'/q=1-2w+O(p^{\min(4b,2a)})
\]
from the leading squared discriminant parameter. In particular \(v_p(q'/q-1)=2b\) exactly. The two flat lifts are 1 modulo \(p^a\). In the cross comparison this gives \((q'/q)^{jn'}\equiv1\bmod p^{\min(4b,a)}\). Odd-prime lifting yields
\[
                p^{\min(2b,a-2b)}\mid j n',\qquad 0<|j|\le6K.
\]
Although \(j\) may vary with the prime, all such contributions divide the single integer \(\lfloor6K\rfloor!\,|n'|\).

In each case the recovered exponent is at least \(\gcd(a,b)\). For integer \(K=10^{63}\) the two cases together give
\[
 \log W\le 6K\left(\log(2K^4)+6K\log(6K)+\log K\right)\le1000K^3 .
\]
This bound also suffices in the nonzero sum-of-squares case.

## 4. Closing the estimate and its scope

Every body prime divides an edge in the case under consideration. Thus \(q_h\mid u_o u_l W\). By (3) and §3,
\[
                \log q_h\le40000K^4+1000K^3 .
\]
All prime powers of \(D\) outside \(u_o,u_l,W\) are among those in (2) for \(y=h\) and \(n\ne0\). Hence
\[
 L\le\log(u_o u_l W)+2+6K\log q_h\le10^{321}.
\]
For the last inequality use \(Q=\log(u_o u_l W)\), \(Y\) the log of the remaining product in the Lean lemma `last_blocks`. This contradicts \(L\ge10^{33}\log T\). The bound under the rational abc input follows.

The [additional Z840 controls](cuboid_linked_receipt.txt) include 36 exact nonzero resultants and 20 comparisons against PARI's division polynomials. The local script tested the extra Tate term in 336 strict \(2b<a\) cases. It also used 180 lifts of odd-order residues at six precisions, including 12 singular special fibers. In 720 multiplication checks, 360 multiples landed in the formal group and the predicted division-polynomial divisibility held. These are local and polynomial tests, independent of any global cuboid. Reproduce with `gp -fq cuboid_linked_extension.gp`.

The [Lean checks](../CuboidLinkedBlocks.lean) include the short equation, simple-root translation, degree and size induction inequalities, scale comparison, conductor estimate, coefficient constant and final assembly. The elliptic curve and local group arguments, division polynomial and resultant inferences and links between the estimates remain external. In particular this is not a machine-verified proof of the displayed cutoff.

The remaining obstruction is now explicit. A hypothetical sufficiently large cuboid would supply three independent specified points on the first curve of \(o\) or \(l\). Either possibility removes one of the two necessary relations. It is still possible that both are independent triples. A successful global argument must address these cases or use other information to exclude them. The earlier [global ceiling](cuboid_explicit_cutoff.md) still governs them, subject to its external inputs.
