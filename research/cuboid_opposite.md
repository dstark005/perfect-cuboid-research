# Opposite gcds in the six cuboid rotations

**Follow-up.** The [second pair of rotations](cuboid_complement.md) gives an unrestricted leading exponent of \(0.5604\). At \(0.5603\) the only possible exceptions have two low rows and exactly seven or eight primes above \(H^{.1434}\) in the shared class.

The [next coefficient argument](cuboid_next_coeff.md) gives a stronger bound on the number of records covering both of the configurations below. The issue of whether either configuration can occur remains open.

16 December 2026 (Central time) · [Lean](../CuboidOpposite.lean) · [Controls](cuboid_opposite.py) · [Runner](cuboid_opposite_run.sh) · [Z840 receipt](cuboid_opposite_receipt.txt)

**Result for review.** The [joint determinant](cuboid_joint_det.md) gives a full interval estimate with leading exponent 0.565. Here is a structural reduction for going below it, applicable even when the three cosine pairs are independent. Write \(H\) for an integer limit on the primitive body \(D\), \(L=\ln H,\ \ell=\ln L\ge10^7\). There is a list of at most
\[
                       H^{0.5649+180000/\ell}                           \tag{1}
\]
projected records with the following alternative. Every genuine box through \(H\) is covered by the list **or** satisfies all the restrictions below. The list alone has not been proved to cover every box.

* Each edge label \(m_i\) is low, \(H^{0.8369}/4<m_i<H^{0.8706}\), or high, \(m_i>H^{1.1298}\). At least two are low. If any is high, the shared label \(N\) is also above \(H^{1.1298}\).
* For **each low row**, both rotations have four square roots of the form \(d_i=P_i s_i\) with distinct primes within a rotation, \(H^{0.1441}<P_i<H^{0.1471}\), and \(\prod s_i<H^{0.003}\).
* If **all three rows are low**, each of the three pairwise edge gcds must contain **exactly two** primes above \(H^{0.1441}\). These six primes are distinct, all below \(H^{0.1471}\). They occur to exponent one in both edges that share them.
* If **exactly two rows are low**, the high edge shares exactly two such primes with each of the two low edges. The gcd between the two low edges has none of them. Its odd squarefree part is between \(H^{0.0669}/64\) and \(16H^{0.1949}\).

The first result below also gives a cheaper separate cover of the entire region with large product of the six gcds. All the counts concern [coupled projected records](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules). Neither the size of the list in (1) nor the structural conditions on its complement give a practical search yet.

## 1. An exact identity on the shared curve

For distinct edges \(i,j,k\) use
\[
 u_i=(i,D),\qquad g_{ij}=(i,j),\qquad A_i=u_i g_{jk},\qquad
 P=A_xA_yA_z,\quad U_i=\operatorname{sf}(u_i),\quad
 G_{ij}=\operatorname{sf}(\operatorname{odd}(g_{ij})).
\]
Parentheses denote gcd, and \(\operatorname{odd}\) removes the power of two. The six gcds are pairwise coprime since no prime divides three core lengths. In particular \(P\) uses the **full** gcds. Write \(r_i=i/(u_i g_{ij}g_{ik})\), \(W=D/(u_xu_yu_z)\), and let \(\epsilon_i=2\) on the edge of highest 2-valuation and 1 otherwise. With \(f_i\) the opposite face, put \(C_i=f_jf_k+jk,\ V_i=f_jf_k-jk,\ m_i=\operatorname{sf}(C_i)\) and \(N=\operatorname{sf}(xyzD/2)\).

In lowest terms \(t_i=iD/C_i=M_i/L_i\). The [shared norm identities](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms) give
\[
 \epsilon_i L_i M_i=W r_i u_i^2,\quad
 \epsilon_i(L_i^2-M_i^2)=2r_jr_k g_{jk}^2,\quad
 (C_i,V_i)=\epsilon_i A_jA_k(L_i^2,M_i^2) .                           \tag{2}
\]
The last display uses ordered pairs for the last equality. For a direct check, \(1/t_i-t_i=2jk/(iD)\) and \(\gcd(L_i M_i,L_i^2-M_i^2)=1\). The gcd of \(iD\) and \(2jk\) is \(\epsilon_i A_jA_k\) by the six disjoint minima. At 2 the edge valuations are \(0,a,b\) with \(2\le a\le b-2\), giving the extra factor exactly on the last edge. Equation (2) follows by reduction and \(C_iV_i=i^2D^2\). In particular \(L_i^2\le H^2/(A_jA_k)\) since \(C_i\le D^2\) by Cauchy.

For a primitive pair \(r>w>0\) write the forms \(r,w,r+w,r-w\) as \(a_i d_i^2\) with \(a_i\) squarefree. Let \(J(r,w)=\prod d_i\) and \(\kappa(r,w)=\gcd(a_3,a_4)\in\{1,2\}\). Define
\[
       K^2=xyzD/(2NP^2)=Wr_xr_yr_z/(2N).
\]
This is an integer square since the last edge has at least two excess factors of 2. Multiplying the first two formulas of (2) gives
\[
 \boxed{\epsilon_i\kappa(L_i,M_i) J(L_i,M_i)=2K A_i.}                 \tag{3}
\]
Indeed the class of the product of the four forms is \(N\), and only the last two squarefree factors can intersect. If \(\epsilon_i=2\), the product \(L_i M_i\) is even, so \(\kappa=1\). On the other rows either value is possible. Thus \(A_i\mid J(L_i,M_i)\) always. The odd part of the gcd of any two of these three \(J\)'s is exactly the odd part of \(K\). Simply setting \(J=KA_i\) on every row would miss a factor of two.

## 2. Covering all large products of gcds

For either \(\gamma=113/213\) or \(0.5649\), the region \(P\ge H^{2-\gamma}\) is covered by at most \(H^{\gamma+175000/\ell}\) records. In particular all three \(m_i>H\) are covered at the smaller exponent, since \(\prod m_i\le2P^2\) by (2).

If some \(A_i=a\le H^\gamma\), then \(L_i^2\le aH^\gamma\). Enumerate every ordered factorization of every such \(a\) into four pieces. Require each piece to divide the corresponding root in the four forms of a primitive pair \(L_i,M_i\). This includes an allocation by (3), even for composite \(a\). Restrict to pairwise coprime pieces as the four roots are pairwise coprime. The determinant between two such pairs is divisible by \(a^2\), giving at most \(1+H^\gamma/a\le2H^\gamma/a\) slopes per allocation. Summing costs at most \(2H^\gamma(1+L)^4\). Read \(N\) from the product of the four forms, discarding \(N>H^{2\gamma}\), impossible by (3) and \(2NP^2\le H^4\).

Otherwise each \(A_i>H^\gamma\), so \(L_i^2\le H^{2-2\gamma}\) and \(N\le H^{4-6\gamma}/2\le H^{2-2\gamma}\). Use the label count of [the joint determinant](cuboid_joint_det.md) at \(H'=\lceil H^{2-2\gamma}\rceil\). Its leading exponent relative to \(H\) is \((113/200)(2-2\gamma)\le\gamma\), with equality at \(113/213\). Here \(\ln\ln H'\ge\ell-1\), and \(\ln H'\le(2-2\gamma)L+1\). In both cases the [packing step](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) uses the original \(H\) for abscissas and applies since \(2\gamma<8/7\). Its cost, including constant factors, is below \(H^{520/\ell}\). This proves the separate claim. No \(A_i\) or \(P\) has to be known in advance.

## 3. A second cut inside the determinant estimate

From now on set
\[
 b=0.5649,\quad \sigma=0.5001,\quad B=H^b,\quad A=H^{2\sigma-b}=H^{0.4353},
 \quad \theta=2b-2\sigma=0.1296,\quad Z=H^{1/\ell}.
\]
Include the second cover of §2. Include also all labels at most \(B\). If a row with \(m_i\le B^2\) has \(u_i\ge H^{1-b}\), include its label as follows. Enumerate primitive Pythagorean triangles with hypotenuse at most \(B\) and both choices of the leg. There are at most \(2B\) choices by Euclid's parameters. For the reduced \(i/D=a/c\) one has \(m_i\mid ac\) by the [cosine gcd formula](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case), so list all squarefree divisors. This costs at most \(2B Z^{10}\) labels by splitting primes at \(\sqrt L\) as in the earlier divisor estimates.

Consider any row with \(m_i\le B^2\). Use its two [rotation pairs](cuboid_seven_cover.md#2-a-short-pair-with-the-right-square-class), whose leading coordinates multiply to at most \(\sqrt8 H\). If one is at most \(2H^{1-\sigma}\), apply the joint label bound with \(H'=\lceil H^{2-2\sigma}\rceil\) when \(m_i\le H'\). The leading exponent is \(0.565\cdot0.9998=0.564887<b\). For \(m_i>H'\) such a pair has \(J\le4\sqrt{H'}\le4B\) and is included by the small-product count below. Thus outside the cover **both** leading coordinates lie between \(2H^{0.4999}\) and \(2H^{0.5001}\).

For any primitive pair \(0<w<r\le2H^\sigma\) with label at most \(B^2\) use the [elementary counts](cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) with \(AB=H^{2\sigma}\). Include \(J\le4B\), the subset cases with product in \([A,4B]\), and \(J_3>B\), where \(J_3\) is the product of the three largest roots. The conic cost works since \(3\sigma-5b/3<b\). Include any other case with a divisor of \(J\) in \([A,B]\) by the four-piece determinant gap used in §2, now giving \(1+4H^{2\sigma}/a^2\le5B/a\) per allocation.

If any \(m_i>B^2\), the reduced \(t_i\) has denominator at most \(H^{1-b}\). When \(N\le B^2\), include this pair by the same elementary rules with the smaller height \(H^{1-b}\) and threshold \(A'=H^{2-3b}\). Indeed \(J>4B\) forces \(J_3\ge J^{3/4}>A'\), and \(3(1-b)-5b/3<b\). This proves the assertion about \(N\).

The remaining rotation pairs have \(J>4B,\ J_3<A\). Group by \(RB\le J<2RB\) for dyadic \(R\ge4\). **Include the ranges \(R\le H^{0.0145}\)** by the joint determinant. Here are the changes that justify its use even on these longer rotations.

* Use the same \(T=RV,\ V=\lceil H^{0.0059}\rceil\), four factors \(F_i\) and two offset arguments as in [§§2–5](cuboid_joint_det.md#2-the-two-interval-lengths-and-the-product-correction). Normalize roots by \(RH^{0.1296}\). The product correction is now \(\prod F_i\ge H^{0.0465}/(4R^3)\) since \(b-4\theta=0.0465\). The coefficient bounds are \(2H^{0.2409}R^{-2}F_i^{-2}\).
* With \(U=\log_2 H,\ v=\log_2 R,\ w_0=U/\ell\), replace \(M\) in (6) there by \(1+0.2409U-2v+128w_0\), and \(Q\) by \(0.5184U+4v+2\log_2(F_3 F_4)\). The width is unchanged. Both strict inequalities hold for \(v\le0.0145U\), as checked by “both_gaps”. The coefficient bounds including the possible second application are still below \(H^{1/4}\), and \(4H^{0.2409}Z^{256}<H^{0.2592}\) gives the terminal contradiction. Interval lengths only decreased relative to the earlier maximum. Thus the two resultant bounds, distance selection and count by completing squares apply unchanged.

One last slope estimate removes unbalanced forms. In the ranges still at issue \(J>H^{0.5794}\), so \(J_3\ge J^{3/4}>H^{0.43455}\) and \(J_3<A\). Include pairs with \(\min(w,r-w)\le H^{0.498}\). Their slopes lie within \(H^{-0.0019}\) of 0 or 1 since \(r>2H^{0.4999}\). For a prescribed triple of largest roots the cost per end is at most
\[
               1+4H^{1.0002-0.0019}/J_3^2\le5B/J_3
\]
because \(0.9983-0.43455<b\). Summing reciprocals over all four choices of the triple costs at most \(40 B(1+\ln B)^3\).

In each of these covers there are at most \(H^{b+175000/\ell}\) projected records, using \(B^2<H^{8/7}\) for packing. The scaled label estimates use \(\ln\ln H'\ge\ell-1\) before packing. Even a factor 100 for combining all rules fits in (1).

Outside this union, for **both** rotations of every row with \(m_i\le B^2\),
\[
  H^{0.5794}<J<A^{4/3},\qquad J_3<A,\qquad H^{0.8369}/4<m_i<H^{0.8706}.
\]
For the upper bound divide \(16H^{4\sigma}\) by \((4B)^2\). For the lower bound three forms exceed \(H^{0.4999}\), the fourth exceeds \(H^{0.498}\), and the product is \(m_i(\kappa J)^2\le4m_i A^{8/3}\). At least one low row exists since \(P<H^{2-b}\) and \(B^6>2H^{4-2b}\). Two high rows together with even one low row would give
\[
        \prod m_i>H^{2(1.1298)+0.8369}/4>2H^{2(1.4351)}>2P^2 ,
\]
impossible. Thus **at least two rows must be low**.

There is no divisor in \([J/B,J/A]\) by taking complements. Since \((J/B)^2<J/A\), all prime factors below \(J/B\) together have product below \(J/B\), counting multiplicity. Otherwise the first partial product reaching the interval would still be in it. Thus each \(d_i>J/A\) has a prime above \(J/A>H^{0.1441}\), and at most one since \(d_i(J/A)^2<J_3<A\) yields \(d_i<H^{0.1471}\). The small factors together have product below \(J/(J/A)^4<H^{0.003}\). Also
\[
         H^{0.2038}<a_i\le4H^{0.2119}\quad\text{on all four forms}.          \tag{4}
\]
This uses \(0.498-2(0.1471)=0.2038\). A large **prime** below means one above \(H^{0.1441}\).

## 4. How each side splits across two rotations

In row \(x\) let \(g^2=x^2+z^2,\ k^2=x^2+y^2\). With primitive rotations \((s,t),(q,p)\) write
\[
 (D+k,D-k,g+x,g-x)=\lambda(sq,tp,tq,sp),\qquad \lambda\in\{1,2\}.
\]
The common factor is the gcd of the four entries, which divides 2 by primitivity and odd \(D\). The corresponding entries for the second side are
\[
 \lambda\big((s+t)(q+p),(s-t)(q-p),(s+t)(q-p),(s-t)(q+p)\big)
             =2(D+g,D-g,k+x,k-x).
\]
First take the \(z\)-side slots \(s,t,q,p\). Their four odd squarefree parts, in that order, have the form
\[
            U_1G_1,\quad U_2G_2,\quad U_2G_1,\quad U_1G_2,\qquad
        U_1U_2=U_z,\quad G_1G_2=G_{xz}.                               \tag{5}
\]
Here the subscripts 1,2 denote local pieces of the two specified gcd classes. The same formula holds with \(z\) replaced by \(y\) for \(s+t,s-t,q+p,q-p\).

To verify (5), at any odd prime the minima of the valuations of \(D\pm k\) and \(g\pm x\) equal the valuations of \(u_z,g_{xz}\), respectively. At most one is positive. Each pair of slots from the same rotation has minimum valuation zero. If the four valuations are \(a,b,c,d\) in slot order, then
\[
 \min(a+c,b+d)+\min(b+c,a+d)=\min(a+b,c+d),\qquad
 a+b+c+d=2\nu(z).
\]
Consequently each rotation contributes the same parity, the parity of the gcd minimum. A positive first minimum places the two positive slots at \(s,p\) or \(t,q\), a positive second at \(s,q\) or \(t,p\). This proves (5). For the second side use the displayed identities and odd primes, so the factor two is harmless. In particular the product of the four corresponding roots, after removing powers of two, equals
\[
                       \operatorname{odd}(z)/(U_zG_{xz})              \tag{6}
\]
and likewise for \(y\).

Every odd prime of \(g_{yz}\) divides neither \(x\) nor \(D\). Its entire \(z\)-valuation appears doubled in one \(z\)-slot, and its entire \(y\)-valuation doubled in one \(y\)-slot. These slots must be in different rotations since no two forms from one rotation share an odd prime. Thus \(\operatorname{odd}(g_{yz})\) divides both \(J\)'s. On a low row any large prime of this gcd has exponent one in **each** of \(y,z\), since it has exponent one in each \(J\). Its partner slot in the other rotation is on the opposite side. Small odd factors of the gcd have product below \(H^{0.003}\). For bounds on the squarefree class of the full gcd there is at most one further factor 2.

## 5. What the three rows force together

Suppose rows \(x,y\) are low. For the common side \(z\), (6) expresses the number of large prime factors of \(z\), counted with multiplicity, as
\[
       \Omega_*(U_z)+\Omega_*(G_{xz})+4
           =\Omega_*(U_z)+\Omega_*(G_{yz})+4 .
\]
There are four because each of the four roots contributes exactly one, even if the two rotations reuse a prime. Thus the two gcds have a common large-prime count. It is at most two by (4) and (5), since each \(G\)-piece occurs in a coefficient and two large primes already exceed its allowed size. The full odd gcd has the same count as its squarefree part by the previous paragraph. 
If the count is one, one \(G\)-piece for the common side is at least \(H^{0.1441}\), the other at most \(H^{0.003}\). Since the larger piece occurs with both \(U\)-pieces by (5), both of those are at most \(4H^{0.0678}\) by (4). In each rotation the coefficient containing the smaller \(G\)-piece is then at most \(8H^{0.0708}\), including 2. This contradicts (4).

If the count is zero and \(z\) is high, then \(m_z\le4 U_x U_y G_{xz}G_{yz}\le4H^{1.006}\) using \(U_xU_y\mid D\). This is impossible. If instead all rows are low, the three counts agree by the same comparison at every side. Count zero would give every \(G_{ij}<H^{0.003}\). From (4) and (5), \(U_iG_{ij}>H^{0.4076}/4\) for each side \(i\) in row \(j\). Thus each \(U_i>H^{0.4046}/4\). Their product exceeds \(D\), again impossible.

Consequently for every common side of two low rows **both gcds have exactly two large primes**. In (5) each \(G\)-piece then contains one. It follows that both \(U\)-pieces are at most \(4H^{0.0678}\), so \(U_z\le16H^{0.1356}\). If all rows are low this applies to every edge.

**The remaining gcd if \(z\) is high.** Put \(a=G_{xy},\ b'=G_{xz},\ c=G_{yz}\). We have \(H^{0.2882}<b',c<H^{0.2972}\) by the two primes and the small remainder. In particular \(U_z>H^{0.1104}/4\) since \(U_z b'>H^{0.4076}/4\). Now
\[
 P\ge U_x U_y U_z a b' c
   > H^{2(0.4076)+0.1104+2(0.2882)}/(64a).
\]
Here \(U_x a,U_y a>H^{0.4076}/4\) from the two low rows. Since \(P<H^{1.4351}\) this gives \(a>H^{0.0669}/64\). Conversely \(H^{1.1298}<m_z\le4U_xU_y b'c\), so \(P\ge m_z U_z a/4\) forces \(a<16H^{0.1949}\).

For the two pieces \(G_1G_2=a\) in (5), the same \(U\)-piece occurs with each, hence \(G_1/G_2,G_2/G_1\le8H^{0.0081}\) by (4). Therefore each is at most \(\sqrt{128}H^{0.1015}<H^{0.1441}\), ruling out a large prime in the squarefree part. In fact the **full** gcd \(g_{xy}\) has no large prime. An even exponent at least two would contribute \(H^{0.2882}\) to \(g_{xy}\), whereas \(P\ge m_z U_z g_{xy}/4\) gives the same upper bound \(16H^{0.1949}\) for it.

## 6. Verification and open cases

[Lean](../CuboidOpposite.lean) checks (3) from the product equations, the slope estimate, the bilinear identities, the valuation minimum, the matched equality, the modified determinant comparisons, the exceptional interval bounds and several numerical and counting implications. The factor allocations, the use of the interval cover and the full case analysis are written proofs. The [Z840 controls](cuboid_opposite_receipt.txt) checked the two sides on 196 ordered two-face inputs. The 160 with the required 2-adic separation covered all three possible \((\epsilon,\kappa)\) cases. The script checked 761 primitive valuation patterns and all four slot permutations. None of these inputs is a rational perfect cuboid.

The next issue is to count the residual configurations. When all three rows are low, each row sees two large primes of the opposite gcd in its square roots and four other large primes in its squarefree coefficients. There are three simultaneous such assignments. With exactly two low rows, each sees two large primes from the opposite gcd in its roots, another two from the common side in its coefficients, and two closely balanced pieces of the remaining gcd class. The restrictions do not imply dependence or give a one-sixteenth count.
