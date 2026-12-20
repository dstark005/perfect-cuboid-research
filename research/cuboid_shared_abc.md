# A lower bound for the shared elliptic label from six pairs of lengths

**Follow-up.** In the small edge label case of §5 the [two other saturation indices](cuboid_rotation_index.md#3-what-follows-across-the-rows) can be read from their shift classes alone. If both are four, the odd row necessarily exhibits the local obstruction to choosing a common torsion shift.

17 December 2026 · [Lean](../CuboidSharedABC.lean) · [Sage](cuboid_shared_abc.py) · [Z840 runner](cuboid_shared_abc_run.sh) · [receipt](cuboid_shared_abc_receipt.txt)

**Proposal for independent review.** This argument applies to every primitive positive perfect cuboid in the indicated height range. It includes three independent cosine pairs. It uses the explicit number field inequality from the [Gaussian calculation](cuboid_gaussian_abc.md#2-the-explicit-input-and-its-cost). It needs no proposed upper bound for the body. The statements about nine and eleven independent points also use the separate plane height and classification inputs in §6.

For edges \(x,y,z\), body \(D\), put \(N=\operatorname{sf}(2xyzD)\), the squarefree label of the shared curve \(E_N:Y^2=X^3-N^2X\). Set \(T_0(a)=a,\ T_{i+1}(a)=2^{T_i(a)}\).

| Primitive body at least | Necessary condition |
|---|---|
| \(T_3(2490370)\) | \(N>D^{1/1000}\). With the extra inputs, **all nine original points are independent** in the direct sum over the distinct labels. |
| \(T_3(9437186)\) | \(N>D^{0.124}\). No nontorsion point anywhere on the shared curve meets either fixed short-point threshold. At most one of the four curves can supply such a point. With the extra inputs the gcd triangle case requires rank at least eleven in the enlarged group. |
| \(T_3(67108866)\) | \(N>D^{0.16}\). |

For each fixed \(\varepsilon>0\) the same argument gives \(N>D^{1/6-\varepsilon}\) beyond an effective threshold. In the other direction it forces the odd product of all six gcds below \(D^{24/13+\varepsilon}\). It does not force the two incompatible inequalities that would exclude large boxes. There is no reduction here of the unrestricted search count to \(H^{1/16}\).

The reason for the new bound is local. When two lengths share a prime power, one sign in a pair of fractions gives a fourth power in the numerator of the difference from 1 after squaring. The other sign gives a large common divisor **before** reducing the fraction. These are two separate savings. Swapping the role of an edge and the body over the Gaussian field gives the result for all six pairs.

## 1. The inputs

Use logarithms in bits and write
\[
 L=\log_2 D,\quad M=\log_2 N,\quad
 G_0=\operatorname{odd}\!\prod_{\{i,j\}\subset\{x,y,z,D\}}\gcd(i,j),
 \quad G=\log_2 G_0,\quad W=\log_2\lambda,\quad
 \lambda=\operatorname{sf}(G_0).
\]
Here \(\operatorname{odd}\) removes the power of two. This \(W\) denotes a logarithm, distinct from the residual body in the shared-rank notes. No prime divides three core lengths. Thus the six gcds are pairwise coprime, and \(G_0^2N\mid xyzD\) by comparing valuations, including the available factors of two. In particular
\[
                    W\le G,\qquad 2G+M\le4L.                         \tag{1}
\]

At integer \(q\ge5\) use parameter \(j=q-2\) of [SlopeOneExplicit](https://math.mit.edu/~drew/alpoge-anon-claude/projects/13-abc-number-fields/logs/AbcInequalityRelative.lean) over \(\mathbb Q(i)\). The [AllDegrees solution](https://math.mit.edu/~drew/alpoge-anon-claude/projects/02-sharp-mordell-faltings-bmy/index.html) was [replayed on the Z840](gaussian_abc_replay.txt). For \(C_0=2^{2^{65536q}}\) and \(K=8C_0^2\), normalized log height \(h\) and log radical \(r\) of any element other than 0 and 1 satisfy
\[
                     (q-1)h\le q r + (q-1)K .                       \tag{2}
\]
The degree normalization divides log ideal norms by two. The discriminant term in natural logs is \(2^{8192q}\ln 2\), and the remaining constant is \(C_0(1+\ln2)^{2^{8192q}}\). Hence \(K\) suffices after conversion to bits. At \(D\ge T_3(65536q+2)\), \(L\ge C_0^4\ge100000K\).

A separate application at the fourth power of the stereographic parameter in [the Gaussian argument, equation (3)](cuboid_gaussian_abc.md#2-the-explicit-input-and-its-cost) gives
\[
               (q-4)L\le q W+(5q-4)+2(q-1)K.                         \tag{3}
\]
I rechecked that calculation. With \(t=U/V\) reduced in \(\mathbb Z[i]\), the height of \(t^4\) is **twice** the logarithm of the norm of \(V\). The product \(2UV(V^4-U^4)\) has norm \(\delta^6(fgk)^2\) for the three faces \(f,g,k\) and the integral stereographic scale \(\delta\). Multiplication by \(\lambda\) or \(2\lambda\) gives a Gaussian square. The product of distinct Gaussian primes therefore divides the square root. This gives twice the radical at most \(W+3L+3\log_2\delta+1\). The omitted scale term is nonnegative for \(q\ge5\).

## 2. Two fractions for each pair

Permute \((x,y,z,iD)\) into \((X,Y,Z,iD')\). Choose \(Y,Z\) to be the pair under study, with \(X\) real. Denote the other length by \(D'\) after removing the displayed \(i\). Then
\[
 X^2+Y^2+Z^2=D'^2,\quad XYZD'=xyzD,\quad
 g^2=X^2+Z^2,\quad k^2=X^2+Y^2,\quad f^2=Y^2+Z^2.
\]
All three faces are original faces times units, since the sum of all four signed squares is zero. In particular all absolute values are at most \(D\). When the target pair includes the original body, \(D'\) is imaginary. In that case one of \(g,k\) is imaginary and so is \(YZ\).

Set
\[
 C=gk+YZ,\qquad t=\frac{XD'}C,\qquad r=\frac X{D'},\qquad
 U_\pm=\frac{1\pm rt}{t\pm r}
      =\frac{D'(C\pm X^2)}{X(D'^2\pm C)}.
\]
The letter \(r\) here denotes a ratio rather than the radical in (2). We have \(t\in\mathbb Q^\times\), also in the imaginary case. Direct multiplication gives
\[
 C(gk-YZ)=X^2D'^2,\quad t^{-1}-t=\frac{2YZ}{XD'},\qquad
 t^{-1}+t=\frac{2gk}{XD'} .
\]
For the raw numerator \(A\) and denominator \(B\) in the last expression for \(U_\pm\),
\[
 AB=XD'C(g\pm k)^2,\qquad A^2-B^2=2CYZf^2.
\]
Here \(g\ne\pm k\) since \(Y^2\ne Z^2\). Two equal real edges would give an irrational face, and a real edge and an imaginary body cannot have equal squares. Thus both fractions are defined and neither square is 0 or 1. Multiplying gives the essential identity
\[
             N AB(A^2-B^2)=(2NxyzD)\,[C(g\pm k)f]^2.                 \tag{4}
\]
The right hand side is a square. Division of both coordinates by any common factor removes a fourth power. Hence if \(U_\pm=a_\pm/b_\pm\) with coprime Gaussian integers, then
\[
 F_\pm=a_\pm b_\pm(a_\pm^2-b_\pm^2),\qquad w_\pm^2=N F_\pm
\]
for Gaussian integers \(w_\pm\), by integral closure. The same **rational** \(N\) works for all twelve fractions.

## 3. One sign loses height, the other loses radical

Let \(v=\operatorname{odd}\gcd(|Y|,|Z|)\) and \(u=\operatorname{odd}\gcd(|X|,|D'|)\), and set \(a=\log_2(uv)\). Write \(t=T/S\) with coprime signed integers and \(r=A_0/B_0\) with \(A_0=X/u,\ B_0=D'/u\). These latter coordinates need not be primitive at 2. In this presentation
\[
 U_\pm=\frac{B_0S\pm A_0T}{B_0T\pm A_0S}.
\]
Let \(\delta_\pm\) be respective Gaussian gcds in this presentation. Write \(h_\pm,r_\pm\) for height and radical of \(\xi_\pm=U_\pm^2\).

Fix an odd rational prime with \(p^b\Vert v\), and **each** Gaussian place above it, normalized by \(\nu(p)=1\). Both \(r,t\) are units. Indeed \(X,D'\) are units and the identity for \(t^{-1}-t\) forces the assertion. Moreover
\[
          \nu(1-r^2)\ge2b,\qquad \nu(1-t^2)\ge2b.
\]
Exactly one of \(t+r,t-r\) is a unit. Their product is divisible by \(p^{2b}\) locally, so the other vanishes to order at least \(2b\). For the latter sign the numerator also vanishes to that order by \(1\pm rt=1-t^2+t(t\pm r)\). This proves
\[
                         v^2\mid \delta_+\delta_- .                    \tag{5}
\]
For the unit sign use
\[
              U_\pm^2-1=\frac{(1-r^2)(1-t^2)}{(t\pm r)^2}.
\]
The reduced numerator and denominator are units here and \(\nu(F_\pm)\ge4b\). Put \(n=\nu(N)\in\{0,1\}\). Then
\(\nu(w_\pm)-1\ge2b-1+n\), by integrality of \((\nu(F_\pm)+n)/2\). For either sign the product of distinct Gaussian primes \(\operatorname{Rad}(F_\pm)\) always divides \(w_\pm\). This includes the place at 2 without claiming any additional saving there. Thus for the integer
\[
 d(v)=\frac{v^2}{\operatorname{rad}(v)}\gcd(v,N)\ \ge v
\]
we have
\[
       d(v)\operatorname{Rad}(F_+)\operatorname{Rad}(F_-)
                       \ \mid\ w_+w_- .                              \tag{6}
\]
Here \(\operatorname{rad}\) denotes the ordinary product of distinct rational primes. The favorable sign may differ at conjugate primes. Taking both signs before norms avoids any choice of a rational sign.

**Height.** The gcd \(C_1=\gcd(|XD'|,2|YZ|)\) contains the four crossing gcds away from 2, so \(C_1\ge G_0/(uv)\). Reducing the difference \(t^{-1}-t\) gives \(|TS|=|XD'|/C_1\), since \(\gcd(S^2-T^2,ST)=1\). Now use the sum to obtain
\[
       T^2+S^2=2|gk|/C_1\le 2D^2 uv/G_0.
\]
Before cancellation the coordinates of each fraction are bounded by \(2(D/u)\max(|T|,|S|)\). After cancellation \(h_\pm=2\log_2\max(|a_\pm|,|b_\pm|)\), including the infinite place. Thus (5) gives
\[
                   h_++h_-\le 8L+6-2G-2a.                            \tag{7}
\]

**Radical.** For \(n_K\) the Gaussian norm, \(2r_\pm=\log_2 n_K(\operatorname{Rad}(F_\pm))\), since the coordinates are primitive. Also
\(\log_2 n_K(w_\pm)\le M+2h_\pm+1\) by \(|a_\pm^2-b_\pm^2|\le2\max(|a_\pm|,|b_\pm|)^2\). Taking norms in (6) now gives
\[
            r_++r_-\le h_++h_-+M+1-\log_2 d(v).
\]
Adding (2) at the two squared fractions and using (7) proves
\[
 q(\log_2 d(v)-M-1)\le 8L+6-2G-2a+2(q-1)K .                          \tag{8}
\]

## 4. Adding the six estimates

Each of the three opposite pairs contributes its \(a\) twice as the target ranges over the six choices. Their three values sum to \(G\). By pairwise coprimality the product of the six \(d(v)\) is \(G_0^2\gcd(G_0,N)/\operatorname{rad}(G_0)\). Thus with \(E=\log_2(G_0\gcd(G_0,N)/\operatorname{rad}(G_0))\ge0\),
\[
       q(G+E-6M-6)\le48L+36-16G+12(q-1)K .                            \tag{9}
\]
In particular (3) and (9) give
\[
 \begin{split}
 (q^2-36q-64)L\ \le\ &6q^2 M+(q+16)\big(5q-4+2(q-1)K\big)\\
                     &+q\big(6q+36+12(q-1)K\big).
 \end{split}                                                         \tag{10}
\]
For \(L\ge100000K\) define
\[
 g_q=1-\frac4q-\frac{7q-6}{100000q},\qquad
 m_q=\frac{(q+16)g_q-48-(18q+24)/100000}{6q}.
\]
Then \(G/L\ge W/L\ge g_q\) and \(M/L\ge m_q\). The lower bounds on \(M/L\) in the three rows of the opening table use \(q=38,144,1024\), respectively. The exact first two values of \(m_q\) are \(24147/18050000\) and \(24191609/194400000\).

For the asymptotic statements, first fix \(q\) and take \(L\) sufficiently large relative to \(K\). The main lower coefficient in (10) tends to \(1/6\) as \(q\) increases. Using (1) in (9) also gives
\[
       (13q+16)G\le (24q+48)L+6q+36+12(q-1)K.
\]
This yields the stated upper exponent \(24/13+\varepsilon\). In particular at \(q=144\) we have \(W>0.972L,\ G<1.86L\). These bounds leave an interval. No existence or nonexistence follows from them.

## 5. What remains of the short-point route

For a nontorsion rational point on \(E_m\), write \(X/m=p/s\) in lowest terms. Its class satisfies \(m=\operatorname{sf}(|ps(p^2-s^2)|)\) and for square \(X\) even \(m=\operatorname{sf}(|ps|)\). The [uniform height comparison](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) gives
\[
 \log_2 m\le8\widehat h+8/3,\qquad
 \log_2 m\le4\widehat h+4/3\quad\text{for square }X.
\]
Consequently \(M>0.124L\) excludes both [short-point tests](cuboid_short_lattice.md#1-counting-labels-from-short-points) on the shared curve, with thresholds \((L+1)/65\) and \(2(L+1)/65\), even for points outside the group generated by the box. The [previous two-large-label result](cuboid_gaussian_abc.md#two-large-labels-and-odd-divisibility) excludes them on at least two edge labels. This reasoning uses the actual \(D\) and does not exclude the small-label test relative to a much larger search cap \(H\).

Let \(m_x\) be the edge label, \(A_x=\operatorname{odd}(\gcd(x,D)\gcd(y,z))\) and \(a_x=\log_2 A_x\). The [cosine class formula](cuboid_cosine_sieve.md) gives \(W\le\log_2 m_x+a_x\). Equation (8) on the two complementary targets gives
\[
 q(a_x-2M-2)\le16L+12-4G-4a_x+4(q-1)K .
\]
At \(q=144\) we get two consequences.

* If \(\log_2 m_x\le0.124L\), then \(a_x>0.848L\) and \(M>0.39L\). Since \(A_x\) divides the opposite face \(f_x\), its remaining factor satisfies \(f_x/A_x<D^{0.152}\).
* If \(m_x=N\), then \(M>0.30L\).

In the [gcd triangle case](cuboid_dependence.md) the three \(A_i\) are the odd parts of the two legs \(B,C\) and hypotenuse \(U\) in some order. We have \(BCU\mid h\), the most even edge. Since each leg has square at least \(U\) by the difference of squares, and \(B^2+C^2=U^2\), we get \(2B^2 C^2\ge U^3\), hence \(U^5\le 2D^2\). Therefore **every** edge label exceeds \(D^{0.57}\) here at the same threshold.

## 6. Rank consequence with additional inputs

This step assumes [Asiryan v2, Proposition 2](https://arxiv.org/html/2612.17510v2#S3), including its low-genus classification and effective plane height assumptions. We do not need the later Witt construction. Here independence means in the direct sum over distinct twists, using a single copy if two labels coincide.

At \(q=38\) all cosine pairs are independent by the [separate dependence ceiling](cuboid_gaussian_abc.md#4-the-dependence-contradiction). Also every nontorsion rational point on \(E_N\) has height exceeding \((L+1)/10000\), by \(M>L/1000\). The three edge labels are distinct because equality of two would force the third to be 2, which is not a congruent number. Any relation among the original nine points must therefore supply a relation in the block on \(E_N\). This block contains three points, or five when one edge label equals \(N\). **The other curves do not need a minimum height bound.**

For clarity, use [the mixed relations argument, §§1–4](cuboid_mixed_span.md) just on this block. For \(J=10000\) a minimal dependent subset of rank \(r\le4\) lies in a saturated lattice of covolume at least \((\sqrt{(L+1)/J}/2)^r\), by packing open cubes. Each column has norm at most \(\sqrt{L+1}\). Signed minors and doubling to kill torsion give a nontrivial exact relation with even coefficients bounded by \(32J^2\). These multipliers give a proper homogeneous equation of degree and bit log sum norm at most
\[
                 68+400(32J^2)^2\le10^{22}.
\]
The argument uses independent sign changes of the three shared points over the generic parameter plane. If an edge pair is present, its simultaneous sign change fixing the shared points separates the two contributions. The edge cosines recover both surface parameters up to finitely many choices, excluding an identity within the pair. The separately homogeneous summation polynomials include the case of an intermediate point at infinity.

The bound from Proposition 2 is then \(\ln D<2(10^{22})^{10^{17}}\), below the assumed \(T_3(2490370)\) threshold for \(D\) after exponentiation. Hence, subject to these extra inputs, the **nine original points must be independent**. In the label coincidence case this requires five independent points on a single curve.

At \(q=144\) in the triangle case all four labels have the point height floor at \(J=65\) by §5. Apply [the two-membership resultant](cuboid_mixed_span.md#5-the-enlarged-rank-in-the-gcd-triangle-case) with this \(J\). Rank at most ten after adjoining the three triangle points would force two memberships in existing spans. This gives a proper equation of degree and bit log sum norm below \(10^{40}\). Proposition 2 again contradicts the body size. The resulting lower rank is eleven, allowing one triangle point to be in a previous span.

These are lower rank requirements, with no upper rank theorem to contradict them. They do not by themselves enumerate the points.

## 7. Verification and limits

[The Lean module](../CuboidSharedABC.lean) checks 24 results including the two sign identities and common square, the opposite-sign divisibility conditional on a unit, the prime exponent saving, the pair and six-pair log inequalities, (10), the three numerical thresholds and the short-point, triangle and coefficient estimates. It does not build the entire number field or elliptic argument starting from a cuboid. The rank application additionally relies on the prior written mixed-span argument and the stated external geometry.

The Z840 runner checked the cached external statement and solution digests against the previous replay, as recorded in the [receipt](cuboid_shared_abc_receipt.txt). It verified the earlier source hashes except for the Lake configuration, whose new hash is recorded after adding this module. The earlier 9,136-chart test and all its parity checks passed again. The new tests use both orientations on the 98 archived two-face examples. For these incomplete examples the square class in (4) is modified by the missing face squared. The tests checked 74 individual Gaussian places with the fourth-power gain and 74 opposite cancellations. They also checked 4,688 local configurations to finite precision, including 16 with excess face order. No test treats a missing face as a global square.

The new Sage checks took 7.04 seconds elapsed, 17.34 user CPU seconds and 209,420 KiB peak resident memory. These costs measure identity tests only. Run **bash cuboid_shared_abc_run.sh** with the staged files in the Z840 Lean project, using Lean 4.29.1 and the Sage Python environment. The cached [external solution replay](replay_gaussian_abc.py) uses the separate Lean 4.36.0 checker.
