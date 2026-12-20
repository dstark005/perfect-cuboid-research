# One gcd triangle for all three dependence tests

**Height update, 17 December.** The [Gaussian radical argument](cuboid_gaussian_abc.md) proposes that every sufficiently large perfect box must have three independent pairs. Its main threshold needs neither the triangle allocation nor a previous exclusion of any small index.

**Two-row extension.** A [differential and resultant argument](cuboid_short_lattice.md#6-combinations-from-two-different-rows-vary-independently) treats a proposed generator in the rational span of an independent pair. For a large box outside the short-point tests, two such memberships at once give a conditional height bound.

**Joint test.** In a positive perfect box [at most one of the three initial fractions](cuboid_row_collision.md) can itself occur in its indicated row. This tests the case of an index equal to one. It does not exclude dependence at larger indices.

**Follow-up.** The [index-norm descent](cuboid_norm_descent.md) replaces the count in §5 by \(48H^{1/29}\), excludes four further ratios, and reduces existence in the dependent branch to an odd index norm equal to a prime or its square. The common triangle is still only a necessary condition for dependence.

16 December 2026 · [Lean](../CuboidDependence.lean) · [Z840 receipt](cuboid_dependence_receipt.txt) · [Independent pairs with matching gcds](cuboid_dependence_controls.md) · [Prior index argument](cuboid_cyclic_pairs.md)

**Result for review.** I did not establish that every perfect cuboid has a dependent pair. The following argument gives a necessary condition common to all three choices, and identifies the only possible generators for an exact test.

Take a primitive positive box, with odd edge \(o\), even edges \(l,h\) ordered by
\(2\le j=v_2(l)<J=v_2(h)\), and body \(D\). The face between \(l,h\) forces \(J\ge j+2\). Put
\[
        B=\gcd(o,h),\qquad C=\gcd(l,h),\qquad U=\gcd(D,h).
\]
In this note \(U\) is a gcd, distinct from the project's global ceiling.

If **any** cosine pair is dependent, then
\[
 \boxed{\gcd(o,l)=\gcd(o,D)=\gcd(l,D)=1,\qquad B^2+C^2=U^2.}       \tag{1}
\]
Consequently failure of any one of these four equalities forces **all three pairs independent** in a hypothetical perfect cuboid. In particular this holds if the body is coprime to the most-even edge, or shares any prime with either lower edge. No prime divides three core lengths by primitivity. Thus \(B,C,U\) are pairwise coprime, with \(B,U\) odd and \(C\) even.

With (1), the exact test uses the following three initial numbers.

| Edge | \(s=m/X(W)\) for the generator of its pair, if dependent | Allowed coprime indices |
|---|---|---|
| \(o\) | \(B/U\) | Both odd |
| \(l\) | \(C/U\) | Both odd |
| \(h\) | \(2BC/U^2\) | Opposite parity |

For each row \(m=\operatorname{sf}(s)\), where the squarefree representative of a reduced positive fraction is that of numerator times denominator. The ordinate sign is immaterial. A pair is dependent exactly when its two abscissas occur at multiples of the indicated point, assuming (1) and the required curve label. Section 5 bounds the index search and gives **at most \(930H^{1/16}\) records through body \(H\)** covering every box with a dependent pair. The previous estimate included a logarithmic factor.

The proof through §4 uses the body and the two faces involving the selected edge, plus the stated parity conditions. It does not use rationality of the opposite face. Section 5 uses that additional face when invoking the four previously forbidden index ratios.

## 1. Coprime multiples and their reductions

Temporarily write \(x\) for the chosen edge, \(y,z\) for the other two, and \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Put
\[
        c=(gk+yz)/D^2,\qquad v=(gk-yz)/D^2,\qquad m=\operatorname{sf}(c).
\]
The two [cosine points](cuboid_cyclic_pairs.md) have abscissas \(m/c,m/v\) on \(E_m:Y^2=X^3-m^2X\). The first descent class of each is trivial. This kernel has no nonidentity rational torsion, since the three nonidentity torsion classes are \([-1],[m],[-m]\) and \(m>1\). See [split descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) and [congruent-number torsion](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf). Dependence therefore gives \(aW,bW\), where \(W\) generates their subgroup, the nonzero signed indices are relatively prime and \(|a|\ne|b|\). Its abscissa is square. Write
\[
             s=m/X(W)=P/Q,\qquad P^2+R^2=Q^2
\]
with \(P,Q,R\) positive and coprime. Indeed \(0<s<1\) and \(1-s^2\) is square by the curve equation.

At a prime extend to a field containing \(\sqrt m\) and work on \(Y^2=X^3-X\), dividing original coordinates by \(m,m\sqrt m\). The normalized abscissa is now \(1/s\). Keep \(v_p(p)=1\). This model is good at every odd prime, including those dividing \(m\). Write \(S=(0,0), T=(1,0), T'=(-1,0)\). The following statements hold modulo each positive depth of the [formal filtration](https://pub.math.leidenuniv.nl/~strengtc/mthesis.pdf#page=19).

* A point is at depth at least \(e\) at infinity exactly when its normalized abscissa has valuation at most \(-2e\). Translation by \(S\) sends \(X\) to \(-1/X\), giving the corresponding test at \(S\). At an odd prime, closeness to \(T\) or \(T'\) is measured by half the valuation of \(X-1\) or \(X+1\) since the roots are simple.
* Both multiples vanish in the quotient exactly when \(W\) vanishes, by Bézout. For two odd indices both equal a given 2-torsion class precisely when \(W\) equals it. For mixed indices, the even multiple equals zero and the odd one equals that class precisely when \(W\) equals it. They cannot both equal the same nonzero 2-torsion class in the mixed case. These are group identities, valid even if one multiple lies deeper than the other.
* At 2 the formal kernel at infinity still exists on this integral model. An odd multiple of a point in it preserves its depth by the linear term of the formal multiplication series. For a point with positive \(v_2(s)\), doubling increases this valuation by two, since the new reciprocal abscissa is \(4s(1-s^2)/(1+s^2)^2\). For negative valuation, translate by \(S\) before using the odd-multiple statement.

For an odd prime let \(\alpha,\beta\) be the valuations of \(c,v\), and use \(X_0,Y_0,Z_0,D_0\) for those of the lengths. From \(cv=x^2/D^2,\ c-v=2yz/D^2\), and at most two positive length valuations, one gets
\[
\begin{aligned}
 \max(0,\min(\alpha,\beta)) &= \min(X_0,Y_0+Z_0),\\
 \max(0,\min(-\alpha,-\beta)) &= \min(D_0,Y_0+Z_0),\\
 \max(0,\min(\alpha,-\beta))+\max(0,\min(-\alpha,\beta)) &= 2\min(X_0,D_0).
\end{aligned}                                                       \tag{2}
\]
For equal valuations use \(\alpha=\beta=X_0-D_0\). Otherwise their minimum is \(Y_0+Z_0-2D_0\). Lean proves the three equalities from these cases.

The first line and the joint kernel test give \(v_p(P)=v_p(\gcd(x,yz))\). For odd indices the second gives \(v_p(Q)=v_p(\gcd(D,yz))\), and the third must vanish. For mixed indices the second vanishes, and the third gives \(v_p(Q)=2v_p(\gcd(x,D))\). Indeed either opposite sign pattern puts \(W\) at \(S\) at the lesser depth. The orientation with the even multiple at \(S\) is impossible.

For odd indices also \(v_p(R)=v_p(\gcd(y,z))\). To see this, simultaneous proximity of \(c,v\) to the same \(1\) or \(-1\) forces \(D,x\) to be units by (2) and \(cv\). Then \(yz\) and \(y^2+z^2\) vanish modulo \(p\), forcing both \(y,z\) to vanish. Conversely when \(y,z\) vanish, \(x,D,g,k\) are units and \(c,v\) have that same sign modulo \(p\). The lesser valuation of \((yk-zg)/D^2,(yk+zg)/D^2\) is \(\min(Y_0,Z_0)\). These are the roots of \(1-c^2,1-v^2\) up to sign. Use the joint odd test at each depth. For mixed indices the same argument prohibits any odd prime of \(\gcd(y,z)\).

## 2. The prime 2 determines the index pattern

For \(x=o\) the cosines are both units at 2 and their complementary roots have valuation \(j\), since \(g,k\) are odd and the other edges have distinct valuations. At least one index is odd. Thus \(s\) must be a unit, since a zero or pole would stay one under the odd multiple. Its double has positive reciprocal-abscissa valuation \(2v_2(R)\), from the displayed duplication formula for an odd unit. Every even multiple therefore has positive valuation and both indices must be odd. Comparing the double of either cosine point with the corresponding odd multiple of \(2W\) gives \(v_2(R)=j\).

For \(x=l\) both cosine valuations are \(j\) since their sum is \(2j\) and \(v_2(c-v)=J+1>j\). Both points lie at infinity in the formal kernel. Hence \(W\) lies there too, and the two indices are odd by equality of depths and coprimality. This gives \(v_2(P)=j\).

For \(x=h\) the two valuations sum to \(2J\), with difference of the cosines of valuation \(j+1<J\). The valuations are \(j+1,2J-j-1\) in some order. They are positive and unequal. Hence \(W\) lies in the kernel, has \(v_2(P)=j+1\), and exactly one index is even.

Combining with (2), for a lower edge one has
\[
 P=\gcd(x,yz),\quad Q=\gcd(D,yz),\quad R=\gcd(y,z),\quad \gcd(x,D)=1. \tag{3}
\]
For the high edge one has
\[
 P=2BC,\quad Q=U^2,\quad \gcd(o,l)=\gcd(o,D)=\gcd(l,D)=1.             \tag{4}
\]
The remaining issue is the allocation of primes to the other two edges. Omitting that step gives weaker identities.

## 3. The two rotations resolve the allocation for a lower edge

Use \(y=h\) and \(z\) the other lower edge. The [rotation points](cuboid_cosine_sieve.md) give \(A,L\) on the same curve with normalized abscissas
\[
  u=(D+k)/(x+g)=s_1/t_1,\qquad w=(x+g)/(D-k)=q_1/p_1
\]
in lowest terms, both greater than one. For the second use translation by \(S\) on the point with normalized abscissa \(-1/w\). The points \(A+L,A-L\) are exactly the two cosine points up to order and signs. In fact, before translating, the chord abscissas for \(u,-r\), \(r=1/w\), have product \((1-ur)^2/(u+r)^2=x^2/D^2\) and sum \(-2(u-r)(1+ur)/(u+r)^2=-2gk/D^2\). The roots are \(-c,-v\). Translating both by \(S\) gives \(1/c,1/v\).

As in the [short rotation calculation](cuboid_seven_cover.md), for a positive integer \(\lambda\) dividing 2,
\[
\begin{aligned}
 (D+k,D-k,x+g,g-x)&=\lambda(s_1q_1,t_1p_1,t_1q_1,s_1p_1),\\
 z^2&=\lambda^2 s_1t_1p_1q_1,\qquad
 4y^2=\lambda^2(s_1^2-t_1^2)(q_1^2-p_1^2).
\end{aligned}                                                       \tag{5}
\]
The products have gcd one. A common odd prime of the four lengths on the left would divide \(x,D,g,k\) and then all three edges. The body is odd.

Write \(A+L=aW,\ A-L=bW\) using signed indices. For a lower row both are odd, so
\[
 A=nW+T_*,\quad L=k_0W+T_*,\qquad n=(a+b)/2,\quad k_0=(a-b)/2.
\]
The shift is the same point killed by two, and \(n,k_0\) have opposite parity. All three of \(A,L,W\) are on the real identity component. Thus \(T_*\) is either zero or \(T\).

**The shift must be \(T\).** For \(x=l\), \(z=o\) is odd. If the shift were zero then both rotations would have poles at 2 since \(W\) is formal there. This contradicts (5). For \(x=o\), \(\lambda=2\) since the four lengths are even. Without a shift the even multiple would have a pole of order at least \(2j\) by §2. The 2-valuation of the right side for \(z^2\) would be at least \(2+2j\), whereas \(z=l\) gives \(2j\).

At any odd prime dividing \(PQ\), \(W\) reduces to zero or \(S\) on the good normalized curve. Thus both rotations reduce to \(T\) or \(T'\), with normalized abscissas units. All four factors in \(s_1t_1p_1q_1\) are units. Equation (5) shows the prime cannot divide \(z\). Every prime of \(\gcd(x,z)\gcd(D,z)\) would be such a prime by (3), and these two gcds are odd. Both are one. Together with \(\gcd(x,D)=1\) this gives the three coprimalities in (1). Now (3) says \((P,R,Q)=(B,C,U)\) or \((C,B,U)\), as required.

## 4. The high edge gives the same triangle

Take \(x=h,y=l,z=o\). The rotations again satisfy \(A+L=aW,\ A-L=bW\), now with one even and one odd index. Thus \(W\) is a double since \(2A=(a+b)W\) with \(a+b\) odd. If \(2P_0=W\), the two rotations are \((a+b)P_0,(a-b)P_0\) up to a common 2-torsion shift. Both coefficients are odd, so the shift can be absorbed into \(P_0\). Both rotations are now odd multiples of this same point.

The normalized abscissa of \(P_0\) is \(r/t>1\), with coprime positive \(r,t\), since its odd multiple is on the real identity component. Both rotations are units at 2 by (5) and \(z=o\). A zero or pole of \(r/t\) would persist under odd multiplication, so \(r,t\) are odd. Duplication gives
\[
   P/Q=\frac{4rt(r^2-t^2)}{(r^2+t^2)^2}
       =\frac{rt\,((r^2-t^2)/2)}{((r^2+t^2)/2)^2}.
\]
The last fraction is reduced by coprimality and the odd denominator. Thus \(U=(r^2+t^2)/2\) and \(BC=rt(r^2-t^2)/2\) by (4).

An odd prime of \(rt\) puts \(P_0\) at infinity or \(S\). Both rotations reduce to that same point, so \(p\mid z=o\) by (5). Since \(p\mid BC\) it cannot divide \(l\) by (4), and its whole power belongs to \(B\). An odd prime of \(r^2-t^2\) instead gives \(T\) or \(T'\). Both rotations have unit abscissas, so \(p\nmid o\), assigning its power to \(C\). The 2-part belongs to \(C\) as \(rt\) is odd. This yields
\[
        B=rt,\qquad C=(r^2-t^2)/2,\qquad B^2+C^2=U^2 .
\]
This completes the common necessary condition.

## 5. Counting the dependent cases without a logarithmic loss

Let \(H\ge2,\ D\le H,\ L=\log_2 H,\ u=\log_2 U\), and let \(\widehat h\) denote the canonical height of \(W\) in bits. By the [cancellation and index arguments](cuboid_cyclic_pairs.md), for \(S_2=a^2+b^2\),
\[
  S_2\widehat h\le L+1\quad\hbox{on the lower rows},\qquad
  (S_2-1)\widehat h\le L+1\quad\hbox{on the high row}.
\]
For actual boxes, the four forbidden ratios give \(S_2\ge34\) on lower rows and \(S_2-1\ge16\) on the high row. This invokes the earlier Gaussian calculation as well as Fermat's theorem. The [normalized height comparison](cuboid_seven_cover.md) gives \(2\widehat h\ge u-2/3\) on the lower rows and \(2\widehat h\ge2u-2/3\) on the high row. Consequently
\[
                          U\le2H^{1/16}.
\]
In either case \(U\ge5\) and \(\widehat h\ge u/3\). Thus \(S_2\le4L\), and \(S_2\le193\) if \(u\ge L/32\).

Set \(t=H^{1/32}\). There are at most \(V\) primitive right triangles of hypotenuse at most \(V\) by counting Euclid parameter pairs inside the square of side \(\sqrt V\). The odd and even legs have fixed roles. Each triangle gives three possible generators via the table, each up to sign. For \(U\le t\) use at most \(4L\) pairs per generator, so at most \(12tL\le384t^2\) records since \(L=32\log_2 t\le32t\). For \(t<U\le2t^2\) each index is at most 13. Allowing equality for the count gives at most 91 pairs, hence \(3\cdot2t^2\cdot91=546t^2\) records. Together this gives
\[
                         \boxed{930H^{1/16}}.
\]
The converse test for a specific pair needs just its proposed generator and the index bound. A match recovers a genuine dependence by construction. Rank estimation is unnecessary. Coverage of the **whole** search would still require the unproved existence of at least one dependent pair in every box.

## 6. What survives without a dependence assumption

There is a separate saving for every box satisfying (1), even with three independent pairs. The [edge class formulas](cuboid_cosine_sieve.md) give twists \(\operatorname{sf}(BU),\operatorname{sf}(CU),\operatorname{sf}(2BC)\), so just the first label suffices for the [two-abscissa search](cuboid_seven_cover.md). Also \(BCU\mid h\) by pairwise coprimality. With \(B=r^2-s^2,\ C=2rs,\ U=r^2+s^2\) for \(r>s>0\),
\[
               r^5\min(s,r-s)\le BCU\le H.
\]
There are at most \(H^{1/3}\) pairs with \(r\le H^{1/6}\). For larger \(r\) the count is at most \(2H\sum_{r>H^{1/6}}r^{-5}\), at most \(8H^{1/3}\) by integrating from \(\lfloor H^{1/6}\rfloor\ge H^{1/6}/2\). Thus **at most \(9H^{1/3}\) labels** suffice in this entire branch. The two-point packing factor from the complete cover still applies. Proving (1) alone would give this weaker gain. The extra height restriction \(U\le2H^{1/16}\), if established by another method, would reduce the label count to \(2H^{1/16}\) even before deciding dependence. Label counts omit the rational point work.

Outside (1) the existing general four-sevenths estimate remains. A route to the requested conclusion must eliminate that entire region and then force one of the three specific multiple tests inside (1). The [matched controls](cuboid_dependence_controls.md) explain why matching the local data and ranks alone is insufficient.

## 7. Verification boundary

[Lean](../CuboidDependence.lean) checks the abstract group identities at each depth, both common torsion shifts, the chord substitutions, valuation identities (2), the unequal depth and pole inequalities, (5), the final triangle implications, and the indicated height and count inequalities given their inputs. The elliptic interpretation, local field arguments, prime assignment, real component reasoning and passage from Euclid parameters to a complete enumeration remain written proofs. The [receipt](cuboid_dependence_receipt.txt) records the build and source hashes.

The [Z840 checks](cuboid_dependence.py) reconstructed the predicted fraction for **885** cyclic pairs built independently from primitive triangles through hypotenuse 400 and coprime indices through ten, subject to the stated parity and reconstruction conditions. For 98 archived two-face controls, 18 fell outside the parity assumptions, 77 failed (1), one passed (1) but failed the exact multiple test, and two passed both. The last two have index ratios \(2:1,3:1\). They lack the opposite face, as the Fermat exclusions require. These are algebraic controls, with no inference about a fraction of global survivors.
