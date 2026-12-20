# A search covering all primitive boxes with a power saving

**Later improvement.** The [four-sevenths cover](cuboid_seven_cover.md) uses all three edges and a shared twist, giving fewer than \(U^{0.571430}\) point records at the same conditional ceiling.

16 December 2026 · [Lean](../CuboidPowerCover.lean) · [Z840 checks](cuboid_power_receipt.txt) · [The class 21 calculation](cuboid_power_21.md) · [Previous survivor count](cuboid_survivor_count.md)

**Result for review.** For each integer \(H\ge2\), every possible primitive perfect cuboid with body diagonal \(D\le H\) is covered by at most **\(2H^{4/5}\) elliptic curve labels** in total. Each label asks for either a single rational abscissa or two rational abscissas of bounded height. Counting those choices too, the number of candidate records is at most
\[
                  H^{\,4/5+25000/\ln\ln H}\qquad(\ln\ln H\ge16).
\]
In particular the proposed [inclusive cutoff](cuboid_explicit_cutoff.md) \(U\) gives **at most \(U^{0.800001}\) records**, including false positives. This saves a power compared with the previous near-linear bound. Both quantities still have six exponentiation levels at \(U\). The proof supplies no feasible method to compute all the rational points on this many curves. The height assumption is needed to infer that **every** primitive box is below \(U\). No height assumption is required for the result on the interval \(D\le H\).

This is a new choice of search records. The earlier count of raw single-edge sieve survivors still applies to those predicates. An upper bound here cannot be divided into an observed count of earlier survivors to estimate a measured rejection fraction.

## 1. Four common divisors give a choice of search

Let \(x\) be the odd edge, \(y,z\) the two even edges and \(D\) the odd body diagonal. Write \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Set
\[
 T=\lfloor H^{1/5}\rfloor,\quad R=\lfloor H/(T+1)\rfloor,\quad
 C=gk+yz,\quad V=gk-yz,\qquad m=\operatorname{sf}(C).
\]
Here sf denotes the squarefree part modulo squares. Since \(CV=x^2D^2\), both positive integers are \(m\) times squares. They are odd, so \(m\) is odd. Their difference \(2yz\) gives \(m\mid yz\), and their product gives \(m\mid xD\). Thus
\[
                 m\mid \gcd(x,y)\gcd(x,z)\gcd(D,y)\gcd(D,z).
\]
For this divisibility alone, split \(m\) into factors dividing \(x,D\), then split each into factors dividing \(y,z\). Lean verifies the divisibility and the following alternative. Either \(m\le T^4\), or at least one of these four gcds is greater than \(T\). There is no rank or mismatch hypothesis.

**Small class.** For each odd squarefree \(m\le T^4\) use
\[
 E_m:\quad Y^2=X(X-m)(X+m).
\]
Take two rational abscissas of ordinary exponential height at most \(H^3\). A box supplies \(X=-mc,-mv\), where \(c=C/D^2,\ v=V/D^2\). Indeed \(mi\) and \(1-i^2\) are squares for \(i=c,v\), by the [cosine identities](cuboid_cosine_sieve.md). An ordinate is \(m\sqrt{mi}\sqrt{1-i^2}\). The height bound follows from \(0<v<c<1,\ m\le H\). For decoding, check \(0<v<c<1\) and take the three nonnegative square roots
\[
 x/D=\sqrt{cv},\qquad (y+z)/D=\sqrt{(1+c)(1-v)},\qquad
 |y-z|/D=\sqrt{(1-c)(1+v)} .
\]
Recover the even edges up to permutation. Keep only rational positive lengths satisfying every face and body check. At most one primitive box can be recovered per pair by clearing common denominators. The class 1 can be left in the count, regardless of Fermat's right-triangle theorem.

**Large common divisor.** The pair sharing this divisor consists of one even edge and either the odd edge or the body. Divide the pair by its gcd \(w>T\). In either case this gives a primitive right triangle whose hypotenuse is at most \(H/w\le R\). For a face, \(w\) divides the face diagonal since its square divides the diagonal squared. For the body, the other leg of the triangle is the opposite face divided by \(w\). In each case the primitive triangle has a unique odd leg, even leg and hypotenuse. There are just two roles to try for that triangle.

| Pair selected | Parameters | Cubic | Abscissa supplied by a box |
|---|---|---|---|
| \(x,y\) | odd leg \(a=x/w\), even leg \(b=y/w\) | \(Y^2=X(X-a^2)(X-b^2)\) | \(X=(D/w)^2\) |
| \(D,y\) | even leg \(a=y/w\), hypotenuse \(b=D/w\) | \(Y^2=X(X-a^2)(X+b^2)\) | \(X=-(z/w)^2\) |

Swap \(y,z\) if necessary. In the first line \(X-a^2,X-b^2\) are the other two squared face lengths in units of \(w\). In the second line \(-(X-a^2),X+b^2\) are squared face lengths in the same units. All roots of each cubic are distinct. Count one rational abscissa of height at most \(H^2\) per record. For the first row recover \(z/w=\sqrt{X-a^2-b^2}\), and for the second recover \(x/w=\sqrt{b^2-a^2+X}\). The sign and remaining square tests again leave at most one primitive box.

**Label count.** Two roles per primitive triangle cost at most \(R\) labels. For example, identify them with the odd-leg and even-leg rows counted by [row_count](../CuboidSurvivorCount.lean), which gives \(Y(Y+1)/2\le Y^2\le R\), \(Y=\lfloor\sqrt R\rfloor\). There are at most \(T^4\) small classes. Both \(T^4\) and \(R\) are at most \(H^{4/5}\). For the second inequality use \(H<(T+1)^5\). This proves the explicit label bound. No completeness of a point search is being presumed.

## 2. Counting the choices inside each label

Write \(F\ge1\) for a common upper bound on the rational points on any of these curves with abscissa height at most \(H^3\). Both coefficients and abscissas have polynomial height in \(H\). [Marta Dujella, Corollary 1.3](https://arxiv.org/pdf/2312.03655#page=3) applies to each curve over \(\mathbb Q\) with rational 2-torsion, taking for example the height parameter \(H^{12}\) for \(H\ge2\). This immediately gives \(F=\exp(O(\ln H/\ln\ln H))\) uniformly. Hence the size of the cover, with all the point choices, satisfies
\[
                 M(H)\le T^4 F^2+ RF\le 2H^{4/5}F^2.                \tag{1}
\]
The numerator and denominator of an abscissa are reduced first. No multiples of rational points and no choices of a common scale are counted a second time. The next argument supplies conservative explicit constants so the bound can be evaluated symbolically at \(U\).

## 3. Making the exponent explicit

Set \(L=\ln H,\ \ell=\ln L\ge16\). All the models are \(Y^2=X(X-u)(X-v)\) with distinct nonzero integral \(u,v\) of absolute value at most \(H^2\). Their discriminants are \(16u^2 v^2(u-v)^2\), so \(\ln|\Delta_{\min}|\le16L\). Let \(k\) count the distinct odd prime factors of the displayed discriminant.

Every such odd prime is bad on the minimal curve. For the triangle models \(u,v\) are coprime, and \(c_4=16(u^2-uv+v^2)\) is a unit there. For \(E_m\) each odd prime of \(m\) has discriminant valuation 6, too small to lower by 12. For the triangle roles \(k\ge1\), since at least one of the odd leg or hypotenuse occurring in the selected pair has an odd prime divisor. An odd leg of 1 cannot occur in a positive integral right triangle. The twist \(m=1\) has \(k=0\) and rank zero by Fermat's right-triangle theorem, or can be omitted at the start.

Write \(\delta=(k/2)\ln(k+1)\) for \(k\ge1\). The product of the odd primes is at least \((k+1)!\), whose log is at least \(\delta\) by pairing factors from opposite ends. Thus the log of the conductor and \(\ln|\Delta_{\min}|\) are each at least \(\delta\). Set \(s=16L/\delta\ge1\), so the Szpiro ratio \(\sigma\le s\).

* By [split 2-descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9), the two square-class coordinates are supported by the sign, 2 and those \(k\) primes. Thus the dimension of \(E(\mathbb Q)/2E(\mathbb Q)\) is at most \(2k+4\). Full rational 2-torsion gives rank at most \(2k+2\le4k\). [Mazur's theorem](https://math.mit.edu/classes/18.783/2025/LectureSlides1.pdf#page=19) bounds torsion by 16.
* Normalize the [canonical height](https://math.mit.edu/classes/18.782/2023sp/LectureNotes25.pdf#page=11) to half the limiting logarithmic abscissa height. The homogeneous duplication formula is \(((a^2-uvb^2)^2,4ab(a-ub)(a-vb))\) for \(X=a/b\). Each entry is at most \(16H^8\max(|a|,|b|)^4\) in absolute value. Iterating gives \(\widehat h(P)\le(3L+(8L+\ln16)/3)/2\le4L\) on the counted set.
* [Petsche, Theorem 2](https://nyjm.albany.edu/j/2006/12-16p.pdf#page=3) gives a lower bound \(\lambda=\delta/(10^{15}s^6\ln^2(c_2s^2))\) on the canonical height of any nontorsion point. We only use \(\ln(c_2s^2)\le10^7s\) for his absolute constant \(c_2\). The estimate is unconditional and uses the actual Szpiro ratio, without a uniform bound conjecture.

In the Mordell–Weil lattice modulo torsion, disjoint balls of radius \(\sqrt\lambda/2\) about the counted points lie in a ball of radius \(\sqrt{4L}+\sqrt\lambda/2\). Restoring torsion, the full point count is at most
\[
 16(1+2\sqrt{4L/\lambda})^{4k}
 \ \le\ 16(10^{16}s^5)^{4k}.
\]
For \(k\ge\sqrt L\), \(ks\le64L/\ell\). Therefore \(k\) and \(k\ln s\) are both at most \(64L/\ell\). For \(k<\sqrt L\), use \(s\le64L\) and \(\ell^2\le8\sqrt L\) from the exponential series to obtain the same two bounds. Consequently
\[
 \ln F\le3+4k(40+5\ln s)\le12000L/\ell .
\]
Inserting this in (1) proves the displayed exponent. For the project's \(U\), the inequality \(\ln\ln U\ge25,000,000,000\) follows already from \(U\ge2^{32L_0^2}\) with \(L_0=T_5(10^{16}9^5)\ge2^{10^{16}}\). No evaluation of a tower is necessary.

## 4. Verification and limitations

I rechecked the earlier bound separately. Complementing a square class twice returns the original class even at repeated prime factors. The determinant buckets use primitive slopes, and the small-prime average requires the truncation to \(D\le Z\) before counting residue lifts. In the tangent construction, the nonvanishing conjugate follows because each primitive conic triple has two nonzero coordinates away from \(2dm\). In the lift, the exact depth of \(6P_0\) at 11 is one, \(v_{11}(K)=44\), and the coefficient \(2y(P_0)/1785\) is a unit there. This preserves \(v_{11}(A)=45\). None of these old tests enforces a pair of global rational points at the same time.

The [Lean module](../CuboidPowerCover.lean) proves the cross-divisibility from the two square-class factorizations, the four-gcd alternative, both cubic identities, the twist point and decoding formulas, the triangle cutoff, the fifth-power comparison, the finite union count under the per-label bounds, and the last numerical inequalities. The geometric encoding, the arithmetic of external height and rank theorems and the lattice estimate remain written arguments. The earlier global height alternative has not been established here.

The [Z840 control program](cuboid_power_controls.py) checked 196 cubic identities and 196 twist points on 98 two-face controls. On the 29 designated odd edges, the small-class branch applied 16 times and the other branch 13 times. The controls omit one face. They validate the available equations separately, not a complete cuboid. The script counts primitive triangles by Möbius inversion and never repeats the old searches.

Even an exact list of the curve labels does not automatically produce the rational points. Any practical implementation must certify rank bounds, generators or another complete method of finding all required points. The [class 21 result](cuboid_power_21.md) is one case where this step can be done and the cost measured. A further global improvement needs to control the number of *viable* labels or bypass them in groups.
