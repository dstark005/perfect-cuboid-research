# A descent on the two indices of a dependent cuboid pair

**Follow-up.** A [common face congruence](cuboid_two_dependent.md) gives a cubic bound in the bit length if at least two pairs are dependent. With one dependent pair the [branch-point count](cuboid_face_genus.md) gives an ineffective subpower count of actual boxes, and an effective subpower list under a plane height hypothesis. The explicit bound below remains smaller at practical heights.

**Joint restriction.** [Two different rows cannot both contain their proposed generators](cuboid_row_collision.md). This uses an earlier rank-zero curve and a separate obstruction at 3. The argument applies to independent pairs too.

16 December 2026 · [Lean](../CuboidNormDescent.lean) · [Quartic field calculation](cuboid_norm17.md) · [Z840 receipt](cuboid_norm_receipt.txt) · [Gcd triangle](cuboid_dependence.md) · [Complete cover](cuboid_seven_cover.md)

**Results for review.** For a primitive perfect cuboid, assume at least one edge gives dependent cosine points. This assumption is still open. The following three conclusions hold under it, without any global height ceiling.

* The four additional reduced ratios \(4:1,4:3,5:3,7:1\) cannot occur. Together with the four previous exclusions they give **at most \(48H^{1/29}\) records** for all such cuboids of body at most \(H\). The exponent was \(1/16\). The count in §§1–3 is independent of the descent in §§4–6.
* Let \(a>b>0\) be the coprime indices of the two points in the subgroup they generate. Write \(N=a^2+b^2=2^\epsilon k\) with \(k\) odd. The largest prime \(q\) of \(k\) is at least 29. There is a box with the same generator, same gcd triangle and no larger body whose odd index norm is **\(q\) or \(q^2\)**. The body strictly decreases when the odd norm decreases. Hence a search for existence in this branch may discard all other norms. The original box need not itself have that form.
* For **every** box, even if all pairs are independent, the reduced denominators of the two cosines on **each** row multiply to \(D^2\). This gives three simultaneous canonical height constraints. They do not yet imply a linear relation on any one curve.

## 1. The exact height on all three rows

Use the [earlier notation](cuboid_dependence.md) for a primitive box with edges \(x,y,z\), body \(D\), and \(g^2=x^2+z^2,\ f^2=y^2+z^2,\ w^2=x^2+y^2\). Put
\[
 c=(gw+yz)/D^2,\qquad v=(gw-yz)/D^2,\qquad m=\operatorname{sf}(c)=\operatorname{sf}(v).
\]
This applies the [earlier complementary denominator identity](cuboid_lcm.md#the-scale-is-forced) to both canonical heights. Both \(1-c^2,1-v^2\) are squares, \(0<v<c<1\), and \(cv=x^2/D^2\). Write \(c=A/B_1,\ v=E/B_2\) in lowest terms. Put \(g_0=\gcd(x,D)\). The cross cancellation \(\gcd(A,B_2)\gcd(E,B_1)\) equals \(g_0^2\). Indeed its valuation at an odd prime is the sum of the minima of opposite valuations in [equation (2)](cuboid_dependence.md), which uses only the two identities for \(cv\) and \(c-v\) and primitivity. Directly, a common prime of \(x,D\) leaves \(y,z\) units. The lesser cosine valuation is \(-2v_p(D)\) by their difference, and the other is \(2v_p(x)\) by their product. Conversely opposite valuations force both \(D,x\) divisible by the prime. The denominators and \(D\) are odd. Therefore
\[
 (D/g_0)^2 = B_1B_2/g_0^2,\qquad \boxed{B_1B_2=D^2}.
\]
Equivalently, \(\gcd(gw+yz,D^2)\gcd(gw-yz,D^2)=D^2\).

Let \(Q_c,Q_v\) be points of abscissas \(m/c,m/v\) on \(E_m:Y^2=X^3-m^2 X\). Use canonical heights in bits, normalized as half the limiting abscissa height. The [uniform comparison](cuboid_seven_cover.md) has error at most \(2/3\) between twice the canonical height and the log height of \(X/m\). Consequently
\[
 \boxed{\left|\log_2 D-\widehat h(Q_c)-\widehat h(Q_v)\right|\le 2/3.}  \tag{1}
\]
In particular if the row is dependent with generator \(W\), then
\(\left|\log_2 D-N\widehat h(W)\right|\le2/3\).
This recovers the entire coefficient \(N\) on the mixed row too. It uses the scale lost on reducing the edge divided by the body. The earlier estimate in terms of the reduced denominator alone remains valid.

## 2. Four more excluded ratios

The [torsion and Kummer argument](cuboid_cyclic_pairs.md) gives a nontorsion generator \(W\) with square abscissa and \(Q_c,Q_v\) equal up to signs and order to \(aW,bW\). Write
\[
 s=m/X(W),\quad F_j=m/X(jW),\quad M_{r,t}=1-F_rF_t.
\]
Each \(F_j\) for \(j>0\) is strictly between zero and one, with \(mF_j,1-F_j^2\) squares. In the mixed case \(W\) is a double and \(s\) has even numerator. The missing face requires \(M_{a,b}\) square.

**The factor at 5.** For coprime positive unequal \(a_0,b_0\), put
\[
 K(a_0,b_0)=5a_0^4-2a_0^2b_0^2+b_0^4 .
\]
This has an odd valuation at an odd prime other than 5. Its 2-valuation is 0 for opposite parities and 2 for two odd inputs. If all odd exponents were at 5, then \(K(x,1)=d y^2\) at \(x=a_0/b_0,\ d=1\) or \(5\). This gives the point
\[
 (X,Y)=(5d x^2,5d^2 xy),\qquad Y^2=X(X^2-2dX+5d^2).
\]
Both curves have rank zero. For [descent by a 2-isogeny, §16](https://qk206.user.srcf.net/notes/elliptic_curves.pdf#page=60) the first image is positive and supported on 5, hence has size at most two. The dual coefficients are \(4d,-16d^2\). Its squarefree classes \(e\) divide \(-16d^2\) and require
\[
 n^2=e u^4+4d u^2v^2-(16d^2/e)v^4,\qquad \gcd(u,v)=1 .
\]
Even \(e\) fail modulo 16. For \(d=5\), \(e=\pm5\) fail modulo 25. The [finite residue checks](cuboid_norm_checks.py) include all primitive classes for these moduli. Hence the dual image has size at most two and the rank is zero by the product formula.

The reduction orders at \(3,7,11,13\) are respectively \(6,6,12,12\) for \(d=1\) and \(2,10,12,16\) for \(d=5\). Using prime-to-residue-characteristic injection prime by prime bounds the torsion orders by 6 and 2. For \(d=1\) the multiples of \((5,10)\) have abscissas \(5,1,0,1,5,\infty\). For \(d=5\) there is only \((0,0)\) besides infinity. Thus the only possible positive rational \(x\) is 1, a contradiction.

In square classes, the [multiplication identities](cuboid_cyclic_pairs.md) give
\[
 [M_{2,1}]=[K(s,1)],\qquad
 [M_{3,1}]=[K(1+s,1-s)K(1-s,1+s)] .
\]
Indeed the product is \(16((1+s^2)^4+64s^4)\). The reciprocal resultant of \(K(x,1),K(1,x)\) is \(2^{18}\). After primitive scaling, no odd prime divides both factors, including at a projective end. Thus both \(M_{2,1},M_{3,1}\) have an odd obstruction outside \(2,5\).

For \(4:3,7:1\) there is also a direct check independent of §§4–6. Cancel the rational functions \(M_{4,3}\) and \(M_{7,1}/(1-s^2)\) using the chord recurrence. The denominators are polynomial squares. The respective numerators contain \(K(s,1)\) and \(K(1+s,1-s)/4\). The absolute resultants with the remaining factors are \(2^{80}5^2\) and \(2^{178}5^2\). The pairs of leading coefficients are \(5,5\) and \(1,1\), so clearing denominators introduces no common prime outside \(2,5\). All factors have even degree. The [exact polynomial check](cuboid_norm_checks.py) gives these factorizations by division. An odd exponent at a prime outside \(2,5\) persists, excluding both ratios.

**The factor at 17.** The [quartic-field argument](cuboid_norm17.md) shows that both \(M_{4,1}\) and \(M_{5,3}\) have an odd valuation away from \(2,17\) in their respective parity regimes. This excludes the other two ratios. That calculation uses an algebraic rank bound and the direction of a global point at an inert prime. It requires no conjecture about analytic rank.

## 3. Counting all dependent records

Let \(H\ge2,\ D\le H,\ L=\log_2 H\). Order the edges \(o,l,h\) by increasing 2-valuation. The [common triangle](cuboid_dependence.md) has legs \(B=\gcd(o,h), C=\gcd(l,h)\) and hypotenuse \(U=\gcd(D,h)\), with \(B\) odd and \(C\) even. Set \(u=\log_2 U\). There are three roles.

| Selected edge | Generator fraction \(s\) | Index parity | \(k\) |
|---|---|---|---|
| \(o\) | \(B/U\) | odd, odd | \(N/2\) |
| \(l\) | \(C/U\) | odd, odd | \(N/2\) |
| \(h\) | \(2BC/U^2\) | mixed | \(N\) |

After the [earlier exclusions](cuboid_cyclic_pairs.md) \(2:1,3:1,3:2,5:1\) and the four in §2, the mixed norm is at least 29 and the odd-odd norm is at least 58. Thus \(k\ge29\). Equation (1) and the height comparison for \(W\) give
\[
 k(u-2/3)\le L+2/3.                                             \tag{2}
\]
For the first two roles \(2\widehat h(W)\ge u-2/3\). For the last \(2\widehat h(W)\ge 2u-2/3\). In particular \(U\le2H^{1/29}\).

Set \(T=H^{1/29}\). Group the odd norms into intervals \(29+18j\le k\le46+18j,\ j=0,1,\ldots\). Since \(U\ge5\) and \(5^{18}\ge2^{41}\), we have \(u-2/3\ge29/18\). Substituting in (2) gives \(U\le 2T/2^j\). Only finitely many intervals can contribute.

For a fixed interval and role, write \(k=r^2+t^2\) with \(r>t>0\) of opposite parity. Take \(r=a,t=b\) for mixed indices, or \(r=(a+b)/2,t=(a-b)/2\) for two odd indices. This substitution is injective for the specified role. Through an upper bound \(V\), the number of opposite-parity pairs is at most \(V/4\), since there are at most \(\sqrt V\) possible positive integers and each pair uses one even and one odd integer. The same argument for the Euclidean parameters bounds the primitive triangles of hypotenuse at most \(V\) by \(V/4\). Thus the record count in interval \(j\) is at most
\[
 3\,\frac{46+18j}{4}\,\frac{2T}{4\cdot2^j}
 = R_j-R_{j+1},\qquad R_j=(48+27j/2)T/2^j.
\]
Summing gives \(\boxed{48H^{1/29}}\). This is an upper bound on an explicitly enumerable list, including false positives. Each triangle, role and pair determines the twist and multiples up to signs, and at most one primitive box. Generating and testing these records still costs arithmetic on integers whose sizes depend on \(H\).

## 4. Transferring an obstruction between index norms

Here is a second reduction that applies to arbitrary index size. Let \(q\) be any odd prime of \(N\), and \(1\le e\le v_q(N)\). By unique factorization in \(\mathbb Z[i]\), choose
\[
 \beta=a+ib=\gamma\alpha,\qquad \alpha=r+it,\qquad
 N_0=r^2+t^2=2^\epsilon q^e .
\]
All odd primes of \(N\) are \(1\bmod4\) by coprimality. Only one of the two Gaussian primes over each can occur, and the power of 2 in \(N\) is \(\epsilon=0\) or 1. Include the entire factor above 2 in \(\alpha\). The coordinates of \(\alpha\) are coprime. Change units or conjugate the factorization as needed to arrange \(r>t>0\), since signs and swaps leave the face unchanged. The quotient has odd norm.

**Claim.** If \(M_{a,b}\) is square and \(v_p(M_{r,t})\) is odd at an odd prime \(p\ne q\), then \(p\ge 2q\) and \(v_p(N/N_0)\) is odd. At \(p=q\) there is no odd obstruction if \(e\equiv v_q(N)\pmod 2\).

Extend locally by \(i,\sqrt m\), normalizing \(v_p(p)=1\). Use the good model \(E_1:Y^2=X^3-X\) on which the transported points have abscissas \(1/F_n\). Write \(I(X,Y)=(-X,iY)\), and interpret Gaussian integers as endomorphisms with \(i\) acting by \(I\). Put \(S=(0,0)\). It is fixed by \(I\), and \(X(S+P)=-1/X(P)\). Write \(d(P)=\max(0,-v_p(X(P))/2)\) for depth at infinity. Then
\[
 v_p(M_{r,t})=
 d(\alpha W-S)+d(\bar\alpha W-S)-2d(rW-S)-2d(tW-S).          \tag{3}
\]
Indeed for \(P=rW,\ Q=S+I(tW)\) one has \(X(Q)=F_t\) and \(M_{r,t}=(X(P)-X(Q))/X(P)\). On the smooth model the divisor of the abscissa difference on the product is the diagonal plus the anti-diagonal minus twice each infinity fibre. There is no vertical term since its generic reduction is nonzero. Pulling back to the section gives \(d(P-Q)+d(P+Q)-2d(P)-2d(Q)\) for its valuation, including at intersections of the two diagonals. Apply \(v_p X(P)=2d(P-S)-2d(P)\) to get (3). The points in these evaluations are distinct from the poles and exact zeros by nontorsion and \(r\ne t\).

Since \(\gamma S=S\), we have
\[
 \beta W-S=\gamma(\alpha W-S),\qquad
 \bar\beta W-S=\bar\gamma(\bar\alpha W-S).
\]
A positive depth stays positive and increases by \(v_p(\gamma)\) or \(v_p(\bar\gamma)\) respectively. Indeed the differential of \(I\) is multiplication by \(i\). At \(p\ge5\) the ramification index is at most two, so positive depths exceed \(1/(p-1)\) and the [formal logarithm](https://pub.math.leidenuniv.nl/~strengtc/mthesis.pdf#page=20) preserves valuation. At \(p=3\) every relevant Gaussian integer is a unit and the linear term preserves depth directly. At split primes at most one of \(\gamma,\bar\gamma\) has positive valuation since \(\gamma\) is primitive.

**Reduction outside the 2-torsion.** Write \(W_0\) for the reduction of \(W\) and suppose \(2W_0\ne O\). Then \(p\nmid m\), since otherwise \(X(W)=1/s\) has odd valuation on the normalized model, forcing reduction to \(O\) or \(S\). All depths are integral. At most one of the two positive-sign and negative-sign terms in (3) has positive depth. Indeed if both are positive, adding and subtracting forces \(2rW_0=2tW_0=O\), hence \(2W_0=O\). The same applies to \(\beta\).

An odd valuation for the small face now forces one positive depth, and only the matching sign contributes for the larger face. To make the latter square, the depth increase must be odd. Thus \(v_p(N/N_0)\) is odd and the correct one of the two Gaussian primes must occur. Merely putting \(p\) into the quotient is insufficient.

Multiplying the surviving relation \(\alpha W_0=S\) or \(\bar\alpha W_0=S\) by the conjugate gives \(N_0 W_0=S\) for mixed indices and \(N_0 W_0=O\) for two odd indices. In either case the order divides \(2q^e\) and is greater than two, hence is divisible by \(q\). Transport back to the original good \(E_m(\mathbb F_p)\), where \(W\) is rational and the full 2-torsion is rational. Therefore \(4q\mid\#E_m(\mathbb F_p)\le 2p+1\). In particular \(p\ge2q\), also excluding \(p=q\) in this case.

**Reduction to a point killed by two.** Denote its exact lift by \(T_0\in\{O,S,(1,0),(-1,0)\}\). Both signed depths are positive exactly when \(\alpha T_0=S\). In the mixed case this means \(T_0=S\), and in the odd-odd case it means \(T_0=(\pm1,0)\). The same criterion holds for \(\beta\). When positive their sum is \(2d(W-T_0)+v_p(N_0)\) by the same formal argument. Otherwise both vanish.

If \(p\nmid m\), all depths are integral. If \(p\mid m\), then \(T_0=O\) or \(S\). Each normalized \(X(nW)\) has odd valuation since \([F_n]=[m]\). Thus \(2d(nW-S)\) is odd exactly when \(T_0=S\) and \(n\) is odd. In the mixed case with \(T_0=S\) this one odd subtraction cancels the parity of \(2d(W-S)\). In the odd-odd case with \(T_0=S\) both subtractions are odd and their sum is even. In every case (3) has parity zero unless \(\alpha T_0=S\), when its parity is \(v_p(N_0)\bmod2\). The identical rule with \(N\) holds for the large face. This proves the claim.

## 5. The prime 2 and recovery of a smaller box

When \(s\) has even numerator all \(F_n\) have positive 2-valuation by the formal kernel at infinity. Then \(M_{r,t}\) is odd. Otherwise this is the odd edge, both indices are odd and \(v_2(1-s^2)=2j\), \(j\ge2\), by [the row parity argument](cuboid_dependence.md). The duplication formula
\(F_{2n}=4F_n(1-F_n^2)/(1+F_n^2)^2\)
gives \(v_2(F_2)=2j\). Hence every even index has valuation at least \(2j\), with equality at twice an odd index by odd multiplication in the formal kernel. For odd \(n\), the recurrence
\[
 F_{n+2}F_n=(F_{n+1}-s)^2/(1+sF_{n+1})^2
\]
shows inductively \(F_n\equiv s\bmod4\) and in fact \(F_n\equiv s\bmod 2^{2j}\). Duplication gives \(v_2(1-F_n^2)=2j\). Now
\[
 2M_{r,t}=(1-F_r^2)+(1-F_t^2)+(F_r-F_t)^2.
\]
After division by \(2^{2j}\) the first two summands are odd squares and the last is divisible by four. Thus \(v_2(M_{r,t})=2j\).

Choose the largest odd prime \(q\mid N\) and take \(e=1\) for odd \(v_q(N)\), \(e=2\) otherwise. The claim in §4 excludes every odd obstruction since no prime \(p\ge2q\) divides \(N\). The 2-adic calculation and positivity now prove \(M_{r,t}\) is a rational square.

To recover a box, order \(F_r,F_t\) as \(c>v\). They differ by nontorsion. Their first split classes are trivial, and their second classes \([1+c],[1+v]\) coincide by odd multiplication in the odd-odd case or because \(W\) is a double in the mixed case. Since \(1-c^2,1-v^2\) are squares, so are all four products \((1\pm c)(1\pm v)\). Recover
\[
 x/D=\sqrt{cv},\quad (y\pm z)/D=\sqrt{(1\pm c)(1\mp v)},\quad
 (w\pm g)/D=\sqrt{(1\pm c)(1\pm v)} .
\]
Take \(y>z\). Squaring verifies the body and the two adjacent faces, while \(f/D=\sqrt{M_{r,t}}\) supplies the last face. All lengths are positive and rational, so clearing to primitive lengths gives a perfect cuboid.

The generator is unchanged because the new indices are coprime. The parity pattern and numerator parity of \(s\) identify the same row role by §3. In the two lower roles \(s\) determines a leg and hypotenuse of the gcd triangle. In the mixed role \(U^2\) and \(2BC\) determine the two legs up to order, fixed by parity. Thus the triangle is unchanged as well. If \(N>N_0\), then \(N\ge5N_0\) and \(N_0\ge5\). By (1) the log body decreases by at least \((N-N_0)\widehat h(W)-4/3>0\), using the uniform height floor \(1/6\) bit.

## 6. Why the largest prime is at least 29

The stronger obstruction at 5 in §2 already shows that if \(5\mid N\), applying §4 with \(e=1\) forces a strictly larger odd prime of odd exponent in \(N\). The same is true of 17 by the [quartic-field calculation](cuboid_norm17.md). At 13 we need a refinement of the [Gaussian proof](cuboid_cyclic_pairs.md).

In that proof put \(F(a_0,b_0)=b_0^6 f((a_0/b_0)^2)\), where \(f(Z)=Z^3+(-11+10i)Z^2+(7-4i)Z+3+2i\). Use \(F(1,s)\) for \(3:2\) or the two orders of \(F(1+s,1-s)\) for \(5:1\). Clear to primitive positive integers. Choose the order with odd first coordinate, possible also in the mixed case by parity of \(s\). The earlier resultants separate the factors and their conjugates away from 2. If there is no odd exponent outside \(2,13\) in the face, then the chosen Gaussian value is a square up to a unit, a power of \(1+i\) and at most one of \(3\pm2i\) to exponent one modulo squares.

For odd \(a_0\) and even \(b_0\), \(F\equiv1\bmod4\). For both odd, \(F/(8i)\equiv1\bmod4\), and \(8i=(2+2i)^2\). The [residue check](cuboid_norm_checks.py) verifies these congruences modulo 32 before division. An odd Gaussian square is \(\pm1\bmod4\). No associate of \(3\pm2i\) is \(\pm1\bmod4\). Thus neither exceptional factor can remain, and the remaining unit must be a square. The earlier rank-one and local direction argument then forces \((a_0/b_0)^2=1\), impossible. This supplies the obstruction outside \(2,13\).

Since \(5,13,17\) are the only primes congruent to 1 modulo 4 below 29, the assertion follows. The smallest new odd norm to test is 29, corresponding to \(5:2\) and \(7:3\).

## 7. Checks and scope

The [Lean module](../CuboidNormDescent.lean) checks the exact scale and canonical-height arithmetic, the minimum indices given the exclusions, the interval bound and telescoping count, Gaussian multiplication and the sign and shift identities in an abstract group, several valuation and size implications, and the stated polynomial identities for 5 and 17. It does not formalize the elliptic curve theory, local divisor argument, number-field descent or the implication from a perfect cuboid to dependence.

The [Z840 runner](cuboid_norm_run.sh) builds Lean and executes [PARI](cuboid_norm17.gp), a [Sage replay](cuboid_norm17_replay.py) and [rational and symbolic tests](cuboid_norm_checks.py). The [receipt](cuboid_norm_receipt.txt) includes source hashes and timings. The three numerical stages took 0.12, 3.54 and 6.53 seconds wall time respectively, with a maximum reported resident size of 210,744 KiB. These times measure the checks alone.

There were 15,901 comparisons of the odd-prime sign rule across a set of 14 generator fractions. The quotient contained the tested prime in 521 comparisons. In 249 it changed the parity, and in 254 it had odd valuation but the other orientation. For example \(s=3/5\), indices \(2:1\) and \(12:1\), give odd valuation at 29 on both faces although \(29\mid145/5\). The comparisons test a local identity on rational points. They do not measure cuboid survivor density.

The outstanding case is a box with three independent pairs. The [matched two-face controls](cuboid_dependence_controls.md) still preclude inferring dependence from matching six gcds and finite local precision alone. In that case (1) remains available, but the integer indices in §§2–6 need not exist. The [simultaneous square divisor argument](cuboid_moment_cover.md) improves the [four-sevenths bound](cuboid_seven_cover.md) for the whole search without using those indices. Applying any count at the proposed [global ceiling](cuboid_explicit_cutoff.md) remains conditional.
