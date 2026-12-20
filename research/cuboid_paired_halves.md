# Two rows with rank at least two on both curves, above an explicit bound

**Follow-up.** The [linked first-curve calculation](cuboid_linked_blocks.md) and [extension to both lower rows](cuboid_linked_extension.md) give a conditional cutoff whenever both lower triples have rank two, including cases with several qualifying rows. The branch with a third independent point on one or both lower rows remains open.

15 December 2026 · [Lean for the halves](../CuboidPairedHalves.lean) · [Lean for the estimates](../CuboidPairBound.lean) · [Z840 record](cuboid_paired_receipt.txt) · [Previous height argument](cuboid_height_gap.md)

**Result of the argument below.** Write \(o,l,h\) for the odd edge, the even edge with fewer factors of two and the even edge with more. Call an edge qualifying when its three [linked curves](cuboid_row_ranks.md) have rational ranks at least \(2,2,1\). The [first-curve argument](cuboid_height_gap.md) and the original third-curve point reduce qualification to rank at least two on the second curve.

* At every height, either \(l\) qualifies or **both** \(o,h\) qualify. This eliminates the cases with only \(o\) or only \(h\) qualifying, including the whole earlier \(10^{334}\) exception for \(h\).
* If only \(l\) qualifies then \(\log D<10^9\), where \(D\) is the primitive body diagonal and the log is natural. This bound arises from comparing the two different curves at the same body primes and then comparing their heights. It does not use the conditional global ceiling.
* Thus above this bound at least two distinct rows must pass the full test. The argument leaves all cases with two or three qualifying rows open. A rank lower bound alone cannot produce a rotation or a cuboid. The special bound is still far beyond a direct search.

These are mathematical arguments with external inputs and partial Lean checks. The second assertion in particular needs independent review of the local comparison in §4 and the estimates in §§5–7.

**Cases with several qualifying rows.** The [three-point comparison](cuboid_paired_first.md) applies even if every second rank is high. It forces a third independent first-curve point when two edges each share sufficiently large partial prime powers with the body. It gives no restriction from that test alone for squarefree bodies.

## 1. Two halves with two square classes each

Use edges \(x,y,z\) and opposite faces \(f,g,k\), so \(x^2+f^2=y^2+g^2=z^2+k^2=D^2=x^2+y^2+z^2\). The edges are primitive and positive. In particular no prime divides three of \(x,y,z,D\). Put \(u_i=\gcd(i,D)\) and \(g_{ij}=\gcd(i,j)\). On
\[
 E_x^+:\quad V^2=U(U+x^2)(U+D^2)
\]
use points \(R,S\) of abscissas \((xz/y)^2,(Dz/y)^2\). All three shifted abscissas are squares. The following triples \((a,b,c)\) give square roots of \(U,U+x^2,U+D^2\), respectively.
\[
 R:\ (xz,xf,kf)/y,\qquad S:\ (Dz,gf,Df)/y .
\]
Write \(A_0,B_0\) for the respective halves with
\[
 U=(a+b)(a+c),\qquad V=U(b+c),\qquad U+D^2=(a+c)(b+c).
\]
The duplication identity gives abscissa \(a^2\). Choose signs of \(R,S\) accordingly. The [torsion calculation](cuboid_row_ranks.md#why-the-points-are-not-torsion) gives \(2E_x^+(\mathbf Q)_{\rm tors}=\{O,T_0\}\), with \(T_0=(0,0)\), so \(R,S\) are nontorsion.

Use the two [split descent coordinates](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) \([|U|],[U+D^2]\), retaining just odd-prime valuation parities. At a root use the product of its differences to the other two roots for the vanishing coordinate. Both homomorphisms kill the rational two-torsion, since \(D^2-x^2=f^2\). A half \(T_4\) of \(T_0\) with abscissa \(xD\) has coordinates \([xD],[D(D+x)]\), the latter equal to \([D u_x]\) at odd primes.

Assume the second rank is one. Then \(u_x=1\) by [the shared-prime test](cuboid_joint_ranks.md#2-any-edge-sharing-a-body-prime-requires-rank-at-least-two). Abbreviate \(r=g_{xy},s=g_{xz},t=g_{yz}\). At all odd primes we obtain

| Point | Absolute abscissa class | Shift by \(D^2\) |
|---|---|---|
| \(A_0\) | \([x u_z r]\) | \([f u_z t]\) |
| \(B_0\) | \([D u_y s]\) | \([D f t u_y]\) |
| \(T_4\) | \([xD]\) | \([D]\) |

For verification, if \(w^2=v^2+d^2\), the parity of \(v_p(w+v)\) at odd \(p\) equals that of \(v_p(\gcd(v,d))\). Remove the common power and use \((w+v)(w-v)=d^2\). Apply this to \(f+z,k+x,D+g\) and to the two cross products
\[
 (kf)^2=(xz)^2+(Dy)^2,\qquad (gf)^2=(Dz)^2+(xy)^2 .
\]
In particular \([xz+kf]=[u_zrt]\) and \([Dz+gf]=[u_yst]\) since \(u_x=1\). Substitution gives the table.

There are coprime nonzero integers \(m,n\) with
\[
 mR+nS=\epsilon T_0,\qquad \epsilon\in\{0,1\}.
\]
Indeed the primitive relation in the free quotient leaves a torsion point that is a double. Hence \(mA_0+nB_0-\epsilon T_4\) is killed by two. For each descent coordinate \(d\), in additive notation,
\[
                 m d(A_0)+n d(B_0)=\epsilon d(T_4).           \tag{1}
\]

## 2. A rank-one middle row forces both other rows to qualify

For \(x=o,l\) take \(y=h\). With \(j=v_2(l)\ge2,\ J=v_2(h)\ge j+2\), both points are in the formal group at 2. The [depth calculation](cuboid_rank_fork.md#what-partial-powers-imply-on-the-second-curve) gives \(\epsilon=0,\ v_2(m)=v_2(x),\ n\) odd. In fact \(T_0\) is outside the kernel and multiplication by an integer adds its 2-adic valuation to a positive depth.

Suppose the row for \(l\) has second rank one. By (1) the two classes of \(B_0\) vanish. In particular
\[
           [D u_h g_{lo}]=1,\qquad [D f_l g_{ho}u_h]=1 ,
\]
where \(f_i\) denotes the face opposite \(i\). Since \(\gcd(l,D)=1\) and \(u_h\mid D\), the first gives separately that \(D u_h\) and \(g_{lo}\) are squares. All factors here, including \(f_l\), are odd. The second gives that \(f_l/g_{ho}\) is a square.

**The odd row cannot also have second rank one.** Otherwise \(u_o=1\), and (1) with both coefficients odd gives \([oD u_h u_l g_{oh}g_{ol}]=1\). So \(o/g_{oh}\) is square as well. This would make \(o/f_l\) a square. No positive rational leg-to-hypotenuse ratio \(c\) of a right triangle is square. Indeed \(1-c^2\) is square and the triangle with legs \(2c,1-c^2\) and hypotenuse \(1+c^2\) would have square area, contrary to [Fermat's theorem](https://kconrad.math.uconn.edu/ross2007/congnumber.pdf#page=3).

**The more even row cannot also have second rank one.** Otherwise \(u_h=1\), so \(D\) is square. By [the unshared-prime argument](cuboid_joint_ranks.md#3-a-prime-of-the-body-that-divides-no-edge), every prime of \(D\) divides \(o\). Use \(x=h,y=l,z=o\) in this row. We need that its coefficient \(m\) is even, independently of \(\epsilon\).

To see this, take any \(p\mid D\). In both even rows translate \(R,S\) by \(T_0\), giving abscissas \((Dy/z)^2,(xy/z)^2\). The second translate is formal. In the \(l\) row the translated relation has right side \(T_0\), and \(m\) is even. Thus the first translate has order divisible by four modulo nonsingular reduction. In particular \(0<v_p(o)<v_p(D)\). The [component-order calculation](cuboid_rank_fork.md#4-partly-shared-powers-at-odd-primes) is identical on the \(h\) row since the width \(2v_p(D)\) and distance \(2(v_p(D)-v_p(o))\) are the same. Multiplication by its coefficient \(m\) must carry this component to a point killed by two. Hence \(m\) is even and \(n\) odd.

Now use the **shifted** class of \(B_0\) on the \(h\) row. The right side of (1) is trivial even if \(\epsilon=1\), since \(D\) is square. Thus \([D f_h g_{lo}u_l]=1\), making the odd face \(f_h\) square. This contradicts the same triangle theorem for \(f_h/D\).

This finishes the all-height assertion. The rest of this note concerns only the case in which \(l\) is the sole qualifying edge.

## 3. Set-up for the remaining case

Put \(x=o,y=l,z=h\). Assume the two second curves for \(x,z\) have rank one and
\[
                      L=\log D\ge10^9 .
\]
Every prime of \(D\) divides \(y\) and neither \(x\) nor \(z\), by the shared and unshared tests. On each low row take denominator \(y\), interchanging \(x,z\) in the second row. Denote the primitive relations by \(m,n\) and \(m',n'\), respectively. On the odd row both coefficients are odd with zero right side. Indeed one changes from denominator \(h\) to \(l\) by translating both points by \(T_0\) and exchanging them up to signs.

On the \(h\) row the right side is also zero, even without the bound on \(L\). At any prime of \(D\), the first point on each row is formal and the second has the same 2-part of its component order on the two rows. This follows from the equal clipped valuations and widths, as in §2. That order is odd on the odd row, so it is odd on the other as well. The right side cannot be \(T_0\). In addition \(m'\) is odd. Otherwise repeat the odd and middle row argument in §2 with \(h\) in place of \(l\). Equation (1) gives that \(g_{ho}\) and \(D u_l\) are squares and \(f_h/g_{lo}\) is square, while the odd row gives that \(o/g_{lo}\) is square. This contradicts the leg-to-hypotenuse test. Thus the [nodal order restriction](cuboid_height_gap.md#6-a-further-restriction-when-the-less-even-edge-alone-qualifies) on \(J,j\) also applies at all heights since it used only odd \(m'\) and a zero right side. We will not need the parity of \(n'\).

Use the integer factors
\[
 A=\gcd(x,y),\quad B=\gcd(z,y),\quad C=\gcd(x,z),\quad U=\gcd(D,y),\qquad
 x=ACX,\quad y=ABV,\quad z=BCZ .
\]
The three pairwise gcds are pairwise coprime. Put \(P=L^7\). Each of the four absolute coefficients is at most \(P\). Indeed the real upper bound for positive abscissas in the [height calculation](cuboid_height_gap.md#4-an-explicit-coefficient-bound-on-a-rank-one-second-curve) gives heights at most \(2L+0.35\). A free generator has height at least \(4L/(2M_0)\) by [Petsche, Theorem 2](https://nyjm.albany.edu/nyjm/j/2006/12-16.pdf#page=3), with \(M_0=10^{15}(9L)^6\log^2(104613(9L)^2)\). Thus the squared free coefficients, and hence the squared primitive relation coefficients, are at most \(2M_0<10^{36} L^{10}\le L^{14}\). For the strict numerical inequality one may replace the logarithm by its argument.

## 4. Comparing the two low curves at each body prime

The key comparison is
\[
           U\mid (mn')^2+(m'n)^2,\qquad \log U\le\log 2+28\log L .       \tag{2}
\]
Fix \(p\mid D\), set \(a=v_p(D), b=v_p(y)>0\). The prime is 1 modulo 4, so \(p\ge5\). If \(b>a\), \(R,S\) are formal of depths \(b,b-a\). Thus \(p^a\mid n,n'\) by comparing depths in the two primitive relations. This suffices. Suppose \(a\ge b\).

Normalize each curve by dividing \(U\)-coordinates by the square of the row edge. The first has equation \(v^2=w(w+1)(w+\lambda)\), with \(\lambda=D^2/x^2\). On the second replace \(x\) by \(z\). In what follows a prime on a variable denotes its counterpart on that curve. We have \(\lambda'/\lambda=x^2/z^2\equiv-1\bmod p^{2b}\). The split node at zero permits the use of [Tate uniformization and the coordinate series](https://www.pdmi.ras.ru/~lowdimma/BSD/Silverman-Arithmetic_of_EC.pdf#page=455) over \(\mathbf Q_p\). We use \(O(p^d)\) for an element of valuation at least \(d\).

Here are the required precisions. The Tate parameter has
\[
 q=\frac{\lambda^2}{256}(1+O(p^{2a})),\qquad q'/q=1+O(p^{2b}).
\]
Indeed \(j=256(1-\lambda+\lambda^2)^3/(\lambda^2(1-\lambda)^2)\) and \(q=j^{-1}+O(j^{-2})\). In the Tate equation \(Y^2+WY=W^3+a_4 W+a_6\), the coefficients \(a_4,a_6\) are \(O(q)\). The change of abscissa to the normalized model is \(w=\rho W+\kappa\), where
\[
                 \rho=4+O(p^{2a}),\qquad\kappa=O(p^{2a}).
\]
Both models are minimal with unit \(c_4\), so the change has unit scale and is integral. The nodes correspond, hence \(\kappa\equiv0\bmod p\). Completing the square and comparing the linear coefficient gives \(3\kappa^2+2(1+\lambda)\kappa+\lambda=\rho^2 a_4\), which proves the second estimate. Comparing the quadratic coefficient gives \(3\kappa+1+\lambda=\rho/4\).

For a Tate lift \(t\) of valuation \(r\) between 0 and \(2a\), the abscissa series gives
\[
 W(t)=\frac{t}{(1-t)^2}+O(p^{4a-r}) .
\]
One can always choose such a valuation by inversion and powers of \(q\). Inverting a lift changes the sign of the point and hence at most the sign of its coefficient. For \(R\), \(w_R=(z/y)^2\), so its lift is a unit and
\[
          t_R=1\pm 2y/z+O(p^{2b}),\qquad
          t_{R'}=1\pm 2y/x+O(p^{2b}).
\]
This follows from \((1-t_R)^2=t_R/W(t_R)\) up to the indicated precision.

For \(S\), \(w_S=(Dz/(xy))^2\) has valuation \(r=2(a-b)<2a\). Its lift has this same valuation, by the displayed series, and \(w_{S'}/w_S=(x/z)^4\equiv1\bmod p^{2b}\). Thus
\[
 \frac{t_S}{(1-t_S)^2}=\frac{w_S}{4}+O(p^{r+2b})
\]
and likewise on the other curve. If \(r>0\), the difference of these formulas implies \(t_{S'}/t_S=1+O(p^{2b})\), since the difference of the two rational functions factors as
\[
             \frac{(t-s)(1-ts)}{(1-t)^2(1-s)^2}.
\]
If \(r=0\), neither lift reduces to 1. Also \(t_S\not\equiv-1\bmod p\) because \(t_R\equiv1\bmod p\), the relation has zero right side and \(n\) is odd. The same factorization, inverting the second lift if necessary, again gives \(t_{S'}/t_S=1+O(p^{2b})\).

With these signs the two relations give \(t_R^m t_S^n=q^i,\ t_{R'}^{m'} t_{S'}^{n'}=(q')^{i'}\). Comparing valuations gives \(4ai=rn,\ 4ai'=rn'\), hence \(in'=i'n\). Raise the relations to \(n',n\), respectively, and divide. All factors except the two \(R\)-lifts cancel modulo \(p^{2b}\) in the unit ratios. Expanding those lifts gives
\[
                    mn'x\equiv\pm m'nz\pmod {p^b}.
\]
Squaring and using \(x^2+z^2\equiv0\bmod p^{2b}\) proves (2). The integer on its right is positive, so this is an effective simultaneous restriction.

### Unequal valuations of two edges

For each of \(A,B,C\) retain just the prime powers at which the corresponding two edge valuations are unequal. Each retained product is at most \(P^2\) (the argument for \(C\) below allows the weaker \(P^2\) as well).

For \(B\), work on the \(x\) row. Take the deeper of \(y,z\) as denominator, translating and exchanging the two points if necessary. The relation still has zero right side since both coefficients are odd. At a prime with unequal positive valuations, write \(d\) for their minimum. Both points are formal at the same positive depth, and \(x,D\) are units. The ratio of the two abscissas equals \((x/D)^2\) or its reciprocal, congruent to 1 modulo \(p^{2d}\). Their parameters \(t=-U/V\) satisfy
\[
                    t^2=U^{-1}/((1+x^2/U)(1+D^2/U)).
\]
The parameter ratio squared is therefore also 1 modulo \(p^{2d}\). Up to sign the parameters agree to at least \(d\) places beyond the common depth, including at 2 since \(2d-1\ge d\). Their sum or difference in the formal group has at least that extra depth by integrality of the group law. The relation then forces \(p^d\mid m+n\) or \(p^d\mid m-n\), since a nonzero integer multiple adds its valuation to the depth. Neither sum nor difference vanishes because \(U(R)\ne U(S)\). This bounds the product by \(|m^2-n^2|\). In particular \(j\log 2\le14\log L\). For \(A\) use the \(z\) row in the same way. If exchanging the denominator would change the right side to \(T_0\), that orientation is impossible since both points would be formal and \(T_0\) is not.

For \(C\) take a prime with \(v_p(z)>v_p(x)>0\). On the \(x\) row with denominator \(z\) the two depths are \(v_p(z)-v_p(x)\) and \(v_p(z)\), so the smaller edge exponent is absorbed by the coefficient of the shallower point. All primes in this orientation divide the same coefficient with these powers. Apply the other row for the reverse orientation, again excluding a translated right side of \(T_0\) by formality. This bounds the product by \(P^2\).

### A second simultaneous divisibility

The following optional check uses no height bound. Put \(w_y=y/(ABU)\). Then
\[
 w_y^2\mid U^2 N,\qquad N=(mn')^2+(m'n)^2-(nn')^2\ne0 .
\]
Indeed \(N\) is odd since \(m,n,m'\) are odd. For a prime with \(d=v_p(w_y)>0\), the exponent of \(y\) exceeds the sum of the exponents of \(x,z,D\) by \(d\). Both pairs are formal at depth at least \(d\). In this model the formal parameter is odd under inversion. Its multiplication series is therefore linear modulo terms of degree three. Each parameter is congruent to the signed reciprocal square root of its abscissa modulo \(p^{3d}\), by the displayed formula above (here \(p\) is odd as \(2^j\mid B\)). Multiplying the linearized relations by \(xzD/y\) yields \(mD\equiv\pm nx,\ m'D\equiv\pm n'z\bmod p^{2d}\). Squaring and adding with the respective weights \((n')^2,n^2\) gives \(p^{2d}\mid D^2 N\). At these primes \(D\) has the same valuation as \(U\), proving the claim. In particular \(V=U w_y\le U^2\sqrt{|N|}\). This extra estimate is independent of the height comparison below.

## 5. The height inequalities used in both orientations

Put
\[
 e=100\log L/L\le 4\cdot10^{-6},\quad
 (a,b,c,p_0)=L^{-1}(\log x,\log y,\log z,\log f),\quad
 (\alpha,\beta,\gamma)=L^{-1}(\log A,\log B,\log C).
\]
All are at most one, \(a\ge\alpha+\gamma,\ b\ge\alpha+\beta,\ c\ge\beta+\gamma\) and \(p_0\ge\max(b,c)\). Interchange \(x,z\), \(\alpha,\beta\) for the other row, using \(k\) instead of \(f\). Rank one now implies
\[
 \boxed{\mathcal H(h+w,k_0+w)\le w+\delta+e},\qquad
 \mathcal H(s,t)=\frac{st}{s+t},                              \tag{3}
\]
where
\[
 h=\max(b,(a+p_0)/2)-\alpha/2,\quad
 k_0=\max(c,(a+p_0)/2)-\gamma/2,\quad w=(1-p_0)/2,
 \qquad 0\le\delta\le\beta-\frac{\beta^2}{2p_0}.
\]

Here is the derivation. Use the opposite points \(P_+,P_-\) of abscissas \(\pm(gk+yz)\), with \(H=P_++P_-, K=P_+-P_-\) of abscissas \(-k^2,-g^2\) as in [the earlier second determinant](cuboid_height_gap.md#5-a-cutoff-for-one-of-the-three-possible-sole-qualifying-rows). The real terms for \(H,K\) divided by \(L\) are at least the two maxima in (3). In the one-step lower bound \(A_{\rm dup}+x^2 B_{\rm dup}=((s+x^2)^2+x^2 f^2)^2\) one can also keep \(s+x^2=-y^2,-z^2\), respectively.

At primes of \(x\), the loss for \(H\) is at most \(\tfrac12\log A+14\log L\). At equal positive valuations of \(x,y\) the loss is exactly half the common exponent times \(\log p\) by the endpoint formula. Else the loss is at most the common exponent times \(\log p\) by [the odd and dyadic recurrences](cuboid_height_gap.md#2-heights-and-their-local-corrections) and the unequal part was bounded in §4. The identical estimate for \(K\) uses \(C\). At primes of \(D\) only \(K\) can lose height, at most \(\log U\) in total. Losses of \(P_+,P_-\) agree at all these primes by opposite abscissas.

At primes of \(f\), write \(d_v=v(B)\), \(t_v=v(f)\) with \(v\) the prime valuation at \(\ell_v\). The two shifted abscissas for \(H,K\) give clipped distance \(2d_v\) at width \(2t_v\). For 2 dividing \(f\) this is the endpoint, since \(v_2(f)=j\). Thus the loss for each, divided by \(L\), is exactly
\[
           \delta=L^{-1}\sum_{v\mid f}
                (d_v-d_v^2/(2t_v))\log\ell_v .
\]
Cauchy gives the upper bound in (3). The absolute difference of the two losses for \(P_+,P_-\) here is bounded by \(L\delta+j\log 2\), since at odd primes at least one is nonsingular and the chord calculation identifies the other loss. At 2 use the dyadic upper bound.

### Real pairing error

We need the absolute difference of the real terms at \(P_+,P_-\) to be at most \(Lw+2\). For \(x\ge D/2\) this follows from the old bounds \((\log x+L)/2\) to \(L+0.35\) on the positive point and \((\log x+\log f)/2\) to \((L+\log f)/2\) on the negative point.

For \(x\le D/2\), scale the abscissa by \(D^2\), adding the same term to both real heights. Put \(q=(x/D)^2\le1/4,\ d=-\log q\). With homogeneous coordinates \(s,t\) take \(M=\max(|s|,|t|)\), \(N=\max(|s|,q|t|)\), \(r=\log(M/N)\). The function
\[
 V=\tfrac12\log M-\psi(r),\qquad \psi(r)=r/2-r^2/(4d)
\]
approximates the scaled real escape term with error at most \(\log(16)/6\). To check this normalize \(M=1\). After duplication,
\[
 A'=(s^2-qt^2)^2,\quad B'=4st(s+qt)(s+t),\quad
 M'=\max(A',B'),\quad N'=\max(A',qB').
\]
On real points \(B'\ge0\). The identities \(A'+B'=(s^2+2st+qt^2)^2\), \(A'+qB'=(s^2+2qst+qt^2)^2\) give
\[
  1/16\le M'e^{2r}\le16,\qquad 1/16\le N'e^{\min(4r,2d)}\le16 .
\]
Indeed the absolute value of the first inner expression lies between \(N/2\) and \(4N\). On the negative component \(t=1,\ q\le|s|\le1\) use \(2-|s|-q/|s|\ge1-q\). The second lies between \((1-\sqrt q)(s^2+qt^2)\) and \((1+\sqrt q)(s^2+qt^2)\), and \(\max(s^2,qt^2)=\exp(-\min(2r,d))\) under the normalization.

For the ideal logarithms \((-2r,-\min(4r,2d))\), the new value of \(V\) is \(4V\) by the folded quadratic recurrence. As a function of \(\log M,\log N\) its partial derivatives are nonnegative and sum to \(1/2\). Thus the one-step error is at most \(\log(16)/2\). Telescoping the powers of four proves the stated approximation. It is invariant under changing the sign of \(s\), so the two real terms differ by less than 1 in this case.

Combining the bounds gives \(\widehat h(H)/L\ge h-\delta-e,\ \widehat h(K)/L\ge k_0-\delta-e,\ |\langle H,K\rangle|/L\le w+\delta+e\). If (3) failed, its left side would be below each of its two inputs but above \(w+\delta+e\). Thus both lower bounds would be positive and their product would exceed the squared pairing bound. This contradicts rank one.

## 6. What both rank-one identities force

We claim
\[
            1/2-80e\le\alpha,\beta\le1/2+80e.                 \tag{4}
\]
The function \(\mathcal H\) is increasing in both variables and raising both arguments by \(d\ge0\) raises the value by at most \(2d\). In particular (3) gives \(\min(h,k_0)\le w+2\delta+2e\).

If \(y\) is largest, choose the orientation \(\beta\le\alpha\), so \(\beta\le1/2\). We have \(b,p_0\ge1-e\), as the largest edge is at least \(D/\sqrt3\). Thus \(h,k_0\ge(1+\beta)/2-e\). For the latter use \(a-\gamma\ge\alpha\). With \(w\le e/2\) we obtain \((1/2-\beta)(1-\beta)\le 4e\). This gives (4).

Otherwise orient so \(x\) is largest. Then \(a\ge1-e\), \(p_0\ge\beta+\max(\alpha,\gamma)\), so again \(h,k_0\ge(1+\beta)/2-e\). Hence
\[
          (p_0/2-\beta)(1-\beta/p_0)\le3e .
\]
It follows that \(\beta\ge p_0/2-6e\), whether or not \(\beta\) is below \(p_0/2\). Thus \(\alpha,\gamma\le1/2+6e,\ \alpha\le\beta+12e\).

Use the other orientation, denoting its data by primes. Now \(p_0'\ge a\ge1-e\) and
\[
 h'\ge(1+\gamma)/2-e,\qquad h'\ge\alpha+\beta/2,\qquad
 k_0'\ge1-\gamma/2-e.
\]
The sum is at least \(3/2-2e\). Put \(d=\min(1/2,\alpha)\), \(v=\max(1/2,3d/2)\). Both entries are at least \(v-6e\). Increase both by \(6e\). They are then at least \(v\), with sum at least \(3/2\), so their harmonic expression is at least \(v(1-2v/3)\) by \((s-v)(t-v)\ge0\). By (3) and monotonicity it is at most \(d-d^2/2+20e\), using \(w'\le e/2\) and \(\alpha\le d+6e\). If \(d\le1/3\) the gap is at least \(1/18\), impossible. Otherwise the gap is \(d(1/2-d)\). Hence \(\alpha\ge1/2-60e,\ \beta\ge1/2-72e\). Their sum is at most one, proving (4).

We can now use either orientation with \(b,p_0\ge1-160e\), \(w\le80e\). Put \(\xi=\log X/L=a-\alpha-\gamma\). We have
\[
 h\ge 3/4-200e,\qquad k_0\ge3/4+\xi/2-200e.
\]
Raising both inputs by \(200e\) and using (3) gives
\[
 3/8+3\xi/32\ \le\ \mathcal H(3/4,3/4+\xi/2)
      \ \le\ \delta+481e\ \le\ 3/8+561e .
\]
The first inequality uses \(0\le\xi\le1\). Thus \(\xi\le6000e\) and \(\delta\ge3/8-481e\). Similarly \(\log Z/L\le6000e\) and the same lower bound holds on the other loss. Also \(\log V/L=b-\alpha-\beta\le160e\).

## 7. The two faces cannot both have the required valuations

The near equality for \(\delta\) controls an entire rational number. Indeed
\[
 \frac1L\sum_{v\mid f}\frac{(d_v-t_v/2)^2}{t_v}\log\ell_v
 =\beta-2\delta+p_0/4\le1042e .
\]
Write \(H(r)=\log\max(|\mathrm{num}(r)|,\mathrm{den}(r))\) for a reduced nonzero rational number. Cauchy gives
\[
 H(f/B^2)\le\sum_{v\mid f}|t_v-2d_v|\log\ell_v
       \le 2L\sqrt{1042e}\le65L\sqrt e.
\]
The other orientation gives \(H(k/A^2)\le65L\sqrt e\).

Set \(r=f/B^2,\ s=k/A^2\). The two faces now say
\[
 B^2r^2=A^2V^2+C^2Z^2,\qquad A^2s^2=B^2V^2+C^2X^2.
\]
Eliminate \(C^2\) to obtain
\[
             (A/B)^2=\frac{r^2X^2+V^2 Z^2}{s^2 Z^2+V^2 X^2}.
\]
As \(A,B\) are coprime, the logarithmic height of the left side is at least \((1-160e)L\). On the right use \(H(uv),H(u/v)\le H(u)+H(v)\) and \(H(u+v)\le H(u)+H(v)+\log 2\). Its height is at most
\[
             (260\sqrt e+48640e)L+2\log 2 .
\]
For \(e\le4\cdot10^{-6}\) the latter is strictly smaller. This is the contradiction. Consequently **if fewer than two rows qualify, \(l\) alone qualifies and \(D<\exp(10^9)\)**.

The proof needs the two different near equalities. An estimate on just one face leaves the factor \(C\) free. All of these calculations concern the exceptional second-rank pattern. They do not bound the body when two or more second ranks are high.

## 8. Scope of the rank statements and checks

**Which points must be independent.** The conclusions hold for the subgroups generated by the displayed points. On the second curve the relevant group is generated modulo torsion by \(R,S\). Independence of the two opposite points used in the shared-prime proof implies independence of their sum and difference, hence of \(R,S\) after torsion translations. The unshared-prime proof uses these same translated points. If they are dependent inside a larger Mordell–Weil group, use the generator of the intersection of their rational line with the free lattice. It satisfies the same Petsche bound. Thus a larger ambient rank cannot substitute for independence of the required points. On the first curve take the subgroup generated by \(F,H_y,H_z\) in [the preceding proof](cuboid_height_gap.md#1-restrict-the-subgroup-before-taking-binary-images). The determinant points differ from their doubles by two-torsion, up to signs. In the shared-prime case the two sums and differences have these same abscissas. This subgroup already has rank at least two.

**Review of the earlier proof.** Restricting to \(F,F+H_z\) before the local projection is valid since the two doubles there lie in the same subgroup of order two modulo nonsingular reduction and doubled torsion has odd order. One must use the selected edge \(z\) in that argument, and the other edge \(y\) in the determinant. For the finite terms of the chord difference, first remove the integer gcd of each chord separately. At an odd prime of \(D^2+x^2\), the shifted abscissa of the flat point is the unit \(-D^2\), which is why the losses agree even when the other point is singular. The bound on the difference of the two removed log gcds is \(2\log z\) with the half-height normalization. The two earlier determinants use distinct pairs. The older bound for the sole \(h\) row is unnecessary after §2 here. These checks did not uncover a change to the first-curve conclusion.

**Lean.** The [first module](../CuboidPairedHalves.lean) checks the halves and duplication identities, descent of a relation to either binary coordinate, gcd and parity calculations, and the two class contradictions given their inputs. The [second module](../CuboidPairBound.lean) checks the Tate comparison identities, the folded real recurrence, and the main inequalities for both orientations through the final contradiction. Its structure Row records the bounds on the logarithms, loss and shifted determinant used in §6. These modules do not construct the global points from a cuboid in Lean or formalize the external elliptic curve results, the local series estimates, the logarithmic height decomposition, or all the passage from valuations to inequalities. The full mathematical claim is not an end-to-end Lean theorem.

**Numerical and exact controls on the Z840.** The [half-point script](cuboid_paired_halves.py) reused 98 earlier examples with two integral faces. Reorienting each to use only the faces present yielded 392 exact rational halves, 392 PARI doubling checks and 1,176 two-torsion translations. The [local comparison script](cuboid_paired_tate.gp) used PARI's Tate lifts over six split primes through exponent 16. The comparison passed 1,440 unequal-exponent tests and 80 equal-exponent tests with two nontrivial linearized local relations. It also identified 96 cases with the excluded residue \(-1\). The [estimate checks](cuboid_paired_estimates.py) tested the real bounds in exact rational arithmetic 3,510 times and the final elimination on 196 orientations. The local tests need no global rational box. None of these figures counts candidates in a global search.

~~~sh
lake build
cd research
python cuboid_paired_halves.py
gp -fq cuboid_paired_tate.gp
python cuboid_paired_estimates.py
~~~

**Computability.** The special upper bound has roughly 434 million decimal digits. The [conditional global ceiling](cuboid_explicit_cutoff.md) remains unchanged for cases where two or three rows qualify. The [30-day comparison](cuboid_joint_ranks.md#work-budget-and-unresolved-gap) is around a billion rank calculations of the measured sizes, or nine quadrillion simple leg combinations. Nothing here bounds the total number of remaining compatible high-rank triples by either budget. The earlier small-denominator table already checked the single remaining scale of every row with second-rank upper bound one, so the new argument removes no additional rows from that table.
