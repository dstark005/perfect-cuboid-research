# An interval bound from conics and a small determinant

**Further bound.** The [determinant modulo a quadratic relation](cuboid_quotient_grid.md) gives an unrestricted \(H^{.558+180/\ell}\) estimate. It counts both configurations of the shared class, leaving open whether either can actually occur.

**Follow-up.** The [second pair of rotations](cuboid_complement.md) gives an unrestricted leading exponent of \(0.5604\). At \(0.5603\) the only possible exceptions have two low rows and exactly seven or eight primes above \(H^{.1434}\) in the shared class.

17 December 2026 · [Lean](../CuboidConicCount.lean) · [Exact controls](cuboid_conic_count.py) · [Runner](cuboid_conic_count_run.sh) · [Z840 receipt](cuboid_conic_count_receipt.txt)

**Result for review.** Let \(H\) be an integer limit on the primitive body diagonal, \(L=\ln H,\ \ell=\ln L\ge10^6,\ Z=H^{1/\ell},\ h=1+L\). For the [two decoders](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules), including cases with three independent pairs, I obtain
\[
 \boxed{\ \#\text{projected records}\ \le H^{1121/2000+57/\ell}\ }.    \tag{1}
\]
The generating slopes alone cost at most \(H^{1121/2000}Z^{44}\) in this count. The [earlier bound](cuboid_next_coeff.md) was \(H^{0.562+172000/\ell}\). At \(\ell=10^{10}\) the two exponents are 0.5620172 and 0.5605000057. The global ceiling remains conditional. No height theorem, dependence assumption or rank computation enters (1).

There is also a [lower bound on this particular list](cuboid_projection_floor.md). Merely improving the upper estimates on the same set cannot reach \(1/16\). The lower bound counts outputs before the extra global exclusions and the linked-row tests.

## 1. What is covered

Use primitive pairs \(0<w<r\le2\sqrt H\), with \(m=\operatorname{sf}(rw(r+w)(r-w))\le H\). The squarefree part is the positive representative. Use both decoders on each label, with ordered rational abscissas on \(Y^2=X^3-m^2X\) of normalized exponential height \(H(X/m)\le2H^2\). Each decoder supplies at most three projections. Repeating a label for every generating slope is unnecessary. The [coverage proof](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) uses the shorter rotation for an edge label at most \(H\), and the small shared parameter otherwise. The latter case follows from the joint product bound on all four labels. This retains all rows of all genuine primitive boxes in the interval. Additional filters can only decrease this count.

Write the four forms in their original order as \(a_i d_i^2\) with \(a_i\) squarefree. Only the two final forms can share a prime, namely 2 with minimum valuation one. Thus the four \(d_i\) are pairwise coprime. Let \(J=\prod d_i\), and \(J_k\) the product of the \(k\) largest roots \(d_i\). Set
\[
 \beta=1121/2000=0.5605,\quad B=H^\beta,\quad A=H/B,\quad
 \theta=2\beta-1=0.121 .
\]
Use the [first two elementary counts](cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) when \(J\le4B,\ J_2\ge A\), or \(A\le J_3\le\sqrt H\). They cost at most \(5832Bh^5+2160Bh^3\). Only \(\beta\ge1/2\) is needed for those two counts. In detail, prescribing roots of product \(J'\) forces every determinant between two distinct slopes to be a nonzero multiple of \(J'^2\). In the first case \(r\min(w,r-w)\le 2BJ\), giving at most \(12B/J\) slopes per dyadic range of \(r\) and side. In the latter two cases \(A\le J'\le4B\), giving at most \(1+4H/J'^2\le8B/J'\) slopes. Summing the reciprocals gives the claimed bounds.

## 2. All triples past the square root

For any fixed triple of forms with root product at least \(\sqrt H\), take the positive relation
\[
              a' u^2+b' v^2=c' z^2 .
\]
Here \(u,v,z\) are those three roots, \(a',b',c'\) are their squarefree parts \(a,b,c\) multiplied by 1 or 2, and each term is at most \(8\sqrt H\). Put \(F=abc\). The original forms give \(F\le64\sqrt H\). We count all three coordinates together. For comparison, uniform bounds for ternary quadratic forms occur in [Heath-Brown, The Density of Rational Points on Curves and Surfaces, Corollary 2](https://ora.ox.ac.uk/objects/uuid%3A61776df1-3232-4fdc-87de-f3c01f6bce3f/files/m59be1594382f3e2554c57fc1628d3c42#page=4). The following special case has a direct proof.

For each odd prime dividing \(F\), exactly one coefficient vanishes modulo the prime and the other two coordinates are units. Their ratio is one of at most two nonzero roots of a quadratic. Group by these ratios. The number of patterns is at most \(2^{\omega(F)}\). In each pattern the determinant of any three root vectors is a multiple of the odd part of \(F\), since two columns are proportional at each prime. The odd part is squarefree and at least \(F/8\).

Scale the columns by \(\sqrt{a'},\sqrt{b'},\sqrt{c'}\) and write a row as
\[
       U(1-q^2,2q,1+q^2),\qquad 0<q<1,\quad U\le3H^{1/4}.
\]
Indeed after dividing by the last coordinate we have \((s,t,1)\) with \(s^2+t^2=1\), and \(q=t/(1+s)\). These parameters are real. Distinct primitive slopes have distinct parameters because two of the original linear forms recover the direction of \((r,w)\). The scaled determinant on three rows equals
\[
  4U_1U_2U_3(q_1-q_2)(q_2-q_3)(q_3-q_1).
\]
It is nonzero and has magnitude at least \(F^{3/2}/8\). On an interval of width \(\sqrt F/(16H^{1/4})\) its magnitude would be at most \(108F^{3/2}/16^3\), a contradiction. Thus the count per coefficient tuple is at most
\[
       2(1+16H^{1/4}/\sqrt F)\,2^{\omega(F)}.
\]
Use \(2^{\omega(F)}\le\tau(a)\tau(b)\tau(c)\). For \(Y=64\sqrt H\), summing the weight over \(abc\le Y\) costs at most \(Y(1+\ln Y)^5\) by viewing the product as six factors. With the extra \(1/\sqrt F\) the cost is at most \(2\sqrt Y(1+\ln Y)^5\) by summing the last coordinate first. All four triples together therefore cost at most
\[
                       2560\sqrt H(5h)^5.                             \tag{2}
\]
This removes the earlier special work for triples near \(H^{9/16}\).

## 3. The remaining four roots

Now \(J>4B,\ J_3<A\). Use dyadic \(RB\le J<2RB\), so \(R\le H^{0.0255}\) by \(J\le J_3^{4/3}\), and every root exceeds \(RH^\theta\). A prescribed root tuple contributes at most one slope by \(J^2>4H\).

As in [the four-root argument](cuboid_next_coeff.md#6-four-roots-and-a-smaller-second-determinant), use the pair of forms \((r,w)\) or \((r+w,r-w)\) containing the largest root as moduli. Denote their squared roots by \(d\ge e\), \(D=de\). Then \(d\ge H^{0.28025},\ e>H^{0.242}\). Denote the other roots by \(p,q\), with dyadic lower endpoints \(P_0,Q_0\). For fixed \(d,e,q\), each position \(p\) has signed nonzero integers \(x,y\) with
\[
 d\mid xp^2+C y,\qquad e\mid xp^2-C y,\qquad C=q^2,\quad (C,D)=1.
\]
They are the other squarefree parts up to sign, since taking sum and difference exchanges the two pairs up to sign and factors of two. In particular, when using the two forms \(r+w,r-w\) as inputs the sums are \(2r,2w\), which suffice. Put
\[
 X=4\sqrt H/P_0^2,\qquad Y=4\sqrt H/Q_0^2.
\]
Then \(|x|\le X,\ |y|\le Y\), and
\[
 X,Y\le16H^{0.258}/R^2,\qquad XY/D\le256 H^{-0.121}/R^2             \tag{3}
\]
by \(4P_0Q_0\sqrt D\ge RB\).

## 4. Two determinants and a degree restriction

Put \(I=\lceil H^{0.00988}\rceil,\ T=RI\), and work on one interval of length \(T\) ending at \(P\) with offset \(t=P-p\). For logs to base two write \(U=\log_2 H,\ v=\log_2 R,\ x_0=\log_2 X,\ y_0=\log_2 Y,\ D'=\log_2 D\), and \(T_0=1+v+0.00988U\). From (3), \(v\le0.0255U,\ x_0\le4+0.258U-2v,\ x_0+y_0-D'\le8-0.121U-2v\). Hence
\[
\begin{aligned}
1660662+11122000x_0+8415200y_0+25042255T_0&<8415200D',\\
29+7x_0+5y_0+31T_0&<5D'+66(0.00988U).                               \tag{4}
\end{aligned}
\]
These strict gaps include factorials. Lean checks the inequalities and both column profiles.

Use the [triangular replacement](cuboid_power_grid.md#2-a-determinant-in-one-moving-coordinate) on the 97,686 columns
\[
 x^j y^{200-j} t^i,\qquad 0\le j\le200,\qquad 0\le i\le285+2j .
\]
For each sign separately the number of removable factors in a column is \(\min(j,\lfloor i/2\rfloor)\). Expanding the power of \(x(P-t)^2\pm Cy\) uses only earlier columns besides the original one. The sum over \(i\) is \(j(285+j)\). Coprimality gives divisor \(D^{8415200}\). The first inequality of (4) forces a nonzero rational relation in \(t,z=x/y\) of bidegrees at most \(685,200\). If there are fewer rows, charge them directly. Pure \(t\) factors cost at most 685 distinct offsets in total.

**Only factors of degrees \(a\le6,\ b=1\) need graph interpolation.** For every irreducible factor \(F(t,z)\) with \(b\ge2\) **or \(b=1,\ a>6\)**, the following local relation will be coprime to it. This second alternative lets the first determinant grow without inflating the graph resultant.

For detail, discard any factor with at most \(2ab\) distinct offsets at that cost. An irreducible factor in \(z\) alone of degree at least two has no rational root. Otherwise the coefficient system on the full rectangle \(0\le i\le a,0\le j\le b\) has nullity one. Any nonproportional relation would be coprime to the irreducible factor, with resultant of degree at most \(2ab\) in \(t\). After clearing \(y^b\), entries have magnitude at most \(H^{0.26\cdot200}T^{685}<H^{80}\). There are fewer than 138,000 columns, so the primitive factor has coefficient height below \(H^{12000000}\) by minors. The resultant with \(F_z\) removes at most \(2ab\le274000\) further offsets. For each remaining offset choose a prime \(\pi\le L^2\) avoiding the nonzero integer \(D y^bF_z(t,x/y)\) of magnitude below \(H^{12001000}\). This integer contains a factor \(y\). The [binomial lower bound on the prime product](cuboid_joint_det.md#4-a-local-determinant-that-retains-the-original-moduli) dominates this height for \(\ell\ge10^6\).

Take \(m_*\) the first positive power of \(\pi\) at least \(I\). Group by \(\pi,t\bmod m_*,z\bmod\pi\). There are at most \(200L^4 I\) groups, using the nonzero derivative for the root count. Use the 12 columns
\[
            yt^i\quad(0\le i\le4),\qquad xt^i\quad(0\le i\le6).
\]
The signed divisibilities give \(D^5\). As in the [local determinant proof](cuboid_joint_det.md#4-a-local-determinant-that-retains-the-original-moduli), within each group all \(z\)'s agree modulo \(m_*^{66}\) with the same integer polynomial evaluated in \(t\). Starting with the common residue, subtract the value of \(F\) times a fixed inverse of the derivative modulo \(\pi\) repeatedly. Polynomial subtraction against the exact root gains a factor of \(\pi\) each time. After taking out the row multipliers \(y\), the distinct powers of \(t-t_0\) in any nonzero determinant term sum to at least \(0+\cdots+11=66\). Thus the second divisor is \(m_*^{66}\), coprime to \(D\). The second inequality of (4) forces vanishing. The resulting nonzero relation of bidegrees at most \(6,1\) is coprime to \(F\) **even when \(b=1,\ a>6\)**. There are at most \(a+6b\le1885\) offsets per group by the resultant, also valid when there are fewer than 12 rows by choosing a nonzero relation in the kernel. Thus each discarded factor costs at most \(IZ\) offsets including derivative exceptions.

## 5. Small graphs, shorter divisor estimate

Split each remaining graph across the \(I\) short intervals of length \(R\). Recenter the endpoint and offset together. Charge graphs with at most \(Z^{42}\) offsets per short interval directly. For the others use [the two-coefficient construction](cuboid_next_coeff.md#2-two-coefficients-of-the-same-graph) with the following changes. They apply also to the second direction below, where \(X,Y\le H^{0.26}\).

Write \(xG(t)=yF_1(t)\) with coprime integral polynomials of joint content one and degrees at most six. Normalize each pair by replacing its gcd by its gcd with \(D\), preserving the signed primitive pair. This retains both congruences. By cross multiplication at \(1+\deg G+\deg F_1\) offsets the coefficients are obtained from minors. Their size is at most
\[
             13!\,H^{13\cdot0.26}R^{42}<H^{9/2}.
\]
Here \(42=2\sum_{i=0}^6 i\). The nonzero absolute resultant \(P_*\) is at most \(12!H^{54}<H^{55}\), using 1 for constants. The common signed multiplier of the primitive pair giving the two polynomial values divides \(P_*\) by Bézout. The normalized input multiplier divides \(D\le H^2\).

In particular \(2\tau(D)\tau(P_*)< Z^{40}\). Separate primes up to \(L^{0.999}\). The logarithm of their cost including the sign is bounded by
\[
 \ln2+2L^{0.999}\ln(1+55L/\ln2)<0.1L/\ell .
\]
Larger primes cost at most \((57\ln2/0.999)L/\ell\) in logarithms. The first estimate uses \(\ell\ge10^6\), where \(\ell^2 e^{-0.001\ell}\) is decreasing. Thus at least \(Z\) offsets share a fixed scaling.

Use the [simultaneous denominator argument](cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval) at \(k=\max(\deg F_1+2,\deg G)\le8\) on the two scaled polynomials and their two signed quotients. The distance selection uses \(R\le H^{0.0255}\), hence all distances are below \(H\). The multiplier bound \(W^k Z^{124}\) for separations in \([W,WZ)\) still holds. The top two interpolation coefficients yield
\[
 (u,v_1),\ (u'-2Pu,v_1')\in\Lambda_C,\qquad (u,v_1)\ne(0,0),
\quad \Lambda_C=\{(a,b):d\mid a+Cb,\ e\mid a-Cb\},
\]
\[
 |u|\le U_1=XR^2 Z^{128},\quad |v_1|\le V_1=YZ^{128},\quad
 |u'|\le RU_1,\quad |v_1'|\le RV_1 .                                  \tag{5}
\]
At most 885 nonconstant factors occur. The total exceptional cost is at most \(IZ^{43}\) per long interval. On a short interval with \(12!X^7Y^5R^{31}<D^5\), the 12 columns alone produce the graph directly. There the exceptional cost is at most \(Z^{43}\) with no auxiliary prime.

## 6. Counting positions

By (3), \(U_1V_1/D\le256H^{-0.121}Z^{256}\), so \(4R^2U_1V_1<D\). For fixed \(q\), all the first vectors in (5) are collinear since their determinants are multiples of \(D\). Neither component can vanish because \(C\) is a unit. Write them, up to sign, as \(n(a,b)\) for a generator of the lattice on that line. The second vector gives
\[
                   nDj+2Puv_1=u'v_1-uv_1'
\]
for an integer \(j\). The [interval count](cuboid_next_coeff.md#3-counting-intervals-using-their-location) is unchanged. For \(j\ne0\) there are at most \(24P_0|uv_1|/(nD)\) such integers, each covering at most \(6RU_1V_1/|uv_1|\) positions including the whole short intervals. Summation over \(n\le H\) costs at most \(144hP_0/R\). The long-interval exceptions contribute at most \(3Z^{43}P_0/R\) since \(T\le P_0\).

When \(j=0\), either \(P|u|\le RU_1\) or \(P|v_1|\le RV_1\). Since \(P\ge p>RH^{0.121}\), one bound shrinks by \(H^{-0.121}\). For each such column \(q\) keep one witness. Split according to the shrunk coordinate and apply the short determinant with moving root \(q\), inputs \(v_1,u\) and \(C=1\). The bounds satisfy
\[
 X_2\le16H^{0.258}Z^{128}/R^2,\quad Y_2\le16H^{0.258}Z^{128},\quad
 X_2Y_2/D\le256H^{-0.242} Z^{256}.
\]
Thus \(12!X_2^7Y_2^5R^{31}<D^5\) by the Lean inequality “diminished”. If the second graph step produced a leading pair \((a,b)\ne(0,0)\), then \(d\mid a+b,\ e\mid a-b\). Both magnitudes would be at most \(16H^{0.258}Z^{256}\) and one at most \(16H^{0.137}Z^{256}\). The sum has magnitude below \(d\), giving \(a=-b\). Then \(2\min(|a|,|b|)<e\), impossible. Only \(6Z^{43}Q_0/R\) exceptional columns remain, in which we count even all positions.

This gives at most \(200hZ^{43}P_0Q_0/R\) positions for fixed moduli and ranges. Sum over the dyadic ranges of their square roots. The product of all four lower endpoints is less than \(2RB\), so the cost per choice of ranges and orientation is at most \(400hZ^{43}B\). There are at most \(24(3h)^5\) choices including \(R\). Adding §1 and (2) costs at most \(2^{42}h^6 B Z^{43}\le BZ^{44}\).

## 7. Packing and verification

Use the [height and split-descent bounds](cuboid_seven_cover.md#4-uniform-point-count-on-every-label). Class 1 contributes no eligible points in the open intervals by Fermat. Put \(\rho=\ln m/L\in(0,1]\). The canonical height is at most \(2L\), with floor \((\ln m)/24\) off torsion. Rank is at most \(2\omega(m)+2\), and the torsion bound 16 suffices. Consequently
\[
 \ln F_m \le \ln16+(2\omega(m)+2)a,\quad
 a=\ln(1+2\sqrt{48/\rho})\le2.71+\tfrac12\ln(1/\rho).
\]
We have \(\omega(m)\le L^{0.999}+\rho L/(0.999\ell)\) by the same prime split. The contribution of \(\ln16+(2L^{0.999}+2)a\) is below \(0.1L/\ell\) since \(\rho\ge\ln2/L\). Using \(\rho\ln(1/\rho)\le1-\rho\) gives \(F_m\le Z^6\). Thus the bound for both decoders and three projections is \(6BZ^{44+12}\le BZ^{57}\), proving (1).

[Lean](../CuboidConicCount.lean) checks the conic identities, pattern divisibility, distinct-parameter determinant and arc gap, the signed and lifted 12-column determinant, both profiles, the degree split and the numerical inequalities including packing. The reduction to root patterns, summations, construction and factorization of the large relation, interpolation and full coverage remain written arguments. The [Z840 replay](cuboid_conic_count_receipt.txt) built 25 declarations with the listed axioms and tested 57,192 nonzero conic volumes and 18 nonzero joint determinants. The 97,686 columns were checked as a support and exponent calculation. No matrix of that size was allocated. Python used 1.47 seconds wall, 1.42 user, 0.05 system and 78,128 KiB peak RSS, excluding the build. This is neither a cuboid search nor an estimate of the work to enumerate the list. There is no proof here of universal dependence, a practical complete search or emptiness.
