# A determinant on the quotient by a quadratic relation

**Extension.** The [all-degree argument](cuboid_full_quotient.md) removes the multiples of any factor and gives a new leading exponent of 0.552805967 rounded up. It handles linear graphs on the same intervals.

17 December 2026 (Central time) · [Lean](../CuboidQuotientGrid.lean) · [Sage checks](cuboid_quotient_grid.py) · [Runner](cuboid_quotient_grid_run.sh) · [Z840 receipt](cuboid_quotient_grid_receipt.txt)

**Claim for review.** For an integer bound \(H\) on the primitive body, write \(L=\ln H,\ \ell=\ln L\ge10^6,\ Z=H^{1/\ell}\). For the [two decoders](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) there is an unrestricted interval estimate
\[
   \boxed{\#\text{projected records}\ \le H^{0.558+180/\ell}}.          \tag{1}
\]
This includes all three cosine pairs independent. It covers **both** the seven- and eight-large-prime cases of the [second pair of rotations](cuboid_complement.md). Neither case has been shown impossible. The reduction in the leading exponent from 0.5604 to 0.558 is over the full range. At \(\ell=10^6\) the exponent here is 0.55818. The leading exponent of the [raw count](cuboid_projection_floor.md) cannot reach one sixteenth by better estimates alone.

The change concerns a possible quadratic factor in the ratio of two coefficients. Earlier estimates on nonlinear factors used a second relation linear in that ratio. Quadratic columns give a better inequality but can recover the very same factor. The proof below removes the space of known multiples. The price is the ratio of an integer divisor to a real coefficient bound. When that price is too high the factor automatically holds on **twice the interval**, so one can charge the whole larger interval at the first scale where the price is affordable.

This is a counting argument. It does not use the proposed global height ceiling, which remains conditional. At that ceiling (1) would still be far too large for an exhaustive search. The proof is partly formalized, with the boundary described in §8.

## 1. The four moving roots

Use [the conic count, §§1–3](cuboid_conic_count.md#1-what-is-covered), taking
\[
 \beta=.558,\quad B=H^\beta,\quad A=H^{.442},\quad \theta=.116.
\]
Briefly, a box has either a low edge label \(m_i\le H\) or the shared label \(N\le H\), by the four-label product. In the former case use its shorter ordinary rotation, and in the latter when all three edges are high use a shared parameter. In each case it is enough to count primitive slopes \(0<w<r\le2\sqrt H\) with label \(\operatorname{sf}(rw(r+w)(r-w))\le H\). Factor the four forms into squarefree parts times squares with roots \(d_i\). Write \(J=\prod d_i\), and \(J_k\) for the product of the largest \(k\) roots. The roots are pairwise coprime, since at 2 at most one of the forms can carry a square factor.

The elementary counts cover \(J\le4B\), \(J_2\ge A\) and \(A\le J_3\le\sqrt H\). The real conic determinant covers \(J_3\ge\sqrt H\). Their combined cost is at most \(2^{30}B(1+L)^5\) by the bounds in that note. Remain \(J>4B,\ J_3<A\). Take dyadic \(RB\le J<2RB\). Then
\[
 R\le H^{(4-7\beta)/3}\le H^{.031334},\qquad d_i>RH^{.116},
\]
since \(J\le J_3^{4/3}\) and \(d_i\ge J/J_3\). Given the four roots there is at most one slope by the determinant gap \(J^2>4H\).

Use the pair of forms \((r,w)\) or \((r+w,r-w)\) containing the largest root as moduli. Denote their squared roots by \(d\ge e\), so \(d\ge H^{.279},\ e>H^{.232}\). In §§1–7 **\(D=de\) denotes the modulus**, and \(p,q\) are the roots on the other pair of forms. For dyadic \(p\in[P_0,2P_0), q\in[Q_0,2Q_0)\), set
\[
       X=4\sqrt H/P_0^2,\qquad Y=4\sqrt H/Q_0^2 .
\]
As in the earlier signed argument there are nonzero integers \(x,y\), of absolute values at most \(X,Y\), with
\[
             d\mid xp^2+q^2y,\qquad e\mid xp^2-q^2y .
\]
Indeed summing and subtracting the other two forms gives the modulus pair up to signs and factors of two. For fixed \(q\) combine by CRT, choosing a fixed \(\gamma\) with \(\gamma\equiv-q^2\bmod d,\ \gamma\equiv q^2\bmod e\). The result is
\[
           p^2 x\equiv\gamma y\pmod D,\qquad (p\gamma,D)=1.           \tag{2}
\]
Select just one eligible pair \(x,y\) at each occupied position. All counts below are of positions.

For binary logarithms write \(U=\log_2 H,\ v=\log_2 R,\ w_0=U/\ell,\ \xi=\log_2 X,\ \eta=\log_2 Y,\ \Delta=\log_2 D\). We have
\[
 \xi,\eta\le4+.268U-2v,\qquad
 \xi+\eta-\Delta\le8-.116U-2v                                      \tag{3}
\]
by the lower bounds on the roots and \(4P_0Q_0\sqrt D\ge RB\).

## 2. An initial relation and local groups

Partition the \(p\) column into intervals of length \(T=RI\) with \(I=\lceil H^{.0064}\rceil\). Use offsets \(t=P-p\) at the upper endpoint. The first determinant has columns
\[
        x^j y^{200-j} t^i,\qquad 0\le j\le200,\quad 0\le i<280+2j .
\]
The [triangular replacement](cuboid_power_grid.md#2-a-determinant-in-one-moving-coordinate) removes a factor \(D^{\min(j,\lfloor i/2\rfloor)}\) from each column in (2). The sum at \(j\) is \(j(279+j)\). The column count is 96,480, and the first inequality checked in Lean is
\[
 1640160+11001400\xi+8294600\eta+24460360(1+v+.0064U)<8294600\Delta.
\]
This includes the factorial since \(96480<2^{17}\). Thus either charge fewer than 96,480 occupied positions directly or obtain a nonzero polynomial in \(t,z=x/y\) of bidegrees at most \(679,200\). Factor over the rationals, using primitive integer coefficients. Pure \(t\) factors cost at most 679 offsets.

For an irreducible factor \(F(t,z)\) of bidegrees \(a,b\), \(b\ge1\), the following construction will also be used on enlarged intervals. Factors in \(z\) alone have no rational zero unless linear. Discard factors covering at most \(2ab\) offsets directly. Otherwise the only relations in the full \(a,b\) rectangle are multiples by scalars, by the resultant bound \(2ab\). The coefficients are bounded by minors. At the original scale entries after clearing the denominator are below \(H^{81}\) by (3), even for the second application in §7. On enlarged intervals only \(a\le10,b=2\) is needed, with \(T\le 4RH^{.02}\). Thus in both cases at most 136,680 columns suffice and the height is below \(H^{12000000}\).

As in [the local determinant construction](cuboid_conic_count.md#4-two-determinants-and-a-degree-restriction), omit the at most \(2ab\) offsets at which \(F_z\) vanishes. Choose at each other point a prime \(\pi\le L^2\) avoiding \(D y^b F_z(t,x/y)\), a nonzero integer of magnitude below \(H^{12001000}\) containing \(y\) as a factor. The [prime product bound](cuboid_joint_det.md#4-a-local-determinant-that-retains-the-original-moduli) suffices. Let \(M\) be the smallest positive power of \(\pi\) at least \(T/R\). Group by \(\pi,t\bmod M,z\bmod\pi\). This costs at most \(200L^4 T/R\) groups. Within each group the roots \(z\) are all given by one polynomial in \(t\) modulo \(M^{351}\). Starting with the common residue, repeatedly subtract the value of \(F\) times a fixed inverse of \(F_z\bmod\pi\). Comparison with the exact roots at the arguments gains one power of \(\pi\) each time.

In particular, for a determinant of \(r'\le27\) such rows with any monomials in \(t,z\), including any common row multipliers \(y^b\), the integer determinant is divisible by \(M^{\binom{r'}2}\). After expanding about the common residue of \(t\) modulo \(M\), distinct powers in a surviving determinant term have total degree at least \(\binom{r'}2\).

## 3. Removing the multiples of a quadratic

Use the 27 columns
\[
      x^j y^{2-j} t^i,\qquad j=0,1,2,\quad 0\le i<7+2j.              \tag{4}
\]
The total exponents of \(X,Y,T\) are \(31,23,112\). The removable modulus exponent is 23. If the factor \(F\) cannot divide any nonzero member of (4), take \(k=0\). This applies in particular to \(b>2\) and to \(a>10\). Leave \(b=1,a\le10\) for the rational graph argument.

For \(b=2\) write \(F=f_2(t)z^2+f_1(t)z+f_0(t)\), also using the homogeneous form
\[
        F(t;x,y)=f_2(t)x^2+f_1(t)xy+f_0(t)y^2 .
\]
Put \(m=\max_j(\deg f_j-2j)\ge0\), since \(f_0\ne0\). The space of multiples of \(F\) in (4) has dimension \(k=\max(0,7-m)\), with basis \(t^a F\) for \(0\le a<k\). A quotient cannot depend on \(z\), and multiplying by a polynomial increases every nonzero coefficient degree by exactly its degree. Write \(r'=27-k\).

If the evaluation matrix in a local group has rank less than \(r'\), there is another polynomial in (4) not divisible by \(F\). Its resultant gives at most \(2a+10b\) offsets. If the rank is \(r'\) take \(r'\) independent rows to make a matrix \(A_0\), and let \(K\) be the \(k\) by 27 coefficient matrix of the multiples. With the usual empty-minor convention,
\[
       |\det (A_0)_{I^c}|=g\,|\det K_I|,\qquad |I|=k,                \tag{5}
\]
where \(g\) is a positive integer. Indeed the row spaces are orthogonal with complementary dimension. The maximal minors are proportional up to the complementary signs, by row reduction on one invertible submatrix. The minors of \(K\) have gcd one. At **every** prime the reductions of the multiples are independent because \(F\) is primitive and a nonzero polynomial over a field cannot annihilate a nonzero polynomial. Thus the proportionality factor is integral, and \(g\) is precisely the gcd of the maximal minors of \(A_0\).

The central estimates for \(k>0\) are
\[
       D^{23}M^{\binom{r'}2}\mid g Q^k,\qquad
       g\,\mathcal H^k T^{\binom{k}2}\le 2^{1400} X^{31}Y^{23}T^{112}. \tag{6}
\]
Here
\[
 \mathcal H=\max_{j,i}|[t^i]f_j|X^jY^{2-j}T^i,\qquad
 Q=\operatorname{content}_{t,Z'}\!\big(F(t;\gamma+D Z',p^2)\big),
 \quad p=P-t.
\]
Equivalently the polynomial defining \(Q\) is simply
\[
        f_2(\gamma+D Z')^2+f_1p^2(\gamma+D Z')+f_0p^4 .             \tag{7}
\]
Content is the positive gcd of the integer coefficients. For \(k=0\) set \(Q=\mathcal H=1\). The usual determinant divisibilities and the size bound then give (6) immediately. For the other cases the proof follows.

## 4. Why the same content controls the divisor and continuation

Replace \(t\) by \(p=P-t\) in the basis (4), an integral unimodular change. For \(h=\min(j,\lfloor i/2\rfloor)\) use the adapted columns
\[
       x^{j-h}y^{2-j}p^{i-2h}(xp^2-\gamma y)^h .
\]
This is triangular with diagonal one. In the new basis each evaluation column is divisible by \(D^h\). Denote the adapted coefficient matrix of the multiples by \(K'\), and let \(W_0\) be diagonal with entries \(D^h\), of determinant \(D^{23}\). Formula (5) is unchanged with simultaneous basis change, since the gcd of maximal evaluation minors is invariant under integral unimodular operations. For each \(I\) this gives
\[
 D^{23} \mid g\det (K' W_0)_I                                      \tag{8}
\]
by multiplying the complementary evaluation minor by the factors on \(I\).

To see the exact gcd in (8), apply the substitution (7) to the adapted basis. Each column after removing its \(D^h\) becomes
\[
              p^{4+i-2j}(\gamma+D Z')^{j-h}(Z')^h.
\]
Modulo a prime dividing \(D\), these are distinct monomials with nonzero coefficients. In fact the pairs \((4+i-2j,h)\) are distinct. At fixed \(4+i-2j\) the integer \(h\) increases by one for each unit increase of \(j\). Thus the substitution after removing the column weights preserves coefficient content at those primes, including after any common prime power is divided out. Working in \(p\) or \(t\) preserves content. Away from \(D\) the substitution itself is injective modulo each prime by the invertible rational change in \(Z'\) over the field of rational functions in \(t\).

Consequently each row of \(K' W_0\) is divisible by \(Q\) and the rows after division are independent modulo every prime. At primes of \(D\) this follows from the images \(t^a\) times (7) divided by its content. At the other primes use primitivity of \(K\) and the invertible weight matrix. In particular \(Q\) is supported on \(D\), and the gcd of the maximal minors is \(Q^k\). Taking gcds in (8), and using \(M^{\binom{r'}2}\mid g\) from §2 and \((M,D)=1\), proves the first part of (6).

At **any** point of (2), write \(p^2 x=\gamma y+D z'\). Homogenizing (7) in \(y,z'\) gives \(Q\mid p^4 F(t;x,y)\). Since \((p,Q)=1\) we have
\[
                         Q\mid F(t;x,y).                            \tag{9}
\]
This uses the entire congruence, including nonsquarefree moduli. It also applies outside the interval used to get \(F\).

## 5. The weighted minor at the real place

Give each column the weight \(w_{ji}=X^jY^{2-j}T^i\). For at least one \(k\)-subset \(I\),
\[
             |\det K_I|\prod_{I}w_{ji}\ \ge\
                       2^{-1200}\mathcal H^k T^{\binom{k}2}.           \tag{10}
\]
Here is a direct proof. Choose one block \(j\) attaining the maximum and set
\(f(s)=X^jY^{2-j}f_j(Ts)\). Its coefficient maximum is \(\mathcal H\) and its degree \(d_0\) is at most \(11-k\) because all \(k\) multiples fit. Among the eleven integers 0 through 10, at most \(d_0\) can have \(|f(s)|<2^{-90}\mathcal H\). Otherwise interpolation on \(d_0+1\) of them bounds every coefficient by \((d_0+1)11^{d_0}2^{-90}\mathcal H<\mathcal H\), using the integral nonzero denominators. Choose \(k\) of the remaining integers. The matrix evaluating \(s^a f(s)\), \(0\le a<k\), has determinant of magnitude at least \(2^{-90k}\mathcal H^k\) by the integer Vandermonde. Expanding by Cauchy–Binet in coefficients and powers uses at most \(2^{11}\) minors of the evaluation matrix, each bounded by \(k!10^{10k}\). The coefficient rows here are the weighted rows in the chosen block after dividing by \(T^a\). Restoring those factors proves (10).

Combine (5) with (10) and the bound \(r'!\prod_{I^c}w_{ji}\) on the complementary determinant. Since \(27!<2^{94}\) we get the second inequality in (6).

## 6. Either the group is small or the interval doubles

Put \(u=\log_2(T/R)\). At every level with \(u\ge .0064 U\), for \(0\le k\le7\) the strict inequality
\[
 10000+31\xi+23\eta+\left(112-\binom{k}2\right)(v+u)
       <23\Delta+\binom{27-k}2 u                                    \tag{11}
\]
follows from (3). Here the leading excess in \(\xi\) is **eight** after removing \(23(\xi+\eta)\). The smallest margin occurs at \(k=4\) in the corner check in the receipt. The positive coefficient of \(u\) on moving terms to the right makes it valid on all larger scales. Lean checks all eight cases.

If \(Q\le 2^{16}\mathcal H\), (6), \(M\ge T/R\) and (11) are incompatible, since \(1400+16k<10000\). Thus in this case all groups have the smaller rank, and there are at most \(Z^{1/2} T/R\) offsets on this factor, including exceptions. Indeed \(a\le679,b\le200\) and the bounds from §§2–3 are polynomial in \(1+L\) with fixed constants.

If \(Q>2^{16}\mathcal H\) then \(k>0\). For any argument in the parent interval of twice the length we have \(|t|\le2T\) in the current offset. Thus
\[
                 |F(t;x,y)|\le27\cdot 2^{10}\mathcal H<Q .
\]
By (9) **every** occupied position in this parent interval lies on the factor. The change of origin to the parent endpoint is integral, keeps the factor primitive, and preserves \(k\). At this point a single such factor suffices for that parent even when many children or factors would have sent requests to it. We always use the same previously selected witnesses for the whole column.

More precisely, start with aligned intervals of length \(RI\), and at each level group consecutive siblings into parents. Work on the ambient integer line and intersect with the dyadic column for counting. Initially there are at most 879 irreducible factors per interval. Charge small factors and the linear graphs as specified, and send any factor with excessive \(Q/\mathcal H\) to its parent. At a requested parent, choose just one of the propagated quadratics and repeat §§2–6 with the new offset and size. If the new interval has at most \(2ab\) occupied positions, charge it directly. The coefficient bound used to select good primes may be obtained again on the new interval.

End at the first level \(u\ge.02 U\). For a propagated factor, which has ratio degree two, use the earlier 12 columns \(yt^i\) for \(0\le i\le4\) and \(xt^i\) for \(0\le i\le6\). They give a coprime linear relation because
\[
                 29+7\xi+5\eta+31(v+u)<5\Delta+66u.
\]
This is the Lean inequality “end_lift”. It ends propagation with the same \(Z^{1/2}T/R\) bound per factor. The last interval length is at most \(4RH^{.02}<P_0\) by the lower bound on the moving root. At any level there are at most \(3P_0/T\) intersecting intervals and at most \(2(1+L)\) levels suffice. Summing therefore costs at most \(Z^2 P_0/R\) positions apart from the small linear graphs, including the initial small matrices and pure offset factors. No large interval is charged once for each short interval that led to it.

## 7. Graphs, the second direction and packing

The other ingredient is [the next coefficient calculation](cuboid_next_coeff.md#2-two-coefficients-of-the-same-graph). Here are the bounds for its use with these parameters. The surviving graphs have degrees at most ten in \(t\) and are linear in \(x/y\). Split each initial interval into its \(I\) intervals of length \(R\) and recenter. The same argument will be used on the second direction below. All coefficient bounds are at most \(H^{.269}\), including the second direction. Charge at most \(Z^{162}\) positions per graph per short interval directly.

On a graph with more points, express the ratio by coprime integral polynomials of joint content one. Their coefficients are bounded by cross multiplication at the requisite number of offsets and minors, giving at most
\[
                    21!\,H^{21(.269)}R^{110}<H^{10}.
\]
Their nonzero absolute resultant \(P_*\) is below \(20!H^{200}<H^{201}\), taking 1 for two constants. Normalize the input pair by replacing its gcd by its gcd with \(D\), so (2) and the two signed congruences persist. The signed common multiplier from primitive values to the two polynomial values divides \(P_*\) in absolute value. The input multiplier divides \(D\le H^2\). Thus there are at most \(2\tau(D)\tau(P_*)<Z^{160}\) scalings. The [divisor bound](cuboid_conic_count.md#5-small-graphs-shorter-divisor-estimate) applies with 201 in place of 55. Small primes up to \(L^{.999}\) cost less than \(0.1 L/\ell\) in logarithms and the other primes cost at most \(203(\ln2)L/(.999\ell)\). At least \(Z\) offsets share the same scaling.

For clarity, take the scaled polynomials \(F_0,G_0\) giving the inputs at these offsets. Use the four polynomials
\[
 F_0,\quad G_0,\quad ((P-t)^2 F_0+C G_0)/d,\quad ((P-t)^2 F_0-C G_0)/e
\]
with \(C=q^2\) initially. For \(k_0=\max(\deg F_0+2,\deg G_0)\le12\), the [simultaneous denominator argument](cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval) gives a single integer coefficient multiplier at most \(V^{k_0}Z^{124}\) on a subset of \(16000k_0\lceil\ell\rceil\) arguments with pairwise distances in \([V,VZ)\). It only uses \(1\le V\le R\le H\), with separate minimizing subsets for distinct primes. Read the top two coefficients of the multiplied polynomials. The first two polynomials at degrees \(k_0-2,k_0\) give a nonzero vector \((a,b)\), respectively. Their coefficients one degree lower, allowing zero, give \(a',b'\). Thus
\[
 (a,b),\ (a'-2Pa,b')\in\Lambda_C,\qquad
 \Lambda_C=\{(i,j):d\mid i+Cj,\ e\mid i-Cj\},
\]
\[
 |a|\le U_1=XR^2 Z^{128},\quad |b|\le V_1=Y Z^{128},\quad
 |a'|\le R U_1,\quad |b'|\le R V_1 .
\]
The bounds use interpolation with the chosen separations, exactly as for the two leading coefficients in the linked calculation.

By (3), \(U_1V_1/D\le256H^{-.116}Z^{256}\), hence \(4R^2U_1V_1<D\). For fixed \(q\), all nonzero first vectors are collinear since their determinants are multiples of \(D\). Neither component vanishes since \((C,D)=1\). Write the vector up to sign as \(n\) times the generator on that line in \(\Lambda_C\). Taking the determinant of the second vector with the generator gives
\[
                   nDj+2Pab=a'b-ab'
\]
for some integer \(j\). For \(j\ne0\) the [position sum](cuboid_next_coeff.md#3-counting-intervals-using-their-location) charges at most \(144(1+L)P_0/R\) positions, including the entire short intervals. For each \(n\le H\), there are at most \(24P_0|ab|/(nD)\) nonzero \(j\) and each covers at most \(6RU_1 V_1/|ab|\) positions. This uses the determinant with the generator, which supplies the harmonic factor \(1/n\).

For \(j=0\) one has \(P|a|\le RU_1\) or \(P|b|\le RV_1\). Because \(P\ge p>RH^{.116}\) one bound shrinks by \(H^{-.116}\). Keep one such witness per column, split by the shrunk component, and move \(q\) with inputs \(b,a\) and \(C=1\) (changing the overall sign of the second congruence if needed). In logarithms the bounds satisfy
\[
 \xi_2\le4+.268U-2v+128w_0,\quad
 \eta_2\le4+.268U+128w_0,\quad
 \xi_2+\eta_2-\Delta\le8-.232U+256w_0 .
\]
Here use the same **96,480-column** determinant with \(I_2=\lceil H^{.007}\rceil\) and then the **12-column** local linear relation on all factors except linear graphs of offset degree at most six. In the notation \(S=1+v+.007U\) the two sufficient inequalities are
\[
\begin{aligned}
1640160+11001400\xi_2+8294600\eta_2+24460360 S&<8294600\Delta,\\
29+7\xi_2+5\eta_2+31S&<5\Delta+66(.007 U).
\end{aligned}
\]
Lean verifies both. The lifting and small graph bounds above therefore apply to this direction without propagation. If a graph produced a nonzero leading pair \((a_2,b_2)\), we would have \(d\mid a_2+b_2,\ e\mid a_2-b_2\). Both entries are at most \(16H^{.268}Z^{256}\) and one at most \(16H^{.152}Z^{256}\) by the shrinkage. The sum has magnitude below \(d\ge H^{.279}\), hence \(a_2=-b_2\). Twice the smaller magnitude is below \(e>H^{.232}\), impossible. Only the exceptional columns remain.

In total each of the two direction estimates, per fixed column in the first case or per shrinkage choice in the second, costs at most \(Z^{163}\) times the dyadic lower endpoint divided by \(R\). This includes at most 879 graphs per initial interval, the \(Z^{162}\) short-interval charges, the level sum and the harmonic term. Count every \(p\) in the exceptional \(q\) columns. The cost per \(d,e\) and ranges is bounded by \(10Z^{163}P_0 Q_0/R\). Summing over the two modulus roots uses the product of all four lower endpoints \(<2RB\). With at most \(24(3(1+L))^5\) choices of ranges and orientations and the elementary cases of §1, the total is at most \(BZ^{164}\) generating slopes.

Finally, [packing on labels through \(H\)](cuboid_conic_count.md#7-packing-and-verification) gives at most \(Z^6\) normalized abscissas per label. The exponent accounts for two such inputs, two decoding rules and at most three projected rows per rule. Thus \(6BZ^{164+12}\le BZ^{180}\), proving (1).

## 8. Verification and scope

The [Lean module](../CuboidQuotientGrid.lean) checks the support and its modulus power, the homogeneous content identity and vanishing implication, the distinct pivots, polynomial cancellation, assembly of a divisor from the weighted minors given their gcd data, a size implication, lifting at arbitrary matrix size, both profiles and the numerical inequalities for all eight ranks and both directions. It does **not** formalize the whole argument. In particular the complementary minors, the exact content of the kernel, the real minor estimate, the propagation and counting steps, the graph interpolation and the applications to cuboids are written mathematics.

The [Z840 replay](cuboid_quotient_grid_receipt.txt) built 18 declarations with no added axioms. [Sage](cuboid_quotient_grid.py) independently enumerated the column profiles and checked the inequalities at the corners of the parameter ranges. On 29 constructed sections it checked the full ranks after removing multiples, the integral elementary divisors of both kernel matrices, three complementary minors per case, and the joint modulus and local powers with nonzero scalars of 1,456 to 4,764 bits. The examples cover \(k=0,\ldots,7\) and contents 1, 9, 25, 225 for \(D=15\). These are algebraic controls, not boxes. The Sage checks used 3.86 seconds wall, 11.31 user, 0.54 system and 214,928 KiB peak RSS, excluding the build. No large determinant was allocated, and there was no new rank or cuboid interval search.

The count does not force dependence. It gives a smaller unconditional bound on a list that still has a high lower bound before the extra exclusions. A route to one sixteenth needs a bound on the linked surviving data after exclusions, or a different representation.
