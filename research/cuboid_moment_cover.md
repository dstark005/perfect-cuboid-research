# A smaller search bound that includes three independent pairs

**Higher powers.** The [two interval sizes and nonlinear factors](cuboid_power_grid.md) further reduce the leading exponent to 3189/5627, using the same list.

**New unrestricted estimate.** The [two-stage grid argument](cuboid_grid_cover.md) retains the same labels and projections and replaces the leading exponent 41/72 with 248/437. It uses two successive one-variable determinants and one simultaneous multiplier for four rational polynomials.

**Short-point alternative.** The [four-curve test](cuboid_short_lattice.md) reaches the one-sixteenth exponent for a larger union that includes some independent pairs. The unrestricted estimate below still applies when every test fails.

**Newer conditional range.** The [length-twelve bound](cuboid_witt_bound.md) allows the arbitrary-height estimates below to be used at a smaller ceiling. A separate [genus-two constraint](cuboid_face_genus.md#4-an-independent-pair-cannot-have-a-bounded-small-member-along-an-unbounded-sequence) applies to each of the six cosine denominators.

**Separate conditional result.** The [search on exceptional curves](cuboid_curve_cover.md) covers all three independent pairs in at most \(U^{24/L_0}\) trials at the proposed global ceiling, using the geometric inputs and \(L_0=T_5(590490000000000000000)\). The estimates below apply to arbitrary body limits without those inputs.

16 December 2026 · [Lean moment argument](../CuboidMomentCover.lean) · [Lean determinant argument](../CuboidShiftDet.lean) · [Z840 checks](cuboid_moment_checks.py) · [Receipt](cuboid_moment_receipt.txt) · [Previous complete cover](cuboid_seven_cover.md)

**Result for review.** Let \(H\ge2\) be an integer upper bound on the body diagonal of a primitive perfect cuboid. No dependence hypothesis is imposed. Write \(h=1+\ln H,\ L=\ln H,\ \ell=\ln L\). A list of twist labels covering every such box has size at most
\[
                  2^{43}H^{1199/2100}h^6 .                             \tag{1}
\]
A second argument for the same list, including the choices of two rational point abscissas per label, gives
\[
       \boxed{\#\mathrm{records}\ \le H^{41/72+836/\ell}}\qquad(\ell\ge16). \tag{2}
\]
The same bound covers the distinct projected ratio and square-class triples after imposing the joint test below. At the [conditional ceiling](cuboid_explicit_cutoff.md) \(U\), this is less than **\(U^{0.569445}\)**, compared with the earlier \(U^{4/7+0.000001}\). The exponent has decreased by about 0.002. This is a saving over the entire interval, including the case of three independent pairs. Both bounds still have six levels of exponentiation at that ceiling.

No proof of universal dependence, finite unconditional height ceiling, witness, proof of emptiness or practical enumeration time follows. The [separate dependent bound](cuboid_norm_descent.md) of \(48H^{1/29}\) is much smaller and retains its hypothesis.

## 1. One list suffices for both decoding rules

For positive primitive edges \(x,y,z\) and body \(D\), let \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Use
\[
 C_x=gk+yz,\qquad V_x=gk-yz,\quad
 m_x=\operatorname{sf}(C_x),\quad N=\operatorname{sf}(2xyzD).
\]
The [four-label divisibility](cuboid_seven_cover.md#1-a-budget-shared-by-four-labels) gives \(Nm_xm_ym_z\mid xyzD\). At an odd prime at most two of the four lengths are divisible. A bit of an edge label requires divisibility on both sides of its cut, so at most two edge bits can occur, and none if just one length is divisible. The shared bit is the parity of the total valuation. At 2 the two even lengths are divisible by four, enough for all four bits. In particular at least one label is at most \(H\).

List the distinct positive integers
\[
 m=\operatorname{sf}(rw(r+w)(r-w))\le H,\qquad
       0<w<r\le 2\sqrt H,\quad (r,w)=1.                               \tag{3}
\]
For each label allow both decoding rules. The pair in (3) generates the label and is not an extra component of a record.

* If some \(m_x\le H\), use the shorter of the two rotations in [§2 of the earlier argument](cuboid_seven_cover.md#2-a-short-pair-with-the-right-square-class). Their squared norms multiply to at most \(8H^2\). The shorter gives (3) with \(m=m_x\).
* If all three edge labels exceed \(H\), then \(N\le H\). Write \(C_x=m_x A^2,\ V_x=m_x B^2\), possible since \(C_xV_x=x^2D^2\). The shared parameter \(t_x=xD/C_x=B/A\) now has reduced numerator and denominator at most \(\sqrt H\), since \(C_x<D^2\). The strict inequality uses \(y\ne z\) and Cauchy on the two unit vectors. By \(1/t_x-t_x=2yz/(xD)\), the class of \(t_x(1-t_x^2)\) is \(N\). Thus the reduced \(t_x=w/r\) itself gives (3) with \(m=N\).

This use of the short shared parameter allows a single cutoff \(H\) for the two types of labels. It is important to use the second rule only after accounting for all three edge labels.

On \(E_m:Y^2=X^3-m^2X\) list ordered abscissa pairs with normalized exponential heights of \(X/m\) at most \(2H^2\). For the edge rule take \(-mc,-mv\) with \(c=C_x/D^2,\ v=V_x/D^2\) in a genuine box. Decode the three squared edge ratios by taking \(cv\) and the roots of
\[
                 Z^2-(1-cv)Z+(c-v)^2/4=0 .
\]
For the shared rule take \(-mt_i,-mt_j\) and compute \(t_k=(1-t_it_j)/(t_i+t_j)\). Decode \(e_i=(1/t_j-t_j)(1/t_k-t_k)/4\) cyclically. These points exist for every actual box by the cosine and [shared equations](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms). Require the input parameters in \((0,1)\) and three positive real squared ratios of sum one. The complete box test takes positive square roots, checks every diagonal and clears to primitive lengths.

To use the result as a sieve, project before this complete box test. For each of the three values \(e\), let \(Q\) be the product of all three and require
\[
                 \sqrt e,\qquad \sqrt{e+Q/e}+\sqrt{Q/e}
\]
to be rational. Output the reduced numerator and denominator of the first and the square class of the second. For an actual normalized row they are the edge ratio and the cosine class since \((1-e_j)(1-e_k)=e_i+e_je_k\). Each record yields at most three triples. Intersect this projection with the old mismatch predicates, and optionally the earlier coupled projection. All rows of every genuine box in range survive. The estimate concerns this **strengthened** sieve. It is not a bound on every false positive of the original single-row program.

## 2. Isolating the difficult interval of square divisors

Put \(B=H^\beta,\ A=H^{1-\beta}\), where \(\beta=1199/2100\) for (1) or \(41/72\) for (2). Factor the four forms in their original order as
\[
 (r,w,r+w,r-w)=(a_1 d_1^2,a_2 d_2^2,a_3 d_3^2,a_4 d_4^2),
 \qquad J=d_1d_2d_3d_4 .
\]
The \(a_i\) are squarefree and the \(d_i\) pairwise coprime, since only the last two forms can share a prime, namely 2 with minimum valuation one. Their product of forms is \(m(\kappa J)^2\) with \(\kappa=1\) or 2. Write \(J_j\) for the product of the \(j\) largest \(d_i\).

Here are the [previous three counts](cuboid_seven_cover.md#3-counting-the-pairs-by-square-divisors) with the modified thresholds. They apply since \(m\le H\le B^2\), \(AB=H\), and \(\beta\ge9/16\).

1. For \(J\le4B\), in each dyadic interval \(Z\le r<2Z\) split by the smaller of \(w,r-w\), denoted \(u\). Then \(ru\le\sqrt{rw(r+w)(r-w)}\le2BJ\). For prescribed \(d_i\), the determinant of distinct pairs is a nonzero multiple of \(J^2\), giving a slope gap of at least \(J^2/(4Z^2)\). There are at most \(1+8B/J\le12B/J\) choices per side and interval. Summing gives at most \(5832Bh^5\).
2. If \(J_2\ge A\), take those two factors, whose product is at most \(4\sqrt H\le4B\). Otherwise if \(A\le J_3\le B\), take that triple. With selected product \(J'\) the gap is at least \(J'^2/(4H)\). Thus at most \(1+4H/J'^2\le8B/J'\) pairs occur. Summation over the ten possible subsets gives at most \(2160Bh^3\).
3. For \(J_3>B\), the three forms with those factors give a diagonal conic. Temporarily write their data as \(a'_i,d'_i\) in decreasing order of \(d'_i\). Prescribing \(a'_1,a'_2,a'_3,d'_3\) costs a product at most
\[
   (4\sqrt H)^3 J_3^{-5/3}\le64H^{3/2-5\beta/3}\le64B.
\]
The linear relation on the three forms has coefficients of magnitude 1 or 2. The resulting equation in \(d'_1,d'_2\) is \(A_0u^2\pm B_0v^2=n\), with \(n=|\lambda_3|a'_3(d'_3)^2\). At odd prime powers of \(n\) a unit slope has at most two roots. At \(2^e\) with \(e\ge3\) both variables are odd, and the two coefficients must have equal valuations at most two. Divide this common power out to obtain at most four slopes modulo \(2^{e-2}\). The cases \(e\le2\) need no restriction. In each resulting direction nonzero determinants have magnitude at least \(n/4\). The positive conic gives at most ten points by the slope gap. On the indefinite conic the values \(\sqrt{A_0}u+\sqrt{B_0}v\) grow by a factor exceeding \(5/4\), as in the earlier calculation. The bound is \(12h\) per direction. Using \(2^{\omega(n)}\le2\tau(a'_3)\tau(d'_3)\), the six-factor sum with twelve choices of the triple and distinguished form costs at most \(12\cdot96h(64B)(5h)^5\).

Thus the only interval still needing a count is
\[
           J>4B,\qquad J_3<A .                                       \tag{4}
\]
Every \(d_i\) then exceeds \(J/A\), and \(J\le A^{4/3}\). A prescribed four-tuple gives at most one primitive pair. Indeed \(J^2>16B^2\) exceeds the maximum absolute determinant \(4H\), and proportional primitive positive pairs coincide.

## 3. Sliding two square roots together

Retain the original order of the forms. For each eligible four-tuple consider multiple outputs
\[
           (p,q,d_3,d_4)=(d_1+t,d_2+t,d_3,d_4)
\]
using nonnegative integer shifts \(t\) in a short interval. For a fixed output, distinct preimages have distinct shifts by the uniqueness just proved. Set \(d=d_3^2,\ e=d_4^2\). Every preimage supplies positive coprime \(a=a_1,b=a_2\) satisfying
\[
 \begin{split}
 d&\mid a(p-t)^2+b(q-t)^2,\\
 e&\mid a(p-t)^2-b(q-t)^2.
 \end{split}                                                        \tag{5}
\]
The gain comes from bounding the number of shifts giving the **same output** without trying all the shifts. The two moduli come from different forms and the opposite signs are essential.

### A direct bound with a Lean proof of the multiplicity

For (1), put \(T=H^{1/6300}\) and first assume \(T\ge2\). Then \(B=T^{3597},\ A=T^{2703}\). Equation (4) gives
\[
 J\le T^{3604},\qquad d_i>4T^{894},\qquad
 a,b\le T^{1362},\quad d,e>16T^{1788}.
\]
Take all integers \(0\le t<T^7\). There are at least \(T^7\) shifts, and each output has product at most \(4T^{3604}\) since each moved factor grows by at most a factor two.

Suppose one output had 32 distinct shifts \(t_i\). Let \(C=\lceil T^{197}\rceil,\ M=\lfloor T^{1362}\rfloor,\ K=\lfloor T^7\rfloor\). For each of the \(C^{32}\) vectors of digits \(0\le c_i<C\), form the four sums of \(c_i a_i,c_i a_i t_i,c_i b_i,c_i b_i t_i\), here indexing the preimages. They take at most \((64CMK+1)^4<C^{32}\) tuples of values. Subtract two colliding vectors to get nonzero weights \(w_i\). The moments
\[
             A_j=\sum_i w_i a_i t_i^j,\qquad B_j=\sum_i w_i b_i t_i^j
\]
vanish for \(j=0,1\). If they vanish at \(j,j+1\), multiply (5) by \(w_i t_i^j\) and sum to get
\[
            d\mid A_{j+2}+B_{j+2},\qquad e\mid A_{j+2}-B_{j+2}.
\]
Through degree 31 the absolute values on the right are at most \(64CMK^{31}<16T^{1788}\), so they vanish exactly. All 32 moments vanish. The Vandermonde determinant of the distinct shifts is nonzero, contradicting \(w_i a_i\ne0\) for at least one \(i\).

Thus at most 31 preimages occur. The number of ordered positive four-tuples of product at most \(Y\) is at most \(Y(1+\ln Y)^3\) by summing three reciprocals. Counting outputs, multiplying by 31, and dividing by \(T^7\) gives at most \(124B(3h)^3\) pairs in (4). Adding §2 and allowing both decoders proves (1). For \(T<2\), the original pair count with \(B_0=H^{4/7}\) applies directly to (3) since \(m\le H\). Here \(B_0/B=T^3<8\), absorbed in (1).

The [Lean proof](../CuboidMomentCover.lean) includes the finite pigeonhole argument, integral moment recurrence, Vandermonde independence by elimination, the preimage count for a finite set of injectively keyed inputs, and the size inequalities. It uses neither an unproved rank claim nor a generic distribution of square factors.

## 4. A sharper bound using a determinant

For (2) set \(\beta=41/72\), and take \(H\ge2^{4096}\), which is implied by \(\ell\ge16\). Subdivide (4) by powers of two \(R\) with \(RB\le J<2RB\). Since \(J\le A^{4/3}\),
\[
 R\le H^{1/216},\qquad d_i>RH^{5/36},\qquad
        a,b\le M=2H^{2/9}/R^2,\qquad d,e>Q=R^2H^{5/18}.              \tag{6}
\]
Take \(0\le t<R\). Each output has product at most \(8RB\).

For any 26 preimages of the same output form the 26 by 26 matrix with columns
\[
                     a t^j,\quad b t^j,\qquad 0\le j\le12 .
\]
Its determinant is divisible by \(d^{11}e^{11}\). To see the factor \(d^{11}\), replace each first-block column of degree \(j=12,11,\ldots,2\) by
\[
              t^{j-2}\big(a(p-t)^2+b(q-t)^2\big).
\]
This adds multiples of other columns and preserves the determinant since the two lower degrees have not yet been changed. Each of the eleven replaced columns is divisible by \(d\). Start again with the original matrix and use the minus sign for \(e\). The moduli are coprime, so the divisibilities multiply. The [Lean proof](../CuboidShiftDet.lean) performs these operations for general integral data.

The determinant has absolute value at most \(26!M^{26}R^{156}\), strictly below \(Q^{22}\). Indeed the ratio is at most
\[
            26!\,2^{26} H^{-1/3} R^{60}\le26!\,2^{26}H^{-1/18}<1 .
\]
Every such determinant is zero. If there are at least 26 preimages, all rows therefore obey a common nonzero rational polynomial relation of the form \(aG(t)=bF(t)\) with degrees at most 12. Neither polynomial vanishes identically, since every \(a,b\) is positive at distinct arguments. Remove common factors, losing at most 12 exceptional values of \(t\), and clear denominators to a coprime pair over \(\mathbb Q\) with jointly primitive integer coefficients. Call the resulting polynomials \(F,G\), and let \(k=\max(\deg F,\deg G)\le12\).

### Controlling cancellation in the rational function

If fewer than \(2k+1\) arguments remain, the original number is at most 36. Otherwise choose \(2k+1\) of the remaining arguments. Among pairs of polynomials of degrees at most \(k\), the nullspace of these equations is one-dimensional. Indeed cross multiplication gives a polynomial of degree at most \(2k\) with \(2k+1\) roots. Coprimality and the maximum degree \(k\) then force a constant multiple. Thus the primitive coefficient vector is bounded by the maximal minors, each at most
\[
                 25!\,(2H^{2/9}R^{10})^{25}\le H^7.                    \tag{7}
\]
For each retained argument write \(F(t)=g_t a,\ G(t)=g_t b\), with nonzero integer \(g_t\) because \(a,b\) are coprime. Then \(|g_t|\) divides the nonzero absolute resultant \(P=|\operatorname{Res}(F,G)|\) by the integral Bézout identity. For a constant pair put \(P=1\), since the coefficients are jointly primitive. In positive degree, (7) and the Sylvester determinant give \(P\le24!H^{168}\le H^{169}\).

## 5. Bounding the number of equal cancellations

We need a fixed-divisor estimate. Suppose \(F_0\in\mathbb Z[X]\) is nonzero of degree at most 14, with coefficient gcd \(c>0\), and a positive integer \(M_0\) divides its values at 210 distinct integers in \([0,R)\). Then
\[
                       M_0\le cR^{15}.                              \tag{8}
\]

Here is an elementary proof. Let \(m=M_0/\gcd(M_0,c)\), which divides every value of the primitive polynomial \(F_0/c\). For a prime \(p^s\Vert m\), take 15 of the arguments minimizing the \(p\)-valuation of their Vandermonde product. In this set some argument \(z\) satisfies
\[
                \sum_{y\ne z}v_p(z-y)\ge s .
\]
Otherwise Lagrange interpolation on the 15 arguments gives all coefficients of the primitive polynomial divisible by \(p\), since the values are divisible by \(p^s\) and each interpolation denominator has valuation less than \(s\).

Keep the 14 arguments other than \(z\) as a group. Every remaining argument, including \(z\), has total valuation of differences to this group at least \(s\). This follows by replacing \(z\) in the minimizing set. Remove the 14 and repeat on what remains. The cross-group differences used at successive stages are disjoint. The full product of pairwise differences therefore has valuation at least
\[
               s(196+182+\cdots+14)=1470s.
\]
The choices of the groups may vary with \(p\). The full product is fixed, so it is divisible by \(m^{1470}\) and has absolute value at most \(R^{210\cdot209/2}\). Since \(210\cdot209/(2\cdot1470)<15\), this proves (8).

Now fix a common value \(g=|g_t|\). If at least 210 arguments have that value, apply (8) to
\[
              F(X)(p-X)^2\ \pm\ G(X)(q-X)^2 .
\]
The plus polynomial takes values divisible by \(gd\) and the minus polynomial by \(ge\), regardless of the sign of \(g_t\). Each nonzero polynomial has content greater than \(gQ/R^{15}\). On the other hand interpolation of \(F,G\) on any \(k+1\) of these arguments bounds their degree-\(k\) coefficients by \((k+1)gM\) in absolute value, since the interpolation denominators are nonzero integers. Both coefficients of degree \(k+2\) in the displayed polynomials have absolute value at most \(26gM\), and
\[
             26M < Q/R^{15},\qquad
             \frac{Q}{26M R^{15}}=\frac{H^{1/18}}{52 R^{11}}
                    \ge H^{1/216}/52>1 .
\]
Thus both degree-\(k+2\) coefficients vanish, including if one polynomial is identically zero. They are the sum and difference of the degree-\(k\) coefficients of \(F,G\). This contradicts the definition of \(k\).

Consequently the number of preimages of an output is at most
\[
          12+209\,\tau(P)\le221\max_{1\le n\le H^{169}}\tau(n).         \tag{9}
\]
This also covers the small sets discarded in the rank and interpolation arguments.

## 6. The complete count and its size at the conditional ceiling

For each \(R\), count ordered output tuples through product \(8RB\). Their number is at most \(8RB(4h)^3\). Multiply by (9) and divide by the \(R\) shifts used for each input. There are at most \(2h\) dyadic choices of \(R\). Adding the three other cases of §2 and a factor of two for the decoding rules gives
\[
         \#\mathrm{labels}\le 2^{40}H^{41/72}h^6
                               \max_{1\le n\le H^{169}}\tau(n).        \tag{10}
\]
Here a label includes the decoding rule. Constants have deliberately been rounded up.

For \(\ell\ge16\) the logarithm of the maximum divisor count is at most \(236L/\ell\). Indeed primes at most \(\sqrt L\) contribute at most \(\sqrt L(\ell+6)\le L/\ell\), since each exponent is at most \(169L/\ln2\). The last inequality holds at 16 and the exponential \(\exp(\ell/2)\) grows faster than \(\ell(\ell+6)\) thereafter. Larger primes have total multiplicity at most \(338L/\ell\), so contribute at most \(338(\ln2)L/\ell\).

Use the [uniform point estimate](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) with \(m\le H\). In brief the normalized duplication comparison gives a canonical height floor \((\ln m)/24\), split descent gives rank at most \(4\omega(m)\), and disjoint balls in the Mordell–Weil lattice bound the point count \(F\) per label by \(\ln F\le259L/\ell\). Class 1 is excluded by Fermat. Multiplying (10) by \(3F^2\), the constant and logarithm of \(h^6\) cost at most \(80L/\ell\), and the projection factor costs at most \(2L/\ell\). The sum of the error coefficients is \(236+80+518+2=836\), proving (2).

The symbolic \(U\) in the [height note](cuboid_explicit_cutoff.md) has \(\ln\ln U>10^{10}\) already from \(U\ge2^{32L_0^2}\), where \(L_0=T_5(10^{16}9^5)\). Hence \(41/72+836/\ln\ln U<0.569445\). Substituting that number as a bound on **all** boxes requires the external geometric and height assumptions. A record count alone does not give the time needed to find all points on a curve or the peak memory and storage needed by a working search. Enumerating every pair in (3) by brute force would still take order \(H\) iterations.

## 7. Checks and limits

* [CuboidMomentCover.lean](../CuboidMomentCover.lean) proves the abstract multiplicity bound and its finite-set counting consequence, the two numerical inequalities for the four moments, the difficult interval sizes, the four-label choice and the shared height implication from their inputs.
* [CuboidShiftDet.lean](../CuboidShiftDet.lean) proves the two determinant divisibilities, the degree sum and determinant size bound, the logarithmic comparisons in (6)–(8), the arithmetic of (2) and the final ceiling inequality. Its content lemma checks the last numerical inequality after the valuation estimate. The minimizing-set argument, polynomial interpolation, resultant bound, conic counts, connection to a cuboid and the elliptic lattice argument are written mathematics outside Lean.
* The [runner](cuboid_moment_run.sh) builds both modules on the Z840 and executes [exact controls](cuboid_moment_checks.py). The [receipt](cuboid_moment_receipt.txt) reports 48 nonzero determinants with both prescribed powers, 2,880 recurrence checks, four large equal-gcd groups with singular determinants, and four 210-point fixed-divisor tests. A separate small rescaling exercised 187 divisor tuples and 1,492 shifted keys. Of 98 archived two-face controls, 79 exercised the short edge rule and 19 the short shared parameter. Only ten of those 19 also had \(N\le D\). The dichotomy requires all three actual rows. These tests make no prevalence claim about genuine cuboids.
* The Python verification took 3.23 seconds wall time, 3.30 seconds user CPU time and 68,404 KiB reported peak resident memory, excluding the Lean build. No historical range or rank campaign was repeated.

### Relation to the dependence tests

The [generator test](cuboid_dependence.md) uses coprime indices in a cyclic subgroup to transfer simultaneous local conditions to a single point. This is where a proof for three independent pairs would need a new step. The exact denominator product survives without the indices. The [Gaussian norm descent](cuboid_norm_descent.md) and its prime-power reduction still need them. In particular its odd-prime test is sensitive to the sign of the local torsion translate. At an odd prime of the twist one first passes to the fixed good model over the field containing the square root of the twist, retaining the normalized valuation. The calculation at 2 is separate. The [new check](cuboid_moment_checks.py) independently recovers the absolute polynomial norm and checks the inert-prime prerequisites for the [quartic field argument](cuboid_norm17.md). The rank certificate itself is in the [earlier receipt](cuboid_norm_receipt.txt). None of these exclusions is needed for (1) or (2).

The [two-row obstruction](cuboid_row_collision.md) applies to the actual cosines with consistent signs. It rules out two initial fractions occurring together. It cannot be applied to arbitrary linear combinations in the three point groups, since the Gram and signed-sum equations have only been proved for the original entries. The separate [two-face controls](cuboid_dependence_controls.md) also lack the common body and opposite faces required for the joint projection here.

**Remaining issue.** The joint dependence question is still open. The new argument bypasses it for a modest global exponent gain by controlling how often two large square divisors can move together. On the determinant route the limiting comparison is now between the size of a polynomial with prescribed divisibilities and the cost of counting its exceptional rational function. The extra small point on each edge twist and the three simultaneous short parameters on the shared twist have not been fully exploited.
