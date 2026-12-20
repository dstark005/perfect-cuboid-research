# Why a bound on the raw projections cannot reach one sixteenth

17 December 2026 · [Lean](../CuboidProjectionFloor.lean) · [Exact controls](cuboid_projection_floor.py) · [Runner](cuboid_projection_floor_run.sh) · [Z840 receipt](cuboid_projection_floor_receipt.txt)

**Result for review.** For an integer primitive body cap \(H\) consider the [original two-decoder list](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules), before intersection with any additional sieve. Use the stated test **separately on each projected edge**. With \(Z=H^{1/\ln\ln H}\) the following lower bounds hold for all sufficiently large \(H\).

| Quantity | Lower bound up to an absolute positive constant |
|---|---:|
| Generating slopes | \(H^{1/2}\) |
| Distinct twist labels | \(H^{1/2}/Z^6\) |
| Distinct projected edge ratios | \(H^{4/9}\) |
| Distinct projected edge ratios with reduced denominator at most \(H\) | \(H^{2/5}\) |
| Distinct ratios of denominator at most \(H\) from independent rational point pairs before the sine test | \(H^{1/3}\) |
| Distinct projected ratios of integral two-face boxes of body at most \(H\), with odd mismatch and local solvability of the missing face at all primes in \(S\) | \(H^{1/5}/(\prod_{p\in S}p)^2\) if \(\prod_{p\in S}p\le H^{1/16}\) |

The last row is at least of order \(H^{3/40}\), and \(3/40>1/16\). The set \(S\) can vary with \(H\) but is fixed across candidates for a given \(H\). At each prime in \(S\) the actual same missing squared length is a square over the local field, so the test allows arbitrary precision.

The dependent examples in §§1–3 are **rejected by the earlier global \(3:1\) exclusion** at the level of the generating pair. The independent examples in §4 fail an individual sine test at 2. These examples give no lower bound after combining the exclusions, after tests on all three rows, or on the number of actual boxes. In particular there is no conflict with the smaller cover of genuine dependent boxes. A ratio or triple produced from a rejected pair might also come from a different pair. The safe rejection applies to the pair.

## 1. Many labels and distinct outputs

Take \(c=w/r\) in lowest terms with \(0<c<1/10\) and \(r\le M\). There are \(\gg M^2\) choices. For instance, take \(M/2<r\le M,\ 1\le w\le M/25\). Pairs with a common divisor greater than one cost at most three quarters of the leading rectangle area plus \(O(M\log M)\) by the union bound and \(\sum_{j\ge2}j^{-2}\le3/4\).

With \(M=\lfloor H^{1/4}\rfloor\), the label \(m=\operatorname{sf}(c(1-c^2))=\operatorname{sf}(rw(r+w)(r-w))\) is at most \(H\). For a positive rational, squarefree part means the squarefree representative of its class. Every such \(c\) gives an eligible abscissa \(-mc\) on \(Y^2=X^3-m^2X\) since \(m c(1-c^2)\) is square. The [packing estimate](cuboid_conic_count.md#7-packing-and-verification) allows at most \(Z^6\) such abscissas per label. This gives the first two rows.

For the projections put
\[
 a=3-6c^2-c^4,\quad b=1+6c^2-3c^4,\qquad
 F=1-6c^2+c^4,\quad G=4c(1+c^2),\qquad
 v=c a^2/b^2,\quad x=c a/b .
\]
Here \(1\le b<a\le3,\ 0<c<v<1,\ F,G>0\). The two identities
\[
             b^2\pm ca^2=(1\pm c)(F\pm G)^2
\]
show that \(v(1-v^2)\) has the same square class as \(c(1-c^2)\). The edge decoder can therefore take \(-mv,-mc\), in that order. The normalized exponential height of the new input is at most \(100r^9\) by homogenizing. The three positive real squared ratios are
\[
      x^2=cv,\qquad e_1=(1-c^2)F^2/b^2,\qquad e_2=(1-c^2)G^2/b^2.
\]
They sum to one, and \(e_1e_2=(v-c)^2/4\). The projection at \(x^2\) passes both rationality tests, since
\[
            \sqrt{cv}=x,\qquad
            \sqrt{cv+e_1e_2}+\sqrt{e_1e_2}=v .
\]
For any fixed output \(x\), the equation \(c a-x b=0\) is a nonzero polynomial of degree five. Thus at most five inputs give that ratio. Taking \(M=\lfloor H^{2/9}/2\rfloor\) gives \(\gg H^{4/9}\) distinct ratios within the normalized height limit \(2H^2\). Their reduced denominators need not be at most \(H\). For the stricter count take \(M=\lfloor H^{1/5}/2\rfloor\), using \(H(x)\le10r^5\).

## 2. Two faces, an odd mismatch and a growing set of primes

Let \(P=\prod_{p\in S}p,\ M=68P,\ K=\lfloor H^{1/10}/(100M)\rfloor\). Take
\[
  1\le j\le K,\quad 21K<k\le22K,\quad t=Mj,\quad s=1+Mk,\quad
  (s,t)=1,\qquad c=2st/(s^2+t^2).
\]
There are \(\gg K^2\) choices uniformly in \(M\). A common prime cannot divide \(M\), so it divides \(j\) and specifies a single class of \(k\) modulo that prime. Failure of coprimality occurs at most
\(\sum_{p\le K}(K/p)(K/p+1)\le 3K^2/4+K(1+\ln K)\) times. Here \(K\) tends uniformly to infinity since \(P\le H^{1/16}\). Distinct reduced \(t/s\) give distinct \(c\) by monotonicity on \((0,1)\). We have \(c<1/10\) and \(1-c^2=((s^2-t^2)/(s^2+t^2))^2\).

Use the formulas of §1 and let \(r\) be the reduced denominator of \(c\). Then \(r\le s^2+t^2\le(24MK)^2\). The three edges \(x,\sqrt{e_1},\sqrt{e_2}\) are rational, as are the two face lengths given by
\[
  b^2(1-e_1)=c^2(c^4-2c^2+5)^2,\qquad
  b^2(1-e_2)=(5c^4-2c^2+1)^2 .
\]
Multiplying by \(D=r^5b\) gives integral edges, body and these two faces. Indeed \(r\sqrt{1-c^2}\) is integral by rationality and its integral square. We have \(D\le10r^5<H\), and primitive reduction only decreases it. The slope and both normalized abscissas meet the height limits in §1.

For each odd \(p\in S\), \(t\equiv0,\ s\equiv1\pmod p\). Thus \(c\equiv x\equiv0\pmod p,\ b\equiv1\), giving \(1-x^2\) a local square root by lifting the simple root 1. At 2, \(4\mid t\) and \(s\) is odd, so \(1-x^2\equiv1\pmod8\) and is a 2-adic square. Scaling by the body multiplies the squared length by a square. The real square root exists as well.

The class of \(v\) is that of \(c\), since \(v/c\) is a square. The quotient of this class by the flat class of \(x\) is represented by \(ab\). At 17 this is a unit congruent to 3, neither a square nor twice a square. Hence some odd prime occurs to odd valuation in this quotient, giving the [odd mismatch](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case). The factor-five bound on multiplicity now gives the final row of the table.

## 3. Why exact rejection is possible

In a genuine box each of the two cosines must have \(1-c^2\) square. If that test passes, the missing face would require \(1-x^2\) square. But
\[
    \frac{b^2(1-x^2)}{1-c^2}=\big((1+c^2)^2\big)^2+(8c^2)^2.
\]
The legs on the right have area \((2c(1+c^2))^2\), contradicting [Fermat's rational square-area theorem](https://kconrad.math.uconn.edu/ross2007/congnumber.pdf). This is precisely the [older tripling exclusion](cuboid_cyclic_pairs.md#2-four-forbidden-index-ratios) written as a filter. It gives a concrete reason to reject these pairs **before** projecting or paying for local searches. The quantitative lower bound concerns a stage that has not yet made that rejection.

[Lean](../CuboidProjectionFloor.lean) checks the polynomial identities, inequalities on the small interval, projected square root identity, rational triangle reduction, obstruction at 17 and exponent comparison. The counting, congruence classes, lifting, and use of the square-area theorem are written steps. The [Z840 replay](cuboid_projection_floor_receipt.txt) checked 3,120 small raw projections and 293 two-face controls across three prime sets. The exact controls took 0.50 seconds wall, 0.50 seconds user and 12,296 KiB peak RSS excluding the build. They do not estimate the time or storage of a complete search.

## 4. An independent pair can also generate many raw projections

[Lean](../CuboidIndependentFloor.lean) · [Exact controls and Sage](cuboid_independent_floor.py) · [Runner](cuboid_independent_floor_run.sh) · [Z840 receipt](cuboid_independent_floor_receipt.txt)

Here is a **different** lower bound. The raw edge decoder still produces \(\gg H^{1/3}\) distinct ratios of denominator at most \(H\) from pairs independent on their rational twist. These pairs all fail a sine-square test at 2. They are separate from the locally soluble two-face controls in §2.

Let \(t=A/B\) be reduced with \(0<t<1/10\). Define
\[
 u=(2t^2-1)/3,\quad v=(2/t^2-1)/3,\quad
 f(z)=z^3-z,\quad R(t)=(1-2t^2)(2-t^2).
\]
Then \(f(u)=4R(t)(1+t^2)/27=t^6f(v)>0\). Put
\[
 m=\operatorname{sf}\big(3(B^2-2A^2)(2B^2-A^2)(A^2+B^2)\big)
 \le12B^6 .
\]
On \(Y^2=X^3-m^2X\) take \(P=(mu,y),\ Q=(mv,y/t^3)\) with \(y=m\sqrt{m f(u)}\) rational. The chord formulas give
\[
             X(P\pm Q)/m=-c(\pm t),\qquad
 c(t)=\frac{(t^2+3t+1)^2}{3(1+t)^2(1+t^2)} .
\]
Indeed the normalized chord formula for the plus sign is \(f(u)(1-t^3)^2/[t^6(v-u)^2]-u-v\), and changing \(t\) to \(-t\) changes the sign of the ordinate of \(Q\). Both \(c(\pm t)\) lie strictly inside \((0,1)\) and \(c(t)>c(-t)\), by subtracting numerators from denominators and cross multiplying. Their product is the square of
\[
                   x=\frac{t^4-7t^2+1}{3(1-t^4)}>0 .
\]
The two other squared ratios from the edge decoder are positive reals because their sum and product are positive and the discriminant is \((1-c(t)^2)(1-c(-t)^2)>0\). The projected ratio \(x\) passes as in §1.

**Independence.** Use natural log heights and the [uniform comparison](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) \(|2\widehat h-h(X/m)|\le\ln(4)/3\). Write \(L_0=\ln B\). Both \(u,v\) have exponential height between \(B^2/6\) and \(3B^2\) since their respective unreduced pairs have gcd at most six. For \(c(t)\) the numerator before cancellation is \((A^2+3AB+B^2)^2\), coprime to \(A+B\). The gcd of the unsquared factor with \(A^2+B^2\) divides three. Thus the entire common divisor with \(3(A+B)^2(A^2+B^2)\) is at most 27. The exponential height lies between \(B^4/27\) and \(25B^4\). Consequently
\[
 |\widehat h(P)-L_0|,\ |\widehat h(Q)-L_0|\le2,\qquad
 |\widehat h(P+Q)-2L_0|\le3 .
\]
For \(L_0\ge7\) the height Gram determinant is positive since both diagonal entries are at least five and the off-diagonal magnitude is at most \(7/2\). Thus \(P,Q\) are independent modulo torsion, and so are \(P+Q,P-Q\). Translation by \((0,0)\) gives the reciprocal positive abscissa convention \(m/c\) used in other notes and preserves independence modulo torsion.

With \(M=\lfloor(H/12)^{1/6}\rfloor\) and \(M/2<B\le M\), the slope \(-u\) supplies the label \(m\) since it has denominator at most \(3B^2\le2\sqrt H\). Both decoder input heights and the reduced denominator of \(x\) are at most \(25B^4<H\) for large \(H\). There are \(\gg M^2\) such reduced parameters by the rectangle count in §1 and at most four parameters per output by the nonconstant quartic formula for \(x\). This proves the claimed order without a uniform bound on ranks.

**A cheap exclusion.** The numerator of \(1-c(t)\) over the displayed denominator is \(R(t)\), while that of \(1+c(t)\) is \((2t^2+3t+2)^2\). Thus \(1-c(\pm t)^2\) have the square class of
\[
                      (B^2-2A^2)(2B^2-A^2).
\]
This integer is 2 or 6 modulo 8 if exactly one of \(A,B\) is odd, and 7 if both are odd. None can be a square in \(\mathbb Q_2\). This illustrates the importance of enforcing the individual rational sine conditions **before** estimating even the independent part of the list. It is not a counterexample to dependence on a perfect cuboid.

The [Z840 replay](cuboid_independent_floor_receipt.txt) tested 2,366 distinct ratios and 64 direct Sage comparisons with both elliptic additions. Its arithmetic run used 1.16 seconds wall and 200,824 KiB peak RSS excluding Lean. Lean checked the chord and twist formulas, shifts and difference, the projected square, the numerical Gram implication, the coefficient transfer and the residue obstruction. The comparison with canonical heights and the counting argument are outside Lean.
