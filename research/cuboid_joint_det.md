# Combining the two square divisors with a local determinant

The [next coefficient argument](cuboid_next_coeff.md) improves the leading exponent from 0.565 to 0.562 for this same list. It uses the local determinant estimates below.

16 December 2026 (Central time) · [Lean](../CuboidJointDet.lean) · [Exact tests](cuboid_joint_det.py) · [Runner](cuboid_joint_det_run.sh) · [Z840 receipt](cuboid_joint_det_receipt.txt)

**Result for review.** Let \(H\) be an integer limit on the primitive body diagonal, \(L=\ln H\), \(\ell=\ln L\). For \(\ell\ge10^6\), the [coupled list](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) of projected rows has at most
\[
                   \boxed{H^{113/200+172000/\ell}}.                    \tag{1}
\]
All three cosine pairs may be independent. No universal height theorem is needed for the interval estimate. At the [proposed conditional ceiling](cuboid_witt_bound.md), using \(\ell\ge10^{10}\), the exponent is at most **0.5650172**. At the same \(H\), the ratio of the [preceding upper bound](cuboid_power_grid.md) to (1) is exactly \(H^{1949/1125400}>H^{0.0017}\). This compares two upper bounds. It gives no measured speedup or estimate of the number of genuine boxes.

The [six-rotation analysis](cuboid_opposite.md) gives a separate reduction below (1) with two configurations still to handle. The change here is in the nonlinear part of the earlier proof. Once a polynomial curve has been found, the points in one local residue group still satisfy the original **two** square divisibilities. Retaining all three divisors in a second determinant reduces the number of residue groups we need. Also, the four square roots cannot all be as small as the separate lower bounds suggest. Keeping their product in both determinants is essential near the start of the range.

## 1. Inputs

Use the same distinct labels and both decoders as before,
\[
 m=\operatorname{sf}(rw(r+w)(r-w))\le H,\qquad
              0<w<r\le2\sqrt H,\quad (r,w)=1 .
\]
Here \(\operatorname{sf}\) takes the positive squarefree representative. For a primitive box with edges \(x,y,z\), body \(D\le H\) and opposite faces \(f_i\), the four labels are \(m_x=\operatorname{sf}(f_y f_z+yz)\) and its two companions, and \(N=\operatorname{sf}(2xyzD)\). Their product divides \(xyzD\). If an edge label is at most \(H\), the [shorter rotation](cuboid_seven_cover.md#2-a-short-pair-with-the-right-square-class) supplies the above pair. Otherwise \(N\le H\) and \(xD/(f_y f_z+yz)\) in lowest terms gives the pair since its denominator squared is at most \(D^2/m_x\). On each label use the two cosine abscissas or two shared abscissas, normalized exponential height at most \(2H^2\), and project before the final box test. This retains all rows from every genuine box in the interval. The output can contain false positives.

Put
\[
 \beta=113/200,\quad \theta=2\beta-1=13/100,\quad
 \rho=(4-7\beta)/3=3/200,\quad B=H^\beta,\quad A=H/B,\quad
 Z=H^{1/\ell},\quad h=1+L.
\]
Write \((r,w,r+w,r-w)=(a_i d_i^2)_{i=1}^4\) in this order, with \(a_i\) squarefree. The \(d_i\) are pairwise coprime since the only possible common prime of the forms is 2 in the last two forms, with minimum valuation one. Let \(J\) be their product and \(J_i\) the product of the \(i\) largest roots.

The [three elementary estimates](cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) apply since \(AB=H,\ B^2\ge H,\ 3/2-5\beta/3\le\beta\). The contributions from \(J\le4B\), a two- or three-root product in \([A,4B]\), and \(J_3>B\) are bounded in total by
\[
       5832Bh^5 + 2160Bh^3 + 12\cdot96h\cdot64B(5h)^5.
\]
These use the determinant gap for a prescribed subset of the roots, followed in the last case by the [conic direction count](cuboid_seven_cover.md#the-remaining-triples).

There remain \(J>4B,\ J_3<A\). Group these into dyadic ranges \(RB\le J<2RB\) with \(R=4,8,\ldots\). We have \(R\le H^\rho\) by \(J\le J_3^{4/3}\), and each root exceeds \(J/A\ge RH^\theta\). Each root tuple supports at most one primitive pair since the nonzero determinant between distinct pairs would have magnitude at most \(4H\) and be divisible by \(J^2>4H\).

## 2. The two interval lengths and the product correction

Fix \(d=d_3^2,\ e=d_4^2\). In the grid \(p=d_1,\ q=d_2\), an occupied position requires
\[
         d\mid a_1p^2+a_2q^2,\qquad e\mid a_1p^2-a_2q^2.              \tag{2}
\]
Use disjoint squares of side \(T=RV\) with \(V=\lceil H^{59/10000}\rceil\), starting the intervals at 1. In one occupied square use \(p_*,q_*\) for the minimum **occupied** coordinates in the two directions, possibly attained at different points. Define the four factors
\[
   (F_1,F_2,F_3,F_4)=(p_*,q_*,d_3,d_4)/(RH^\theta).
\]
Each exceeds 1. Since \(T<RH^\theta\), the two varying roots are each less than twice their respective minima. Applying \(J\ge RB\) to any occupied position gives
\[
   \prod F_i\ge H^{9/200}/(4R^3),\quad
   M_i=2H^{6/25}R^{-2} F_i^{-2}\ (i=1,2),\qquad
   de=H^{13/25}R^4(F_3F_4)^2 .                                     \tag{3}
\]
In particular \(a_i\le M_i\) for \(i=1,2\).

The following one-variable assertion will be used twice. Let \(i,j\) be 1,2 in either order. At each distinct offset \(0\le t<T\) under consideration take nonzero signed integers \(x_t,y_t\) with
\[
 \begin{gathered}
 d\mid x_t(P-t)^2+c y_t,\qquad e\mid x_t(P-t)^2-c y_t,\\
 |x_t|\le X\le M_i Z^{128},\qquad |y_t|\le Y\le M_j R^2 Z^{128}.
 \end{gathered}                                                       \tag{4}
\]
Here \(P\) is the upper endpoint, and \(c=q^2\) or 1 is fixed and coprime to \(de\). **More than \(V Z^{170000}\) offsets** imply a nonzero integer pair \((u,v)\) with
\[
 d\mid u+cv,\qquad e\mid u-cv,\qquad
              |u|\le XR^2 Z^{128},\qquad |v|\le Y Z^{128}.            \tag{5}
\]

## 3. First determinant

Use the [higher-power columns](cuboid_power_grid.md#2-a-determinant-in-one-moving-coordinate)
\[
       x_t^k y_t^{30-k}t^i,\qquad 0\le k\le30,\quad 0\le i\le61+2k .
\]
Their triangular changes, separately for each sign in (4), make every determinant on 2,852 rows divisible by \((de)^{37820}\). The determinant has absolute value at most \(2852!X^{47740}Y^{37820}T^{134726}\).

For both determinant comparisons let
\[
 U=\log_2 H,\quad v_0=\log_2 R,\quad w_0=U/\ell,\quad
 (a,b,g,k)=\log_2(F_i,F_j,F_3,F_4)
\]
with the logarithm applied entrywise. Thus \(2\le w_0\le10^{-6}U,\ v_0\le3U/200\), and \(a+b+g+k\ge9U/200-3v_0-2\). Put
\[
 M=1+6U/25-2v_0+128w_0,\quad W=1+v_0+59U/10000,\quad
 Q=13U/25+4v_0+2(g+k).
\]
Here \(Q=\log_2(de)\) and \(\log_2 T\le W\). The two strict inequalities we use are
\[
\begin{aligned}
 34224+47740(M-2a)+37820(M-2b+2v_0)+134726W &<37820Q,\\
 45+9(M-2a)+7(M-2b+2v_0)+57W &<7Q+120(59U/10000).
\end{aligned}                                                        \tag{6}
\]
Both follow by replacing the total excess by its lower bound, dropping the remaining favorable multiple of \(a\), and using the upper bounds on \(v_0,w_0\). Lean checks them as “power_gap” and “mixed_gap”. The additive constants cover the factorials. The first inequality forces vanishing, giving a nonzero polynomial relation in \(t,z=x_t/y_t\) of degrees at most \(121,30\). Factors depending only on \(t\) cost at most 121 offsets. If there are fewer than 2,852 offsets, the premise of (5) already fails.

## 4. A local determinant that retains the original moduli

Consider an irreducible factor \(F(t,z)\) of degrees \(a_0\le121,\ 2\le b_0\le30\). We claim that it accounts for at most \(VZ^{10}\) distinct offsets. We can assume more than \(2a_0b_0\) and \(a_0>0\), since an irreducible polynomial in \(z\) alone of degree at least two has no rational root.

The [coefficient and derivative argument](cuboid_power_grid.md#3-the-nonlinear-factors-cost-at-most-a-square-root-of-the-interval-length) applies since \(X,Y<H^{1/4}\) and \(T\le H^{0.021}\). In detail, a second independent relation in the same degree rectangle would be coprime to \(F\), giving a nonzero resultant in \(t\) of degree at most \(2a_0b_0\). Therefore the primitive coefficients of \(F\) can be obtained by minors with entries bounded by \(H^{11}\) after multiplying each row by \(y_t^{b_0}\). They have size below \(H^{50000}\). The resultant with \(F_z\) removes at most \(2a_0b_0\) offsets. For each other offset choose a prime \(\pi\le L^2\) avoiding
\[
                    de\, y_t^{b_0} F_z(t,x_t/y_t).
\]
This is a nonzero integer of magnitude below \(H^{51002}\) and contains a factor \(y_t\). The product of primes up to \(s=\lfloor L^2\rfloor\) is at least \(2^s/((s+1)s^{\sqrt s})\), by the binomial coefficient bound for the least common multiple and removal of the higher prime powers. This suffices for the choice.

For each prime take its least positive power \(m=\pi^j\ge V\), so \(m\le \pi V\). Group by prime, \(t\bmod m\) and \(z\bmod\pi\). There are at most \(30 L^4 V\) groups because the derivative at the chosen root is nonzero modulo \(\pi\).

In one group form the **16 columns**
\[
               x_t t^i\ (0\le i\le8),\qquad
               y_t t^i\ (0\le i\le6).
\]
On any 16 rows the determinant is divisible by \((de)^7\) by the two signed column operations of [the first grid argument](cuboid_grid_cover.md#the-rectangular-determinant). It is also divisible by \(m^{120}\). Indeed, modulo \(\pi^{120j}\), the values \(x_t/y_t\) are given by one integer polynomial in \(t\). Start with the common root modulo \(\pi\) and repeatedly subtract \(F(t,z)\) times a fixed inverse of the common derivative modulo \(\pi\). Comparing with the exact root by polynomial subtraction gains a factor of \(\pi\) in the error at each step. Expand each column after removing the row multiplier \(y_t\) in powers of \(t-t_0\) for the common residue \(t_0\). Each difference is a multiple of \(m\). The distinct powers in any nonzero term of the column expansion add up to at least \(0+\cdots+15=120\). Restoring the integer multipliers preserves divisibility.

The choice \(\pi\nmid de\) now gives
\[
                  (de)^7 m^{120}\ \mid\ \det .
\]
The absolute value is at most \(16!X^9Y^7 T^{57}\), strictly smaller by the **second** inequality of (6). Thus every such determinant vanishes. Even with fewer rows this gives a nonzero relation linear or constant in \(z\), with \(t\)-degree at most eight. It is coprime to \(F\) by irreducibility and the \(z\)-degree. Their resultant bounds the number of distinct offsets in this group by \(a_0+8b_0\le361\). Adding back the derivative exceptions proves the claim. This argument works for quadratic factors, including the case that previously cost a square root of the full interval length.

## 5. Rational graphs and the two directions

There are at most 151 nonconstant factors. Under the premise of (5), some factor linear in \(z\) supports more than \(Z^{169990}\) offsets in one of the \(V\) subintervals of length \(R\). Recenter the offset and \(P\) by the same amount. Use the [common multiplier proof](cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval) with short length \(R\). One size estimate needs care as \(R\) can be larger here.

Write the graph \(x_t G(t)=y_t F_1(t)\) with coprime integer polynomials of joint content one and degrees \(f,g\le121\). Both are nonzero. On \(f+g+1\) distinct offsets the coefficient system has nullity one by cross multiplication. In its minors each column contributes its **own degree** in the offset. Thus the coefficient bound is
\[
 243!\,(H^{1/4})^{243} R^{2\sum_{i=0}^{121}i}
      =243!\,H^{243/4}R^{14762}<H^{300}.
\]
The absolute resultant is at most \(242!H^{300\cdot242}<H^{73000}\). Use 1 for two constants. These are within the previous bounds.

For clarity, replace the gcd of each input pair by its gcd with \(de\), retaining the primitive signed pair. The two congruences persist. The new common factor divides \(de\), and the signed multiplier taking the primitive pair to the two polynomial values divides the resultant. The [divisor estimate](cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval) allows fewer than \(Z^{140000}\) choices. On at least \(Z\) offsets one fixed rational scaling gives polynomials \(F_0,G_0\) taking the input values. The four polynomials \(F_0,G_0,((P-t)^2F_0+cG_0)/d,((P-t)^2F_0-cG_0)/e\) have integral values there. For \(k_0=\max(f+2,g)\le123\), the previous distance selection and simultaneous multiplier argument give distances in \([D_0,D_0 Z)\), \(1\le D_0\le R\), on a subset with a common coefficient denominator at most \(D_0^{k_0} Z^{124}\). Multiplying the coefficients of degrees \(k_0-2,k_0\) in the first two polynomials by that denominator gives (5) by interpolation. At least one coefficient is nonzero by the choice of \(k_0\). The last two polynomials give the two divisibilities.

Call a column \(q\) large if it has more than \(E=V Z^{170000}\) occupied positions. Apply (5) with \(i=1,j=2,\ c=q^2,\ X=M_1,\ Y=M_2\). For each large column obtain
\[
 d\mid u_q+q^2 v_q,\quad e\mid u_q-q^2 v_q,\qquad
 |u_q|\le M_1R^2 Z^{128},\quad |v_q|\le M_2 Z^{128}.
\]
Both entries are nonzero. Otherwise the other would be divisible by \(de\) and strictly smaller, since \((q,de)=1\). If more than \(E\) columns were large, apply (5) to \(q\) with \(i=2,j=1,\ c=1,\ (x,y)=(v_q,u_q)\). The minus congruence changes sign. The result satisfies
\[
    d\mid u+v,\quad e\mid u-v,\qquad
    |u|+|v|\le4H^{6/25} Z^{256}<\min(d,e)
\]
using \(\min(d,e)>R^2H^{26/100}\). This forces \(u=v=0\), a contradiction.

## 6. Count and scope

Each square has at most \(2TE\) occupied positions including the large columns. The occupied fraction is at most \(2Z^{170000}/R\). Complete each occupied square to all \(T^2\) positions. Each varying coordinate at most doubles, so the enlarged root tuples have product at most \(8RB\). For this \(R\) the squares are disjoint for each fixed pair of last roots. Summing the first three reciprocal factors bounds the enlarged count by \(8RB(1+\ln(8RB))^3\). Multiplication by the fraction above cancels \(R\) exactly. Summing over at most \(2h\) ranges and adding the elementary cases gives at most \(2^{40} B Z^{170000}h^6\le B Z^{171400}\) labels. The [point packing proof](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) gives at most \(Z^{259}\) eligible normalized abscissas per label. Two decoding rules and three projections per rule give (1).

The [Lean module](../CuboidJointDet.lean) checks determinant divisibility under truncated local polynomial expansions, the joint determinant vanishing under the two signed conditions, coprimality and size hypothesis, and the numerical inequalities including both directions and the final saving. It imports the earlier signed and polynomial determinant proofs. The polynomial fitting, choice of good primes, construction of the local expansion, resultants, graph interpolation and overall covering proof remain written arguments. This is not a Lean proof of the entire count or of dependence.

The [Z840 test](cuboid_joint_det_receipt.txt) checked 81 nonzero joint determinants on explicit nonlinear curves. In 45 the local valuation was exactly the asserted minimum. A control with an overlapping prime shows why multiplying divisors without coprimality would fail. The test also checked 300 cells with unequal scales. It took 6.38 seconds wall time, 6.91 user CPU seconds and 30,216 KiB peak resident memory excluding the Lean build. This is a check of proof ingredients. There was no new cuboid range scan.

The generator can still examine order \(H\) primitive slopes. The theorem counts projected records after coupling, with a different scope from the old uncoupled sieve. It leaves the \(1/16\) target, the universal dependence question, practical enumeration and the existence problem open.
