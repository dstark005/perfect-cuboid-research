# Higher powers in the unrestricted cuboid count

**Further unrestricted improvement.** The [joint determinant](cuboid_joint_det.md) retains both square moduli on each nonlinear branch and lowers the leading exponent to 0.565. The [six rotations](cuboid_opposite.md) restrict what could escape a smaller list.

16 December 2026 (Central time) · [Lean](../CuboidPowerGrid.lean) · [Exact tests](cuboid_power_grid.py) · [Z840 runner](cuboid_power_grid_run.sh) · [Receipt](cuboid_power_grid_receipt.txt)

**Result for review.** Write \(H\) for an integer limit on the primitive body diagonal, \(L=\ln H,\ \ell=\ln L\). For \(\ell\ge10^6\), the number of records in the [coupled list of projected rows](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) is at most
\[
                 \boxed{H^{3189/5627+172000/\ell}} .                     \tag{1}
\]
This includes three independent cosine pairs, irrespective of shared rank, signed divisibility and the presence of a short point. At the [proposed conditional ceiling](cuboid_witt_bound.md), using only \(\ell\ge10^{10}\), the new exponent is below **0.566750**. The [previous estimate](cuboid_grid_cover.md) gave 0.567506 and remains available whenever it is stronger. The leading exponent drops by \(1903/2458999\). For \(\ell\ge10^{10}\) the new upper bound is smaller than the old upper bound by a factor exceeding \(H^{0.00075}\). This improves an upper bound over the entire interval. It does not demonstrate a corresponding decrease in running time or a practical way of finding the candidates.

The change is to let both small coefficients enter the determinant to degree 30. Previously they entered linearly. The new difficulty is that a polynomial relation can give several possible ratios for the same offset. Over an interval of length \(S^2\) the genuinely nonlinear factors cost only \(S\) times a small overhead. The factors that are graphs can then be handled over intervals of length \(S\). Using the shorter interval for the leading coefficients is essential in the second determinant.

## 1. Where a saving is needed

As in [the four-label reduction](cuboid_grid_cover.md#1-input-and-reduction-to-a-grid), use the distinct labels
\[
 m=\operatorname{sf}(rw(r+w)(r-w))\le H,\qquad
 0<w<r\le2\sqrt H,\quad\gcd(r,w)=1,
\]
and both decoding rules on every such label. For an actual box the product \(N m_x m_y m_z\) divides \(xyzD\). If a row label is at most \(H\), its shorter rotation supplies a pair above. Otherwise \(N\le H\) and the shared parameter \(t_x\) supplies one. This is the same list as before. Every ordered pair of eligible normalized abscissas on a label gives at most three projections per rule. A label can produce false positives.

Set
\[
 \beta=3189/5627,\quad B=H^\beta,\quad A=H/B,\quad
 Z=H^{1/\ell},\quad h=1+L,\quad \theta=2\beta-1=751/5627.
\]
In the original order of the forms write
\[
 (r,w,r+w,r-w)=(a_1d_1^2,a_2d_2^2,a_3d_3^2,a_4d_4^2),
 \quad J=\prod_i d_i.
\]
The \(a_i\) are squarefree and the \(d_i\) are pairwise coprime, including at 2 since at most one of the two even shifts is divisible by 4. Let \(J_i\) be the product of the \(i\) largest roots. The [first three counts](cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) use only \(AB=H,\ H\le B^2,\ \beta\ge9/16\). The slope estimates for \(J\le4B\) and for \(J_2\ge A\) or \(A\le J_3\le B\) give \(5832Bh^5+2160Bh^3\) pairs. When \(J_3>B\), the conic estimate costs at most \(12\cdot96h\cdot64B(5h)^5\), using \(3/2-5\beta/3\le\beta\).

This leaves \(J>4B,\ J_3<A\). Use dyadic ranges \(RB\le J<2RB\) starting at \(R=4\). Since \(J\le J_3^{4/3}\) and each root exceeds \(J/A\), we have
\[
 \begin{split}
 &R\le H^\rho,\qquad \rho=(4-7\beta)/3=185/16881<0.011,\qquad
 d_i>R H^\theta,\\
 &p=d_1,\quad q=d_2,\quad d=d_3^2,\quad e=d_4^2,\qquad
 d,e>R^2 H^{2\theta},\\
 &a=a_1,\quad b=a_2,\qquad a,b\le M=2H^{1/2-2\theta}/R^2,\qquad
 d\mid ap^2+bq^2,\quad e\mid ap^2-bq^2 .
 \end{split}                                                           \tag{2}
\]
Each root tuple gives at most one primitive pair. The determinant \(rw'-wr'\) of two pairs would be divisible by \(J^2>4H\) and of magnitude at most \(4H\).

Fix \(d_3,d_4\), and partition the positive \(p,q\) grid into squares of side
\[
                 S^2,\qquad S=\max(1,\lfloor R/Z^{256}\rfloor).
\]
The intervals start at 1 plus multiples of the side. We show that each square has at most \(2S^3 Z^{170000}\) occupied positions. This holds immediately for \(S=1\). Assume \(S>1\) until the final count.

## 2. A determinant in one moving coordinate

Inside an interval of length \(S^2\) write the moving coordinate as \(P-t\), with \(P\) the upper endpoint. Choose distinct integer offsets \(0\le t<S^2\), and at each one nonzero signed integers \(x_t,y_t\) such that
\[
 \begin{gathered}
 d\mid x_t(P-t)^2+c y_t,\qquad e\mid x_t(P-t)^2-c y_t,\\
 |x_t|\le X\le MZ^{128},\qquad |y_t|\le Y\le MR^2 Z^{128}.             \tag{3}
 \end{gathered}
\]
The constants \(c\) will be \(q^2\) and 1. We prove that **more than \(S Z^{170000}\) offsets** imply a nonzero integer pair \((u,v)\) with
\[
           d\mid u+cv,\quad e\mid u-cv,\qquad
           |u|\le XS^2Z^{128},\quad |v|\le YZ^{128}.                   \tag{4}
\]

Use 2,852 columns in lexicographic order of \((j,i)\),
\[
           x_t^j y_t^{30-j}t^i,\qquad
           0\le j\le30,\quad 0\le i\le61+2j .
\]
The sums of the three exponents are respectively \(47740,37820,134726\). Every square determinant using all these columns is divisible by \((de)^{37820}\). For the plus sign replace a column by
\[
 x_t^{j-s}y_t^{30-j}t^{i-2s}
           (x_t(P-t)^2+c y_t)^s,\qquad s=\min(j,\lfloor i/2\rfloor).
\]
Its leading term is unchanged and all other terms are earlier in the list. Losing a power of \(x_t\) also loses at least two degrees in \(t\), so no new column is needed. The sum of \(s\) is \(\sum_{j=0}^{30}j(61+j)=37820\). Start over with the minus sign for \(e\), then use coprimality. The Lean proof implements successive triangular changes, one additional quadratic factor per step.

The absolute value is at most
\[
       2852!\,(MZ^{128})^{85560}R^{75640} S^{269452}.
\]
Put \(U=\log_2 H,\ v_0=\log_2 R,\ w_0=\log_2 Z\). Its log bound is strictly below that of the required divisor, since
\[
\begin{aligned}
34224+85560(1+(1/2-2\theta)U-2v_0+128w_0)
 +75640v_0+269452(v_0-256w_0)
 <37820(4\theta U+4v_0).
\end{aligned}
\]
Here \(2852!\le2^{34224},\ v_0\le \rho U,\ w_0\ge2\). At \(v_0=\rho U\) the terms in \(U\) alone balance exactly. Thus every determinant vanishes.

There is a nonzero polynomial relation in \((t,z)\) with \(z=x_t/y_t\), of degrees at most \(121,30\). Factor it over \(\mathbb Q\). There are at most 151 nonconstant factors, and factors involving only \(t\) account for at most 121 arguments. We next control irreducible factors of degree at least two in \(z\), without treating them as graphs.

## 3. The nonlinear factors cost at most a square root of the interval length

This is a one-variable form of quantitative Hilbert irreducibility. For background see [Paredes and Sasyk, §3](https://arxiv.org/pdf/2202.10420#page=5). We give a determinant proof here to track the dependence on \(H\), including for a factor that varies with the interval.

Fix an irreducible factor \(F(t,z)\) of degrees \(a\le121,\ 2\le b\le30\). The claim is that at most \(SZ^{10}\) of the distinct offsets lie on it. We may assume there are more than \(2ab\), and \(a>0\), since an irreducible polynomial over \(\mathbb Q\) in \(z\) alone of degree at least two has no rational root.

**Small coefficients and good primes.** A relation in the full rectangle of degrees \(a,b\) is unique up to scale. Otherwise two coprime relations, one of them \(F\), give a nonzero resultant of degree at most \(2ab\) in \(t\). A multiple of \(F\) in this rectangle has constant quotient. Clear the denominator of each row by \(y_t^b\). Since \(X,Y<H^{1/4}\) and \(S^2\le H^{0.022}\), each entry is bounded by \(H^{11}\). Minors of size below \(122\cdot31=3782\) give a primitive integral \(F\) of coefficient height at most \(H^{50000}\).

Remove at most \(2ab\) offsets where \(F_z(t,z)=0\) as well, using separability and the resultant. For each remaining row the nonzero integer \(y_t^b F_z(t,x_t/y_t)\) has magnitude at most \(H^{51000}\). It contains a factor \(y_t\), even in the term of highest \(z\)-degree. Choose for this row a prime \(\pi\le L^2\) not dividing that integer. Such a prime exists. For \(s=\lfloor L^2\rfloor\), the least common multiple of \(1,\ldots,s\) is at least \(2^s/(s+1)\) because every \(\binom{s}{i}\) divides it. The latter follows from the factorial valuation formula, with each prime power contributing at most one. The extra powers beyond the product of the primes contribute at most \(s^{\sqrt s}\). Thus the prime product exceeds \(H^{51000}\) for the stated \(\ell\). In particular \(y_t\) is a unit at the chosen prime.

Choose the least positive power \(m=\pi^j\ge S Z^4\). Then \(m\le\pi S Z^4\). Group by the prime, the residue of \(t\) modulo \(m\), and the residue of \(z\) modulo \(\pi\). For a given prime and \(t\)-residue there are at most \(b\) choices of \(z\), since the derivative is a unit at the chosen root. There are at most \(30L^4 S Z^4\) groups.

**Local divisibility.** Put \(I=\lceil\ell\rceil,\ n=Ib\). Use the \(n\) integral columns
\[
             t^i x_t^j y_t^{b-1-j},\qquad 0\le i<I,\quad0\le j<b.
\]
For \(n\) rows of one group the determinant is divisible by \(m^{n(n-1)/2}\). To see this, divide each row by the unit \(y_t^{b-1}\) locally. All \(z\)'s in the group are given, to any prescribed \(\pi\)-adic precision, by one integer polynomial in \(t\). Start with the common residue of \(z\), and iterate
\[
              z_{\rm new}=z_{\rm old}-c_0 F(t,z_{\rm old})
\]
using a fixed integer \(c_0\) inverse to the common derivative modulo \(\pi\). Subtract the true root and expand the polynomial difference. At every step the error gains at least one power of \(\pi\). Use precision at least \(j n(n-1)/2\), where here \(j\) denotes the exponent in \(m=\pi^j\). Each column is now a polynomial in \(t-t_0\) modulo the required divisor for the common \(t\)-residue \(t_0\). Expand the determinant by multilinearity. Repeated powers give zero, and distinct exponents sum to at least \(n(n-1)/2\). This last determinant lemma is formalized as "local_det".

**Absolute size.** The absolute value is at most
\[
             n!\ S^{n(I-1)}H^{n(b-1)}.
\]
In fact the exponent of \(H\) can be divided by four. Even the displayed bound is strictly below the divisor, since \(n!\le Z^n,\ Iw_0\ge U\), and
\[
      2(w_0+(I-1)\log_2 S+(b-1)U)
            <(Ib-1)(\log_2 S+4w_0).
\]
Here \(b\ge2\) is essential. Thus all such determinants vanish. Each group lies on a second nonzero polynomial of degrees at most \(I-1,b-1\), also if the group has fewer than \(n\) elements. It is coprime to \(F\) by the degree in \(z\). The resultant therefore gives at most \(a(b-1)+b(I-1)\) offsets per group. Multiplying by the group count and adding the exceptions proves the claim, using \(30L^4(121\cdot30+30I)+2\cdot121\cdot30<Z^6\). This step uses neither a uniform genus bound nor a conjecture about rational points.

## 4. A rational graph in a shorter interval

With more than \(SZ^{170000}\) offsets, there is a linear factor in \(z\) supporting more than \(Z^{169990}\) offsets in one subinterval of length \(S\). Indeed there are at most 151 factors, the preceding exceptions are at most \(121+151SZ^{10}\), and the long interval splits into \(S\) shorter ones. Recenter \(t\) at the start of this short interval, and decrease \(P\) by the same amount so that \(P-t\) stays unchanged.

Normalize each input pair by replacing its positive gcd \(h_t\) by \(\gcd(h_t,de)\) and retaining the signs of the primitive pair. This preserves (3) and can only decrease sizes. Now \(h_t\mid de\). We have
\[
    x_tG(t)=y_tF(t),\qquad f=\deg F\le121,\quad g=\deg G\le121
\]
with coprime polynomials over \(\mathbb Q\), jointly primitive integral coefficients and neither polynomial zero. The factor is linear and irreducible, so no common polynomial factor survives.

On \(f+g+1\) distinct arguments this relation has nullity one in the rectangle of coefficient lists, by cross multiplication and coprimality. Its primitive coefficients are at most
\[
                 243!\,(H^{1/4}S^{121})^{243}<H^{400}
\]
by minors. A nonzero absolute resultant \(P_*\) for the pair is bounded by \(242! H^{400\cdot242}<H^{97000}\). Take \(P_*=1\) when both polynomials are constants. As in [the earlier resultant step](cuboid_grid_cover.md#controlling-rational-coefficients), \(F(t)=n_t x_t/h_t,\ G(t)=n_t y_t/h_t\) with a nonzero **signed** integer \(n_t\) whose absolute value divides \(P_*\). This uses the integral Bézout identity for the resultant.

There are at most \(2\tau(de)\tau(P_*)\le Z^{140000}\) possible pairs \((h_t,n_t)\). Indeed \(de\le16H\le H^2\). For primes at most \(\sqrt L\) the two divisor counts cost at most \(2\sqrt L\ln(1+97000L/\ln2)\le2L/\ell\) in logarithms. Larger primes have total multiplicity at most \(194004 L/\ell\), each costing at most \(\ln2\). This leaves at least \(Z\) offsets with one fixed pair. Put \(F_0=(h_t/n_t)F,\ G_0=(h_t/n_t)G\) using that pair.

**One common multiplier.** On these offsets all four polynomials
\[
    F_0,\quad G_0,\quad
    ((P-t)^2 F_0+cG_0)/d,\quad ((P-t)^2 F_0-cG_0)/e
\]
take integer values. Put \(k=\max(f+2,g)\le123\). The [simultaneous denominator argument](cuboid_grid_cover.md#3-a-common-multiplier-for-four-polynomials) applies as follows. Set \(b_0=\lceil\ell\rceil\) and \(n_0=16000 k b_0\). Color pairs of arguments according to the intervals \([Z^i,Z^{i+1})\) of their distance. There are at most \(b_0\) colors, and \((b_0+1)^{b_0n_0+1}\le Z\). Successively keeping the largest color class of neighbors gives \(n_0\) arguments all of whose distances are in \([V,VZ)\), with \(1\le V\le S\).

For the least common denominator \(C_0\) of **all four** coefficient lists, let \(\pi^s\Vert C_0\). In each \(k+1\) subset, interpolation forces some vertex to have total incident difference valuation at least \(s\). In a subset minimizing the valuation of the Vandermonde product, remove that vertex. Every vertex outside the remaining \(k\) has incident valuation at least \(s\) to those \(k\), by minimality. Delete the \(k\) and repeat. As \(k\mid n_0\), this charges the pair differences a total of at least \(s n_0(n_0-k)/(2k)\) without reuse. Taking the product over primes gives
\[
 C_0\le(VZ)^{k(n_0-1)/(n_0-k)}
      \le (VZ)^{k+1/\ell}\le V^k Z^{124}.
\]
The loss bound uses \(VZ\le H\). Take \(u=C_0[t^{k-2}]F_0,\ v=C_0[t^k]G_0\). The quotient polynomials supply both congruences in (4). At least one of the two coefficients is nonzero. Interpolation at \(k-1\) or \(k+1\) arguments bounds their magnitudes by \(C_0(k-1)X/V^{k-2}, C_0(k+1)Y/V^k\) respectively, proving (4). The proof also covers a missing coefficient.

## 5. Two applications and the complete count

Call a column \(q\) large if it has more than \(S Z^{170000}\) occupied positions in the square of side \(S^2\). Apply (4) with moving coordinate \(p\), \(c=q^2\) and \(X=Y=M\). For every large column choose one resulting pair
\[
 d\mid u_q+q^2v_q,\quad e\mid u_q-q^2v_q,\qquad
 |u_q|\le MS^2 Z^{128},\quad |v_q|\le MZ^{128}.
\]
Both entries are nonzero. Otherwise the other is divisible by both moduli, since \(q\) is a unit at both, and is smaller than either modulus.

If more than \(SZ^{170000}\) columns are large, use (4) on \(q\) with \((x,y)=(v_q,u_q)\), \(c=1,\ X=MZ^{128}, Y=MS^2 Z^{128}\). The minus congruence changes sign only. We get a nonzero pair with
\[
 d\mid u+v,\qquad e\mid u-v,\qquad |u|+|v|\le 2MS^2Z^{256}
     \le4H^{1/2-2\theta} Z^{256}<\min(d,e).
\]
Here \(1/2-2\theta+256/10^6<2\theta\). Both combinations must vanish, a contradiction. Allowing all positions in the large columns now gives the claimed \(2S^3Z^{170000}\) bound.

Enlarge each occupied square to all \(S^4\) positions. Each moving coordinate increases by at most a factor two since \(S^2\le R^2\) and \(R\le H^\rho<H^\theta\). The enlarged tuples have product at most \(8RB\). There are at most \(8RB(1+\ln(8RB))^3\) such tuples. The squares are disjoint for fixed \(R,d_3,d_4\). Thus the cost per dyadic range is at most
\[
          16 B(R/S) Z^{170000}(3h)^3
               \le 32 B Z^{170256}(3h)^3 .
\]
This also holds for \(S=1\). Summing over at most \(2h\) ranges and adding the earlier elementary counts gives at most \(2^{40}B Z^{170256}h^6\le B Z^{171400}\) labels. The [per-label packing argument](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) bounds the number of eligible normalized abscissas by \(Z^{259}\). Two rules and three projections each give at most \(6B Z^{171400+518}\), proving (1).

## 6. Prime factors in the remaining interval

Here is a further restriction for future improvements. It is unnecessary for (1). The slope argument can prescribe **divisors** of the four roots, since the same determinant divisibility holds. If \(J\) has a divisor in \([A,B]\), prescribing the four pieces of that divisor gives a total count at most \(8B(1+\ln B)^4\). Indeed for product \(J'\) the slope count is at most \(1+4H/(J')^2\le 5B/J'\), and summing the four reciprocal weights suffices. Every possible way to allocate those pieces to the forms is included.

Suppose now that (2) holds and no such divisor exists. Then
\[
 d_i=P_i s_i,\qquad
 H^{751/5627}<J/A<P_i\le d_i<H^{936/5627},\qquad
 \prod_i s_i < H^{185/22508}.
\]
Each \(P_i\) is a distinct prime, and each occurs to exponent one in \(J\).

To prove this, there is no divisor of \(J\) in \([J/B,J/A]\) by taking complements. Also \((J/B)^2<J/A\), by \(J<A^{4/3}\) and the exponents in (2). The full product of prime factors below \(J/B\), with multiplicity, is still below \(J/B\). Otherwise its first partial product crossing that lower threshold could not jump past the upper threshold. Each \(d_i>J/A\) therefore has a prime above \(J/A\). It has at most one such prime, counting multiplicities, since \(d_i\le 2H^{1/4}\) and \(2\cdot751/5627>1/4\). Also \(d_i(J/A)^2<J_3<A\), which gives the displayed upper bound. With \(s=\prod_i s_i\), we have \(s<J/B\) and \(s<J/(J/A)^4\). Multiplying the cube of the first bound by the second gives \(s^4<A^4/B^3=H^{185/5627}\). Each \(a_i\le4H^{1/2-2\theta}\) can contain at most one prime above \(H^\theta\), since \(1/2-2\theta<2\theta\).

This locates the remaining difficulty in factors of the square divisors. It does not force all six rotations to be in this interval. To use such a restriction across rows, one must account separately for long rotations and for labels above \(H\).

## 7. Verification and limits

The [Lean module](../CuboidPowerGrid.lean) proves the triangular determinant change, the two signed divisibilities and determinant vanishing given the column layout and size comparison, the profile sums, the determinant size inequality, local polynomial determinant divisibility, and numerical steps for the shorter intervals, denominator loss, prime factor bounds and final exponent. The earlier module supplies the minimizing-group induction and the terminal contradiction. The implicit polynomial iteration, irreducible-factor and resultant reasoning, spacing selection, analytic estimates, cuboid projection and full bound are written proof steps. Lean has not checked the entire theorem.

The [Z840 replay](cuboid_power_grid_receipt.txt) built the module with Lean 4.29.1. It checked 40 smaller nonzero signed determinants by exact arithmetic, all transformed entries on 32 full-width rows, 36 nonzero determinants on nonlinear branches, and 120 synthetic counts on the two interval sizes. It did not evaluate a full 2,852-row determinant or scan a new range of cuboids. The arithmetic tests took 3.22 seconds wall time, 4.25 user CPU seconds and 39,020 KiB peak resident memory, excluding the Lean build.

No universal height ceiling enters the interval proof. The numerical substitution at a proposed ceiling remains conditional. A direct scan of the generating slopes can still take order \(H\) inputs. The estimate bounds a coupled list, not every record of the old single-row sieve. It gives no new hardware feasibility claim and leaves the much smaller \(1/16\) target open.
