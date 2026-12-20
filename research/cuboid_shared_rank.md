# A third independent point when the body has a residual factor

**New test.** The [three-point index argument](cuboid_shared_index.md) also proves independence when \(N^{10}G^4>2^{43}D^{12}\), with \(G=\prod_i\gcd(i,D)\). In this range halves determine the full saturation index, including when the residual body is one.

**Further extension.** The [shared label estimate](cuboid_shared_abc.md#6-rank-consequence-with-additional-inputs) gives a separate conditional argument for independence at sufficiently large body, including when the residual body factor is one.

**Further restrictions.** The [fourth-division test](cuboid_quartic_line.md#4-stronger-restrictions-when-the-fourth-root-is-generated-by-the-three-points) gives new prime and size conditions on a relation with all three coefficients odd, including an obstruction at primes of even excess.

**Extension.** Outside a [short-point test](cuboid_short_lattice.md#3-a-small-relation-on-the-shared-curve), any dependence of the three shared points forces a relation with even coefficients of absolute value at most 74.

16 December 2026 · [Lean](../CuboidSharedRank.lean) · [Local checks](cuboid_shared_rank.py) · [Z840 receipt](cuboid_shared_rank_receipt.txt) · [The two joined norms](cuboid_projection_ranks.md#what-survives-after-matching-a-body-and-a-third-edge)

**Result for review.** On the single Paulsen–West congruent-number curve of a primitive perfect cuboid, the three points must be independent if
\[
               W=\frac{D}{\gcd(o,D)\gcd(l,D)\gcd(h,D)}>1 .
\]
The labels \(o,l,h\) are the odd, less even and more even edges, respectively. This includes every prime at which the body has a strictly larger exponent than all three edges, even when the leftover factor is itself a square. In particular **a proven upper rank of two on this curve forces \(W=1\)**. There are further tests at each prime of the three remaining gcds in §§4–5. For instance, if \(5^e\Vert D,\ e>0\), rank at most two forces \(5^{e+1}\) to divide one edge.

This is a condition on one curve **shared by the three edges**. The [70 projections per edge](cuboid_projection_ranks.md) generally have other twists. The argument works whatever the ranks on those curves or the older three-point row groups. It neither forces rank zero on a projection nor rules out rank three on the shared curve. It gives no global upper cutoff, and uses no conditional height estimate. The [earlier per-edge lower bounds](cuboid_mixed_quartics.md) remain as before.

[Asiryan, *On the Rank Condition for Perfect Cuboids*](https://arxiv.org/abs/2610.10643) establishes generated rank at least two for every positive configuration, repairing the rank-one argument. The proof below for \(W>1\) starts directly with three local tests and does not require the rank-one result. The rank-two restrictions below apply to any dependence among the three points, even if their ambient curve has high rank.

## 1. How the points arise from the joined norms

Write \(i,j,k\) for any cyclic ordering of the edges and \(f_i\) for the face opposite \(i\). Set
\[
 u_i=\gcd(i,D),\quad g_{ij}=\gcd(i,j),\quad
 r_i=\frac{i}{u_i g_{ij} g_{ik}},\quad B_i=D/u_i,\quad
 \epsilon_h=2,\quad \epsilon_o=\epsilon_l=1 .
\]
No prime divides three of the four core lengths. The three gcds in each denominator are therefore pairwise coprime. After removing the pairwise minima, \(r_o,r_l,r_h,W\) are pairwise coprime. Let
\[
 N=\operatorname{sf}(olhD/2)=\operatorname{sf}(W r_o r_l r_h/2),\qquad
 t_i=\frac{i D}{f_j f_k+j k}\in(0,1).
\]
Here sf means positive squarefree representative. The [existing Lean proof](../CuboidCongruent.lean) gives rational points \(P_i\) of abscissa \(-N t_i\) on \(E_N:Y^2=X^3-N^2X\), together with
\[
             t_o t_l+t_l t_h+t_h t_o=1,\qquad
             1/t_i-t_i=2jk/(iD).                                      \tag{1}
\]
The second identity also follows by subtracting the two expressions for \(iD/t_i\) and \(iD t_i\). The signs of the point ordinates do not affect independence.

Use the two half-angle parameters \(a/b=i/(j+f_k),\ c/d=i/(k+f_j)\) of the [shared norm calculation](cuboid_projection_ranks.md#what-survives-after-matching-a-body-and-a-third-edge). In lowest terms,
\[
 H=(ac)^2+(bd)^2=\delta_i u_j u_k L_i^2,\qquad
 J=(ad)^2+(bc)^2=\delta_i u_j u_k M_i^2,\quad
 \delta_i=1+(i\bmod2).
\]
The roots are positive and coprime. The sum, difference and product identities there give
\[
 \boxed{t_i=M_i/L_i,\qquad L_i M_i=W r_i u_i^2/\epsilon_i.}             \tag{2}
\]
Indeed \(J/H=(f_jf_k-jk)/(f_jf_k+jk)=t_i^2\). For the product use \(2ab=\ell_1 i/g_{ij},\,2cd=\ell_2 i/g_{ik}\). Here \(\ell_s\) is 2 for two odd parameters and 1 otherwise. The quantity \(\ell_1\ell_2/(2\delta_i)\) is 1 for the first two edges and \(1/2\) for the most even edge. Hence \(L_i M_i=2abcdD/(i\delta_i u_j u_k)\) gives the stated formula. In particular \([t_i]=[W r_i/\epsilon_i]\).

This identifies the shared curve directly from the 70-projection data. Let \(m_i\) denote the class on the two \(j=1728\) projections of row \(i\), and \(m_{0i}=[iD]\) the flat class. The [three-row product identity](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case) gives
\[
          [N]=\prod_i m_i/m_{0i}, \qquad m_i/m_{0i}=[t_i]=[W r_i/\epsilon_i].
\]
Indeed \([f_j f_k+jk]=m_i\) and \(\prod_i m_i=[2]\). Thus the three mismatch labels alone determine which extra rank to test. If the product has rank upper bound two, the search only has to retain \(W=1\) and the restrictions below. This does not give an absolute bound on the possible products.

## 2. Two tests at 2

Write \(S=(0,0), T=(N,0), U=(-N,0)=S+T\). The rational torsion of a [congruent-number curve](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf) consists just of these three points and infinity \(O\). If the three points are dependent modulo torsion, choose a primitive relation
\[
       m_oP_o+m_lP_l+m_hP_h=Z\in\{O,S,T,U\}.                            \tag{3}
\]
At each place pass to \(Y^2=X^3-X\) over the field with \(\sqrt N\) adjoined, dividing the coordinates by \(N,N\sqrt N\). The new abscissas are \(-t_i\). Use the same letters for the torsion points, now at abscissas \(0,1,-1\). Their two binary coordinates refer to the basis \(S,T\).

Let \(\nu_2(l)=a,\ \nu_2(h)=b\). Then \(a\ge2,\ b\ge a+2\) by the face triangles. The right side of (1) has valuations \(1+a+b,1+b-a,1+a-b\) in order. Thus \(t_o,t_l\) are units. For either unit, of \(1+t_i,1-t_i\) one has valuation 1 and the other valuation \(a+b\) or \(b-a\), respectively. Also \(|\nu_2(t_h)|=b-a-1\).

Translating a point of abscissa \(-t\) by \(T\) changes that abscissa to \((t-1)/(t+1)\). Apply this to \(P_o,P_l\) alone. Then translate each of the three resulting points by \(S\) if its abscissa has positive valuation, which changes \(X\) to \(-1/X\). The new abscissas all have negative valuation. The three translated points lie in the kernel of reduction at infinity, at respective depths
\[
                   (a+b-1)/2,\quad (b-a-1)/2,\quad (b-a-1)/2.          \tag{4}
\]
Depth means the valuation of \(-X/Y\), normalized by \(\nu_2(2)=1\). The last two depths coincide and are strictly smaller than the first.

No nonzero point of order two belongs to this kernel, since all three roots are integral. Thus the translated relation has right side \(O\). Comparing the \(T\) coordinates of the translations gives the first test below. At the lowest depth the quotient is additive of characteristic two. Exactly one odd coefficient on the two shallowest terms would give a nonzero residue. This gives the second test.
\[
         Z_T=m_o+m_l\bmod2,\qquad m_l=m_h\bmod2.                       \tag{5}
\]
Only the formal group at infinity is used at 2, so good reduction of the entire curve is unnecessary. See [Silverman, Chapters IV and VII](https://www.math.ens.psl.eu/~obenoist/refs/Silverman.pdf#page=204) for the kernel and its filtration. The depth assertion also follows by substituting a negative-valuation \(X\) into \(Y^2=X^3-X\).

## 3. A prime in the residual body

Suppose \(p\mid W\). This is an odd prime and
\[
             \nu_p(D)>\nu_p(o)+\nu_p(l)+\nu_p(h).
\]
Indeed at most one edge has positive valuation here, and its entire valuation has been removed in forming \(W\). Thus each \(2jk/(iD)\) has negative valuation. By (1), each \(t_i\) is either a pole or a zero. At this good prime on the fixed model each point reduces to \(O\) or \(S\), respectively. This works at primes of \(N\) too, after the indicated field extension.

There are **one or three poles**. Three zeros violate (1) and two poles give a unique term of least valuation in the sum in (1). In particular the sum of the three reductions is \(O\). Equation (3) implies \(Z_T=0\) since the four two-torsion points stay distinct. By (5) and primitivity all three coefficients are odd. Reducing (3) at \(p\) now gives \(Z=O\). But at the real place all three points lie on the nonidentity component since \(-N<X<0\). An odd sum cannot be \(O\). This proves independence.

Equivalently, on the generated group modulo torsion the first row is the difference of the \(T\) coordinates at 2 and \(p\), with values \((1,1,0)\). The second row \((0,1,1)\) is the leading formal residue in (4) after subtracting the unique translating torsion, composed with a binary linear functional nonzero on both shallow residues. Such a functional exists whether the two residues are equal or linearly independent. The third row is the difference of the real component and the \(S\) coordinate at \(p\), and has odd weight. Each row kills torsion. The [Lean argument](../CuboidSharedRank.lean) proves independence abstractly from these three tests by descent on the sum of the absolute coefficients.

## 4. Consequences even when every body prime is covered

Assume a primitive relation (3), so \(W=1\). By (5) and the real component the possibilities are exactly the following necessary patterns, in order \(o,l,h\).

| Coefficients modulo 2 | Torsion \(Z\) |
|---|---|
| 111 | \(S\) |
| 100 | \(U\) |
| 011 | \(T\) |

For either of the last two patterns one has
\[
      r_o=1,\qquad u_o=A B,\quad A>B>0,\quad \gcd(A,B)=1,\quad
      A^2+B^2=2K^2 .                                                    \tag{6}
\]
In particular \(u_o>1\), and **every** prime of \(u_o\) is \(1\bmod8\).

To see this, take an odd prime at which one edge \(i\) has valuation larger than the sum of the other two and the body. This is precisely an odd prime of \(r_i\). By (1) \(t_i\) is a zero or pole, and the other two parameters are units congruent to \(1\) or \(-1\). Consequently \(Z_T=m_j+m_k\bmod2\). For \(i=o\) this is zero by (5), impossible for the last two patterns. As \(o\) is odd, \(r_o=1\). Equation (2) now gives \(L_o=A^2,\ M_o=B^2,\ AB=u_o\) with coprime positive integers \(A>B\).

Use the [split descent character](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) \([X-N]\) on the rational model, with its conventional value \([2N^2]\) at \(T\). At \(P_i\) it equals \([-N(1+t_i)]\). In case 100 comparison to \(U\) gives \([1+t_o]=[2]\) immediately. In case 011 comparison to \(T\) gives \([(1+t_l)(1+t_h)]=[2]\).

For clarity, when \(W=1\) the product \(\prod_i(1+t_i)\) has even valuation at every odd prime. If the total exponent in \(olhD\) is even, this follows from (1). A pole of \(t_i\) has even order, and for a unit near \(-1\) the valuation of \(1+t_i\) equals that of \(2jk/(iD)\). Otherwise a single edge has excess exponent, since no prime divides three lengths and the body has no excess. Write \(i\) for that edge. If \(t_i\) is a zero, \(t_j,t_k\) reduce to the same sign by (1), so either both contribute odd valuations or neither does. If \(t_i\) is a pole, the other signs are opposite by (1) divided by \(t_i\). Exactly one contributes an odd valuation and the pole contributes another. This proves the assertion.

Thus also in case 011 the only possible prime in the class of \(1+t_o\) is 2. Since \(t_o=(B/A)^2\) is an odd unit square, \(\nu_2(1+t_o)=1\). Positivity gives \([1+t_o]=[2]\), proving (6). A prime dividing \(AB\) cannot divide \(K\), so 2 must be square there. It also divides \(D\) and is \(1\bmod4\), because the two other unit edges have squared sum zero modulo this prime. This proves the claim modulo 8.

## 5. A group test at the prime factors of each scale

For either even edge \(i\), every prime \(p\mid u_i\) must satisfy
\[
                             (B_i/p)=1,                                \tag{7}
\]
where the parentheses denote the Legendre symbol. In the 111 case the odd edge has the condition \((2B_o/p)=1\) at all its scale primes too. The proof actually gives a stronger finite-group condition whenever the edge and body exponents agree.

Here \(W=1\), so \(p\nmid B_i\) and \(\nu_p(i)\ge\nu_p(D)\). Put \(a=i/D,\ b=f_i/D\), both \(p\)-integral with \(a^2+b^2=1\). At this prime \(j,k\) are units and \(\zeta=k/j\bmod p\) satisfies \(\zeta^2=-1\). If \(a\) is a unit, then \(t_j,t_k\) are units different from \(\pm1\bmod p\). Indeed \(f_k=\sigma j\bmod p\) with \(\sigma=\pm1\), so
\[
                 1/t_j=\sigma b+\zeta a\bmod p .
\]
The product of this expression with \(\sigma b-\zeta a\) is 1. The analogous formula holds for \(t_k\). The parameter \(t_i\) is either a zero or a pole. Write \(e=1\) for a zero and \(e=0\) for a pole. At the good reduction of the fixed curve the reduction of \(P_i\) is \(eS\).

Let \(I(X,Y)=(-X,\zeta Y)\), so \(I^2=-1\) on the group and \(I\) fixes \(S\) and exchanges \(T,U\). If \(e=0\), then \(t_k=-t_j\) in the residue field. If \(e=1\), then \(t_k=1/t_j\). Both statements follow from (1). Hence
\[
               \bar P_k=\pm I\bar P_j+eS .
\]
Use this in (3) and put \(P=\bar P_j,\ m=m_j,\ n=\pm m_k\). Then
\[
            mP+nIP=Z-e(m_i+m_k)S=:Z'.                                  \tag{8}
\]
For 111 the right side is \(S\) and both coefficients are odd. For 100 and 011 with \(i\) even the right side is \(T\) or \(U\) and the two coefficients have opposite parity. In all these cases **some odd multiple of \(P\) must be \(T\) or \(U\)**.

Indeed apply \(m-nI\) to (8). In the first case \((m^2+n^2)P=O\) and \(q=(m^2+n^2)/2\) is odd. Then \(R=qP\) is two-torsion and \(R+IR=S\) by multiplying (8) by \(q\). In the second case \(q=m^2+n^2\) is odd and \(R=qP=mZ'-nIZ'\) is \(T\) or \(U\). These are the Lean lemmas cm_both_odd and cm_opposite. The test is evaluated by taking the odd part of the order of \(P\) and multiplying \(P\) by it. This retains the full information at 2 in the finite group.

In particular \(t_j\) must be square modulo \(p\). To see why the twist matters, use \(Y^2=X^3-d^2X\) over \(\mathbb F_p\), with \(d\) chosen so \(d^3(t_j-t_j^3)\) is square. The point at \(X=-d t_j\) is defined over \(\mathbb F_p\) and maps to \(P\) up to sign over the algebraic closure. An odd multiple equals the root \(d\) or \(-d\). The descent character \([X]\) over \(\mathbb F_p\) is unchanged under odd multiplication. Since \(-1\) is square this implies \([t_j]=1\). Using \(v=1/t_j\), one has \((1+v)^2=2(1+\sigma b)v\), so \(2(1+\sigma b)\) is square modulo \(p\).

In the primitive triangle of hypotenuse \(B_i\), \(B_i\pm f_i/u_i\) are twice squares for even \(i\), and squares for odd \(i\). This follows from their square product and the gcd of the two factors. For odd \(i\) the same formula gives the extra factor 2 in the character. If \(a\) is a nonunit, \(b\equiv\pm1\), so use the sign with \(\sigma b=1\) and the same square conclusion holds without (8). This proves (7) and the stated odd-edge variant.

At 5 the only possible values \(t_j\ne0,\pm1\) are 2 and 3, both nonsquares. This excludes equality of exponents at 5 for either even scale or any scale in case 111. In the two other cases (6) forbids 5 on the odd scale entirely. As \(W=1\), this proves the opening consequence for every positive power of 5 in \(D\).

## 6. Testing the relation at moving primes of the faces

Take any odd \(p\mid f_i\) with \(p\nmid olhD\). Equivalently \(p\) divides the primitive factor \(F_i=f_i/(g_{jk}u_i)\) **and** divides none of the four core lengths. Keep that last condition since a face can have excess valuation. Normalize \(i=1\) modulo \(p\). Then
\[
       D=\pm1,\quad k=\zeta j,\quad \zeta^2=-1,\quad
       f_k^2=1+j^2,\qquad f_j^2=1-j^2.
\]
In particular \(p\equiv1\bmod4\), and \(N\) is square locally since \([N]=[Djk/2]\) here and \(2\zeta=(1+\zeta)^2\). Formula (1) and the definitions give \(t_j=-t_k=\pm\zeta\). On the fixed curve the corresponding two points both double to \(S\) by duplication at \(X^2=-1\). Their sum and difference each lie in \(\{T,U\}\), since their abscissas are different. Neither point is at infinity.

Consequently pattern 111 requires an odd multiple of \(P_i\) to be \(T\) or \(U\) here too. For 100 or 011 and **even** \(i\), doubling the relation gives instead
\[
                          [2m_i]\bar P_i=S.                            \tag{9}
\]
In particular \(m_i\ne0\) whenever there is such a prime. At **all** such primes of the same face, the 2-part of the order of \(\bar P_i\) must be exactly \(2^{2+\nu_2(m_i)}\), and its unique point of order two must be \(S\). This is 4 in pattern 011 and at least 8 in pattern 100. Thus a disagreement of these orders at two primes on one face excludes both unequal patterns. The finite order test on just one face prime can also be combined with tests on the body scales.

Here \(t_i\) is square modulo \(p\), because \(t_i=D(f_j f_k-jk)\) and
\[
       (f_k+\zeta f_j)^2=(1+\zeta)^2(f_k f_j-\zeta j^2).
\]
So every multiple of \(P_i\) with nonzero finite abscissa has square abscissa by the first descent character. If \(p\equiv5\bmod8\), (9) would give a half of \(S\) with abscissa \(\pm\zeta\), a nonsquare. This congruence alone is also consistent with (6). In fact for 100 or 011, (2) gives
\(F_l F_h=(A^4+B^4)/2\), so every odd prime of this product is already \(1\bmod8\). The order and distinguished-root requirements in (9) keep more information.

The [finite-field script](cuboid_shared_rank.py) enumerates all normalized \(j\), both signs of \(D\) and of \(f_jf_k\) for split primes through 400. Reversing \(\zeta\) only changes the choices by an overall sign and sign of \(f_jf_k\), already included. At 17 and 41 none of the tested abscissas has an odd multiple at \(T\) or \(U\). Thus an unshared face prime 17 or 41 excludes 111. In particular, if one of these occurs on a face **and** (6) is impossible, the three points are independent. This test applies to arbitrarily large boxes.

## 7. Checks and scope

The [local program](cuboid_shared_rank.py) verifies (2) on 98 two-face controls. It uses the two available faces only and does not treat a missing face as square. It also checks 1,568 signed 2-adic configurations, 1,880 with odd body excess, and 1,776 with odd edge excess. These are local solutions generated separately at each prime. The proof uses the symbolic valuations, independently of these checks.

For the 24 primes \(p\equiv1\bmod4\) up to 251 the program enumerates all \(t\in\mathbb F_p^\times\setminus\{1,-1\}\). Among 2,656 local inputs, 1,304 pass the square condition and 892 pass the stronger group test. On the first four primes it also evaluates (8) directly for coefficient pairs from 0 to 7. The figures describe this local test only. They give no global density estimate.

The [Lean module](../CuboidSharedRank.lean) verifies the two norm roots' ratio, half-angle identity, valuation inequalities, pole parity, the abstract independence proof, the two group calculations, and the algebra of the character and Pell tests. The construction of the reduction homomorphisms, standard local group theory, the geometric and valuation arguments, the use of descent characters, and assembly into a cuboid statement remain mathematical inputs outside Lean. The source and the [receipt](cuboid_shared_rank_receipt.txt) are saved for review. This proof does not require the proposed all-height torsion exclusion on the 70 projections.

For the unresolved search the distinction is now sharp. A body with \(W>1\) needs a shared twist of rank at least three, even if the excess has even exponent at every prime. If the shared points are dependent, all body factors are allocated to edges, the [balanced Gaussian constraints](gaussian_block_coupling.md) apply, and (6) or the full 111 test applies. The shared twist \(N\) still varies. An independent upper bound or a contradiction for high-rank triples is needed.
