# Three simultaneous twists and a way to recover the starting box from one point

**Follow-up.** The [four linked midpoints](cuboid_reciprocal_frame.md) put all four rational-half tests in the same coordinates. Three pairs at each midpoint must lie in one cubic fiber. The Z840 example shows that even infinitely many individual pairs can miss that condition.

15 December 2026 · [Lean](../CuboidRotationRanks.lean) · [Rotation audit](cuboid_rotation_ranks.py) · [Inverse algorithm](cuboid_rotation_inverse.py) · [Z840 receipt](cuboid_rotation_ranks_receipt.txt)

**The forcing question remains open.** This gives two ways to attack it. First, three failed growing directions require simultaneous rank increases on three fixed curves over the same biquadratic field. Second, in the direction with the smallest starting factor, even one of the resulting points severely restricts the original box. Given that point and a factorization of its denominator, the inverse search takes at most one Gaussian lattice reduction for each choice of two divisors and one modular root up to sign. It needs no scan through possible box sizes.

The parameter identifying the point still ranges over an unbounded set in this argument. The [height cutoff](cuboid_explicit_cutoff.md) is not made practical by this inversion. The results below use no height cutoff.

## A condition that would force the additional point

Adopt the [rotation notation](cuboid_rotation_walk.md). Write \(N=x^2+y^2+z^2=D^2\), \(f,g_0,h\) for the three opposite faces, and use one signed orientation at a time. Put
\[
       T=xf+yg_0+zh,\qquad R=N^2+4T^2,\qquad \delta=\operatorname{sf}(R).
\]
Here \(\operatorname{sf}\) denotes the positive squarefree representative, also for positive rationals. Write \([a]\) for a square class. By the [rational-half criterion](cuboid_rotation_forcing.md), the additional point exists for this direction exactly when \(\delta=1\).

Single out row \(x\) and take the two complementary cosines
\[
       c=(g_0h+yz)/N,\qquad v=(g_0h-yz)/N.
\]
Both are strictly between zero and one and both have rational complementary sine. Their product is \(x^2/N\). In particular they have the **same class** on a perfect input, and changing the signs either preserves or exchanges them. Set \(m_x=\operatorname{sf}(c)\), and define \(m_y,m_z\) cyclically. These three numbers work for all four directions. The identity \(2c_xc_yc_z=(T/N)^2\) gives \([m_xm_ym_z]=[2]\).

Let \(J_x=2(g_0+z)(h+y)\) as in the [shared class calculation](cuboid_rotation_forcing.md). For the three fixed curves
\[
             E_m:\quad Y^2=X^3-m^2X,\qquad m\in\{m_x,m_y,m_z\},
\]
the starting box gives points on \(E_m\) and each growing rotation gives points on **all three** \(E_{m\delta}\), with specified square classes.

Indeed, the rotation preserves \(c\). The new complementary cosine \(v'\) satisfies \([v']=[m_x\delta]\), since \(cv'\) is a nonzero edge square divided by the new squared body. With \(w'\) its rational sine and \(n=m_x\delta\), choose \(a^2=nv'\). Then
\[
        X=-nv'=-a^2,\quad Y=naw',\qquad
        Y^2=X^3-n^2X,\qquad [n+X]=[n-X]=[J_x].
\]
For the last equality, with \(A=(g_0+z)(h+y),\ C_0=g_0h+yz\), we have \((A\pm x^2)^2=2A(C_0\pm x^2)\). Apply this to the new rows and use preservation of the \(J\) classes. The starting-point calculation takes \(v\) in place of \(v'\) and \(\delta=1\). A growing step cannot end at a zero edge by [the earlier nondegeneracy argument](cuboid_rotations.md#why-longer-paths-help-and-a-limit-on-any-fixed-list-of-rotations). Unequal absolute edges exclude a zero sine.

These points have infinite order by the [torsion theorem for congruent-number curves](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf#page=12). One may use a nonsquarefree \(n\), since scaling out its square factor gives a rational isomorphism. A point from a failure maps to
\[
        \left(X/\delta,\ Y/(\delta\sqrt{\delta})\right)\in E_m(\mathbb Q(\sqrt{\delta})).
\]
Conjugation sends it to its negative.

**Rank implication.** If the three chosen growing directions all fail, at least two classes \(\delta_1,\delta_2\) are distinct and nontrivial. Otherwise a prime of their common class divides all three tests, contrary to the [joint gcd theorem](cuboid_companion_sieve.md#a-restriction-on-all-four-transformations). Over the *same* degree-four field \(F=\mathbb Q(\sqrt{\delta_1},\sqrt{\delta_2})\), each of the three curves satisfies
\[
 \mathrm{rank}\ E_m(F)-\mathrm{rank}\ E_m(\mathbb Q)\ \ge 2 .
\]
The two automorphisms reversing just one square root show independence modulo rational points after tensoring with \(\mathbb Q\). Apply each to a proposed rational linear combination fixed by both, and subtract.

Consequently, it suffices to show that **for every pair of independent failure classes among the chosen directions, at least one of the three curves gains at most one rank**. Equivalently for this purpose, ruling out two distinct nontrivial classes supplying the required triples would suffice. For all four directions, ruling out two distinct failure classes forces at least two successes. An alternative is to rule out a failure in a direction with minimal starting factor, which always increases. The rank upper bound and that exclusion are both open.

## Exact denominator restrictions

Use \(B_i=\sqrt{\text{content}_i}\) from the four-coordinate calculation. The product of the four \(B_i\)'s is \(N\). Take direction \(i\), let \(j\) be the direction differing in the singled-out row, and let \(k,l\) be the two other directions. The reduced denominators of \(c,v\) are respectively
\[
                         B_k B_l,\qquad B_i B_j.
\]

To see this, at a prime \(p=\pi\bar\pi\) of \(N\), the two relevant Gaussian rows have \(\pi\)-exponents \(a,b\). The quotient of the unit-length directions has valuations \(a-b,b-a\) over \(p\). The denominator exponent of its real part is \(|a-b|\). For \(a\ne b\) the two conjugate terms in the real part have different valuations, and for \(a=b\) both are integral. All primes of \(N\) are odd split primes. The sum of the two flip exponents for these rows is \(|a-b|\) by the [distance formula](../CuboidRotationWalk.lean) and the addition in the new Lean file. Reversing one row exchanges the two complementary pairs of signs. This proof works for primitive Euler bricks too.

For the rest of the note use
\[
 B=B_i,\quad K=\prod_{j\ne i}B_j,\quad
 g=B_i'\ \text{(the new factor, not the content)},\quad L=T/B.
\]
The point on \(E_{m_j\delta}\) above determines \(v'=-X/(m_j\delta)=P/q\) in lowest terms, and a complementary sine \(S/q\), either sign. Write \(q_j\) for the denominator indexed by the other direction \(j\). Then
\[
 q_j=g B_j,\quad \gcd(q_1,q_2,q_3)=g,\quad
 K=\prod_{j\ne i}(q_j/g),\quad
                 g B=K^2+4 L^2.
\]
Here the three \(q\)'s are indexed locally. The gcd follows because at most two of the four original \(B\)'s share any prime. The update formula follows from \(g B^3=R\). These identities give a joint test across directions too. With \(q_{ij}=B_i' B_j\), every directed three-cycle satisfies \(q_{ij}q_{jk}q_{ki}=q_{ik}q_{kj}q_{ji}\).

**A large common divisor is mandatory.** For a direction with \(B\le K\), the inequalities \(0<T^2\le2N^2\) give \(K<g\) and \(K^2<gB\le9K^2\). If \(B\) is minimal among the four, \(B^3\le K\), so
\[
                 \boxed{K^5<g^3,\qquad B^5<g.}
\]
At most one starting factor is 1, since two factors 1 would give a cosine of denominator 1 strictly between 0 and 1. All nonunit factors are at least 5, so \(K\ge25\) and \(g>8K\).

There is also a congruence. With \(P_0,S_0\) the input numerator pair for \(v\), oriented with the move, the complex double angle gives
\[
 P+iS=\frac{(K-2iL)^2}{B^2}(P_0+iS_0),\qquad
 (K+2iL)^2(P+iS)=g^2(P_0+iS_0).
\]
Put \(C=\gcd(B,K)=\gcd(g,K),\ M=K/C,\ u=L/C,\ Q=B/C,\ n=g/C\). Then \(M^2+4u^2=Qn\), \(\gcd(M,2u)=\gcd(2M,n)=1\) by [the rotation law](cuboid_rotation_walk.md). Taking imaginary parts of the second identity after division by \(C^2\) and reducing modulo \(n\) gives
\[
       n\mid M S+2uP,\qquad g\mid K S+2L P .
\]
There is no need to assume \(\gcd(Q,n)=1\). In particular, given all three denominators and one numerator pair, \(2L\) is just the centered residue of \(-KS/P\bmod g\) for a minimal direction. Indeed \(|2L|\le 2\sqrt 2 K <g/2\). Reversing the sine reverses \(L\). The starting squared body is now forced to be \(K(K^2+4L^2)/g\).

## An inverse search using only one point

Suppose only \(P,S,q\) of a proposed outgoing point are available, with \(P^2+S^2=q^2,\ 0<P<q\), in primitive terms. The other two points and the original body are unknown. For a perfect starting box in a minimal direction, the [square-coordinate theorem](cuboid_rotation_walk.md) gives \(Q=r^2,\ M=m^2\) for positive integers \(r,m\). Here \(m\) is the square root of the reduced denominator of \(T/N\), separate from the three curve parameters above.

1. Try \(g\mid q,\ C\mid g\), with \(g>200,\ C^5<g\). Set \(n=g/C\). We have \(n>64\), since \(C\le2\) gives \(n>100\), and \(C\ge3\) gives \(n>C^4\). From \(B=C r^2\) and \(B^5<g\) we obtain **\(r^{10}<n\)**.
2. Let \(\rho=\gcd_{\mathbb Z[i]}(n,P+iS)\), of norm \(n\). This norm assertion follows prime by prime since the primitive Gaussian numerator has norm \(q^2\) and is oriented entirely to one side at each odd prime dividing \(q\). The residue congruence implies \(n\mid(M+2iu)(P+iS)\) in the Gaussian ring. Its real part follows by multiplying by the unit \(P\bmod n\) and using \(P^2+S^2=0\bmod n\). Hence \(\bar\rho\mid M+2iu\).
3. The quotient has square norm \(r^2\) and is primitive, since \(M+2iu\) is. Unique factorization gives
\[
       m^2+2iu=\gamma\alpha^2,\quad
       \gamma=a+ib\sim\bar\rho,\quad \alpha=x+iy,\quad
       a^2+b^2=n,\quad x^2+y^2=r .
\]
Choose \(x\) odd, \(y\) even by a unit. Then \(a\equiv1\bmod4\), fixing the associate of \(\bar\rho\). The variables \(x,y\) here are Gaussian coordinates.
4. Completing the square gives \((ax-by)^2=a m^2+n y^2\). Since \(m,a\) are units modulo \(n\), try the roots \(\lambda^2 a=1\bmod n\), identifying opposite roots. In \(\mathbb Z[i]/(\bar\gamma)\) we have \(i=-b/a\), so the required pair satisfies
\[
                       \alpha=\lambda m\bmod\bar\gamma.
\]
This is a lattice in \(\mathbb Z[i]^2\) with basis \((\bar\gamma,0),(\lambda,1)\). At most \(2^{\omega(n)-1}\) root choices remain after identifying signs, since \(n\) is odd and \(a\) is a unit.

### Why a single shortest vector suffices

Use squared length \(\ell(z,w)=H|z|^2+|w|^2\), \(H=\lfloor\sqrt n\rfloor+1\). The actual vector obeys
\[
     \ell(\alpha,m)^2=(Hr+m^2)^2 < Hn.
\]
Indeed \(m^4\le nr^2,\ H^2\le4n\) and \(64r^4<n\). The last inequality follows from \(n>64\) for \(r=1\) and \(r^{10}<n\) otherwise. The weighted Lagrange identity gives \(\ell(v)\ell(w)\ge H|\det(v,w)|^2\). For independent lattice vectors their determinant is a nonzero Gaussian multiple of \(\bar\gamma\), so this product is at least \(Hn\). Every shortest vector must therefore be proportional to the actual vector. The latter is primitive, as \(\gcd(m,r)=1\), so only its unit multiples can be shortest. Choose the unit making the second coordinate positive real. This proves completeness for each divisor and root choice.

The code uses exact complex Gauss reduction. Round each component of the projection to its nearest integer and swap if the reduced vector becomes shorter. When it stops, the orthogonal component of the second vector has squared length at least half the first vector's squared length. A Gaussian multiple of norm at least two cannot improve on the first vector. A unit multiple is covered by the nearest-integer reduction. Thus the first vector is shortest. No floating-point approximation is used.

### Recovering the edges

Check the norm identity, oddness, coprimality and all size conditions. Reconstruct \(B=C r^2,\ K=C m^2,\ L=C u,\ N=BK,\ t=L/K\). Undo the double angle,
\[
       V+iW=\frac{K+2iL}{K-2iL}\frac{P+iS}{q}.
\]
The retained cosine solves the quadratic \(c^2-(V+2tW)c+t^2=0\), by \(t=xf/N+cW,\ (xf/N)^2=cV(1-cV)\). Each of the at most two roots gives
\[
 x^2=NcV,\qquad (y\pm z)^2=N(1-cV\pm(c-V)).
\]
Test integer roots, positivity, primitive gcd, all diagonals and the actual forward rotation. Changing the sign of \(S\) only conjugates the data. The bound on the number of candidates is independent of the unknown body once the point is specified. Factoring \(q\) and finding the modular roots are real costs. More importantly, there is no practical uniform list of the points to which to apply this algorithm.

## What the computations establish

The rank implication can be tested without presuming a box. For \((m_x,m_y,m_z)=(5,15,6)\), \((J_x,J_y,J_z)=(1,6,6)\), the audit gives explicit rational points with the required descent coordinates for four independent nonsquare classes. Each also has a rational \(t\) with square reduced denominator and \(1+4t^2\) in its class. The four \(t\)'s are individual controls. They need not be the signed sums of one box.

| Class | \(t\) | Common divisor \(g\) of the three point denominators | \(K\) | Result for these points |
|---:|---:|---:|---:|---|
| 193 | \(5418/97^2\) | 965 | 212224067633136166205 | \(g<K\) |
| 265 | \(264/29^2\) | 53 | 148617420125 | \(g<K\) |
| 505 | \(6/53^2\) | 101 | 23462349866015158203125 | \(g<K\) |
| 2929 | \(24/5^2\) | 2929 | 25 | Only a degenerate source |

In the last row \(9K^2/g<2\) forces \(B=1\). One other starting factor is 1, impossible for a nondegenerate source. The inverse search then tested **each of the twelve individual points separately**, allowing arbitrary partners. None comes from a nondegenerate perfect source through a minimal direction. This excludes those points, not every point on the same curves.

The Z840 also verified 759 linked twist points from 253 nondegenerate moves on 65 primitive Euler bricks and recovered all 201 individual minimum-direction inputs. For these nonsquare-body controls only, the inverse routine was supplied the two actual squarefree parts \(h=\operatorname{sf}(Q), k=\operatorname{sf}(M)\) and used \(Q=h r^2,M=k m^2\). The code loops over the possible Gaussian factors of norm \(h\) and uses the corresponding modified congruence. These controls exercise the reconstruction with known inputs. They are not perfect boxes.

The exhaustive small-Gaussian-factor loop and shortest-vector method agreed on all 1,137 candidate sets in the perfect-source tests and 12,900 in the relaxed controls, before the edge checks. Four planted arithmetic examples with factors of 81, 161, 321 and 641 digits each recovered the expected candidate in one reduction. These last tests supply the intended divisors directly and test the lattice step alone. The 641-digit example has \(r\) just over \(10^{64}\).

~~~sh
lake build
python research/cuboid_rotation_ranks.py
python research/cuboid_rotation_inverse.py
~~~

Lean checks the transfer identities, independent-sign argument, conditional forcing implication, gcd, bounds, residue, quadratic recovery and shortest-vector inequalities. The Gaussian allocation and factorization arguments, elliptic curve and Galois interpretations, lattice algorithm and enumeration are separate mathematical or computational checks. The receipt records the complete build and file hashes.

## Which constraints remain independent?

The three outgoing points share an orientation at the common divisor. Write \(Z_j=(P_j+iS_j)/(g B_j)\) with the actual sine signs. Then \(Z_j\bar Z_k\) is the quotient of two original row directions, since the common rotation cancels. Its reduced denominator is \(B_j B_k\) by the same distance formula. Hence
\[
 g^2\mid P_j P_k+S_j S_k,\qquad g^2\mid S_j P_k-P_j S_k .
\]
The audit checks both assertions. In particular the three ratios \(S_j/P_j\bmod g^2\) agree. They give the **same** oriented Gaussian factor and the same lattice choices when \(g,C\) are fixed. Treating the three shortest-vector events as independent would be an error.

Here is a way to keep the remaining constraint visible. Choose the common primitive Gaussian factor \(\pi\) of norm \(g\) with \(\pi^2\mid P_j+iS_j\) for every \(j\). The divisibilities above force this common orientation prime by prime. Put \(A_j=(P_j+iS_j)/\pi^2\), of norm \(B_j^2\), and
\[
 \Theta=\bar A_1 A_2 A_3+A_1\bar A_2 A_3+A_1 A_2\bar A_3 .
\]
The normalized outgoing rows have pairwise products \(Z_j\), so the sum of their squares is \(\sum Z_k Z_l\bar Z_j=(K-2iL)/K\). Substitution gives \(\pi^2\Theta=g(K-2iL)\). As \(\pi,\bar\pi\) are coprime, there is a single Gaussian integer \(\beta\) with
\[
 \Theta=\bar\pi\beta,\qquad K-2iL=\pi\beta,\qquad
 |\beta|^2=B,\qquad \operatorname{Re}(\bar\Theta\beta^2)=BK=D^2 .
\]
In particular \(|\Theta|^2=K^2+4L^2\) has the class of the rotation test. The missing point exists exactly when this norm is square. The common Gaussian factor alone cannot prove that statement.

**Next global target.** Use the exact three-term expression for \(\Theta\), the small factor \(B\le\min_j B_j\), and the analogous equations for the other growing directions. Ruling out a nonsquare norm in the minimal direction, or in all but one of the four directions, would give the desired increase. The inverse method currently removes the unbounded choice of partners at a specified point, leaving the unbounded choice of the point itself.
