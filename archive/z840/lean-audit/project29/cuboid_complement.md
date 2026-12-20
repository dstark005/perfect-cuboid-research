# A second pair of rotations cuts the simultaneous search

**Further bound.** The [determinant modulo a quadratic relation](../../../../research/cuboid_quotient_grid.md) gives an unrestricted \(H^{.558+180/\ell}\) estimate. It counts both configurations of the shared class, leaving open whether either can actually occur.

17 December 2026 (Central time) · [Lean](../../../../CuboidComplement.lean) · [Exact checks](../../../../research/cuboid_complement.py) · [Runner](../../../../research/cuboid_complement_run.sh) · [Z840 receipt](../../../../research/cuboid_complement_receipt.txt)

**Results for review.** Take an integer cap \(H\) on the primitive body diagonal \(D\), and put \(L=\ln H,\ \ell=\ln L,\ Z=H^{1/\ell}\). The new arithmetic observation works at every height. In each row it produces two primitive pairs with label given by a **sum** of squares in the last factor. Both square divisors carry the entire common scale \(\gcd(x,D)\). In the earlier rotations both carried the opposite gcd \(\gcd(y,z)\).

For \(\ell\ge10^7\), the following are bounds on records for the [two decoders](../../../../research/cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules). They include cases with all three cosine pairs independent.

* **Every box** is covered by at most \(H^{0.5604+57/\ell}\) projected records. This improves the [previous unrestricted estimate](../../../../research/cuboid_conic_count.md) by a factor \(H^{1/10000}\) at fixed \(H\). The change here is a determinant calculation.
* A smaller list of at most \(H^{0.5603+60/\ell}\) records covers every box **except possibly** the configuration in §§6–7. In particular it covers the entire region where all three cosine labels are at most \(H^{1.1206}\). The second pair of rotations is needed to establish this conclusion. It removes the case with six large edge-gcd primes from the list of exceptions.

The remaining configuration needs at least four distinct primes exceeding \(H^{0.1434}\) in the body, and four more exceeding \(H^{0.1455}\) in pairwise edge gcds. Section 7 shows that the shared squarefree class has **exactly seven or eight** primes above \(H^{.1434}\). Two specific edge labels must be small relative to the other edge label and the shared label. The proof restricts what could lie outside the smaller list. It does not exclude such boxes or put a lower bound on their number.

The global height ceiling is conditional and is unnecessary here. Neither list is practical at the proposed ceiling. The statements give upper bounds for projected rows, with no runtime estimate for finding them. Dependence and the target \(1/16\) remain open under the inputs used here.

## 1. A change of the four length combinations

Write \(x,y,z\) for positive primitive edges and \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Then \(D^2=g^2+y^2=k^2+z^2\). Let
\[
 C=gk+yz,\qquad V=gk-yz,\qquad m_x=\operatorname{sf}(C)=\operatorname{sf}(V).
\]
Here \(CV=x^2D^2\), and sf denotes the positive squarefree representative. In lowest terms take
\[
                   r/w=(g+z)/(k+y),\qquad t/s=(g-z)/(k+y).
\]
Since the products of opposite shifts equal \(x^2\), we have
\[
 (g+z,g-z,k+y,k-y)=\lambda(rs,wt,ws,rt),\qquad \lambda\in\{1,2\}.
\]
The four products on the right have joint gcd one. The multiplier is therefore the gcd of the four shifts, dividing \(2g,2k,2y,2z\), hence dividing 2 by primitivity and \(g^2=x^2+z^2\). Direct multiplication gives
\[
 x^2=\lambda^2rwst,\quad 4D^2=\lambda^2(r^2+w^2)(s^2+t^2),\quad
 2V=\lambda^2(r^2+w^2)st,\quad 2C=\lambda^2(s^2+t^2)rw.                \tag{1}
\]
For either pair \((a,b)=(r,w),(s,t)\) put
\[
 n=a^2+b^2,\quad M=\operatorname{sf}(abn),\quad abn=M J_+^2 .
\]
Equation (1) implies
\[
                  M=\operatorname{sf}(2m_x),\quad
                  \boxed{m_x=\operatorname{sf}(2ab(a^2+b^2))}.          \tag{2}
\]
In particular these pairs generate the same label used by the existing edge decoder after the indicated power of two correction. We do not use them as abscissas on the original negative-sign elliptic curve.

**Common scale.** Put \(u_x=\gcd(x,D)\). The primitive body is odd. We claim
\[
                     u_x\mid J_+\quad\text{for both pairs}.            \tag{3}
\]
At a prime \(p\mid u_x\) the other two edges are units since no prime divides three core lengths. Thus \(g,k\) are units too. Exactly one of \(g\pm z\), and exactly one of \(k\pm y\), has positive valuation. The two positive valuations are both \(2\nu_p(x)\). In the four products of (1) those two slots intersect in just one coordinate among \(r,w,s,t\). This coordinate has valuation \(2\nu_p(x)\) and the other three have valuation zero. Its own pair norm is a unit, so the other pair norm has valuation \(2\nu_p(D)\) by (1). Hence the two \(J_+\) valuations are precisely \(\nu_p(x),\nu_p(D)\) in some order. Only this divisibility is needed. No reverse inclusion is assumed at primes outside the common scale.

## 2. An elementary cover using any divisor of the scale

Take the shorter pair in (1), so \(n\le2D\). Put \(\rho=ab/n\). The product of the two such ratios is \(x^2/(4D^2)\), and each is at most \(1/2\). Thus
\[
              x^2/(2D^2)\le\rho\le1/2,\qquad J_+=n\sqrt{\rho/M}.       \tag{4}
\]
For any \(B\ge1\) we can cover all labels having an integer \(q\mid J_+\) with \(n/B\le q\le B\), using at most \(O(B(1+\ln(2H))^5)\) generating pairs for \(B\le H\). This also gives a finite procedure for an arbitrary supplied height cap. This count itself works for either pair, regardless of its norm, since the hypotheses give \(n\le Bq\).

Indeed the three forms \(a,b,n\) are pairwise coprime. Allocate \(q=q_1q_2q_3\) to their square divisors. The first two conditions are \(q_1^2\mid a,\ q_2^2\mid b\). The third fixes \(a/b\) to a root of \(-1\bmod q_3^2\). The norm of a primitive pair is never divisible by four, so \(q_3\) is odd. There are at most \(2^{\omega(q_3)}\le\tau(q_3)\) root choices by simple lifting and CRT. For fixed data the determinant between distinct primitive pairs is nonzero and divisible by \(q^2\). All pairs have \(a,b\le\sqrt{Bq}\). Order each by its larger coordinate, keeping track of the orientation. The slope gap is at least \(q/B\), giving at most \(2(1+B/q)\le4B/q\) pairs. Summing reciprocals over the three factors, with the third weighted by \(\tau\), costs at most \(4B(1+\ln B)^4\). One may generate the allowed slopes by the corresponding planar congruence lattices.

In particular, putting \(q=J_+/e\), every divisor \(e\mid u_x\) satisfying
\[
                 \frac{\sqrt2 D}{\sqrt M}\le B e,\qquad
                 \frac{\sqrt{2M}D e}{x}\le B                              \tag{5}
\]
suffices by (3) and (4). This all-height test does not require knowing \(e\) in advance.

## 3. The unrestricted estimate and the parameters of the smaller count

Use the [conic and determinant proof](../../../../research/cuboid_conic_count.md) with the changes below. Denote the old four forms by \(r,w,r+w,r-w\), their square roots after removing squarefree parts by \(d_i\), their product by \(J\), and the product of the largest three by \(J_3\). Set
\[
 B=H^\beta,\quad A=H^{2\sigma-\beta},\quad
 \theta=2\beta-2\sigma,\quad X_0=\sigma-2\theta .
\]
We apply the estimates on \(r\le2H^\sigma\), to labels at most \(B^2\). The elementary arguments cost \(O(B(1+L)^5)\) when \(J\le4B\) or **any divisor** of \(J\) is in \([A,B]\). For the latter, allocate the divisor to the four factors and use the same determinant gap as in (2) of the [opposite-gcd count](cuboid_opposite.md#2-covering-all-large-products-of-gcds). Also count \(A\le J_3\le H^\sigma\) this way. For \(J_3\ge H^\sigma\) use the [three-coordinate conic count](../../../../research/cuboid_conic_count.md#2-all-triples-past-the-square-root) with \(H^{2\sigma}\) in place of \(H\). Its cost \(O(H^\sigma(1+L)^5)\) fits. This leaves \(J>4B,\ J_3<A\).

Use dyadic \(RB\le J<2RB\). For the first line below the range of \(R\) covers everything by \(J\le J_3^{4/3}\). For the second, keep \(J\le H^{0.5854}\) for this step. The largest root is in the modulus pair. Intervals have length \(RI\), with \(I=\lceil H^\iota\rceil\).

| Use | \(\beta\) | \(\sigma\) | \(\theta\) | \(X_0\) | upper exponent of \(R\) | \(\iota\) |
|---|---:|---:|---:|---:|---:|---:|
| Full | .5604 | .5000 | .1208 | .2584 | .025734 | .010016 |
| Smaller list | .5603 | .5001 | .1204 | .2593 | .025100 | .009840 |

As in [§§3–4 of the previous proof](../../../../research/cuboid_conic_count.md#3-the-remaining-four-roots), write \(d,e\) for the squares of the two roots used as moduli, \(D'= \log_2(de)\), \(x_0,y_0\) for the binary logs of the two coefficient bounds, \(U=\log_2 H,\ v=\log_2 R,\ w_0=U/\ell,\ T=1+v+\iota U\). Every root exceeds \(RH^\theta\) by \(J/J_3\). Thus \(x_0\le4+X_0U-2v,\ x_0+y_0-D'\le8-\theta U-2v\). In the first determinant use the columns
\[
   x^j y^{2000-j}t^i,\qquad 0\le j\le2000,\quad 0\le i<2860+2j.
\]
Here \(x,y\) stand only for coefficients on this grid. The triangular substitutions work as before, and the sum of the removable orders at \(j\) is \(j(2859+j)\). There are 9,724,860 columns. The vanishing inequalities are
\[
\begin{aligned}
233396640+11060194000x_0+8389526000y_0+24961881370T&<8389526000D',\\
29+7x_0+5y_0+31T&<5D'+66\iota U.
\end{aligned}
\]
The first factorial is covered by \(24\cdot9724860\). The second line is the earlier locally lifted 12-column determinant. It applies also to irreducible factors linear in the ratio with offset degree above six. For either table row the first relation has bidegrees at most \(6859,2000\), and the full rectangle has fewer than 14 million entries per row. Entries after clearing denominators are below \(H^{1000}\). Thus the coefficient bound by minors is below \(H^{20000000000}\). The nonzero derivative integer in the local argument is below \(H^{20000002000}\), so the same prime-product bound through \(L^2\) suffices. The change in fixed counts of factors, groups and resultant degrees fits in \(IZ\) per discarded factor and \(IZ^{43}\) total exceptions per long interval.

The surviving graph degrees are still at most six. The coefficient bound \(13! H^{13\cdot0.26} R^{42}<H^{9/2}\) and the divisor loss \(Z^{40}\) remain valid. Use the [two coefficients and harmonic count](../../../../research/cuboid_conic_count.md#5-small-graphs-shorter-divisor-estimate) without change. In the zero-quotient second direction the bounds now satisfy
\[
 x_2\le4+X_0 U-2v+128w_0,\qquad x_2+y_2-D'\le8-2\theta U+256w_0 .
\]
Use **ten** columns, \(yt^i\) for \(0\le i<4\) and \(xt^i\) for \(0\le i<6\). Their determinant has divisor \((de)^4\), with
\[
                         22+6x_2+4y_2+21v<4D'.
\]
There is no prime-power lifting in this second direction. The terminal bounds still hold since \(d\ge H^{\beta/2},\ e>H^{2\theta}\) and
\(32H^{X_0}Z^{256}<d,\ 32H^{X_0-\theta}Z^{256}<e\).
The [final position summation](../../../../research/cuboid_conic_count.md#6-counting-positions) costs at most \(BZ^{44}\) generating pairs in either specified range.

For the first line take just labels \(\le H\) with the earlier coverage by the shorter ordinary rotation or the shared parameter. The [packing estimate](../../../../research/cuboid_conic_count.md#7-packing-and-verification) gives at most \(Z^6\) normalized abscissas per label. Thus \(6BZ^{44+12}\le BZ^{57}\) as asserted.

## 4. Consequences of missing the smaller list

For the rest take \(b=.5603,\ B=H^b,\ \sigma=.5001,\ A=H^{.4399}\). Call an edge low if \(m_i\le B^2\), and high otherwise. Write
\[
 g_{ij}=\gcd(i,j),\quad u_i=\gcd(i,D),\quad A_i=u_i g_{jk},\quad
 P=A_xA_yA_z,\quad U_i=\operatorname{sf}(u_i),\quad
 G_{ij}=\operatorname{sf}(\operatorname{odd}(g_{ij})).
\]
Use both decoders and project the labels from the smaller table line, the positive-form count in §2, and the following preliminary covers. Drop labels above \(B^2\) after converting to the decoder label. For all the labels retained, the previous packing proof gives \(Z^7\) abscissas. In its notation \(\rho=\ln m/L\le1.13\), so one can use \(\ln16+\frac12\ln(1/\rho)\) for the log of the ball ratio and \(\rho\ln(1/\rho)\le1-\rho\). Class 1 has no eligible points. All the covers together use at most \(BZ^{45}\) labels and \(6BZ^{45+14}\le BZ^{60}\) projections, including the following costs.

1. Include \(P\ge H^{2-b}\) by the [shared-root count](cuboid_opposite.md#2-covering-all-large-products-of-gcds) at \(\gamma=b\). If \(A_i\le B\), the denominator squared is at most \(A_iB\) and \(A_i\) divides the shared root product, so the divisor count applies. Otherwise the squared denominators are at most \(H^{2-2b}\) and \(N\le H^{4-6b}/2\). Use the full count of §3 on the cap \(\lceil H^{2-2b}\rceil\) for generating slopes. The leading cost exponent is \(.5604(2-2b)<b\). In the first case \(2NP^2\le H^4\) gives \(N\le B^2\).
2. A low row has two [ordinary rotations](../../../../research/cuboid_seven_cover.md#2-a-short-pair-with-the-right-square-class) whose larger coordinates multiply to at most \(\sqrt8 H\). If either is at most \(2H^{.4999}\), include that label by the full slope count scaled to \(H^{.9998}\). The leading exponent is \(.5604\cdot.9998=.56028792<b\). This uses the slope count before packing. For labels above \(H^{.9998}\) through \(B^2\), the product of roots is at most \(16H^{.4999}<4B\), covered directly. The scaled estimates only require the logarithm of the logarithm to exceed \(10^6\) in the determinant and packing inequalities, and their \(Z^{44}\) loss at the smaller cap is at most the original \(Z^{44}\).
3. If row \(i\) is high then \(t_i=iD/(f_j f_k+jk)\) in lowest terms has denominator \(\le H/\sqrt{m_i}<H^{1-b}\). Its four forms give the shared class \(N=\operatorname{sf}(2xyzD)\). When \(N\le B^2\) include this label by the elementary and conic estimates with \(\sigma'=1-b\). Indeed \(J>4B\) implies \(J_3\ge J^{3/4}>H^{2\sigma'-b}\). Thus a high row outside the list requires \(N>B^2\).

Outside these covers both larger coordinates on every low row are between \(2H^{.4999}\) and \(2H^{.5001}\). For both rotations, \(J>H^{.5854}\), \(J_3<A\), with no divisor in \([A,B]\). Also include any such rotation with \(\min(w,r-w)\le H^{.499}\). Its slope is within \(H^{-.0009}\) of an endpoint, and \(J_3>H^{.43905}\). The cost for prescribed triple is \(\le1+4H^{1.0002-.0009}/J_3^2\le5B/J_3\), so the summed cost is \(O(B(1+L)^3)\). All four forms now exceed \(H^{.499}\).

Call a prime large in the ordinary rotations if it exceeds \(H^{.1455}\). Each root \(d_i\) exceeds \(J/A>H^{.1455}\) and is below \(A/(J/A)^2<H^{.1489}\). No divisor of \(J\) is in \([J/B,J/A]\) by complements. Since \((J/B)^2<J/A\), all primes below \(J/B\) together have product below \(J/B\), counting multiplicity. Otherwise multiply successively up to the first crossing. Each root therefore has exactly one large prime, with no repetition in the rotation, and all remaining factors have product below \(A^4/J^3<H^{.0034}\). In the four forms \(a_i d_i^2\) this gives
\[
 H^{.2012}<a_i\le4H^{.2091},\qquad
 H^{.8048}/4<m_i\le256H^{.8296}.                                      \tag{6}
\]
The upper label bound uses the product of the four original forms divided by \(J^2\). The lower allows both sum and difference to have even squarefree part.

Since \(\prod m_i\le2P^2<2H^{2.8794}\), at least two rows must be low. Three high rows would violate the bound, and two high labels and one low would already cost \(H^{2(1.1206)+.8048}/4\). Each edge occurs as a side in a low row, and the product of the four slots on that side is its square up to a factor between \(1/4\) and 4. Consequently **each edge exceeds \(H^{.998}/2\)**.

## 5. The two gaps act on different gcds

Retain the [slot allocation](cuboid_opposite.md#4-how-each-side-splits-across-two-rotations). On side \(z\) of a low row \(x\), the four odd squarefree coefficients, in appropriate slot order, are
\[
          U_1G_1,\ U_2G_2,\ U_2G_1,\ U_1G_2,\quad
               U_1U_2=U_z,\quad G_1G_2=G_{xz}.
\]
This follows by taking opposite minima in the four shift products. The product of the odd parts of the four roots on that side is \(\operatorname{odd}(z)/(U_zG_{xz})\). The opposite edge gcd \(\operatorname{odd}(g_{yz})\) divides **both** products \(J\) on the row. Its primes have their two edge valuations doubled in slots of different rotations, since an odd prime cannot divide two forms of one rotation. Thus its large primes occur to exponent one in the two edges, and its part below the large-prime threshold has product \(<H^{.0034}\).

Suppose \(x,y\) are low. Counting large primes of \(z\) with multiplicity from those two rows gives
\(\Omega_*(U_z)+\Omega_*(G_{xz})+4=\Omega_*(U_z)+\Omega_*(G_{yz})+4\).
The common gcd count is at most two by (6). If it is one, one \(G\) piece is at least \(H^{.1455}\) and the other at most \(H^{.0034}\). The larger occurs with both \(U\) pieces, so the smaller gives a coefficient at most \(8H^{.2091-.1455+.0034}\), contradicting (6). If the count is zero and \(z\) high, \(m_z\le2 U_xU_yG_{xz}G_{yz}\le2H^{1.0068}\), impossible. If all rows are low the three counts agree. Count zero then gives \(U_i\ge H^{.4024-.0034}/4\) on every side by (6), impossible since \(\prod U_i\mid D\).

Thus \(G_{xz},G_{yz}\) each contain two large primes, one per piece. Both full odd gcds are between \(H^{.2910}\) and \(H^{.3012}\), by the two prime bounds and the small remainder. Since \(U_zG_{xz}\ge H^{.4024}/4\) and each \(U\) piece is at most \(4H^{.2091-.1455}\), we obtain
\[
                         H^{.1011}<U_z<H^{.1273}.                     \tag{7}
\]

**The new gap.** For each low row, take the shorter positive-form pair of §2. By (4), (6), and the lower bound just proved on every edge,
\[
 \rho>H^{-.004}/8,\qquad H^{.8048}/8<M\le512H^{.8296},\qquad
       J_+/B < H^{.0374},\qquad J_+B/n>H^{.1434}.
\]
Indeed \(J_+\le4H^{.5976}\) and \(J_+B/n\ge H^{.1435}/64\). If \(e\mid u_i\) belongs to the interval
\[
                        [H^{.0374},H^{.1434}],                       \tag{8}
\]
then \(q=J_+/e\) is an integer in \([n/B,B]\) and §2 covers its label. Thus outside the smaller list **no divisor of \(u_i\)** is in (8) for any low row. This is about the whole scale and allows composite divisors.

If \(z\) were low, \(U_z\mid u_z\) and (7) would violate (8). This removes the entire three-low configuration from the exceptional set. It uses the row with the common side as an edge in its own right.

## 6. The only remaining configuration for the smaller list

After permuting edges, the following simultaneous conditions are necessary outside the list.

* \(m_x,m_y\) satisfy (6), while \(m_z,N>H^{1.1206}\), and \(P<H^{1.4397}\).
* Each of \(g_{xz},g_{yz}\) has exactly two primes between \(H^{.1455}\) and \(H^{.1489}\), with exponent one in both edges. Their small odd remainders are below \(H^{.0034}\). The four primes are distinct. The third body scale has (7).
* Each of \(U_x,U_y\) has exactly two primes above \(H^{.1434}\). These four further distinct primes divide the body and are \(1\bmod 4\). Each occurs to exponent one in the corresponding **gcd**. The residual body \(D/(u_xu_yu_z)\) is below \(H^{.3253}\).
* \(H^{.0584}<G_{xy}<H^{.1315}\). The full \(g_{xy}\) has no prime above \(H^{.1455}\).

Here are the remaining verifications. Write \(a=G_{xy}, b'=G_{xz}, c'=G_{yz}\). Both \(U_x a,U_y a\) lie between \(H^{.4024}/4\) and \(16H^{.4182}\) by the slot products. Since \(m_z\le2U_xU_y b'c'\) and \(b',c'<H^{.3012}\), we obtain \(a<H^{.1592}\). Each of the two pieces of \(U_x\) in the low \(y\) row exceeds \(H^{.2012}/(2a)>H^{.0374}\) and is at most \(4H^{.2091}\). Apply (8). Each piece must have a prime above \(H^{.1434}\), since products of smaller primes could not cross the gap. There can be only one in each piece. The same applies to \(U_y\). The body primes are split since the other two edges are units whose squared sum vanishes modulo each prime.

Now \(U_x,U_y>H^{.2868}\), giving \(a<H^{.1315}\) and the residual body estimate. Also \(P\ge (U_xa)(U_ya)(U_z b')c'/a\) gives \(a>H^{.0584}\). If any of the four body primes had exponent greater than one in its gcd, the exponent would be at least three by squarefree parity. This would add a factor \(>H^{.2868}\) to \(U_xU_yU_zab'c'\), whose exponent already exceeds \(.6747+.0584+.582\). This contradicts the bound on \(P\). Finally \(P\ge m_z U_z g_{xy}/2\) gives \(g_{xy}\le 2H^{.2180}\). A prime above \(H^{.1455}\) there could only occur once and would appear in \(a\), a contradiction.

## 7. The shared class has exactly seven or eight large primes

In this section only, count primes above \(H^{.1434}\). Set
\[
       W=\frac{D}{u_xu_yu_z},\quad r_i=\frac{i}{u_i g_{ij}g_{ik}}.
\]
The six gcds are pairwise coprime. The four residual numbers \(W,r_x,r_y,r_z\) are pairwise coprime too, since each common minimum was removed. They may have factors in common with the six gcds.

**Claim.** Outside the smaller list each \(r_i\) has exactly two primes above the threshold, both in \((H^{.1455},H^{.1489})\), occurring once. The integer \(W\) has one or two, also occurring once. Consequently \(N=\operatorname{sf}(2Wr_xr_yr_z)\) has exactly seven or eight. In the seven-prime case the sole large prime in \(W\) exceeds \(H^{.1886}\). On **each** low row both large common body primes have to go to the same norm, opposite the prime from \(W\).

### Both positive pairs are constrained

Use a low row \(x\), and write \(n_1=r^2+w^2,\ n_2=s^2+t^2,\ h_i^2=n_i/\operatorname{sf}(n_i)\) in (1). Then
\[
 \operatorname{odd}(\gcd(n_1,n_2))=u_yu_z,\qquad
 \operatorname{odd}(\operatorname{sf}(n_i))=U_yU_z,\qquad
 h_1 h_2=\frac D{U_yU_z}.                                               \tag{9}
\]
Indeed an odd prime dividing both norms divides \(D\) and all four coordinates are units there by primitivity of the pairs. By (1) it divides both \(C,V\), hence \(yz\). Conversely at \(p\mid u_y\) the other edges \(x,z\) and the four coordinates are units. The two norm valuations are those of \(C,V\) in some order. Their minimum is
\(\min(\nu_p(gk),\nu_p(yz))=\min(\nu_p(g),\nu_p(y))=\nu_p(u_y)\)
since \(k^2=D^2-z^2,\ g^2+y^2=D^2\). The same argument with \(y,z\) exchanged deals with \(u_z\). Their sum at every odd prime is \(2\nu_p(D)\), so the parities agree with that of the minimum. At 2 both roots are odd by primitivity, proving (9).

In the ordinary rotation at least three of the forms exceed \(H^{.4999}\) since \(r>2H^{.4999}\) there. The fourth exceeds \(H^{.499}\). Thus the positive label satisfies \(M\ge H^{1.9987}/(8A^{8/3})>H^{.8255}\) by \(J_3<A\). For **either** positive pair \(J_+B/n>H^{.1434}\), as in §5. Therefore \(J_+>B\) or §2 applies with \(q=J_+\). From \(J_+\le n/\sqrt M\) and \(n_1 n_2\le4H^2\) we get
\[
 H^{.9730}<n_i<H^{1.0271},\qquad J_+/B<H^{.0541}.
\]
The same cover with \(q=J_+/e\) now excludes any divisor \(e\) of **either** \(J_+\) in \([H^{.0541},H^{.1434}]\). Since \(2(.0541)<.1434\), all factors at or below the prime threshold in each \(J_+\) together have product below \(H^{.0541}\). This applies in particular to each \(h_i\).

By §6, \(H^{.2868}<U_y<H^{.3599}\) and (7) holds for \(U_z\). Using (9) gives
\[
                     H^{.2427}<h_i<H^{.3200}.                          \tag{10}
\]
Each large prime in \(U_x\) is below \(H^{.1840}\). Indeed in the ordinary low row \(y\), the two pieces of \(G_{xy}\) have ratio at most \(8H^{.0079}\) in either order since each occurs with the same \(U_x\) piece. Their product exceeds \(H^{.0584}\), so each exceeds \(H^{.0252}\). Divide the upper coefficient bound in (6) by this. The argument also gives the same large-prime bound for \(U_y\).

### The three residual edges

For any low row \(i\) and side \(j\), the product of its four odd roots on that side equals
\[
       \frac{\operatorname{odd}(j)}{U_j G_{ij}}
       =\frac{u_j}{U_j}\frac{\operatorname{odd}(g_{ij})}{G_{ij}}
          \operatorname{odd}(g_{jk})\operatorname{odd}(r_j).
\]
The two square quotients have no large prime. In fact the product of all six odd square quotients is at most \(P/(U_x U_y U_z a b' c')<H^{.1246}\) by §6, even allowing the power of two in \(P\). The left side has four large primes counted with multiplicity by §4. The opposite gcd has two by §5. This proves the count two for \(r_j\) and the narrower range of its primes.

These two primes occur once each. For \(j=z\), a large prime of \(r_z\) cannot divide \(u_z\) by (7) and the square quotient bound, or either incident gcd by §5. The two complementary products of \(z^2\) in the ordinary slot calculation each have a unit entry at this prime. Only one of the four slots can therefore be divisible by it, with valuation \(2\nu_p(z)\). Its root has large-prime valuation one. For \(j=x\) or \(y\) a large residual prime cannot divide either incident gcd by §§5–6 (the small \(G_{xy}\) and the square quotient suffice). In the positive rotation for that edge the complementary products in (1) then have a unit entry on each side, so a single coordinate has valuation \(2\nu_p(j)\). Its size is below \(H^{1.0271/2}\), less than the fourth power of the prime. Thus \(\nu_p(j)=1\), also excluding overlap with \(u_j\).

### How the remaining body primes are allocated

Each \(r_i\le4H^{.3066}\) by the lower bounds \(U_x a,U_y a,U_z b'>H^{.4024}/4\) and the other incident gcd exceeding \(H^{.2910}\). Hence \(N>H^{1.1206}\) gives \(\operatorname{sf}(W)>H^{.2007}\). Since \(W<H^{.3253}\), it has at most two large primes counted with multiplicity. A repeated large prime is impossible by the bound on \(W/\operatorname{sf}(W)\).

On low row \(x\), (9) reads \(h_1 h_2=u_x (u_y/U_y)(u_z/U_z)W\). The large factors come precisely from the two primes of \(U_x\) and those of \(W\), counting contributions separately even if a prime divides both. Each norm root takes at most two by (10). A root taking no large prime from \(W\) must take **both** from \(U_x\), since \(.1840+.0541<.2427\). This proves that \(W\) supplies at least one. If it supplies two, each norm root takes two large factors in total. If it supplies one, the opposite root takes both common factors and the root with the \(W\) prime takes no other large factor. That prime exceeds \(H^{.2427-.0541}=H^{.1886}\). The same alternatives apply on row \(y\), with the **same** \(W\).

For example, in the seven-prime case put \(F_x\) equal to the product of the two large primes of \(U_x\). Then \(F_x^2\) divides either the reduced numerator or the reduced denominator of \(t_x=xD/C_x\), and the large prime of \(W\) divides the other. At each common prime the linear coordinate and opposite norm in §1 contribute to the same one of \(C,V\) in (1), with the other a unit. Both common primes chose the same norm. The \(W\) prime exceeds the bound for common primes so divides neither \(x\) nor the other two edges, and contributes to the other member through its norm. Use \(t_x^2=V/C\). This gives the corresponding paired restriction on \(t_y\) as well.

## 8. Checks and limits

[Lean](../../../../CuboidComplement.lean) checks the slots and label identity, valuation implication at the common scale, the ratio and divisor gap, the three-low contradiction from its inequalities, the residual numerical bounds, norm valuation parity, conditional prime allocations, the determinant profiles, ten-column divisibility and the strict logarithmic margins. It imports the earlier determinant and opposite-gcd modules. The translation from the seven lengths to the hypotheses, analytic counts, congruence allocations, height packing and full implication are written proof steps. These results have not been checked end to end in Lean.

The [Z840 replay](../../../../research/cuboid_complement_receipt.txt) built 33 declarations with the listed axioms, checked 392 orientations of the new pairs from 98 archived two-face controls, 6,698 nonzero direction determinants and 24 nonzero ten-column determinants. The controls check the common-scale divisibility in reduced fractions and the five possible ordered count patterns in §7. The 9,724,860 columns were summed by degree without building the large matrix. The arithmetic checks took 1.79 seconds wall, 1.77 user, 0.02 system and 27,944 KiB peak RSS excluding Lean. They include no new cuboid search or rank run. The controls each lack a face and do not measure the prevalence of the remaining configuration.
