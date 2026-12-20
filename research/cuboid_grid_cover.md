# A two-stage determinant bound for all four cuboid labels

**Further unrestricted improvement.** The [higher-power argument](cuboid_power_grid.md) treats nonlinear factors over longer intervals and graphs over shorter ones. At the proposed conditional ceiling it lowers the exponent to below 0.566750. The estimate here is still useful at smaller heights.

16 December 2026 (Central time) · [Lean](../CuboidGridCover.lean) · [Independent checks](cuboid_grid_checks.py) · [Runner](cuboid_grid_run.sh) · [Z840 receipt](cuboid_grid_receipt.txt)

**Result for review.** For any integer upper limit \(H\) on the primitive body diagonal, put \(L=\ln H,\ \ell=\ln L\). For \(\ell\ge1000\) the [joint list of projected rows](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) has at most
\[
            \boxed{ H^{248/437+850/\ell} }                              \tag{1}
\]
records. This includes three independent cosine pairs and an independent shared triple. It needs no universal height theorem, rank assumption, or short point beyond the two rotations and the shared parameter already obtained from every box.

The previous leading exponent was \(41/72\). The saving is \(61/31464\), about 0.00194, before the terms in \(1/\ell\). At a [proposed conditional ceiling](cuboid_witt_bound.md) with \(\ell\ge10^{10}\) the new bound is below \(H^{0.567506}\). The previous bound was below \(H^{0.569445}\). This is still far from \(H^{1/16}\). The [short-point argument](cuboid_short_lattice.md) retains substantially smaller bounds on its own cases.

The new step counts a grid of two square divisors. For a fixed second divisor, too many first divisors give a smaller relation in which the first variable has disappeared. A second application removes the other variable and gives two impossible divisibilities. A single simultaneous denominator estimate keeps the congruences intact even when the fitted polynomials are only rational.

## 1. Input and reduction to a grid

Use the positive squarefree representative \(\operatorname{sf}\). Take the distinct integers
\[
       m=\operatorname{sf}\big(rw(r+w)(r-w)\big)\le H,\qquad
              0<w<r\le2\sqrt H,\qquad\gcd(r,w)=1.                      \tag{2}
\]
Use **both** of the earlier rules on every label. For completeness, let \(x,y,z\) be primitive edges, \(D\) the body, and \(g,k\) the faces with \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Write \(m_x=\operatorname{sf}(gk+yz),\ N=\operatorname{sf}(2xyzD)\). The [four-label budget](cuboid_seven_cover.md#1-a-budget-shared-by-four-labels) gives \(N m_xm_ym_z\mid xyzD\). If one \(m_x\le H\), the shorter of the two normalized rotation pairs for that row gives (2), by the norm product bound \(8H^2\). Otherwise \(N\le H\) and the parameter \(t_x=xD/(gk+yz)\) is a reduced fraction of height at most \(\sqrt H\) since \((gk+yz)(gk-yz)=x^2D^2\) and both factors have squarefree part \(m_x>H\). The equation \(1/t_x-t_x=2yz/(xD)\) gives (2) with label \(N\).

Use the [two decoding rules](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) on ordered pairs of normalized abscissas of exponential height at most \(2H^2\) on \(E_m:Y^2=X^3-m^2X\). These are either the two negative cosines, or two of the negatives of the three \(t_i\). Require the three decoded squared edge ratios to be positive, sum to one, and have the indicated rational projections. Thus three projected ratio and square-class triples per decoder suffice. This construction preserves every genuine box through \(H\). It can include false positives and does not bound all outputs of the old uncoupled single-row test.

Put
\[
 \beta=248/437,\quad B=H^\beta,\quad A=H/B,\quad h=1+L,\quad Z=H^{1/\ell}.
\]
In the **original order** write
\[
 (r,w,r+w,r-w)=(a_1d_1^2,a_2d_2^2,a_3d_3^2,a_4d_4^2)
\]
with squarefree \(a_i\). The \(d_i\) are pairwise coprime. The last two forms can share only the prime 2, with minimum valuation one. Put \(J=\prod d_i\), and let \(J_i\) be the product of the \(i\) largest roots, without reordering the forms.

The [three elementary counts](cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) work unchanged since \(AB=H,\ H\le B^2\) and \(\beta\ge9/16\).

* For \(J\le4B\) the slope gap after fixing all four roots gives at most \(5832Bh^5\) pairs.
* For \(J_2\ge A\) or \(A\le J_3\le B\), fix the indicated subset. Its product is between \(A\) and \(4B\), and the determinant gap gives at most \(2160Bh^3\) pairs in total.
* For \(J_3>B\), the conic argument fixes three squarefree parts and the smallest of the three selected roots. Their product is at most \(64H^{3/2-5\beta/3}\le64B\). The [direction count for the conic](cuboid_seven_cover.md#the-remaining-triples) therefore costs at most \(12\cdot96h\cdot64B(5h)^5\) pairs.

It remains to count
\[
              J>4B,\qquad J_3<A .                                     \tag{3}
\]
Since \(J\le J_3^{4/3}\), divide into dyadic ranges \(RB\le J<2RB\) with \(4\le R\le H^{4/437}\). Then
\[
 d_i>R H^{59/437},\quad a=a_1,\ b=a_2\le M=2H^{201/874}/R^2,\qquad
 d=d_3^2,\ e=d_4^2>R^2H^{118/437}.                                    \tag{4}
\]
The bound \(M\) applies to both \(a,b\), and the last lower bound to both \(d,e\). Each root exceeds \(J/A\). A fixed four-tuple of roots gives at most one primitive positive pair, since the determinant of two such pairs is divisible by \(J^2>4H\) and has magnitude at most \(4H\).

Keep \(d_3,d_4\) fixed and subdivide \(p=d_1,q=d_2\) into square cells of integer side
\[
                S=\max(1,\lfloor R/Z^4\rfloor).
\]
The cell starts at nonnegative multiples of \(S\) plus 1 in each coordinate, including the first interval from 1 to \(S\). In a cell, the necessary congruences are
\[
             d\mid ap^2+bq^2,\qquad e\mid ap^2-bq^2.                  \tag{5}
\]
We will show that there are at most \(2S Z^{238}\) occupied positions in each cell. For \(S=1\) this already holds.

## 2. One variable at a time

Assume \(S>1\). Let \(t\) be a distinct integer offset from 0 to \(S-1\), with moving coordinate \(p_0-t\) measured from the upper endpoint of its interval. Attach to each offset a pair of **nonzero signed integers** \(x_t,y_t\) satisfying
\[
 \begin{split}
 d&\mid x_t(p_0-t)^2+c y_t,\qquad e\mid x_t(p_0-t)^2-c y_t,\\
 |x_t|&\le X,\quad |y_t|\le Y,\quad X\le MZ^{11},\quad Y\le MZ^{11}R^2 .
 \end{split}                                                          \tag{6}
\]
Here \(c\) is fixed. We only use \(c=q^2\) or 1. Both are units modulo \(de\). When more than \(Z^{238}\) offsets occur, the conclusion is a nonzero integer pair \((u,v)\) satisfying
\[
 \boxed{
       d\mid u+c v,\quad e\mid u-c v,\qquad
       |u|\le X S^2 Z^{11},\quad |v|\le Y Z^{11}.}                       \tag{7}
\]
One coordinate of this output may initially be zero. We check this possibility before reusing it.

### The rectangular determinant

Form 16 columns
\[
          x_t t^i\ (0\le i\le8),\qquad y_t t^i\ (0\le i\le6).
\]
Every 16-row determinant is divisible by \(d^7e^7\). In descending order \(j=8,\ldots,2\), replace column \(x_t t^j\) by \(t^{j-2}(x_t(p_0-t)^2+c y_t)\), using only columns still unchanged. This gives the factor \(d^7\). Start afresh for the minus sign to get \(e^7\), and use coprimality. [Lean](../CuboidGridCover.lean) proves these operations and the determinant size comparison. With \(U=\log_2 H,\ v_0=\log_2 R,\ w_0=\log_2 Z\),
\[
 \begin{aligned}
 |\det|&\le16!(MZ^{11})^{16} R^{14}S^{57},\\
 45+16(1+201U/874-2v_0+11w_0)+14v_0+57(v_0-4w_0)
                   &<14(118U/437+2v_0).
 \end{aligned}
\]
Indeed \(437v_0\le4U,\ w_0\ge2\). Thus every determinant vanishes. The unequal column lengths matter. The moving coordinate has a quadratic factor and the other coordinate has none.

### Controlling rational coefficients

Normalize each row first if necessary. With \(h_t=\gcd(|x_t|,|y_t|)\), replace its two coefficients by the primitive pair times \(\gcd(h_t,de)\). This preserves (6) since for each modulus \(m=d,e\), the primitive combination is divisible by \(m/\gcd(m,h_t)\). It never increases either size and now \(h_t\mid de\) for the new gcd.

Rank deficiency supplies a common relation \(x_t G(t)=y_t F(t)\) with \(\deg F\le6,\ \deg G\le8\). Neither polynomial is zero since all the input coefficients are nonzero and there are more than eight distinct arguments. Remove the polynomial gcd, dropping at most eight arguments. Clear denominators to integral \(F,G\) with joint coefficient gcd one. Put \(f=\deg F,g=\deg G\). On any \(f+g+1\) remaining arguments the homogeneous system in coefficients of degrees at most \(f,g\) has nullity one. Cross multiplication gives a polynomial of degree at most \(f+g\) vanishing at more points than its degree, and coprimality then forces a constant multiple. Therefore the primitive coefficients are bounded by the minors, at most \(15!(MZ^{11}R^2 R^8)^{15}\le H^5\). The nonzero absolute resultant \(P\) is at most \(16!H^{80}\le H^{81}\). Take \(P=1\) for a pair of constants.

At every retained argument \(F(t)=n_t x_t/h_t,\ G(t)=n_t y_t/h_t\), where \(n_t\) is a nonzero integer with \(|n_t|\mid P\) by the integral Bézout identity for the resultant. Hence the number of \((h_t,n_t)\) is at most \(2\tau(de)\tau(P)\). Since \(de\le16H\le H^2\), the two divisor counts together are bounded by \(Z^{236}\). For primes at most \(\sqrt L\), the sum of the logs of their contributions is at most \(2\sqrt L(\ell+6)\le2L/\ell\). Larger primes have total multiplicity across the two numbers at most \(166L/\ell\), contributing at most \(166(\ln2)L/\ell\). This uses the product of two divisor counts separately even when the numbers share primes.

Consequently for more than \(Z^{238}\) input rows there is a group of at least \(Z\) offsets with **the same** \(h_t,n_t\), allowing for the at most eight deletions. On these offsets the rational polynomials
\[
              F_0=(h_t/n_t)F,\qquad G_0=(h_t/n_t)G
\]
take exactly the input values \(x_t,y_t\).

## 3. A common multiplier for four polynomials

The crucial point is to take one multiplier for **all** of
\[
    F_0,\quad G_0,\quad
    \frac{(p_0-t)^2F_0+cG_0}{d},\qquad
    \frac{(p_0-t)^2F_0-cG_0}{e}.                                       \tag{8}
\]
All four take integer values on the group just obtained. Set \(k=\max(f+2,g)\), so \(2\le k\le8\).

**Selecting distances.** Let \(b=\lceil\ell\rceil,\ n=840b\), a multiple of every possible \(k\). Color each pair of arguments according to the interval \([Z^i,Z^{i+1})\) containing the absolute difference. At most \(b\) colors are used since the diameter is smaller than \(H\). There are \(n\) arguments with all pair distances in \([V,VZ)\) for some \(1\le V\le S\). Indeed \((b+1)^{bn+1}\le Z\), by \((bn+1)\ln(b+1)<e^\ell/\ell\) for \(\ell\ge1000\). Pick a vertex and keep the largest color class of its neighbors at each step. From at least \((b+1)^j\) vertices this leaves at least \((b+1)^{j-1}\). Among \(bn\) picked vertices one color occurs at least \(n\) times as the retained color, giving the asserted set.

**The prime-by-prime estimate.** Let \(C\) be the least common denominator of all coefficients of all four polynomials. Fix a prime power \(p^s\Vert C\). For every \(k+1\) of the selected arguments, some \(z\) of them has
\[
                        \sum_{y\ne z}v_p(z-y)\ge s.
\]
Otherwise Lagrange interpolation using their integral values would bound every coefficient denominator at \(p\) by an exponent smaller than \(s\). This applies jointly to all four polynomials, including lower degrees.

Choose a \((k+1)\)-set minimizing the valuation of its Vandermonde product. Remove \(z\) as above from that set to obtain a core of \(k\) arguments. Every argument outside the core has total valuation of differences to it at least \(s\), by replacing \(z\) in the minimizing set. Delete the core and repeat in the remainder. The cross differences used at successive steps are disjoint. Writing \(n=mk\), the total valuation of the product of all pair differences is at least
\[
                  sk(m-1+m-2+\cdots+1)=s\,n(n-k)/(2k).
\]
Different primes can choose different minimizing sets. The product of differences is fixed, so
\[
 C^{n(n-k)/(2k)}\le (VZ)^{n(n-1)/2},
 \qquad C\le (VZ)^{k+1/\ell}\le V^k Z^{10}.                             \tag{9}
\]
The last inequality uses \(k(n-1)/(n-k)\le k+1/\ell\), \(VZ\le H\) for \(S>1\), and \(k\le8\). The [Lean lemmas](../CuboidGridCover.lean) choose the minimizing set and prove the full induction for nonnegative symmetric weights with zero diagonal, given the local interpolation inequality. They use ordered pairs, doubling the two sides of the valuation estimate.

**Taking the top coefficients.** Set
\[
             u=C[t^{k-2}]F_0,\qquad v=C[t^k]G_0 .
\]
These are integers, and at least one is nonzero by definition of \(k\). The two quotient polynomials in (8) give the exact divisibilities of (7) by taking the coefficient of degree \(k\). Lagrange interpolation on \(k-1\) or \(k+1\) of the selected arguments gives
\[
           |u|\le C(k-1)X/V^{k-2},\qquad |v|\le C(k+1)Y/V^k .
\]
These hold also when the indicated coefficient is absent. By (9), \(V\le S\), and \(9\le Z\), this proves (7). Clearing just the denominators of \(F_0,G_0\) could have lost one or both congruences.

## 4. The second application and the count

In a fixed cell call a column \(q\) large if it has more than \(Z^{238}\) occupied positions. Apply (7) with moving variable \(p\), \(c=q^2,\ X=Y=M\) in every such column. Its output satisfies
\[
             d\mid u_q+q^2 v_q,\quad e\mid u_q-q^2 v_q,\qquad
             |u_q|\le MS^2Z^{11},\quad |v_q|\le MZ^{11}.
\]
Both coefficients must be nonzero. Otherwise the other one is divisible by both \(d,e\), since \(q\) is a unit, yet its magnitude is smaller than either modulus by (4).

If more than \(Z^{238}\) columns were large, apply the same lemma with moving variable \(q\), input pair \((v_q,u_q)\), and \(c=1\). The minus congruence is merely negated in exchanging the order. This time \(X=MZ^{11},\ Y=MS^2Z^{11}\), within (6). We get a nonzero pair \((u',v')\) with
\[
             d\mid u'+v',\qquad e\mid u'-v',\qquad
       |u'|+|v'|\le2MS^2Z^{22}\le4H^{201/874}Z^{22}<\min(d,e).
\]
The strict inequality follows from \(201/874+22/1000<118/437\), with room for the factor 4. Both combinations must vanish, a contradiction. The cell therefore contains at most \(2S Z^{238}\) positions, allowing every position in the large columns and at most \(Z^{238}\) positions in each other column.

Enlarge each occupied cell to all \(S^2\) integer positions in it, retaining the fixed other two roots. These enlarged cells are disjoint for fixed \(R\). Each of the two moving coordinates increases by at most a factor 2, since \(S\le R\) and \(p,q>R\). Every enlarged tuple thus has product at most \(8RB\). The four-factor sum bounds the total number of enlarged tuples by \(8RB(1+\ln(8RB))^3\). Dividing by \(S^2\) and multiplying by the cell bound gives at most
\[
         16 B(R/S) Z^{238}(1+\ln(8RB))^3
                         \le32 B Z^{242}(3h)^3
\]
actual pairs for this dyadic \(R\), using \(R/S\le2Z^4\) even at \(S=1\). Summing over at most \(2h\) ranges and adding the three terms of §1 gives at most \(2^{40} B Z^{242}h^6\) labels. This is at most \(B Z^{330}\) since \(40\ln2+6\ln h\le80L/\ell\).

The [uniform elliptic point bound](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) is at most \(Z^{259}\) individual abscissas per label, by split descent and packing with canonical height. Allow two decoding rules and three projections per ordered pair. The count is at most \(6 B Z^{330+518}\le B Z^{850}\), proving (1). No assumption about the frequency of simultaneous divisibility or about ranks of typical twists enters the argument.

## 5. Checks and open questions

The [Lean module](../CuboidGridCover.lean) verifies the two determinant divisibilities and the degree sum, the determinant size bound, numerical inequalities, terminal contradiction, cell count from the large-column bound, the minimizing-group argument and its induction, and the final exponent comparisons from their inputs. The interpolation and resultant construction, Ramsey selection, valuation interpretation, derivation from the cuboid, analytic sums and point packing are written mathematical steps. A complete Lean proof of the interval bound remains open.

The [Z840 replay](cuboid_grid_receipt.txt) built the module with Lean 4.29.1, verified 64 nonzero 16-row determinants with 128 separate signed transformations, 64 local minimizing-group tests, 21 simultaneous denominator examples and 972 synthetic two-stage inputs. The constructed two-stage examples deliberately exceed the final size limit so that a nonzero output can be checked. A separate small-scale test found 1,482 primitive pairs exceeding the determinant uniqueness threshold, checked five cell sides, and replayed the 98 two-face inputs for the two label rules. The exact arithmetic checks took 2.58 seconds wall time, 2.64 seconds user CPU and 67,040 KiB maximum resident memory, excluding Lean. No large search interval was rerun.

At the scale of the proposed ceiling this improves a **count** while leaving a huge gap to feasibility. Scanning (2) directly still takes order \(H\) input pairs. A small number of eligible abscissas per label also leaves their discovery cost unresolved. No CPU, RAM or storage estimate for the full search follows from these controls. The result does not force one cosine pair to be dependent, prove a global height limit or settle whether the list is empty.
