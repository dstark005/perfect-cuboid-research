# An enumerable cover using all seven lengths

**Follow-up.** [Dense vectors and modular rejection](cuboid_dense.md) now include both 168 and 248 dimensions. [The revised transport estimates](cuboid_tail.md#5-reducing-the-digit-parameter-separately) give smaller conditional starting thresholds.

18 December 2026 · [Lean](../CuboidLengthLattice.lean) · [lattice](cuboid_length_lattice.py) · [controls](cuboid_length_controls.py) · [runner](cuboid_length_lattice_run.sh) · [Z840 receipt](cuboid_length_lattice_receipt.txt)

**Conditional result for review.** There is a way to get below one sixteenth on a list that can be generated before testing whether any of the entries are boxes. The smallest version here uses a lattice of dimension **168**. The construction uses all seven lengths together in the local interpolation and works even if the three cosine pairs are independent.

For an integer body cap \(H\), with the inputs and starting thresholds in §1, these are alternative bounds on trials, including three projections and **unsuccessful** coordinate pairs. They are upper bounds on different algorithms.

| Auxiliary degree \(h\) in lengths | Lattice dimension \(m\) | Disk parameter \(t\) | Trials at most |
|---:|---:|---:|---:|
| 5 | 168 | 600 | \(H^{0.0604}\) |
| 6 | 248 | 490 | \(H^{0.0494}\) |
| 7 | 344 | 410 | \(H^{0.0414}\) |
| 8 | 456 | 360 | \(H^{0.0364}\) |

The [older small-lattice construction](cuboid_witt_cover.md#7-a-smaller-lattice-if-the-objective-is-one-sixteenth) used 33,153 coordinates and gave \(H^{29/512}\), approximately \(H^{0.05664}\). The 248-dimensional version improves both numbers. With somewhat higher starting thresholds, [§6.1](#61-crossing-the-earlier-dependent-pair-exponent) reaches \(H^{0.0324}\) in 584 dimensions and \(H^{0.0174}\) in 1,928. The old large-lattice option gives a much smaller exponent at its own scale. Here even prime generation and disk enumeration fit within \(O(H^{(t+1)/10000}\operatorname{poly}(\log H))\) **bit operations** for fixed transfer parameters, with polynomial working space in the bit length of \(H\). The entries themselves can still be much too large to store. These estimates give no practical running time on the global range.

This is a separate route from counting rational points on the [unknown simultaneous equation](cuboid_natural_lifts.md) and the [split cubic count](cuboid_split_count.md). That work does not bound its coefficients, and the small-degree cases there are still open under those weaker hypotheses. Here we use a point-dependent small equation from the earlier arithmetic transfer and a height hypothesis on a curve of small degree. No coefficient bound on the simultaneous equation is inferred.

## 1. What the count assumes

Use \(T_0(a)=a,\ T_{j+1}(a)=2^{T_j(a)}\) and choose a row of the table. Put \(L=2^b,\ \chi=L^{-n_0}\). The integer \(N\) is a **lower threshold index for this search**. Require \(H\ge T_4(N+47)\). The two columns use the stated obstruction bound and the [proposed smaller version](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54), respectively. The smaller version has an additional proof obligation.

| Length | \(b\) | \(n_0\) | \(N\) with stated obstruction | \(N\) with modified obstruction |
|---:|---:|---:|---:|---:|
| 11 | 1950000 | 11283 | 25865195756400010 | 406563300009 |
| 12 | 10500000 | 2096 | 36666678048000010 | 452844000009 |

* **Relative equation.** For any positive primitive perfect cuboid with ordered edges \(x,y,z\) and body \(D\ge T_4(N)\), assume a nonzero homogeneous integral equation of degree at most \(L\) through \((x^2:y^2:z^2)\), with log maximum coefficient at most \(4\chi\ln D\). Use [the ordinary relative transfer](cuboid_witt_cover.md#2-parameter-check-for-the-relative-equation) with the elimination sizes from [length twelve](cuboid_witt_bound.md#1-lowering-the-degree-without-changing-the-geometric-construction) or [length eleven](cuboid_eleven.md). The latter depends on the extra conics in that geometric argument.
* **Height on a small component.** Use the classification and plane height assumption in [Asiryan v2, §§2.1 and 3](https://arxiv.org/html/2612.17510v2#S3), with the projection argument detailed below. In particular, the quoted Proposition 2 as stated requires its parameter to be at least \(10^6\). We do **not** apply that proposition with parameter 256.

These inputs, including the arithmetic transfer with changed parameters, remain conditional. Their status does not change because Sage and Lean checked computations. The search needs neither the partial-row obstruction nor a flag certificate. No global upper height is required to cover an interval. Applying the list to every possible box also requires a valid global ceiling. The four [proposed local-product endpoints](cuboid_local_product.md#7-from-a-failed-identity-to-the-proposed-ceiling) exceed the corresponding starting thresholds here.

For the numerical adaptation take \(W_0=\binom{s+2}{3}\) and \(A=b(n_0+300)\). In the stated prescription set \(B=2^{1001 W_0 A},\ K=2^{2B^4}\), and in the modified prescription \(B=2^{16 A},\ K=2^{2^{18 A}}\). Use \(Q=K^2,n=K^{20},X=nB\) in that proof only. The indices are \(4004 W_0 A+10,\ 18 A+9\). Thus \(\ln D>2^{X^3}\) by the [tower comparison](cuboid_witt_bound.md#3-using-the-obstruction-lemma-as-stated). The checks needed for this use are as follows.

* The ordinary simultaneous elimination and restoration costs fit by \(33\cdot3^{10}+10\le1950000,\ 59\cdot3^{11}+10\le10500000\). Neither changes with \(n_0\). Use the original smaller derivative orders here.
* We have \(4\chi L^3<1/(2\cdot10^{12})\), \(K>L^{100(n_0+300)}\), \(K\chi/2>2L+2\) and \(K(1-\chi/2)>L^3\). The scalar exclusion and rounding tests have \(\ln D>K^{100}\).
* For \(C=L^{100},\ \rho=\zeta=\chi L^{-110}\), the gap \(\chi/4-3\rho C-2/K>(C+1)\zeta\) persists. The dimension bound is \(L^{(n_0+222)W_0}\). Its logarithm is below \(2^A\) for the modified comparison. All other helper and simulation bounds use the margins of the [original parameter check](cuboid_witt_cover.md#2-parameter-check-for-the-relative-equation).
* As in [the factor estimate](cuboid_witt_cover.md#3-a-factor-of-degree-greater-than-the-auxiliary-degree), take a primitive rational irreducible factor \(g\) through the point, dehomogenized at \(z^2=1\). Its degree \(e\le L\) and coefficient sum satisfy
\[
             W=\ln\|g\|_1\le5\chi\ln D.                              \tag{1}
\]
The univariate substitution separating monomials through degree \(L\) costs at most \(L(L+1)\ln2+3\ln L<\chi\ln D\). Rehomogenizing does not change the sum norm.

## 2. The component that has to be large

Use the projective complete intersection \(S\) of four quadrics in the seven length coordinates including the three faces and the body. It is integral of degree 16. The map to the plane of squared edges is finite since adjoining the square roots is integral in each coordinate chart. In the chart \(z=1\) write \(U=x^2/z^2,\ V=y^2/z^2\). The six other normalized lengths are square roots of
\[
                   U,\ V,\ U+V,\ U+1,\ V+1,\ U+V+1.                  \tag{2}
\]
These classes are independent over \(\overline{\mathbb Q}(U,V)\) by the six distinct linear divisors. This also shows directly that the affine ring obtained by adjoining the roots is a domain, since it is free on squarefree products over the polynomial ring and becomes a field generically. There is no claim of square-class independence on \(g=0\).

For \(e\le256\) we claim **every geometric component through the target point in the pullback of \(g=0\) to \(S\) has degree greater than 128**. The proof avoids using the maximum degree of the whole pullback inside the most expensive height term. Put \(X_D=\ln D\). Suppose one such component \(C'\) has degree at most 128. The full pullback is a pure curve of degree \(32e\le8192\). Its coefficients are controlled via \(g\), even if a separate large auxiliary polynomial also vanishes on \(C'\).

For each edge use the projection in [the proof of Proposition 2](https://arxiv.org/html/2612.17510v2#S3), with \(d_0=8192,\ M=16384\), retaining these constants all the way to the choice of a plane factor. More explicitly choose \(u=x/D\) or the respective edge ratio, and \(v\) a linear combination of the six non-body ratios with coefficients \(1,t_0,\ldots,t_0^5\), \(1\le t_0\le6d_0^2\). Separating the at most \(d_0\) geometric generic fiber points of the nonvertical components and two chosen points on each vertical component excludes at most \(5\binom{d_0}2+5d_0\) integers. Thus the image is a curve, birational for a nonconstant \(u\). Its degree on \(C'\) is at most 128 by intersecting with a general line.

The degree-\(M\) piece of the coordinate ring of the full curve has dimension at most \(16(2e)(M+1)<\binom{M+2}2\) by the four quadrics and the form of degree \(2e\), a regular sequence. Hence a plane relation is obtained by a column dependence as in that proof. Its matrix has ambient dimension \(N_1=\binom{M+6}6<2^{90}\). The log bound on an entry is at most \(W+2^{22}\), using \(6d_0^2<2^{30}\) in the substituted linear forms and retaining the four quadrics. By a pivot minor, the log sum norm of the relation is at most \(2\ln(M+2)+N_1(\ln N_1+W+2^{22})\). Factoring by the univariate substitution adds at most \(M(M+1)\ln2\). In particular a rational irreducible plane factor containing the image of \(C'\) has log sum norm at most \(2^{128}(1+W)\).

If the factor is univariate in \(u\), use the rational root theorem. If it depends on \(v\) and is geometrically reducible, the rational point belongs to every conjugate and the derivative in \(v\) vanishes there. The Sylvester resultant with this derivative is nonzero by characteristic zero and irreducibility over \(\mathbb Q(u)\). Its log sum norm is at most \(2^{160}(1+W)\) by the determinant of size at most \(2M\). These cases give the corresponding rational height bounds, also at a drop in specialized leading degree.

Otherwise the factor is absolutely irreducible and depends on \(v\). Its curve is exactly the image of \(C'\) and its degree is at most **128**. The classification excludes genus zero and one through a positive box. The plane height input at degree 128 therefore gives
\[
          h(u)\le 2^{22\cdot10^9}\big(1+2^{128}(1+W)\big)
                          +2^{44\cdot10^{16}}
\]
because \(15\cdot128<2^{11}\). The lcm of the three ratio denominators is \(D\) by primitivity. Combining all cases gives
\[
            X_D\le 2^{5\cdot10^{17}}+2^{22000000256} W .              \tag{3}
\]
Both schedules have \(bn_0\ge22000000256+4\). By (1) the second term is less than half \(X_D\), and the first term is also less than half since \(D\ge T_4(N)\). This proves the claim.

## 3. The columns and their norm

A basis of the degree-\(h\) coordinate ring of \(S\), in the \(z=1\) chart, is
\[
                U^i V^j\prod_{a\in I}r_a,\qquad
                   2i+2j+|I|\le h,                                   \tag{4}
\]
where the six \(r_a\) are roots of (2), \(I\) is a subset, and the missing degree is supplied by powers of \(z\) before dehomogenizing. Reduction by the square relations gives spanning, and generic independence follows from the six line classes. Thus
\[
        m=\sum_{l=0}^{\min(6,h)}\binom6l
          \binom{\lfloor(h-l)/2\rfloor+2}{2}.
\]
At a boxed point, multiplying a row by \(z^h\) gives integers of absolute value at most \(H^h\).

For **any** nonzero integral combination \(A\) in this basis, take the product over the 64 independent sign changes of the roots. Pairing opposite signs of one root at a time replaces \(a+b\sqrt f\) by \(a^2-f b^2\) at each elimination. Thus the product \(\mathcal N(A)\) is a nonzero integral polynomial in \(U,V\) of total degree at most \(32h\). It is nonzero by the generic field property above.

For the required \(g\) in (1), we have
\[
                          g\nmid\mathcal N(A).                         \tag{5}
\]
Otherwise \(e\le32h\le256\). Choose any geometric component of the preimage of \(g\) through the box. The product of the sign translates of \(A\) vanishes identically there. By irreducibility, one sign translate vanishes identically there, even if the polynomial first found by the lattice is nonzero at the generic point of this particular component. That translate is a nonzero degree-\(h\) section on \(S\), so by Bézout its curve section has degree \(16h\le128\). This contradicts §2. This argument is why the whole sign product can safely be used without deciding the square-class rank along \(g\).

## 4. An explicit procedure with small base primes

Choose a row \((h,m,t)\) of the first table. Let \(Z=\lfloor H^{1/10000}\rfloor,\ C=\lceil\log_2 H\rceil,\ P=(LC)^4\). These letters are local to the search. At the stated threshold,
\[
   T_4(N)\le Z,\qquad Z^{10000}\le H<Z^{10001},\qquad
   C>L,\qquad 64P^2L<Z .                                               \tag{6}
\]
The first follows already from [the 46-fold root comparison](../CuboidWittCover.lean) since \(10000<2^{46}\). For the other inequalities \(Z>2^{10001}\), \(C>2^{100}\), and \(Z\ge2^{(C-1)/10000-1}\) more than suffice. The letter \(P\) here does not denote a Witt weight.

1. Test all positive triples of edges through \(Z\). This covers the lower range \(D\le Z\).
2. Enumerate all nonzero arrays of integer coefficients in two variables of total degree \(1\) through \(L\), with coefficient maximum at most \(\lfloor H^{5\chi}\rfloor\). Integer roots suffice. The count is at most \((3H^{5\chi})^{(L+1)^2}\le H^{1/L}\le Z\), using \(\ln 3\le 2\chi\ln H\) and \(28 L^3\chi\le1\). This includes (1). Only one array is needed in memory at a time. We call the current polynomial \(g\) even when it is an extraneous array. No factorization of the enumerated arrays is required.
3. Intersect \(g\) with each nonzero first partial using §6. This covers singular points on the required irreducible curve.
4. Enumerate odd primes \(p\le P\). Skip primes with identically zero reduction. For each choose the **least** positive integer \(a\) such that \(Q=p^a\ge Z^t\). Work with \(Q\le P Z^t\). Enumerate the affine smooth solutions of \(g=0\bmod p\) by the two residue loops. Keep only those where every radicand in (2) is nonzero and square, and record each possible choice of the six signs. A brute-force residue search in the small field suffices. Fix a coordinate with unit partial, interchanging \(U,V\) and the labels of the radicals as necessary. Each residue lifts to exactly \(p^{a-1}\) disks modulo \(Q\) using the free coordinate digits. The dependent coordinate and the six roots lift uniquely at each step. Indeed the first derivative in the dependent coordinate is a unit, and twice each root is a unit. Stream the free coordinate representatives and compute the others as needed.
5. From each such disk compute a nonzero \(A\) by §5 and intersect \(g\) with \(\mathcal N(A)\) as in §6. Test the recovered coordinates exactly.

**Why some base prime works.** At a smooth target choose a nonzero derivative \(g_i\) there. Avoid divisors of the nonzero integer
\[
               n=2xyzD f_1 f_2 f_3\,z^{2e}g_i(x^2/z^2,y^2/z^2),
\]
where \(f_i\) are the face lengths. Clearing the derivative and using (1) gives \(\log_2|n|<(2L+12)C\). The product of primes through \(P\) exceeds this integer in magnitude. In fact the lcm of \(1,\ldots,P\) is at least \(2^P/(P+1)\), since it is divisible by each binomial coefficient of order \(P\) by the factorial valuations. Passing from that lcm to the prime product costs at most \(\sqrt P\log_2 P\) bits from prime powers. Thus the product has log at least \(P/2>(2L+12)C\). A prime avoiding \(n\) also avoids the exceptional reduction of the array and gives the right disk. Singular targets were covered separately.

This differs from needing a prime of size \(H^\alpha\) itself. The base primes are polynomial in \(C\) for fixed transfer parameters, and lifting uses a large prime **power**. That power still has bit length of order \(\log H\).

## 5. One lattice before knowing any rational lift

In the ordering with \(g_V\) a unit, take the free disk representative \(u_0\) and set \(U=u_0+T\). Work modulo \(Q^m\) and \(T^m\). First lift the constant term of \(V\) to solve \(g=0\bmod Q^m\), and the constant terms of the roots to their indicated signs. Solve successive series coefficients by the unit partial and the six unit derivatives. Every genuine lift in the disk agrees with these series modulo \(Q^m\) upon substituting \(T=U-u_0\in Q\mathbb Z_p\), by the unit divided differences and \(T^m=0\bmod Q^m\).

Let \(J\) be the matrix whose rows are the resulting coefficients in degrees \(0,\ldots,m-1\) of (4). Find a short nonzero integral row \(v\) satisfying
\[
                    (vJ)_j=0\bmod Q^{m-j},\qquad 0\le j<m.             \tag{7}
\]
The index of this lattice is at most \(Q^{m(m+1)/2}\), the size of the product of the target residue groups.

One basis construction scales column \(j\) by \(Q^j\) and works modulo \(Q^m\). In the unprocessed block take a nonzero entry of least \(p\)-valuation, moving its row first. Clear its column in all other unprocessed rows by multiples of the pivot row. The scalar needed on this pivot row is \(Q^m/\gcd(Q^m,\text{pivot})\). This kills the whole row by minimality of the valuation. Continue on the remaining rows and columns. Keep the row operations on an identity matrix, permuting the variable order with row swaps to retain a unit lower triangular basis before scaling. Choosing integral representatives with the true pivot factors on the diagonal gives a lattice of index their product in this ordering. This is exact, by the successive cyclic image orders, and the representatives can be reduced modulo \(Q^m\) throughout. Undo the variable permutation. The implementation checks the original congruences directly.

Ordinary LLL with parameter \(3/4\) and exact size reduction gives
\[
                 B^4\le2^m Q^{2(m+1)},\qquad B=\|v\|_\infty .           \tag{8}
\]
The index bound was used here. Any nonzero vector passing (7) and (8) works, irrespective of how it was found. Write \(A\) for its combination. At an actual point \(z^h A\) is an integer divisible by \(Q^m\) by the series substitution. Moreover
\[
       |z^h A|\le m B H^h<Q^m.
\]
Indeed take fourth powers. After (8), it suffices to have \(2^{5m}Z^{4h\cdot10001}<Q^{2m-2}\) since \(m\le2^m\). As \(Z\ge8\) this follows from
\[
                       2m+4h\cdot10001 < t(2m-2).
\]
The respective margins in the four rows are 44, 1540, 544 and 6656. This proves exact vanishing at all targets in the disk.

## 6. Recovery and costs

Intersect only coprime pairs over \(\mathbb Q\). A constant nonzero constraint gives no point. For nonconstants compute both univariate resultants. If both constraints use the same single variable, coprimality excludes any solution. In all other cases the corresponding Sylvester determinants are nonzero polynomials, and the identity for each resultant captures all affine common points including a degree drop. The degrees are at most \(2L^2\). Test the Cartesian product of the two rational-root lists. This allows at most \(4L^4\) trials per intersection, including spurious combinations. The required irreducible array survives by (5) and the degree drop for each nonzero partial.

For \(U,V>0\), the normalized squared edges are \((U,V,1)/(1+U+V)\). Test these and their three pair sums for rational squares. Clear the denominators of the positive roots, divide out the common gcd and verify the body and all diagonals directly. This recovers the ordered primitive box uniquely. The trial budget can also pay for all three row projections at every coordinate pair.

Write \(Z^t\le Q\le PZ^t\) separately for each base prime. There are at most \(ep\) smooth affine residues before adjoining the signs by the two-variable root bound. Thus the total number of lifted disks per array is at most \(64P^2L Z^t\le Z^{t+1}\). Both singular lists together cost at most \(8L^4\le Z\) and each disk at most \(4L^4\le Z\). Consequently
\[
  \#\text{projected trials}\le
       3\big(Z^3+Z(Z+Z^{t+1} Z)\big)\le Z^{t+4}\le H^{(t+4)/10000}.     \tag{9}
\]
This is a count of a replacement search, including false positives. There is no corresponding assertion for the number of outputs of the unmodified elliptic sieve.

**Bit complexity and storage.** Here the asymptotic statement treats the transfer parameters as fixed. Generate small primes even by trial division through \(P\), and test the base residue pairs and their square roots even by loops of polynomial cost in \(P\). Listing the lifts with a free coordinate uses \(O(Q)\) iterations per residue, with arithmetic on numbers with \(O(m\log Q)\) bits. The power series lengths, number of sign operations and lattice dimension are fixed per row. Use polynomial-time exact LLL for the guarantee. All matrix coefficients in the basis construction above can be kept to \(O(m\log Q)\) bits. Standard polynomial-time rational polynomial arithmetic, determinant computation and univariate factorization suffice for the resultants and rational roots. The coefficient lengths are polynomial in \(L,C\), by the fixed sign product and determinants of order \(O(L)\). The iteration counts therefore give
\[
                   O\big(H^{(t+1)/10000}\operatorname{poly}(C)\big)
\]
bit operations, with constants depending on the transfer parameters. The low \(Z^3\) loop is absorbed. The array index, primality work, disk counter, lattice data, and univariate root work can be streamed in space polynomial in \(C\), with the same caveat. This gives a strict asymptotic exponent below \(1/16\) for each row. The proof of (9) is explicit at the indicated endpoints. The asymptotic bit bound does not claim a machine-specific threshold for its hidden factors.

For just a dense matrix, moving from 33,153 to 168 rows and columns reduces the number of entries from 1,099,121,409 to 28,224. Integer widths and the number of disks are separate costs. A modulus \(Q^m\) in the first row has about \(10.08\log_2 H\) bits up to the base-prime rounding and floor terms. Even a single such integer at a proposed ceiling takes three nested exponentiations in bit length. This is still far beyond the Z840. No disk throughput from the toy control is extrapolated to that interval.

### 6.1. Crossing the earlier dependent-pair exponent

Slightly increase \(n_0\) while retaining the ordinary elimination, the proof of §1 and the \(N+47\) convention. This gives three further options under the same kinds of hypotheses.

| Length | \(b\) | \(n_0\) | \(N\) with stated obstruction | \(N\) with modified obstruction |
|---:|---:|---:|---:|---:|
| 11 | 1950000 | 12308 | 28154052326400010 | 442540800009 |
| 12 | 10500000 | 2286 | 39574302768000010 | 488754000009 |

| \(h\) | \(m\) | \(t\) | Strict margin in §5 | Trials at most |
|---:|---:|---:|---:|---:|
| 9 | 584 | 320 | 11916 | \(H^{0.0324}\) |
| 10 | 728 | 280 | 5624 | \(H^{0.0284}\) |
| 16 | 1928 | 170 | 11260 | \(H^{0.0174}\) |

To verify the change, use §2 for \(e\le512\), testing components of degree at most 256. Set \(d_0=16384,\ M=32768\). Then \(N_1<2^{96}\), \(6d_0^2<2^{31}\), and the log entry bound is \(W+2^{23}\). The same determinant, factor and resultant estimates still give \(2^{128}(1+W)\) and \(2^{160}(1+W)\). Now \(15\cdot256<2^{12}\), so in (3) replace 22000000256 by 24000000256, leaving the absolute constant unchanged. The new \(bn_0\) absorbs this. In (5) use \(32h\le512,\ 16h\le256\). The other arguments through (9) are unchanged.

All three exponents are strictly below \(1/29\), the power in the earlier [dependent-pair list](cuboid_norm_descent.md). The new calculation allows all three pairs to be independent. Its transfer and starting-height requirements are much stronger. The old list retains its usefulness at smaller caps.

## 7. A second consequence without an upper endpoint

There is a separate **absolute count of genuine high boxes** by combining the simultaneous equation and the common factor test. This uses different parameters and stronger arithmetic hypotheses than (9), including the partial-row implication. It avoids the iterative flag certificate, the omitted-increment argument and a height cutoff. It does not locate these high boxes.

Use the following schedules. The start here is \(D\ge T_4(N)\) itself. There is no cap \(H\).

| Length | \(b\) | \(n_0\) | \(k\) | \(N\) with stated obstruction | \(N\) with modified obstruction | High boxes, fewer than |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 1950000 | 273000 | 256 | 610287317640000010 | 9592830000009 | \(2^{1950257}\) |
| 12 | 10500000 | 48200 | 243 | 742209468000000010 | 9166500000009 | \(2^{10500244}\) |

**First family of equations.** Use [integer centers and the stationary count](cuboid_natural_lifts.md#1-inputs-and-two-budgets) §§1–2 only, with the same \(u,R\) and initial test level zero. Spend the first \(s\) gaps on the lists below and use \(s\) further gaps of one for the point components.
\[
\begin{aligned}
 g_{11}&=(1,1,1,1,1,1,1,3,28,164,715),\\
 g_{12}&=(1,1,1,85,28933,2270955,59764056,758723657,5785157779,30454438744,121450607261,391244822403).
\end{aligned}
\]
The sums including the last gaps do not exceed \(R\). The curve cost of that argument is \(A<2^k\), while the point cost is \(B<2^j\) with \(j=750,1440\), respectively. There is therefore one rational form \(F\) of degree at most \(A\) through the entire high population except at most \(B\) points, by the finite-discard argument there. It need not be known or have bounded coefficient height. These thresholds exceed the corresponding integer-center thresholds.

**Second family.** Use the ordinary relative equation with the table's \(b,n_0\), together with [the common divisor implication](cuboid_common_form.md#3-which-obstruction-hypothesis-is-required). In particular assume its arithmetic application to each finite selection of boxes, with the same nonzero ordinary elimination at a given prime. The bounds on scalar exclusions and the minima gap use \(8\chi L^3<1/(2\cdot10^{12})\) and \(X_D>2^{X^3}\) as before. Only the undifferentiated elimination is needed. At length eleven use the same partial-row hypothesis with its own contacts. Each high box lies on a primitive rational irreducible form \(g\) of degree at most \(L\) with (1). For any finite selection the sum of degrees of the **distinct** resulting forms is at most \(L\). Indeed their pairwise coprimality survives for sufficiently large primes by the projective resultant or by resultants after a generic coordinate change. Their product divides the common elimination modulo these primes, of degree at most \(L\). No uniform bound on a certificate prime is needed.

Each \(g\) has degree **greater than \(2^k\)**. Otherwise the pre-rounding projection estimate in [the height calculation](cuboid_witt_bound.md#2-keeping-the-coefficient-of-the-variable-height-small) with \(2^k\) in place of the equation degree cap would give
\[
       X_D\le3\left((960\cdot2^k)^{2\cdot10^9}
              (1+2^{16k}(1+W))+(960\cdot2^k)^{4\cdot10^{16}}\right).
\]
Here \(2^k>10^6\). The comparisons
\[
  (k+10)2\cdot10^9+16k+10<bn_0,\qquad
  (k+10)4\cdot10^{16}+10<b\,10^{17}
\]
make the term with \(W\) less than \(X_D/2\) by (1) and all constants together less than \(X_D/2\). This proves the degree gap.

**Intersect the two families.** By rational irreducibility and the strict degree gap, no \(g\) shares a geometric component with \(F\). A shared absolute component would put its full Galois orbit in \(F\), forcing divisibility by \(g\). Thus each intersection costs at most \(A\deg g\), even at singularities. Counting on any finite sample first gives
\[
                    \#\{\text{high boxes}\}\le B+AL<2^{b+k+1}.         \tag{10}
\]
A larger population would give a larger finite sample. The point set consists of ordered positive primitive boxes, which have distinct squared projective points. This bounds the whole high population under the indicated hypotheses regardless of how high the last point might be. A count alone cannot tell us where to stop an exhaustive search.

## 8. What was checked

[Lean 4.29.1](../CuboidLengthLattice.lean) checks 16 statements. They include the dimension sums, parameters, implication from the coefficient and component inequalities to a degree gap, one-step norm identities, unit-root uniqueness, the fourth-power comparison and exact integer vanishing **given** the jet and short-vector inequalities, the trial arithmetic, two new schedules, and the finite union bound for (10). The [Z840 receipt](cuboid_length_lattice_receipt.txt) records the axioms, hashes and reruns of the relative-cover, natural-lift and split-cubic tests. Lean does not prove the transfer, geometric classification, component projection, sign-field independence, LLL construction, or the end-to-end algorithm.

The [new controls](cuboid_length_controls.py) checked 1,336 smooth lifts, 125 sign orbits including all 64 signs on each, and three synthetic graphs through archived two-face points. All three recovered projected points failed the missing-face test. The 18-dimensional recovery controls check divisibility and exact evaluation with a known root, not independent factorization of the full resultants. These checks took 20.28 seconds wall, 28.92 s user CPU, 0.27 s system CPU and 238,488 KiB peak RSS.

The [lattice controls](cuboid_length_lattice.py) used \(p=23,Q=529\). At dimension 56 on the graph \(V=U^{257}+3(U-1)\), all 56 vector coefficients were active. At dimension **168** the graph was \(V=1+(U-1)^{257}\) on the disk \(U=1\bmod Q\). This is an intentionally easy high-contact example. It produced a two-term vector and a nonzero sign product of degree 128. The local center \((1,1)\) has no rational lift to all seven lengths. At both dimensions the output vector was checked against all the original congruences, the exact fourth-power bound, and six evaluations modulo \(Q^m\). The determinant of the reduced basis matched the computed index. The two tests together took 25.91 s wall, 34.38 s user CPU, 0.26 s system CPU and 277,192 KiB peak RSS. The Lean build took 9.31 s wall, 11.00 s user CPU, 1.73 s system CPU and 2,919,784 KiB peak RSS.

The varying graph is much more costly at 168 dimensions. The [dense test attempts](cuboid_length_benchmarks.txt) using direct, rescaled and PARI reductions were stopped at 584 s, 730 s and 675 s respectively, with no verified answer. Two experiments with a fast floating-point reduction also failed. These runs are excluded from the successful control timings. They illustrate why the easy 168-dimensional example gives no generic throughput estimate. The [follow-up dense run](cuboid_dense.md) resolved this test at 168 and 248 dimensions with a separate reducer and independent verification. The larger dimensions remain checked only by formula and scalar inequalities. The default runner uses the two documented small controls. Passing an optional method name to the lattice script selects the expensive varying graph instead.

No full enumeration, dense coefficient-array search, completed rank replay or GPU run was started. There is no claim of universal cosine dependence, an unconditional height bound, a perfect cuboid, or nonexistence.
