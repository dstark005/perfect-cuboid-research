# Exact division tests for the three shared points

18 December 2026 · [Lean](../CuboidSharedIndex.lean) · [Sage](cuboid_shared_index.py) · [Z840 runner](cuboid_shared_index_run.sh) · [receipt](cuboid_shared_index_receipt.txt)

**Result for review.** All three shared points are independent, with rational saturation index **1, 2 or 4**, whenever
\[
                    N^{10}G^4>2^{43}D^{12}.                           \tag{1}
\]
Here \(D\) is the primitive body, \(N=\operatorname{sf}(2xyzD)\) is the label of the shared curve, and \(G=\gcd(x,D)\gcd(y,D)\gcd(z,D)\). Seven tests for halves and at most two further tests for halves determine the index exactly. No rank calculation, height ceiling or number field abc input is needed.

In both the seven- and eight-prime configurations of [the complementary rotations, §§6–7](cuboid_complement.md#6-the-only-remaining-configuration-for-the-smaller-list), the shared subgroup is **already saturated**. Combining this with the [rotation indices](cuboid_rotation_index.md) gives nine independent points with index exactly **eight** in the sum of their four saturated spans. All the missing cosets come from the three known rotations. This constrains those configurations without showing they occur or excluding them.

At every height, even if (1) fails, an independent shared triple with index at least **257** is covered by a short-point list of less than \(H^{1/16}\) records for \(\ln\ln H\ge10^7\). With the earlier number field estimates the index is at most **143**, then **95**, and eventually **90** for independent triples. Section 6 distinguishes the inputs.

This is a restriction on the hard case. It leaves the small-index independent triples open. The later [all-degree determinant](cuboid_full_quotient.md) gives an unrestricted record bound \(H^{(40-3\sqrt7)/58+14/\ln\ln H}\) without the extra hypotheses of the Witt approach. The proposed global height ceiling remains conditional.

## 1. Four signed heights bound a whole cube

Work modulo rational torsion in \(E_N(\mathbb Q)\), \(Y^2=X^3-N^2X\). Use the [three points](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms) with \(X/N=-t_i\), denoted \(A,B,C\). The saturation is the intersection of their rational linear span with this free lattice. A half throughout means a half in the free lattice, allowing a rational torsion shift before division on the curve. Write \(h\) for canonical height in bits and \(K\) for the subgroup of classes with a square-\(X\) representative, including zero. The first descent character modulo its torsion values gives this subgroup. It contains all doubles. With \(L=\log_2D,\ M=\log_2 N\) put
\[
      \alpha=(M-8/3)/8,\qquad
      U=\max_{\pm,\pm} h(A\pm B\pm C),\qquad
      \tau=h(A)+h(B)+h(C).
\]
By [height comparison](cuboid_seven_cover.md#4-uniform-point-count-on-every-label), a nonzero class costs at least \(\alpha\), and a nonzero class of \(K\) costs at least \(2\alpha\). The bit height of \(X/N\) differs from \(2h\) by at most \(2/3\). The four signed heights average to \(\tau\). By convexity every vector with real coefficients in \([-1,1]^3\) costs at most \(U\).

No nonzero combination with coefficients in \(\{0,1,-1\}\) vanishes modulo torsion. For singles the normalized abscissas are strictly between \(-1\) and zero. For pairs the [chord calculation](cuboid_signed_residual.md#2-what-the-four-factorizations-mean-on-the-shared-curve) gives \((1\pm t_k k/D)/(t_k\pm k/D)>1\), since \(0<k/D<t_k<1\). For triples, after adding \((0,0)\), the normalized abscissas are
\[
              \frac{W s^2}{2T}=\frac{d^2+e^2}{2de},\qquad
  W=D/G,\quad T=xyz/G,\quad s=f\pm g\pm k,                            \tag{2}
\]
where \(f,g,k\) here denote the opposite faces and \(d,e\) are the [two positive integers](cuboid_signed_residual.md#1-four-exact-factorizations-and-a-test-at-every-prime-of-the-residual-edge-product). The ratio exceeds 1 because \(W\) is odd, so \(W s^2=2d^2\) is impossible at 2. Each triple belongs to \(K\) since \(N=\operatorname{sf}(2WT)\). The second descent class \([X+N]\) of the translated point is \([W]\).

The numerator in (2) is at most \(9WD^2\), so
\[
         2U\le 3L-\log_2 G+4 .
\]
Consequently (1) gives \(U<10\alpha\). The stronger \(N^8G^4>2^{38}D^{12}\) gives \(U<8\alpha\). The arguments below work directly with the corresponding signed height bounds even if these sufficient integer tests fail.

## 2. Why no odd prime can occur

For §§2–4 assume \(\alpha>0\), divide all heights by \(\alpha\), and use \(U<10\) in these units. Put \(Q(i,j,k)=h(iA+jB+kC)\). Write its diagonal as \(a,b,c\) and its off-diagonal pairings as \(u,v,w\) in order \(AB,AC,BC\).

First suppose a combination with coefficients nonzero as a vector modulo 3 lies in three times the free group. Reduce its coefficients to \(0,\pm1\). Its value is nonzero by §1. With a missing coordinate the cost is less than 9 by averaging over the two signs of that coordinate and subtracting its cost of at least 1. With full support the value and hence its third belong to \(K\), since \(K\) contains the doubles. The cost would have to be at least 18. Both are impossible. This proves independence by taking a primitive relation, and excludes index divisible by 3.

Suppose a prime \(p\ge5\) divides the index. There is a nonzero coefficient vector modulo \(p\) whose combination lies in \(p\) times the lattice. Multiply it by each nonzero residue and center the three coefficients in \([-(p-1)/2,(p-1)/2]\), dividing by \(p\). Each resulting point is integral in the saturated lattice and nonzero by independence. Its average cost must be at least 1. Each active coordinate has mean square
\[
                     V=\frac{p+1}{12p}.
\]
Cross terms need not vanish. With one or two active coordinates the average is at most \(VU\), by Cauchy and the two signed heights on that support. This is strictly below 1.

With three active coordinates let \(r,s,t\) be their pairwise mean products. For the four signs \((i,j,k)\) up to simultaneous reversal put
\[
                 w_\sigma=V+ijr+iks+jkt .
\]
Expansion gives \(4\,\mathrm{avg}\, Q=\sum_\sigma w_\sigma Q(i,j,k)\). The weights sum to \(4V\). Any two sum to a nonnegative number by Cauchy. Each is at least \(-V/2\) by nonnegativity of the mean square of the corresponding signed sum of the three coordinates. Thus the positive weights sum to at most \(9V/2\). For \(p\ge17\) the average cost is less than \(45V/4<1\).

For \(p=5,11,13\) all four weights are nonnegative. Normalize the first signed residue to 1. With \(b,c\) ranging independently from 1 to \(p-1\) and brackets denoting centered residues, the finite check is
\[
 12\sum_{j=0}^{p-1}([j]+[bj]+[cj])^2\ \ge\ p(p^2-1).
\]
This says the signed mean square is at least \(V\), as required. Lean checks the full table. Again the cost is at most \(VU<1\).

At 7 the same bound works if two coordinates agree up to sign. Cancellation leaves mean square \(V\), and a repeated summand gives at least \(5V-4V=V\). Otherwise the three absolute values are 1, 2, 3 before division. After changes of order and signs take the residue \((1,2,-3)\). Its cyclic permutations are multiples. Use both \((1,2,-3)\) and \((1,2,4)\) and their cyclic permutations. Let \(S=Q(1,1,1)\) in this orientation. The sums of the three costs of the undivided vectors are \(7(3\tau-S)\) and \(7(\tau+2S)\), respectively. Each is at least \(3\cdot49\). Hence \(4\tau-S\ge30\), contradicting the other three signed costs being below 10. This finishes the odd primes.

## 3. Which quarters and eighths could occur

For order four in the quotient take a numerator with coefficients among \(0,\pm1,2\) and at least one odd. If there is no 2, the cost is below 10 and cannot reach 16. There are just three other possibilities up to signs and order.

* \(A+B+2C\) divisible by four would put \(C\) in \(K\) since \(A+B\) is even and \(A+B+C\in K\). Then \((A+B)/2\) is in \(K\) as well, so \(h(A+B)+c\ge8+2\). This contradicts the average over the signs of \(C\).
* \(A+2B+2C\) divisible by four would put \(B+C\) in \(K\) since \(A\) is even. Then \(A/2\in K\), so \(\tau\ge8+1+1\).
* Only \(A+2B\) can work. Here \(a\ge4\) and both \(Q(1,\pm2,0)\ge16\), giving \(a+4b\ge16\). Thus \(\tau\ge8\).

In the last case there cannot be an additional independent half. A second single, say \(B\), would give \(a+b\ge8\) and \(C\in K\), impossible. Modulo the first single the only other possibility is that \(B+C\) is even. Then \(A/2,B,C\) are congruent modulo doubles. Both signs in \(A/2\pm B\) and \(A/2\pm C\) cost at least 4. Averaging gives \(a/4+b,a/4+c\ge4\), whence \(\tau\ge8+a/2\ge10\).

An element of order eight would double to one of the permitted quarters. Up to odd multiplication modulo 8 and sign changes it has numerator \(A+2B\) or \(A+2B+4C\). The first costs at most \(4U<64\). In the second case either sign of \(4C\) is possible, so
\[
            a+4b+4u+16c\ge64,\quad a+4b\pm4u\ge16,\quad a\ge4.
\]
Adding the first and the minus inequality gives \(2a+8b+16c\ge80\). Using \(a+4b\ge16\) gives \(\tau\ge10\), again impossible. This excludes all higher powers of two.

## 4. Exact test and its sharpness as a lattice statement

Test all seven nonempty subset sums for a half. In the free group this can be done by trying the four torsion shifts, requiring the three root differences \(X,X+N,X-N\) to be rational squares for a common shift by [split descent](cuboid_rotation_index.md#1-row-test-and-inputs). Each tested sum is nontorsion. The successful subsets, with the empty one, are the binary kernel, naturally identified with the 2-torsion of the saturation quotient. Three independent successes would give three even singles and \(\tau\ge12\). Hence the following table is exhaustive.

| Successful nonempty subsets | Index |
|---|---:|
| None | 1 |
| Three | 4 |
| One, of size two or three | 2 |
| One single \(A\), after relabeling | 4 if \(A/2+B\) or \(A/2+C\) halves, otherwise 2 |

To obtain \(A/2\) any of the rational halves after the successful torsion shift suffices. All choices give the same class modulo torsion. For \(U<8\) skip the last two tests and return 2 on the last row. The criterion can be used before deciding the rank of the full curve.

The strict 10 matters. In the standard integer lattice take \(A=(1,1,0), B=(2,-1,0), C=(0,0,1)\). The index is three at \(U=10\). For a cyclic index of four at \(U=8\) take \(A=(2,0,0), B=(-1,2,0), C=(0,0,1)\) with form \(x^2+xy+y^2+z^2\). In both examples take \(K\) given by \(x=z\bmod 2,\ y=0\bmod 2\). It contains all doubles and the signed triples, and costs at least 2 away from zero. These are abstract lattice examples only.

## 5. The two remaining prime patterns

Use the hypotheses of [the complementary rotations, §§6–7](cuboid_complement.md#6-the-only-remaining-configuration-for-the-smaller-list). Write \(B_0=\log_2 H\). There \(M>1.1206B_0\) and \(\log_2 G>.6747B_0\) from the three body scales, while \(L\le B_0\). Thus (1) holds with room to spare.

Choose one prime of exponent one in each of the four residuals \(W,r_x,r_y,r_z\) where \(r_i=i/(\gcd(i,D)\gcd(i,j)\gcd(i,k))\). They are distinct odd primes. At those four primes the first descent coordinate for subset bits \(a,b,c\) has parity vector
\[
                         (0,b+c,a+c,a+b).
\]
Indeed \([X_i]=[-Nt_i]\) and \([t_i]=[Wr_i/\epsilon_i]\) with \(\epsilon_i\) a power of two. The torsion classes can only flip all four bits together. This excludes every nonempty subset except the triple. For the triple use its translated representative in (2) with square \(X\). No nonidentity torsion shift preserves that class, and its second coordinate has nonsquare class \(W\). Therefore the shared index is one. More generally, given (1), the existence of those four distinct odd factors to odd order suffices.

For each cosine row, \(\log_2 m_i\ge.8048 B_0-3\). This is enough for the [rotation index test](cuboid_rotation_index.md#3-what-follows-across-the-rows) and for \(\log_2 m_i>2(L+1)/3+8/3\). The shift class \(d_i\) is nontrivial because the other body scales have nontrivial odd squarefree parts. Thus each cosine index is two. The edge labels are distinct by their disjoint opposite factors, all three of which are nontrivial. The large primes of the residual edges occur in none of the six gcds by §7 of the complementary rotations, so \(N\) differs from every edge label. The four groups therefore form a direct sum. The quotient of the saturation by the nine given points is precisely \((\mathbb Z/2)^3\).

## 6. Index bounds when the exact test fails

Return to heights in bits. Here we assume independence of the shared triple. Let \(P\) be the odd part of the product of all six pairwise gcds of the four core lengths, and let \(I\) be the shared index. We first show
\[
       2\tau\le3L-\log_2P+5/3,\qquad
       27 I^2\delta^3\le2\tau^3,                                      \tag{3}
\]
where \(\delta\) is the minimum nonzero height in the saturation.

For the first inequality use (2). For an odd prime dividing \(\gcd(i,j)\) to exponent \(b\), the body is a unit. Each of edges \(i,j\) contributes its entire valuation to one of \(d,e\), since just one of the two shifts of its opposite face is divisible by that prime. For exactly two of the four sign choices those contributions go to opposite sides, giving \(p^b\mid d,e\). Then at least \(p^{2b}\) cancels in (2). The three edge gcds are pairwise coprime. Over the four signs the mean logarithmic cancellation is at least \(\log_2(P/G)\). The mean of \(s^2\) is \(2D^2\). Use concavity of log on the unreduced numerators \(Ws^2\), subtract the cancellation and add \(2/3\). This proves the first inequality.

Here is a short determinant argument for the second. Normalize the minimum squared length to one, take a shortest primitive vector, project perpendicular to it and take a reduced basis of the projected lattice. Let its squared lengths be \(b\le c\) and dot product \(0\le w\le b/2\). Lift the two vectors to have first coordinates \(x,y\) of absolute values at most \(1/2\) along the shortest vector. Then \(b\ge3/4\). The determinant of the height matrix of the saturation in these units is \(bc-w^2\), at least \(3bc/4>1/2\) if \(c\ge15/16\).

Otherwise put \(s=\sqrt{1-b},t=\sqrt{1-c}\), both in \([1/4,1/2]\). We have \(|x|\ge s,\ |y|\ge t\). The distance of \(x-y\) to the nearest integer is at most \(1-s-t\), by comparing their absolute values for the same sign and subtracting their sum from 1 for opposite signs. Thus \(1\le b+c-2w+(1-s-t)^2\). This gives \(w\le(1-s)(1-t)\) and
\[
        bc-w^2\ge2(1-s)(1-t)(s+t)\ge1/2 .
\]
For the last step use \((1-s)(1-t)\ge3/4-(s+t)/2\) and \(1/2\le s+t\le1\). Restoring units, the determinant of the given triple is at least \(I^2\delta^3/2\), and at most \((\tau/3)^3\). This gives (3).

**All heights.** Since \(\tau\le3(L+1)/2\), an index \(I\ge257\) forces \(\delta<(L+1)/64.1\) by (3). Use [the short-point list, §1](cuboid_short_lattice.md#1-counting-labels-from-short-points) with real parameter \(J=64.1\) for this test. Explicitly enumerate reduced normalized abscissas of height at most \(2H^{2/J}\), then their labels. There are at most \(8H^{4/J}\) such signed pairs and each label is at most \(16H^{8/J}\le H\). The same packing and decoding give at most \(48H^{4/J}\exp(518\ln H/\ln\ln H)\) records. This is below \(H^{1/16}\) for \(\ln\ln H\ge10^7\). This bounds the count, with no corresponding runtime assertion.

**Large bodies with extra inputs.** Apply [the number field estimates, §4](cuboid_shared_abc.md#4-adding-the-six-estimates) for \(q=144,1024\). As in that note write \(T_0(a)=a,\ T_{k+1}(a)=2^{T_k(a)}\). Use \(\delta\ge\alpha\) in (3).

| Starting at \(D\) | \(\log_2 P/L\) exceeds | \(M/L\) exceeds | \(\tau/\alpha\) below | \(I\) at most |
|---|---:|---:|---:|---:|
| \(T_3(9437186)\) | .972 | .12444 | 65.2 | 143 |
| \(T_3(67108866)\) | .996 | .16075 | 49.9 | 95 |

The limiting lower coefficients for the two logarithms are 1 and \(1/6\). Thus eventually \(\tau/\alpha<48.05\), giving \(I\le90\). These bounds use the number field inequality and the written estimates transferring it to the labels. They do not require the plane height theorem if independence is assumed. If using that theorem and the classification as in §6 of the shared label note, the independence assumption also follows there. When \(N=m_i\), these indices concern only the three shared points inside their own rational span.

## 7. Checks and limits

The [Lean module](../CuboidSharedIndex.lean) builds 36 declarations with axiom reports. It checks the numerical thresholds, sum of squares, weight identity and bounds including the small residue tables, the two order-seven sums, group and cost implications for quarters and eighths, residual parity, the two projected determinant estimates and terminal index inequalities. The passage from cuboid arithmetic to heights, use of descent, assembly of the averaging argument over arbitrary prime orders, lattice reduction and counting are written parts. The end-to-end cuboid statements have not been formalized.

The [Z840 replay](cuboid_shared_index_receipt.txt) verified the hashes of the listed earlier modules, rebuilt the shared index and quotient grid targets, and reran the quotient grid and rotation controls. New [Sage checks](cuboid_shared_index.py) verified the four signed abscissas in 98 quadratic controls with one irrational face. They also tested the division procedure on five triples constructed from points on \(E_{1254}\), independently detected modulo doubles. Those triples test group arithmetic only.

An independent exact rational linear program minimized the largest signed cost over six Gram entries using necessary lattice inequalities on representatives in the unit cube. It omitted positive definiteness, so its minima give lower bounds. Up to permutations, signs and choice of generator, it checked the cyclic directions of orders \(2,3,4,5,7,8,11,13,17,19,23\). At order four only \((0,1,2)\) fell below 10. The minima were 10 at orders 3, 5, 7 and 13 at order 8. These finite checks supplement the proof for arbitrary primes.

The new Sage run used 16.63 seconds wall, 25.16 seconds user CPU, 0.30 seconds system CPU and 225,764 KiB peak resident memory, excluding Lean and the earlier controls. No new large rank run or cuboid search was made. No extrapolation of search throughput is used.
