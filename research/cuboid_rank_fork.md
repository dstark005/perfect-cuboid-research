# At least two edge ratios require rank two

**Latest result.** [Comparing rational halves on two different curves](cuboid_paired_halves.md) leaves only the less even edge as a possible sole qualifying row and bounds that case. The estimates for individual cases in this note predate that comparison.

**Superseded rank alternative.** The [height determinant argument](cuboid_height_gap.md) now requires rank at least two on **every first curve**, including at arbitrary scale. It uses a two-generator restriction which removes the partly shared primes left open here. The second-curve arguments and the rank-three tests below remain useful. The two independent finite checks in §5 have both finished.

15 December 2026 · [Lean](../CuboidRankFork.lean) · [Local controls](cuboid_rank_components.gp) · [Z840 log](cuboid_rank_fork_receipt.txt) · [Previous argument and notation](cuboid_twin_ranks.md)

**The one-edge exception is closed when the two curve families are considered together.** For any primitive perfect cuboid, at least two distinct edges must each have rank at least two on the first or second elliptic curve of that row. These may be different curves for the two edges. The three first ranks sum to at least five. This statement is about ranks. It does not supply two successful rotations.

**Stronger alternative.** At least two ratios must meet the full \(2,2,1\) rank test unless some reduced denominator is square and **every prime of it occurs at least cubed in the body**. In particular this double requirement holds for every cube-free body. The [second-curve argument](#what-partial-powers-imply-on-the-second-curve) is independent of the bounded sieve.

Order the edges as \(o,l,h\), with \(o\) odd and \(2\le j=v_2(l)<J=v_2(h)\). In fact \(J\ge j+2\) by the primitive face triangle after removal of the common power of 2. The only way two first ranks could be one is

| Edge | First rank | Second rank |
|---|---:|---:|
| \(o\) | 1 | at least 1 |
| \(l\) | 1 | at least 2 |
| \(h\) | at least 3 | at least 2 |

This case requires **every prime of \(olD\) to divide \(h\)**, with \(o,l,D\) pairwise coprime and \(h/D=A/B\) in lowest terms having square denominator. This turns the other two edges at a fixed \(A/B\) into a problem about products of a specified finite set of primes. The bounds and searches for this case do not cover the other rank patterns.

## 1. Two extra reductions

For each choice of edge \(x\) use the [first curve and the three points](cuboid_twin_ranks.md#the-reduction-subgroups-give-extra-coordinates) \(F,H_y,H_z\), where \(y,z\) are the other edges and \(f^2=D^2-x^2\). The \(F\) here is a point. In the search below \(F\) instead denotes an integer face. Use the ordered generators
\[
                F,\quad F+H_y,\quad F+H_z .
\]
Each binary row is a homomorphism on the generated subgroup, trivial on torsion, evaluated at these generators. Their binary rank cannot exceed the rational rank. We use the earlier valuation rows of \([xD],[d_y],[d_z]\), and the reductions of the doubles of \(F,H_y,H_z\). On the model with \(u=\gcd(x,D)\) removed, their abscissas and the abscissas after translation by \(T_0=(0,0)\) are respectively
\[
             \left(\frac{xD}{ut}\right)^2,\qquad
             -\left(\frac{t}{u}\right)^2,\qquad t=f,y,z.
\]
The local facts are the [nonsingular reduction subgroup and filtration at infinity](https://math.mit.edu/classes/18.782/2023sp/LectureNotes24.pdf#page=5). The first curve has no rational point of order four. Twice a torsion point therefore has odd order, which disappears under any binary test on the doubled subgroup.

**Unequally shared prime.** Suppose an odd prime has different positive exponents in \(x\) and \(D\). The reduced model has its node at zero. The two other edges are units and \(v_p(f)=v_p(u)\). Each of the three doubles is singular, whereas its translate has unit or negative abscissa valuation. Thus all three doubles represent the same nonzero class \(T_0\) modulo the nonsingular subgroup. On the ordered generators this gives **\((1,0,0)\)**.

**The direction at 2.** For both \(x=o\) and \(x=l\), use \(y\) for the other of \(o,l\) and \(z=h\). Both rows get **\((1,0,1)\)**. For \(x=l\) this was already the whole-power test at 2. For \(x=o\) the three doubles have depths \(j,j,J\) in the reduction kernel, since \(v_2(f)=j\). The two shallower points have the same nonzero image modulo depth \(j+1\). Their sum vanishes there, and the third point vanishes by itself. This establishes the claimed vector even though the odd edge supplies no factor 2.

## 2. Why two low first ranks force a particular exceptional pattern

Write \(u_i=\gcd(i,D)\). A first rank of one forces \(u_i=1\), and its two labels \(d_y,d_z\) have classes \([xD]\) and 1 in some order, by the [prior argument](cuboid_twin_ranks.md#a-rank-one-row-forces-a-square-denominator-on-a-different-edge). Call the edge with label \([xD]\) the selected edge. For \(x=o,l\), the vector at 2 forces the selected edge to be \(h\).

To check the last sentence, a nonzero row in a one-dimensional binary space must be the unique nonzero vector. In particular the ordinary prime valuations at the first and third coordinates coincide and those at the second vanish. The following argument also uses the classical fact that [neither 1 nor 2 is a congruent number](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf#page=3). Thus the area of a nondegenerate rational right triangle cannot be a square or twice a square.

Suppose two first ranks are one, for edges \(x,y\). Ignore powers of 2 in square classes for a moment. The class of \(xD\) is still nonzero. Indeed \(c=x/D\) gives \(1-c^2\) square, and the triangle with legs \(2c,1-c^2\) has area \(c(1-c^2)\). Likewise \(yD\) is nonzero. Their classes are different since otherwise \(xy/2\), the area of a face, would be a square or twice a square. But the label for \(y\) in the row for \(x\), and the label for \(x\) in the row for \(y\), have the same odd part \(\gcd(x,y)\) since \(u_x=u_y=1\). Its class must therefore be zero. **Neither low row can select the other.** At least one is \(o\) or \(l\), which selects \(h\). Consequently the low pair must be \(o,l\), both selecting \(h\).

Here is what follows without any height restriction.

1. Every body prime is on \(h\). A prime on neither of the other edges nor \(h\) would force first rank at least two everywhere. Also \(u_o=u_l=1\).
2. The edges \(o,l\) are coprime. At a common odd prime, the row with smaller or equal exponent would receive the whole-power vector pointing to the other low edge. This conflicts with the vector pointing to \(h\) at 2.
3. Every prime of \(o\) and \(l\) divides \(h\). An odd prime on just one of those edges and on no other length among the four \(o,l,h,D\) gives \((1,0,0)\) in its row, which conflicts with the vector at 2. The prime 2 already divides \(h\).
4. None of \(o,l,D\) divides \(h\). For the first two this would require \(1+n^2\) square for a positive integer \(n\) by the corresponding face. For the body use \(D>h\). Choose one prime from each with exponent strictly higher than in \(h\). They are distinct and odd, by \(J>j\).
5. On the first curve for \(h\), the prime from \(D\) supplies \((1,0,0)\) by unequal sharing. The primes from \(o,l\) supply \((1,1,0),(1,0,1)\) by the whole-power test. So its rank is at least **three**. Its second rank is at least two since it shares a body prime.
6. On the second curve for \(l\), the two [translated points](cuboid_twin_ranks.md#a-restriction-even-if-a-scale-is-square) have abscissas \((lo/h)^2,(Do/h)^2\). At 2 their depths are \(J-j,J\). At the chosen prime of \(o\), both translates by \(T_0\) have negative abscissa valuation, since \(o,l,D\) are pairwise coprime. Thus the previous two-place independence argument applies to this pair. This gives rank at least two on a **second edge**.

If fewer than two first ranks are one, two edges already have first rank at least two. The claimed rank sum and two-edge assertion follow in all cases.

## 3. When all three first ranks are at most two

Suppose both \(u_o,u_l>1\). If all first ranks are at most two, then
\[
 \gcd(o,l)=1,\quad u_o,u_l\ \text{are squares},\qquad
 p\mid u_o u_l\ \Longrightarrow\ p^3\mid B_h=D/u_h .
\]
In particular the reduced denominator for \(h\) must contain two distinct prime cubes, so \(B_h\ge 5^3 13^3=274625\). The primes of a primitive body are 1 modulo 4.

Call a scale detected if it is nonsquare or includes a whole prime power of \(D\). On either other row this gives a binary vector whose last two coordinates select the associated edge, by a prime-valuation or whole-power test. If any exponent is unequal between \(o\) and \(D\) at a shared prime, the row for \(o\) has both \((1,0,0)\) and the vector pointing to \(h\) at 2. So \(u_l\) must be undetected, or it would give a third independent vector. An undetected nonunit scale itself has an unequal exponent. The same reasoning goes back from \(l\) to \(o\).

If neither row has an unequally shared prime, both give whole powers. Each of the three rows then has the two vectors \((1,1,0),(1,0,1)\), using the vector at 2 on \(o,l\) and the two whole powers on \(h\). Rank at most two forces every valuation vector to have even parity. Multiplying the three resulting class equalities gives the [square-area contradiction](cuboid_twin_ranks.md#3-a-rank-three-consequence-that-needs-all-three-rows). Hence both scales must be undetected. Every exponent in either is positive even when present and strictly below the body exponent. The same two vectors \((1,0,0),(1,0,1)\) on both lower rows prohibit any common prime of \(o,l\), as in §2.

## 4. Partly shared powers at odd primes

This refinement is independent of the two-edge proof. It strengthens the fourth-power exception in the earlier work to **sixth powers**. It also handles powers too large for direct rank tables.

Use an odd prime dividing exactly one of \(x,D\), write \(a=v_p(xD)>0\), \(0<b=v_p(y)<a\), and suppose \(z\) is a unit. The binary projections on the same ordered generators are as follows.

| Comparison of exponent valuations | Available vector |
|---|---|
| \(v_2(b)>v_2(a)\) | \((1,0,0)\) |
| \(v_2(b)=v_2(a)\) | \((1,1,0)\) |
| \(v_2(b)<v_2(a)\) | \((0,1,0)\) |

Swap the last two coordinates when \(z\) is the partially shared edge. One can obtain these vectors directly, without assuming a formula for the component index. On the integral curve \(V^2=U(U^2+\alpha U+\beta)\), here \(\alpha\) is a unit and \(v_p(\beta)=2a\). Let \(M\) denote the nonsingular reduction subgroup. Define \(d(P)\) to be the valuation of \(U\) clipped to \([0,2a]\), using 0 at infinity and \(2a\) at \(T_0\). The endpoints represent \(M\) and \(T_0+M\), respectively, by translation.

Two points with the same distance represent equal or opposite classes modulo \(M\). For an interior value \(r\), equal abscissas are immediate. For distinct abscissas \(s,t\) of valuation \(r\) the sum of the two chord abscissas is
\[
 \frac{2(s+t)(st+\beta)+4\alpha st}{(s-t)^2}.
\]
The numerator has valuation exactly \(2r\), the denominator at least \(2r\), so at least one chord is nonsingular. This proves the assertion.

Duplication has abscissa \((U^2-\beta)^2/(4V^2)\). For an interior value \(r\), \(v_p(V)=r\), so
\[
 d(2P)=\min(2r,4a-2r).
\]
At \(r=a\) cancellation only increases the valuation before clipping. At the endpoints the formula holds by the subgroup law. Thus \(d(2^nP)\) is congruent to \(\pm 2^n d(P)\) modulo \(4a\), in the interval \([0,2a]\).

If \(v_2(r)>v_2(2a)\), the modulus \(4a/\gcd(4a,r)\) is odd. Some positive power of 2 is one modulo that number. The distance returns to \(r\), so an odd multiple of \(P\) is in \(M\). If \(v_2(r)\le v_2(2a)\), put \(k=v_2(2a)-v_2(r)\). The distance after \(k\) doublings has precisely the 2-adic valuation of \(2a\). Translation by \(T_0\) subtracts that distance from \(2a\), giving either zero or a distance divisible by a strictly higher power of 2. It follows that the component of \(2^kP\) equals \(T_0\) after removing odd-order classes. In particular the 2-part of the order of \(P+M\) is \(2^{k+1}\).

Apply this to \(2H_y\) with \(r=2(a-b)\). The other two doubles already represent \(T_0\). After discarding odd-order classes the image is cyclic, generated by \(T_0\) or by the component of \(2H_y\) whose suitable multiple is \(T_0\). Reduction modulo twice that cyclic group gives exactly the three displayed vectors. This reasoning uses the group generated by the three doubles only.

**Consequences.** If the first rank for \(x\) is one and \(y\) is selected, a prime of \(D\) partly shared with \(y\) must have \(v_2(b)=v_2(a)\). If instead the prime is shared with the other edge \(z\), its exponent \(b\) on \(z\) is strictly smaller than \(a\), the two exponents are even by the ordinary valuation rows, and \(v_2(b)>v_2(a)\). Thus \(4\mid b\) and \(a\ge6\). In particular, **if \(D\) is sixth-power-free, a first rank of one puts all body primes on the same other edge**. For §3, each prime on either lower scale must have \(v_2(b)>v_2(a)\) as viewed from the other lower row. Otherwise a third binary direction would appear.

There is another consequence in §3. **If \(u_o,u_l>1\) and all first ranks are at most two, \(u_h\) must be nonsquare.** Choose a prime on \(u_o\). Its projection on the row for \(h\) is \((1,0,0)\), just as on the row for \(l\), since the same exponents are compared. Suppose \(u_h\) were square. For \(o,l\), their labels for each other are square and their labels for \(h\) must each have an odd prime to odd exponent. Indeed their product of labels represents \(C\), which cannot be square or twice square by applying the triangle in §2 to \(c=C/D^2\). Since \(u_h\) is square, these odd exponents must come from \(\gcd(o,h)\) and \(\gcd(l,h)\), respectively. They are on distinct primes since \(o,l\) are coprime. In the row for \(h\), where \(u_o,u_l\) are squares, they give two independent projections onto the last two coordinates. With \((1,0,0)\) this would give rank three.

The [PARI check](cuboid_rank_components.gp) tested 1,080 local points for exponents through 16, varying which coefficient contains the prime. The computed component orders were odd in 315 cases, twice odd in 315, and divisible by four in 450. All matched the formula. This is a control of the local calculation, independent of any claimed cuboid.

The [prior-table comparison](cuboid_rank_fork_join.py) found that the new tests removed none of the 38 triples already passing the earlier rank projections through 100,000. The new rank-three requirement covers 1,302 of 4,570 compatible triples by itself. Those exclusions overlap earlier checks. The 38 had already failed the body equation.

### What partial powers imply on the second curve

The same distance calculation works on \(E_x^+\). It used only \(v_p(\alpha)=0\) and \(v_p(\beta)=2a\). The extra 1,200 [local controls](cuboid_rank_components.gp) on this curve gave counts 350, 350 and 500 in the same three order categories.

**If only one second curve has rank at least two, there is an edge with square reduced denominator, every prime of which occurs to at least the third power in \(D\).** Indeed, the earlier [shared and unshared prime tests](cuboid_joint_ranks.md) show that all primes of \(D\) then divide the same edge \(t\), the one with high second rank. This statement refers to divisibility by the prime, not necessarily its full power.

For \(x=o\) or \(x=l\), put \(y=h\), with \(z\) the remaining edge. On the second curve use the previously constructed points with abscissas
\[
                 U(R)=(xz/y)^2,\qquad U(S)=(Dz/y)^2 .
\]
At 2 both are in the formal subgroup at infinity. Their depths are \(J-v_2(x)-v_2(z)\) and \(J-v_2(z)\), respectively. On this model doubling increases a positive depth by exactly one, immediately from the duplication formula at negative abscissa valuation. Odd multiples preserve the depth by the successive filtration quotients. If the rank is one there is an integer relation \(mR+nS=0\) with both coefficients nonzero. Divide out all common powers of two, which is legitimate since there is no nonzero two-torsion in this kernel. Equality of depths on both sides gives
\[
                 v_2(m)=v_2(x),\qquad v_2(n)=0 .
\]

**If \(t\ne o\)** take \(x=o\). Both coefficients are odd. For a body prime put \(a=v_p(D), b=v_p(t)>0\). If \(b\ge a\), the exponent remaining in \(D/u_t\) is zero. Suppose \(b<a\). If \(t=y\), \(R\) is formal there, and \(S\) has abscissa valuation \(2(a-b)\). Its class modulo nonsingular reduction must have odd order by the relation. If \(t=z\), translate both points by \(T_0\). The same relation still holds since \(m+n\) is even. The translated abscissas are \((Dy/z)^2,(xy/z)^2\), so the first has valuation \(2(a-b)\) and the second is formal. Again the first has odd component order. The calculation in §4 forces \(v_2(a)=v_2(b)\), so \(a-b\) is even. Thus \(B_t=D/u_t\) is square, and any prime in it has \(a\ge3\).

**If \(t=o\)** take \(x=l\) and \(z=o\). Now \(v_2(m)=j\ge2\) and \(n\) is odd. After the two translations the right side of the relation is \(T_0\), which is nonzero modulo nonsingular reduction at this prime. The second translate is formal and the first cannot be nonsingular. Therefore \(b<a\). The component of the first translate, of abscissa valuation \(2(a-b)\), has order with 2-adic valuation exactly \(j+1\), since multiplication by \(m\) takes it to a nonzero point of order two. The formula in §4 gives
\[
                   v_2(a)=v_2(b)+j .
\]
This holds at **every** prime of \(D\). In particular \(D\) is a \(2^j\)-th power, hence at least a fourth power in the sense of divisibility of exponents. Both other edges have denominator \(D\).

**Combined consequence.** If there is no square reduced denominator with all its primes cubed in \(D\), all three first ranks must be at least two by the previous work, and at least two second ranks must be at least two by this argument. Thus **two distinct ratios must simultaneously meet the \(2,2,1\) rank thresholds**, including for every cube-free body. This alternative need not be exclusive. It gives a necessary condition for failure of the two-row test, not a universal assertion about two successful rotations.

**The exceptional denominator can be located more precisely.** Suppose only one row \(t\) meets all three thresholds. A body prime dividing no edge would force two such rows, and every edge sharing a body prime meets all three thresholds. Hence every body prime divides \(t\), the other two denominators both equal \(D\), and \(B_t\) is the unique minimum. If any first rank is one, the previous square-class test forces \(w_D=D/u_t=B_t\) to be square. Otherwise there is just one high second rank and the preceding analysis applies. Thus either **the unique minimum denominator is square**, or **the unique qualifying edge is odd and the body is a fourth power**. In the square-minimum case each prime of that minimum occurs at least cubed in \(D\), since it also divides \(u_t\).

**One mixed case collapses.** If the first rank for \(o\) is one, the second rank for \(l\) is at least two. Otherwise the translated-point argument of §2, step 6 excludes every prime \(q\) with \(v_q(o)>v_q(lhD)\). Therefore \(o\mid lhD\). But \(u_o=1\), so \(o\mid lh\). No prime of \(o\) can divide \(l\), since such a prime is absent from \(h\) by primitivity and would give a whole-power projection toward \(l\) on the odd row, which selects \(h\). This leaves \(o\mid h\), impossible. Thus if the sole row meeting the full thresholds is \(h\) and the first rank for \(o\) is one, then the first rank for \(l\) must also be one. That case is covered by §5.

## 5. Sieve for the only possible pair of rank-one first curves

In the exceptional pattern from §2 put \(u=\gcd(h,D)\), \(A=h/u,\ B=D/u,\ F^2=B^2-A^2\), so \(o^2+l^2=(Fu)^2\). Every prime of \(B\) divides \(u\) because every body prime divides \(h\). The denominator \(B\) is square by [the rank-one direction](cuboid_twin_ranks.md#a-rank-one-row-forces-a-square-denominator-on-a-different-edge). Each prime of \(o,l\) divides \(A\), because it divides \(h\) and is coprime to \(D\).

Since \(o,l\) are coprime, write
\[
 o=|M^2-N^2|,\quad l=2MN,\quad Fu=M^2+N^2,\quad
 P=M+N,\quad Q=M-N
\]
with \(M>0\) odd, \(N>0\) even, coprime, and \(Q\) signed. The four integers \(M,N,P,Q\) are pairwise coprime up to signs. All their primes divide \(A\). For a fixed \(A\), \(M/P+N/P=1\) is an [effective S-unit equation](https://math.deweger.net/papers/%5B9%5DdW-SumSUn-Indag%5B1990%5D.pdf#page=1), with a further restriction on \(Q\). The sieve below avoids solving even one such equation. It excludes its possible square classes together with the remaining face conditions.

### Structural constraints on the high row

* Every prime of \(F\) is 1 modulo 4 since \(Fu\) is the hypotenuse of a primitive right triangle. In fact each is 1 modulo 8. Write \(B=m^2+n^2,\ A=2mn,\ F=|m^2-n^2|\) with \(m\) odd. A prime dividing \(F\) has \(B\equiv2m^2\) and \(B\) is square, so 2 is a quadratic residue there.
* Since \(J\ge4\), \(8\mid n\). The case \(n>m\) would give \(F\equiv7\bmod8\). Thus \(m>n\). Both \(m-n,m+n\) have every prime 1 modulo 8, so \(m\equiv1\bmod8\).
* Write \(B=(r^2+s^2)^2\), with \(m=r^2-s^2,\ n=2rs,\ r>s>0\) coprime of opposite parity. These parameters exist because \(m^2+n^2\) is square. Then \(r\) is odd, \(4\mid s\), and \(r>(1+\sqrt2)s\). Also \(A=4rs(r-s)(r+s)\).
* **\(70,224=16\cdot3\cdot7\cdot11\cdot19\) divides \(A\).** Each of the four odd primes is 3 modulo 4, so it cannot divide \(D\). For each such prime, normalize the three squared edges by \(D^2\). The only eligible nonzero residues are squares whose complements are squares. No three of these sum to 1, even with repetitions, as checked by the Lean theorem `forced_primes`. Hence at least one edge is divisible by this prime. Since every prime of either low edge divides \(h\), and the body is a unit, it divides \(A\).

### Local tests on the four parameters

Choose the primes of \(A\) that occur to odd exponent in each of \(M,N,P,|Q|\), as four disjoint sets. The remaining primes can be absent or have positive even exponent. Include both signs of \(Q\). The exact 2-adic exponent of \(N\) is \(j-1\), \(2\le j\le J-2\). Values \(j\ge4\) need only be distinguished by parity, since the odd-prime tests use square classes and \(N\) is zero modulo 8 then.

1. Enforce \(P=M+N,\ Q=M-N\) modulo 8, using that odd squares are 1. For any assigned odd prime the two equations also give character equalities on the other three variables. For example, if \(p\mid P\), then \(M=-N,\ Q=2M\bmod p\). No such condition is imposed at an unassigned prime of \(A\).
2. There is an odd prime on each of \(o,l\) whose exponent exceeds its exponent in \(A\), by §2. These two primes are distinct. For such a prime the parity in the leg equals the parity in \(A\), from \([o]=[\gcd(o,h)]\) and \([l]=[\gcd(l,h)]\). These follow by separating the body primes in the selected classes. In particular an unassigned prime can supply such an excess only if it has even exponent in \(A\). The programs test existence of two possible distinct primes and need not fix which ones.
3. At a prime of \(FB\), \(M,N\) are units and \(t=N/M\) has \(t^2=-1\). This yields \(\chi(t)=\chi(2)\) and \(\chi(1-t^2)=\chi(2)\), where \(\chi\) is the quadratic character. For a prime 1 modulo 8 both roots give the same \(\chi(1+t)\), since \((1+t)(1-t)=2\). For a prime 5 modulo 8 the two values differ.
4. At each odd prime \(p\le250\) outside \(A\), all four parameters are units. Enumerate \(t\ne 0,\pm1\) in the residue field. Both expressions
\[
     A^2(1+t^2)^2+F^2(1-t^2)^2,\qquad
     A^2(1+t^2)^2+4F^2t^2
\]
must be squares, **including zero**. These are the two remaining face equations multiplied by \(F^2/M^4\), so they remain necessary even if \(p\mid F\). Keep the triples of quadratic characters of \(t,1+t,1-t\) that occur. One assignment of the four square classes must work at every tested prime simultaneously.

The [direct program](cuboid_rank_fork_faces.py) uses the [four-variable partition](cuboid_rank_fork.py). The [independent verifier](cuboid_rank_fork_verify.py) uses the odd parts of \(MN,PQ,MP\) modulo squares. If their support masks are \(a,b,c\), then \(a,b\) are disjoint and \(c\subseteq a\cup b\). Conversely \(M,P\) have masks \(a\cap c,b\cap c\), with \(N,|Q|\) taking the remainders of \(a,b\). The verifier combines character restrictions on the three ratios before reconstructing any of the four classes. It also uses a different order and a smaller domain for the Pythagorean parameters.

### What the Z840 established

The slower direct cross-check finished in 5,192.194 seconds. It visited 15,915,492 labels, then 264,768 with the forced divisors, 21,613 with split face, 5,581 after the face tests and 825 after the parameter tests. Zero survived. Its [output](cuboid_rank_fork_faces_100000000.txt) is byte-for-byte identical to the [independent verifier output](cuboid_rank_fork_verify_100000000.txt). The all-height proof is independent of this comparison.

For **two first ranks of one**, the reduced denominator of the more even edge must exceed **\(10^{16}\)**, subject to the mathematical argument and the finite machine check. This is a lower exclusion for a specific global rank pattern. It puts no upper bound on a solution. In particular it is not a search of all body diagonals up to that number.

The independent verifier inspected \(r^2+s^2\le10^8\). After the split-face and individual local face tests, 5,581 high-row labels needed further testing. Zero simultaneous class assignments survived. The run took 8.6 seconds. The [positive controls](cuboid_rank_fork_controls.py) supplied 148 actual pairs of Pythagorean parameters with synthetic prime supports, including both signs of \(Q\) and six cases with \(j>5\). Both implementations retained their true classes under the parameter tests. These are controls for the part before imposing both missing faces.

The earlier smaller run through \(B\le10^{12}\) gave 159,139 even-numerator square-denominator labels, then 79,561 with \(16\mid A\), 4,306 with split \(F\), 2,905 after leg classes and 411 after parameter classes. PARI rank bounds alone left 150 of those 411. Adding the face and joint character tests to all 411 removed every label, independently of those rank calculations. This is why the larger verifier does not invoke PARI ranks.

The [Lean file](../CuboidRankFork.lean) checks scale and valuation algebra, the shallow subgroup argument, binary pivots, the abstract rank and class implications, the small-prime calculation, the chord and duplication algebra, and the face and parameter identities. The elliptic group and reduction theory, proof connecting the projected rows to ranks, noncongruent number inputs, valuation arguments and finite enumeration are external. The solver is not a formal proof that the full perfect cuboid set is empty.

~~~sh
lake build
cd research
gp -fq cuboid_rank_components.gp
python cuboid_rank_fork_join.py
python cuboid_rank_fork_controls.py
python cuboid_rank_fork_verify.py 100000000
# Earlier experiments and a slower cross-check
python cuboid_rank_fork.py 1000000 16
python cuboid_rank_fork_faces.py
python cuboid_rank_fork_faces.py 100000000 250
~~~

**Remaining gap.** Nothing here requires two first ranks to be one. Even in that exceptional case the set of primes dividing \(A\) is unbounded. The main question is whether enough of the support restriction can be forced when the first ranks are two or higher. At a prime dividing only one low edge, compare the orders of the reduced flat points on the other two curves with the allowed binary planes. Explore whether the simultaneously required restrictions force a third independent direction or restrict that prime to the high numerator. The six-level [conditional height ceiling](cuboid_explicit_cutoff.md) has not decreased.
