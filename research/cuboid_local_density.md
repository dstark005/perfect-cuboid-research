# What finite prime tests can decide about the perfect cuboid

**Status.** The existence question remains open here. There are two separate results. The first is an exact reformulation of existence. The second shows why several ways to finish such a reformulation using local square tests fail, even if the first three squares hold exactly and the edge ratios are restricted to an arbitrarily small open region.

A **primitive Euler brick** has positive integer edges of gcd one and three positive integer face diagonals. Its body sum is \(N=x^2+y^2+z^2\). It is perfect precisely when \(N\) is an integer square.

## A local test can fail arbitrarily late, in any open region of shapes

**Theorem.** Fix any finite set of primes \(S\) and any nonempty open set \(U\subset (0,\infty)^2\). Infinitely many primitive Euler bricks have \((y/x,z/x)\in U\) and a nonsquare body sum \(N\) satisfying both of the following properties simultaneously.

* \(N\) is coprime to all six known lengths and to every prime of \(S\).
* \(N\) is a square in \(\mathbb Q_p\) for every \(p\in S\) and every prime dividing any of the six lengths.

In particular their body sums pass the test modulo every power of each of those primes. The same brick works at all those primes. The body sums can even be chosen pairwise coprime by adjoining the prime divisors of the earlier sums to \(S\) at each step.

This theorem has a mathematical proof below. The two separate Lean results are stated later.

### Moving one edge

For distinct positive rational \(a,b\) write
\[
 E_{a,b}:\quad Y^2=X(X+a^2)(X+b^2).
\]
This is nonsingular. If \(r,r_a,r_b\) are positive rational numbers with \(r_a^2=r^2+a^2,\ r_b^2=r^2+b^2\), take \(P=(r^2,r r_a r_b)\). Suppose \(P\) has infinite order.

For every positive integer \(j\), the three numbers \(X(jP),X(jP)+a^2,X(jP)+b^2\) are nonzero rational squares. To see this, intersect the chord or tangent line \(Y=L(X)\) with the curve at three abscissas \(X_1,X_2,X_3\), counting multiplicities. Evaluating the monic cubic minus \(L^2\) at a root \(-e\), for \(e=0,a^2,b^2\), gives
\[
 (X_1+e)(X_2+e)(X_3+e)=L(-e)^2.
\]
Apply this to \(P\) and \(jP\) and use induction. Reflection preserves abscissa. There is no vertical line or point of order two in these additions. Thus each \(\sqrt{X(jP)}\) can replace \(r\) while keeping both face equations exact.

Here are three elementary facts used to choose \(j\).

* The real identity component is a circle, with finite abscissas filling \([0,\infty)\). A point of infinite order in that component gives a dense set of multiples even along any fixed infinite arithmetic progression of positive indices. This is the irrational rotation property of the circle. See [Poonen's notes on elliptic curves](https://math.mit.edu/~poonen/papers/elliptic.pdf#page=7).
* For finitely many primes one can simultaneously keep \(jP\) arbitrarily close to \(O\), or keep it close to \(P\), by imposing respectively \(j\equiv0\) or \(1\bmod L\) for a suitable positive integer \(L\). In detail, \(E(\mathbb Q_p)\) is compact by projectivity. Choose a clopen neighborhood \(V\) of \(O\) inside the desired neighborhood translated to the identity. Its translation stabilizer is contained in \(V\) and is open. Indeed continuity and compactness of \(V\) furnish one symmetric neighborhood \(W\) of \(O\) with \(W+V\subset V\), giving equality under each translation by \(W\). The stabilizer has finite index by compactness. Take a common multiple of the orders in these finite quotients. This also works at bad primes.
* If \(a,b\) are 2-adic integers and \(v_2(X(P))<0\), the point has infinite order. In the doubling formula
\[
 X(2P)=\frac{(X(P)^2-a^2 b^2)^2}{4X(P)(X(P)+a^2)(X(P)+b^2)}
\]
the valuation goes from \(k<0\) to \(k-2\). Repeated doubling produces distinct points. The same criterion applies if some multiple first reaches negative valuation.

### Varying both edge ratios

Choose a product of two open intervals inside \(U\). Start with \(x=44,\ y_0=117,\ z_0=240\). The face diagonals are \(125,244,267\).

1. On \(E_{44,117}\), use \(P=(240^2,240\cdot244\cdot267)\). The valuations of \(X,X+44^2,X+117^2\) are \(8,4,0\) at 2. In the doubling formula the numerator has valuation 8 and the denominator has valuation 14. Hence \(v_2(X(2P))=-6\), certifying infinite order. Choose \(jP\) 2-adically close enough to \(P\) to preserve \(v_2(X)=8\), and simultaneously choose \(z=\sqrt{X(jP)}\) with \(z/44\) in the second interval. The real density just proved allows this. In particular \(v_2(z)=4\), so \(z\ne44\).
2. Fix this \(z\). Enlarge \(S\) to \(S'\) by adding 2 and the primes in the numerators and denominators of \(44,z,\sqrt{44^2+z^2}\). On \(E_{44,z}\), use \(P'=(117^2,117\cdot125\sqrt{117^2+z^2})\). Its coordinates are rational by step 1. Both fixed edges are even in \(\mathbb Z_2\) and \(117^2\) is a unit, so \(v_2(X(2P'))=-2\). This point also has infinite order. Choose \(kP'\) close to \(O\) at all primes in \(S'\), and take \(y=\sqrt{X(kP')}\) with \(y/44\) in the first interval. The function \(1/X\) vanishes at \(O\), so we may demand \(v_p(y)<\min(v_p(44),v_p(z))-1\) for each of these primes. In particular
\[
 \frac{N}{y^2}=1+\frac{44^2+z^2}{X(kP')}
\]
is \(1\bmod p\) at every odd prime selected and \(1\bmod 8\) at 2. These units are local squares. There are infinitely many distinct such positive \(y\).
3. Only finitely many of those \(y\) can give a rational body diagonal \(H\). Otherwise substituting \(X=H^2-44^2-z^2\) in the second elliptic curve gives infinitely many rational points on
\[
 Y^2=(H^2-44^2-z^2)(H^2-z^2)(H^2-44^2).
\]
The six roots are distinct since \(44,z\) are positive and unequal. The smooth projective curve has genus two, so [Faltings' theorem](https://math.mit.edu/~roed/courses/18.782/LectureNotes33.pdf) gives finiteness. Different positive \(y\) give distinct positive \(H\). This step does not require computing those points.
4. Clear denominators and divide the edges by their gcd. Every rational square root of an integer is integral, so the face diagonals remain integral. Scaling by a nonzero rational multiplies \(N\) by a rational square, preserving local and global square tests. At \(p\in S'\), the rescaled \(y\) is a unit and both other edges are divisible by \(p\), so the new \(N\) is a unit. Distinct ratios give distinct primitive bricks.
5. At \(p\notin S'\) the unscaled \(44,z,\sqrt{44^2+z^2}\) are units. If \(v_p(y)<0\), again only the rescaled \(y\) is a unit among the edges, and \(N\) is a unit. Otherwise the rescaling factor is a unit. If \(p\mid N\), then the squares of \(y\) and the two faces through it reduce to the negatives of the squares of the three fixed units in some order. All six lengths are therefore units. This proves the coprimality assertion. Finally, at an odd prime dividing an edge or face, \(N\) reduces to the square of the opposite face or edge. By coprimality this is a nonzero square, so it lifts to a square in \(\mathbb Q_p\).

This proves the theorem. It allows an arbitrarily small open set around \((1,1)\). It makes no claim of a perfect cube or of any one nonsquare passing at **every** prime.

**Order of choices.** The finite list \(S\) may even depend arbitrarily on the reduced ratio \(z/x\). Step 1 fixes that ratio before any restrictions are imposed in step 2. In contrast, the proof does not allow an arbitrary rule depending on both final ratios. Factoring the final primitive \(N\) itself, for instance, would always find an odd-exponent prime when \(N\) is nonsquare.

### Where can an odd-exponent prime of the body sum come from?

One can additionally require \(N\) to be coprime to **every nonzero integer linear form in all six lengths with coefficients bounded by any preassigned constant**. This includes fixed sums and differences of faces. This extra statement concerns divisibility of \(N\). A prime not dividing \(N\) can still see a nonsquare unit.

Write \(d,e,f\) for the faces in \(xy,xz,yz\) order. If \(p\mid N\), the preceding proof ensures that \(p\) is odd and all six lengths are units. Modulo \(p\) one has
\[
 (d,e,f)=(\epsilon_1 i z,\epsilon_2 i y,\epsilon_3 i x),\qquad i^2=-1,
\]
for some signs, since \(d^2=-z^2,\ e^2=-y^2,\ f^2=-x^2\). Existence of \(i\) follows already from \(d/z\). Substitution in a fixed linear form gives \(A x+B y+C z\) with \(A,B,C\) Gaussian integers, not all zero, for each sign choice. A zero of that form would force
\[
 F(z)=(44A+Cz)^2+B^2(44^2+z^2)=0\pmod p
\]
after returning to the unscaled coordinates at \(p\notin S'\). The polynomial over \(\mathbb Q(i)\) is nonzero. Otherwise \(AC=0\) and \(A^2=C^2=-B^2\), forcing \(A=B=C=0\).

There are finitely many forms and sign choices. At step 1 avoid the finitely many zeros of all these polynomials. At step 2 add to \(S'\) all primes in the nonzero rational norms \(F(z)\overline{F(z)}\) and their denominators. The construction excludes these primes from \(N\), so the proposed simultaneous zero modulo \(p\) is impossible. In particular each of the selected forms is nonzero on the final brick, since \(N>1\).

### Reproducible checks

Run `python research/cuboid_local_density.py` from the project root. The [script](cuboid_local_density.py) uses exact rational addition, tests all three face equations, checks primitivity and the integer square root, and computes the first prime at which \(N\) fails to be a local square. Decimal ratios below are rounded.

| Indices \(j,k\) | Digits per edge | Longest / shortest | First failure |
|---|---:|---:|---:|
| 7, 2 | 176 | 1.15658552 | 17 |
| 7, 11 | 5,360 | 1.02476441 | 7 |
| 7, 24 | 25,314 | 1.11354805 | 31 |

The first and third examples also have body sum coprime to the product of the six lengths. These small indices illustrate the choices in the proof. They are not required to meet its sufficient approximation conditions.

## Even the primes in the six known lengths can all miss the failure

For this part an explicit construction dispenses with elliptic curves and Faltings. It does not impose an open set of shapes. [CuboidPrimeEscape.lean](../CuboidPrimeEscape.lean) proves `Cuboid.body_square_escapes` for arbitrary positive integer \(M\) and arbitrary threshold \(B\). There are primitive Euler bricks with a face diagonal greater than \(B\), with \(N\equiv1\bmod M\), and with
\[
 N=c^2 K,\qquad \gcd(K,Mxyzdef)=1,\qquad N\ne D^2\quad(D\in\mathbb Z),
\]
where \(d,e,f\) are the face diagonals in \(xy,xz,yz\) order. Thus every odd-exponent prime of \(N\) avoids all six lengths and \(M\).

Use [Saunderson's construction](https://mathworld.wolfram.com/EulerBrick.html), choosing \(t=2M(100+|B|)\), \(a=2t,\ b=t^2-1,\ c=t^2+1\), and
\[
 (x,y,z)=(a(4b^2-c^2), b(c^2-4a^2), 4abc),\qquad
 (d,e,f)=(c^3,a(4b^2+c^2),b(4a^2+c^2)).
\]
Here \(K=c^4+(4ab)^2\). In particular
\[
 16xyzdef=(4ab)^3c^4(16c^8-K^2).
\]
Since \(\gcd(4ab,c)=1\), this gives the required coprimality. The inequality
\[
 (s^2+34s-639)^2<K<(s^2+34s-638)^2,\qquad s=t^2\ge40000,
\]
proves nonsquareness. The Lean proof checks these calculations including the strict inequalities.

**Local consequence.** Choose \(M\) divisible by 8 and all odd primes in \(S\). For any odd prime dividing a known length but not \(c\), \(N\) is a unit and reduces to a square by the opposite face or edge equation. For a prime dividing \(c\), the unit \(K\) reduces to \((4ab)^2\). Hensel lifting and the choice of \(M\) now give local squares at every prime in \(S\) and every prime dividing a known length. This corollary uses the displayed explicit construction in addition to the Lean statement.

## An exact progression criterion at all heights

[CuboidProgression.lean](../CuboidProgression.lean) proves `Cuboid.existsPerfect_iff_circleGP`. A perfect cuboid exists if and only if there are integers \(0<u<w<n,\ v>0\) with
\[
 uw=v^2,\qquad n^2-u^2=A^2,\quad n^2-v^2=B^2,\quad n^2-w^2=C^2,\qquad
 (n-u)(n-w)=H^2.
\]
The first four equalities describe three rational unit-circle coordinates in geometric progression. The last tests the product of the endpoint gaps. All witnesses are integers. Clearing a common denominator gives the same criterion for rational coordinates.

For a cuboid with face diagonals \(a,b,c\) in \(xy,xz,yz\) order and body diagonal \(D\), use
\[
 (n,u,v,w)=(D^2,bc-xy,zD,bc+xy),\qquad
 (A,B,C,H)=(xb+yc,aD,xb-yc,D(b-c)).
\]
Conversely take \(A,B>0\). Since \(H^2\mid (AC)^2\), one can take \(J=AC/H\), choosing signs so \(J>0\). Then \(J^2=(n+u)(n+w)\). The reconstructed edges and diagonals are
\[
 \begin{aligned}
 (x,y,z)&=((A+C)(J-H),(A-C)(J+H),2v(u+w)),\\
 (a,b,c,D)&=(2B(u+w),(J+H)(u+w),(J-H)(u+w),2n(u+w)).
 \end{aligned}
\]
The Lean proof checks positivity and all four original equations. It also verifies that \(5/13,3/5,117/125\) pass the circle and progression equations but their endpoint product \(64/1625\) is nonsquare.

For endpoints \(a/c,b/d\) in lowest terms, the extra test says **the two numerators have the same parity and \(cd\) is a square**. Indeed, in a reduced Pythagorean triangle the hypotenuse \(c\) is odd, and \(c-a\) is a square for an even leg and twice a square for an odd leg, by Euclid's parametrization. The same holds at the other endpoint. The power of 2 in their product tests the parity agreement, and the remaining squareclass is that of \(cd\).

### Fixed prime tests also miss the last progression condition

Here is an independent proof for the progression coordinates. Fix \(q=3/5\) and seek positive rational \(p\ne1\) with
\[
 R^2=1+q^2p^2,\qquad T^2=p^2+q^2,\qquad R,T>0.
\]
Put \(u,w=(RT\mp p(1-q^2))/(1+p^2)\), now in rational units with \(n=1\). Then \(uw=q^2\) and
\[
 1-u^2=(1-q^2)\frac{(R+pT)^2}{(1+p^2)^2},\qquad
 1-w^2=(1-q^2)\frac{(R-pT)^2}{(1+p^2)^2},\qquad
 (1-u)(1-w)=\frac{(T-R)^2}{1+p^2}.
\]
These give \(0<u<q<w<1\), since \(R^2-p^2T^2=1-p^4\) and \(uw>0\).

Use \(E_{25,9}\) with \(r=105/4,\ r_a=145/4,\ r_b=111/4\), so \(v_2(X(P))=-4\). For any multiple \(jP\) take \(p=\sqrt{X(jP)}/15\). The other two shifted squares are \(625R^2\) and \(225T^2\), so the first equations hold. Choose \(jP\) near \(O\) at all primes in any prescribed finite set and restrict \(p\) to a real interval around \(7/4\) avoiding 1. Then \(1+p^2=p^2(1+225/X(jP))\) is a square at every prescribed prime. Global squareness would give \(h^2=X(jP)+225\), hence
\[
 Y^2=(h^2-225)(h^2+400)(h^2-144).
\]
Again this is a squarefree sextic and Faltings gives only finitely many rational points. Infinitely many exact circle progressions therefore pass the chosen local square tests while failing the rational endpoint test. The argument does not identify the complete rational point set of this genus-two curve.

## Scope of the conclusion

A contradiction based solely on the final square failing at one of a fixed list of primes cannot work, even after the other three squares are imposed exactly. This remains true if one restricts the real shape to any open region and also checks all primes dividing the six known lengths. These results leave open arguments using primes selected in other ways, relations between primes, descent, and effective bounds on primitive height. They neither furnish such a bound nor decide whether a single positive perfect cuboid exists.

