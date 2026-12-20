# Gaussian allocation directions and the body-diagonal cutoff

The [rotation calculation](cuboid_rotations.md) now removes the entire common Gaussian rotation by a binary quadratic and handles the remaining allocation gap separately. Its 15 December Z840 scan covers all cofactors through \(10^8\) with one unrestricted prime power.

The [signed face calculation](cuboid_signed_faces.md#four-gaussian-directions-recovered-directly-from-a-brick) recovers the four direction products by integer gcds on the reciprocal brick. It gives an exact weighted quadratic relation including all four products.

Let (D) be the body diagonal of a primitive candidate. Use three Gaussian rows of norm (D^2), with imaginary parts the two even edges and their face diagonal. The signs in the squared imaginary-part relation are (+,+,-). A whole block is a prime power (P=p^e) dividing (D) exactly. A row is extreme at (P) if it uses only one of the two Gaussian primes above (p), and balanced if it uses each to exponent (e). Primitivity forces at least two extreme rows at each block.

## Coupling across directions

Orient the two extreme rows at (P) in the same direction and write the third row's smaller valuation as (d). Let (G) be a common Gaussian divisor of the two extreme cofactor labels and (m=D/P). The mixed trace relation puts (arpi^{2d}) into a signed sum of their squares. After dividing by (G^2) and, for a sum, rotating one label by (i), the expression is (x^2-y^2). The two linear factors cannot both contain (arpi). The identity (x\overline{x-y}=-\bar y(x-y)) and coprimality put the conjugate prime power into the same factor. Consequently (p^{2d}|G|\le 2m).

If two selected blocks (P,Q) balance different rows and (D=TPQ), each supplies a common divisor to the other. Multiplying the two bounds gives ((PQ)^3\le16T^4). For three blocks balancing three different rows, the cyclic calculation gives (PQR\le8T^3) and (D\le8T^4). The weighted calculation in `balanced_block_profiles.py` extends this to any selected list. Its weight is 1 across different balanced labels, 2 in the same label with opposite relative direction, and 0 in the same label with the same relative direction. Both the product bounds and the underlying Gaussian equal-norm identity are checked in `GaussianCoupling.lean`.

After removing the full Gaussian gcd, the two equal-norm labels are conjugates up to sign. Their remaining coordinate parities fix the unit up to sign. The signed difference of squares is therefore controlled by one of the real or imaginary coordinates, and the signed sum is controlled by a sum or difference of these coordinates. Taking absolute values gives improved squared constants 1 for a positive balanced row and 2 for the negative balanced row. The improved size bounds exclude the two four-block cases with finite cutoffs directly, and also exclude one five-block case that the Z840 independently checked through \(D=67108864\).

The strict size inequalities alone still permit unbounded bodies. For balanced counts split into direction groups of sizes \(1,1\) in one row and \(1,2\) in a second row, put \((P,Q,R,S,U)=(125,169,289,29,37)\). These five prime powers satisfy every strict inequality even with constant 1. Raising all five to the same positive exponent preserves all five inequalities and gives an unbounded product. Lean checks this example in `unbounded_five_block_size_profile`.

## All balanced blocks with fixed pair directions

When each balanced label uses one relative direction across its blocks, the direction constraints on the extreme rows form a graph on three vertices. If the signs are consistent around the graph, conjugate rows to make every extreme allocation agree. Put (G\bar G=D) and write the rows as (GX,GY,GZ). The trace equation gives (X^2+Y^2-Z^2=\bar G^2q), where (q) has real part 1 and absolute value at most 3. The required coordinate parities give (q\equiv1\pmod 4), so (q=1). The same argument shows that any strictly unbalanced prime absorbed into such a coherent full-body factor is impossible because it would divide the quotient 1. In the balanced case, grouping the primes by their balanced row gives a grouped square equation. Its conjugate and subtraction force two grouped squares to be real and a physical leg to vanish.

An inconsistent three-edge sign cycle can be oriented so that exactly the two positive rows disagree where the negative row is balanced. This gives the multiplicative relation (z_1z_2=Dz_3). The common norm and the cuboid equation then give (2\Im(z_1)\Im(z_2)\Re(z_3)=0). The trace, polynomial cancellation, and multiplicative implications are checked in `GaussianCoherence.lean`.

## The four-block pattern at equality

With four balanced prime powers and (T=1), the size and direction arguments leave three patterns. Two have explicit bounds, (D\le262144) and (D\le2642245). The Z840 enumerated all four-prime bodies in those ranges, 65 and 1,951 respectively, with no witnesses.

The remaining pattern has two balanced rows and two opposite relative directions at each. When both balanced rows have positive sign, all four doubled gap divisibilities require at least the corresponding block squared to divide a real or imaginary coordinate strictly smaller in absolute value than the norm bound. Multiplication contradicts the equality of the products of the four norm bounds and the four block squares.

With a negative and a positive balanced row, two coordinates are sums or differences of real and imaginary coordinates. Each is strictly smaller than \(\sqrt 2\) times the Gaussian absolute value, because the real and imaginary coordinates have opposite parities. The other two coordinates are strictly smaller than their Gaussian absolute values. The product of the four positive integer quotients is therefore less than 2 and all four quotients equal 1. Parity forces the two single-coordinate divisibilities to use the real coordinate.

Use Gaussian factors \(\alpha,\beta,\gamma,\delta\) with respective norms \(P,Q,R,S\), oriented against the row that is extreme at all four primes. Put \(N=PQ\), \(M=RS\). The negative balanced row is \(N\gamma^2\bar\delta^2\), the positive balanced row is \(M\alpha^2\bar\beta^2\), and the all-extreme row is \((\alpha\beta\gamma\delta)^2\). Write \(H_i,E_i\) for their real and imaginary parts in that order. The single-coordinate equalities give

\[
 |\Re(\delta^2\alpha\beta)|=R^2,\qquad
 |\Re(\gamma^2\alpha\beta)|=S^2,\qquad H_3+H_1=2M^2.
\]

Initially the product of the real coordinates only gives \(|H_3+H_1|=2M^2\). Since \((H_3+H_1)(H_3-H_1)=E_2^2\) and \(E_2=2Mu\), either sign gives \(H_3=\pm(M^2+u^2)\) with the same sign. The Gaussian factors make \(u\) even and \(H_3\equiv1\pmod4\), so the sign is positive. Thus \(H_3=M^2+u^2\), \(H_1=M^2-u^2\), and \(H_2=MH\) with \(H^2+4u^2=N^2\). If a prime divided \(M\) and \(u\), it would divide both of the first and third rows' real coordinates and hence their imaginary coordinates by the norm equation. It also divides the second row, contradicting primitivity. So \(\gcd(M,u)=1\).

The two remaining coordinate equalities multiply to \(|H_3\pm E_2|=N^2\) for opposite signs, and \(|H_2\pm E_3|=N^2\) for the same sign. These product identities and their subsequent polynomial consequences are checked in `GaussianCritical.lean`.

### Opposite signs

Here \(|H_3\pm E_2|=(M\pm u)^2\), so positivity and \(H_3<MN\) give \(N=M+|u|\) and \(0<|u|<M\). Replace \(u\) by its absolute value. The two norm equations give

\[
 H^2=(M-u)(M+3u),\qquad E_3^2=u(M-u)(2M^2+Mu+u^2).
\]

The first two factors are coprime and odd, so \(M-u=s^2\) and \(M+3u\) is a square. Since \(M\equiv1\pmod4\), the first square gives \(4\mid u\). The second identity, after removing \(s^2\), gives a square product of \(u\) and \(2M^2+Mu+u^2\). Their only common prime can be 2, and the latter has 2-adic valuation 1. Hence \(u=2v^2\) and \(2M^2+Mu+u^2=2w^2\). Substituting \(M=s^2+2v^2\) gives \(w^2=s^4+5s^2v^2+8v^4\). The rational point \((s^2/v^2,sw/v^3)\) has positive first coordinate on \(y^2=x^3+5x^2+8x\). This contradicts the rank and torsion of [Cremona 56b1](https://www.lmfdb.org/EllipticCurve/Q/56/b/2), reproduced by PARI on the Z840.

### Same signs

The norm equations give \((M^2-u^2)^2=N^2(\pm2MH-N^2)\). Absorb the sign into \(H\). At any prime \(q\mid M\) this gives \((u/N)^4=-1\pmod q\), so \(q\equiv1\pmod8\). Define \(s=H/M\) and \(x=u/M\). The same branch lies on the quartic

\[
 (s^2+4x^2)^2-2s(s^2+4x^2)+(1-x^2)^2=0.
\]

Lean checks the absence of singular points both on the affine chart and at infinity. The smooth plane quartic has genus 3 and is geometrically integral. Faltings alone implies finiteness because the reduced denominator of \(x\) recovers \(M\), and \(N\) is the positive square root of \(H^2+4u^2\). The square conditions below give a full exclusion of this branch. [Faltings theorem statement](https://www.mathe2.uni-bayreuth.de/stoll/papers/rank1.pdf#page=1)

In projective coordinates \((s:x:z)\), write \(Q_1=s^2+4x^2\), \(Q_2=z^2-x^2\), and \(Q_3=2sz-Q_1\). The equation is \(Q_1Q_3=Q_2^2\). A cuboid gives a point of the double cover with \(Q_1=r^2\), \(Q_2=rw\), and \(Q_3=w^2\), where on \(z=1\), \(r=N/M\) and \(w=H_1/(MN)\). The quadrics have no simultaneous projective zero, so on the chart of either nonzero square the cover is unramified. It is geometrically connected. Otherwise the square root of \(Q_1/z^2\) would have poles bounded by the line section \(z=0\), so it would come from a linear form divided by \(z\). Then \(Q_1\) would be the square of a linear form, since a conic cannot contain the irreducible plane quartic. Its rank is two. This makes the cover a smooth curve of genus 5. It is nonhyperelliptic because a quotient of a hyperelliptic curve by an involution has genus zero or is hyperelliptic.

Bruin's formula gives the Prym as the Jacobian of \(y^2=-\det(Q_1+2tQ_2+t^2Q_3)\), using the symmetric matrices of the three forms. Its rational model after inversion and scaling is \(y^2=(x^2+x-4)(x^3-4x+4)\). The exact certificate `critical_four_blocks_prym.gp` certifies class number one in both number fields, generates the square-norm unit classes outside the bad primes, and filters them by the full Kummer images at the real place and at 2, 11, and 17. Two classes survive, giving a rank upper bound of zero since the degree-two polynomial factor already supplies a rational point of order two. Reduction at 3, 5, and 7 gives group orders 10, 16, and 36, so the rational Jacobian has order exactly two. [Bruin's covering theorem](https://arxiv.org/pdf/math/0408069) [Stoll's 2-descent](https://www.impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/98/3/83397/implementing-2-descent-for-jacobians-of-hyperelliptic-curves)

Fix the rational point \(P_0=(1:0:1:1:1)\) on the cover. If \(\iota\) is its deck involution, the Abel–Prym map sends \(P\) to \([P-\iota(P)]-[P_0-\iota(P_0)]\). Equal images of two points \(P,Q\) would give linearly equivalent effective divisors \(P+\iota(Q)\) and \(Q+\iota(P)\). Distinct such divisors would give a degree-two map to the line, contradicting nonhyperellipticity. Identical divisors imply \(P=Q\) because the involution has no fixed points. Thus the cover has at most two rational points. The two choices \((r,w)=(1,1),(-1,-1)\) at \((s,x,z)=(1,0,1)\) already supply them, and both have \(x=0\). Together with the opposite-sign exclusion this closes the whole four-block pattern. The same proof applies when any of the four blocks is a composite product of whole prime powers, provided its primes all go into the same linear factor after the common Gaussian gcd at that direction is removed. The bound is on the product of their squared prime powers, so no step in that argument needs one prime per direction group.

There is also an exact quotient to the genus-one quartic \(y^2=(1+4t)^2-4(1+t^2)^2\), with \(t=H_1/N^2\). Put \(r=N/M\). Then \(r^2=2(1+4t+y)/(1+t^2)^2\), and \(x^2=1-tr^2\). Write \(h_1=H_1/N\). If a prime divided \(h_1\) and \(N\), then \(h_1^2=2MH-N^2\) and \(H^2+4u^2=N^2\) would force it to divide \(H,u\) and finally \(M\), a contradiction. Thus the reduced denominator of \(t\) is \(N\). The inequalities \(M<N<2M\) follow from \(M^2+u^2=H_3<MN\) and \(N^2\le 2MH<2MN\), and give \(|t|<1\). The script `critical_four_blocks.gp` found eight quotient points with abscissa height below \(10^7\) and only the degenerate lift \((r,x)=(1,0)\). This excludes the branch for \(N<10^7\). The quotient Jacobian has rank 1, so its rational points extend beyond the search. [PARI point-search bounds](https://pari.math.u-bordeaux.fr/dochtml/html/Hyperelliptic_curves.html#hyperellratpoints)

## Fixed lists of primes

For a fixed finite set of allowed body primes, divide each Gaussian row by \(D\) and square to get norm-one S-units \(w_1,w_2,w_3\) in \(\mathbb Q(i)\). The full trace is

\[
w_1+\bar w_1+w_2+\bar w_2-w_3-\bar w_3=2.
\]

`trace_no_zero_real_subsum` in `GaussianSupport.lean` proves that every nonempty left-hand subsum has nonzero real part. The theorem of Evertse, Schlickewei and Schmidt then gives finitely many triples of phases. Square roots give finitely many normalized edge ratios, and primitivity determines the integer scale for each ratio. This proves finiteness with all allocation directions and exponents allowed on the fixed set. The S-unit counting theorem gives no numerical height bound in this argument. [Evertse–Schlickewei–Schmidt theorem](https://annals.math.princeton.edu/2002/155-3/p04)

There is an effective result when a largest exponent is balanced. At a block \(p^e\) with gap \(d\), let \(u\) be the primitive cofactor label after maximal gcd removal. The coordinate divisor gives \(p^{2d}\mid u^4-\bar u^4\), which Lean checks. Write \((u/\bar u)^4=\prod_{q\ne p}(\pi_q/\bar\pi_q)^{4b_q}\) with \(|b_q|\le 2E\), where \(E\) is the largest exponent. The product differs from 1, since the ratio bases are independent by their valuations and the residual label is a nonunit. At the Gaussian place above \(p\), each rotation from another prime is a local unit and has logarithmic height \((\log q)/2\). Yu's bound gives \(2d<C\log(8E)\) with a computable \(C\) from the prime list. When \(d=e=E\) this gives a numerical bound on every exponent. With a single unrestricted prime, apply the same estimate at the other primes and use the composite cofactor inequality \(p^e\le6m^4\) to bound its exponent as well. [Yu's explicit bound](https://matwbn.icm.edu.pl/ksiazki/aa/aa89/aa8944.pdf#page=1)

The script `fixed_support_lattice.gp` lowers the first bound using exact congruences. At precision \(p^k\), take the discrete logs of the rotations raised to \(p-1\) in the cyclic group generated by \(1+p\). A gap with \(2d\ge k\) forces the vector \((b_q)\) into the kernel lattice of the resulting linear congruence modulo \(p^{k-1}\). The calculation checks the logs, basis index, and unimodularity of the basis change, then uses the smallest exact Gram–Schmidt length as a lower bound for every nonzero vector. Rescaling the coordinates permits different exponent bounds at each prime. If the lower bound exceeds the radius of the allowed exponent box, the gap is smaller than \(k/2\). An exceptional set can use the same coarse cutoff when its primes form one synchronized Gaussian group, so that the product of their prime powers is bounded by \(6m^4\).

For primes \(5,13,17,29,37\), the first bound was about \(1.3\cdot10^{28}\). The Z840 reduced it first to 4 and then to the individual bounds \((2,2,2,1,1)\). Allowing \(41\) gives \((4,3,2,2,2,2)\), with 1,620 bodies checked and no witnesses. Allowing \(53\) and \(61\) gives \((7,5,4,3,3,3,3,3)\). Of the 245,760 exponent vectors in this last box, the rotation congruences exclude 245,265. The Z840 checked the remaining 495 bodies exactly and found no witnesses. With the five-prime list, the five scans allowing one unrestricted block and the ten scans allowing two synchronized unrestricted blocks also found no witnesses. They use the signed cofactor-square sum from outside the synchronized group to restrict the interior allocations in the group.

## Two conflicting groups at a fixed residual cofactor

For two groups with only extreme allocations, the relative direction pattern of their three rows is either the same or differs. With the same pattern, both groups form a single all-extreme block and the earlier cutoff applies to their entire product. With different patterns, some pair of rows has equal relative direction across the two groups. After fixed conjugations, write the rows as \(A^2B^2X,A^2B^2Y,A^2\bar B^2Z\), with \(X,Y,Z\) of absolute value \(m\). The body diagonal is \(D=mN(A)N(B)\). Each group can contain several primes, with all of them in the same direction in the three rows.

Let \(L\) be the signed sum of \(X^2,Y^2\) and \(C\) the signed square of \(Z\). The Gaussian trace makes \(\Re(A^4(LB^4+C\bar B^4))=m^2N(A)^2N(B)^2\). Eliminating the phase of \(A\) gives a rational square

\[
 J^2=N(L)N(B)^4+2\Re(L\bar C B^8).
\]

For a nondegenerate candidate, \(0<|L|<2m^2\). Equality at either endpoint would make the first two rows equal up to sign or relate them by multiplication by \(i\), depending on the signs in their sum. The parity convention forbids multiplication by \(i\). Equal squared imaginary coordinates would force an even edge to vanish or give a positive integer right triangle with equal legs. With \(B=u+iv\), the polynomial on the right is homogeneous of degree 8. In the variable \(t=(u+iv)/(u-iv)\) its roots are the roots of \(L\bar C t^8+N(L)t^4+\bar L C\). The quadratic in \(t^4\) has nonzero constant and nonzero discriminant \(N(L)(N(L)-4m^4)\). The eight roots are simple, and the double cover of the line is a genus-three curve. Faltings gives finitely many rational ratios \(u:v\) for each cofactor label choice. Since \(B\) is a primitive Gaussian integer, the ratio fixes its norm. The fixed-cofactor Gaussian cutoff now bounds the other group. `GaussianCoherence.lean` checks the binary octic identity, that its value is an integer square, and the additional factorization of the transformed octic through ratios of cofactor labels.

If the rational primes in the second group are drawn from a fixed set, the same proof gives a numerical bound even when the primes in the first group are unrestricted. Divide the octic equation by \(\bar B^8\) to get an S-integral point \((t,J/\bar B^4)\) on the squarefree polynomial equation. Take \(S\) to include the complex place and both primes above each permitted rational prime of \(N(B)\). Writing \(s=|S|\) and \(Q_S\) for the product of the finite prime norms, the coefficient height is at most \(\log(4m^4)\). Bérczes, Evertse and Győry, Theorem 2.2, give

\[
 h(t)\le H=(32s)^{868352s}4^{4096}Q_S^{10240}(4m^4)^{409600}.
\]

The coprimality of \(B\) and \(\bar B\) gives \(h(t)=\tfrac12\log N(B)\), so \(N(B)\le3^{2H}\). The first group has norm at most \(3(mN(B))^2\) by the all-extreme cutoff. Thus \(3(m3^{2H})^3\) bounds the entire body diagonal in this family. [Explicit hyperelliptic height bound](https://publi.math.unideb.hu/paper/1797/download/10_5486_PMD_2013_5748.pdf#page=4)

## Mixed blocks with at most two dominant directions

The large part of a mixed allocation at \(p^e\) is an extreme rotation of size \(p^{e-d}\), where \(d\) is the smaller Gaussian valuation. At each row, the factors left over from this rotation have absolute value \(p^d\). For example, the interior row has \(\pi^{2e-d}\bar\pi^d=\pi^{2(e-d)}p^d\), and the extreme row has \(\pi^{2e}=\pi^{2(e-d)}\pi^{2d}\). A balanced allocation has no large part. After stripping all gaps, the new cofactor is \(m'=\prod p^{d_p}\) and every remaining prime power is represented by an extreme rotation. The coherent classes of these large parts are their three row directions modulo reversal of all three directions at that prime. There are four possible classes.

Fix a finite list of allowed primes. Write \(E\) for the largest original exponent and \(t=\log(8E)\). The same local coordinate argument bounds every \(2d_p\le C_0t\), so \(\log m'\le H_0t/2\) with an explicit \(H_0\) from the prime list. If the large parts have just one direction pattern, the all-extreme bound applies to the product of those parts even though \(m'\) can share some of their primes. The proof uses coprimality of the Gaussian rotation with its conjugate.

With two direction patterns, use the opposed-rotation trace as above, now with cofactor \(m'\). At a prime \(p\) of the first group, \(\bar\pi^{2(e-d)}\mid LB^4+C\bar B^4\). The two leading terms before summing have valuations \(v(L)\) and \(v(C)\) because the second group is a local unit at \(p\). If the valuations differ, the smaller one is at most \(\log(4(m')^4)/\log p\) and already bounds \(2(e-d)\). If they agree, the local unit \(-C/L\) must be approximated by \((B/\bar B)^4\). Its absolute value differs from 1, since \(N(L)\) is even while \(N(C)\) is odd. Thus the linear form is nonzero and Yu applies with this one additional base of height at most \(\log(2(m')^2)\). The fixed-prime valuation is bounded by an explicit constant times \(t^2\). Choose a prime of largest original exponent to conclude \(E\le Kt^2\) with explicit integer \(K\). Since \(\log(8E)<4E^{1/4}\), \((16K)^2\) is an initial bound and binary logarithms reduce it. The script `fixed_support_cutoff.py --two-dominant-groups` calculates the bound. It covers two arbitrary mixed exceptions among balanced primes, including conflicting exceptions, as well as any larger number of mixed blocks that use at most two large-part direction patterns. [Yu's explicit bound](https://matwbn.icm.edu.pl/ksiazki/aa/aa89/aa8944.pdf#page=1)

With three large-part direction patterns, the terms of highest valuation order at a chosen prime can be three distinct monomials in the other rotations. The preceding linear-form estimate compares two monomials via their ratio. An effective substitute for the three-term case would extend this fixed-support cutoff to shapes that remain open here.

## Remaining cutoff problem

The [global Gaussian height and squareclass analysis](gaussian_twist_cutoff.md) relates the gap valuations of body primes to a second formulation that covers arbitrary prime supports.

The full problem allows an unbounded number of split prime powers, includes strictly mixed and entirely extreme allocations, and may leave an unbounded cofactor \(T\). A global cutoff requires an exhaustive reduction that controls the cofactor and the unrestricted direction profiles. For example, `finite_search_of_uniform_prime_caps` proves in Lean that universal bounds \(P,E\) on primes and exponents would make \((P!)^E\) a single finite-search bound.

For unrestricted directions, the real parts of \(z_1z_2\) and \(z_1\bar z_2\) multiply to \(D^2\Re(z_3)^2\) when rows 1 and 2 have positive sign. At a block \(p^e\), write their signed allocations as \(k_i=\nu_\pi(z_i)-e\). The rational contents of the two products at this prime have exponents \(2e-|k_1+k_2|\) and \(2e-|k_1-k_2|\). Since at least one of rows 1 and 2 is extreme, the exponents sum to \(2e\). Removing the rational contents therefore gives two primitive Gaussian products whose real parts multiply exactly to \(\Re(z_3)^2\). At least one product has norm divisible by each \(p\mid D\), so its real part is a unit modulo \(p\). Thus the common signed squarefree part of the two real coordinates is coprime to \(D\). The cancellation identity is checked in `GaussianCoherence.lean`.

The common signed squarefree part can be nontrivial even for Gaussian factors with disjoint norm supports. For all-extreme rows, each primitive product is a fourth power. The factors \(1+4i\) and \(25+8i=(3+2i)(7-2i)\) have coprime norms 17 and 689. The real parts of their fourth powers are 161 and 154721, and their product is \(4991^2\). For the corresponding allocation with third row \(((1+4i)(3+2i)(7+2i))^2\), its real part is \(-3775\), which fails the required equality. This shows why matching squarefree parts alone leaves room for large blocks. The next arithmetic condition is the exact relation with the third row.
