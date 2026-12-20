# One rational line section and an exact fourth-division test

16 December 2026 (Central time) · [Lean](../CuboidQuarticLine.lean) · [Exact checks](cuboid_quartic_line.py) · [Runner](cuboid_quartic_line_run.sh) · [Z840 receipt](cuboid_quartic_line_receipt.txt) · [Nine independent points over a quadratic field](cuboid_quadratic_control.md)

**Status.** Lean proves the equivalence in §1 for positive rational edges. A line cutting a quartic at four rational points must pass two further square tests. The new criterion in §3 decides when a signed sum of the three shared points is a fourth multiple. This gives an explicit restriction on the all-odd shared relation and a count for boxes passing that test, including independent cases. No proof forces a fourth multiple, a dependent cosine pair, or a short enough point on every rational box.

## 1. A single split quartic

Choose \(D,n>0\) and \(B\) in \(\mathbb Q\), and define
\[
     Y=2DZ+B,\qquad Y^2=Z^4-n^2,\qquad X(Z)=Z^2+2DZ+B.
\]
A perfect cuboid exists **if and only if** for some such parameters the polynomial
\[
                 Z^4-(2DZ+B)^2-n^2
\]
has four rational roots \(p,q,r,s\), counted with multiplicity, and **both**
\[
                      X(p)X(q),\qquad X(p)X(r)
\]
are squares in \(\mathbb Q\). The test works for any labeling. Since \(n>0\), at a root \(|Y|<Z^2\), so all four \(X\)'s are positive.

For edges \(x,y,z\), body \(D\) and opposite faces \(f,g,h\), set
\[
 B=2fgh/D,\qquad n=2xyz/D,\qquad
 (p,q,r,s)=(f+g+h,f-g-h,-f+g-h,-f-g+h).
\]
Conversely put \(f=(p+q)/2,\ g=(p+r)/2,\ h=(p+s)/2\). The zero root sum recovers exactly the displayed signs. With \(a=D^2-f^2,\ b=D^2-g^2,\ c=D^2-h^2\), the remaining Vieta equations are equivalent to
\[
 f^2+g^2+h^2=2D^2,\qquad DB=2fgh,\qquad 4abc=D^2n^2.
\]
For the constant term use
\[
 D^2pqrs+4f^2g^2h^2+4abc=D^2(f^2+g^2+h^2-2D^2)^2 .
\]
At the first root \(D X(p)=2(D+f)(D+g)(D+h)\), and the other three have the corresponding signs. Multiplication gives
\[
 aX(p)X(q)=n^2(D+f)^2,\quad bX(p)X(r)=n^2(D+g)^2,\quad
 cX(p)X(s)=n^2(D+h)^2.
\]
No factor on either side vanishes since \(abc\ne0\). If the first two products are \(u^2,v^2\), take \(x=|n(D+f)/u|,\ y=|n(D+g)/v|,\ z=Dn/(2xy)\). Their squares are \(a,b,c\). These add to \(D^2\), so the absolute values of the faces are positive. Conversely any positive rational box supplies the two square roots. Multiplying by a common denominator gives integer lengths and one can then divide out the common gcd.

The Lean statement "box_iff_line" uses the four Vieta equations for the split condition. The identity "factor" verifies their polynomial product. The equivalence between having four roots with multiplicity and the coefficient equations is ordinary coefficient comparison for a monic quartic.

**Two-point generation.** Given two distinct points with coordinates \(p,q\) on the same quartic, the joining line determines \(D,B\). Reject nonpositive slopes. For the other two roots the sum is \(-p-q\) and
\[
                 (r-s)^2=16D^2-3p^2-2pq-3q^2.
\]
Thus choosing the first two in a common square class leaves a discriminant and one further class test. A genuine box has distinct roots, since equality of two faces would force equality of two edges and a face of irrational length. No upper height for the input points follows from this reformulation.

## 2. Relation to the four shared sums

For a primitive rationally scaled integer box use the notation from the [signed-face calculation](cuboid_signed_residual.md),
\[
 G=\gcd(D,xyz),\quad W=D/G,\quad T=xyz/G,\quad
 N=\operatorname{sf}(WT/2).
\]
Here \(\operatorname{sf}\) means the positive squarefree representative. Since \(n=2T/W\), write \(\lambda^2=N/n\) with rational \(\lambda>0\). On scaling \(Z,Y\) by \(\lambda,\lambda^2\) the quartic parameter becomes \(N\). Write \(z_0,y_0\) for the scaled coordinates. The maps
\[
 (U,V)=(2(z_0^2+y_0),4z_0(z_0^2+y_0)),\qquad
 (\bar X,\bar Y)=(z_0^2,z_0 y_0)
\]
give points on \(V^2=U^3+4N^2U\) and \(E_N:\bar Y^2=\bar X^3-N^2\bar X\), respectively. Also \(\bar X=(U^2+4N^2)/(4U)\). For a particular signed sum \(s_0\) define the positive integers \(d,e\) by the products of the three \(D+\text{face}\) and \(D-\text{face}\) factors with those signs, divided by \(G\) and square-rooted. Then
\[
 de=T,\quad d^2+e^2=W s_0^2,\quad U=4\lambda^2d^2/W,\qquad
 \frac{\bar X}{N}=\frac{W s_0^2}{2T}.
\]
Thus the common class of \(U\) is \([W]\). The last expression is the abscissa of the corresponding shared sum \(R=\pm S_x\pm S_y\pm S_z+S_0\), up to the choice of signs and overall negation, with \(S_0=(0,0)\). This follows from the [earlier chord calculation](cuboid_signed_residual.md#2-what-the-four-factorizations-mean-on-the-shared-curve). Here \(N>1\), since \(xD,yz\) are legs of a rational right triangle with hypotenuse \(gh\) and area in class \(N\), and 1 is [not a congruent number](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf). In particular \(d\ne e\), as equality would give \(N=1\).

There is also a direct expression for the common class on each edge. For \(c=(gh+yz)/D^2\),
\[
                   [W]=[(1+c)(1+x/D)] .
\]
The [rational character calculation](cuboid_quadratic_control.md#4-all-four-signed-sums-fail-to-be-doubles-eventually) verifies this without factoring the core lengths.

## 3. Exactly when one of the signed points is a fourth multiple

For a **fixed** signed point \(R\), first require \(W\) square. Divide \(d,e\) by \(L=\gcd(d,e)\), swapping them if necessary so the even leg is first. Write the resulting primitive Pythagorean triple as
\[
         d_0=2mn,\quad e_0=m^2-n^2,\quad c_0=m^2+n^2=\sqrt W\,|s_0|/L
\]
with \(m>n>0\) coprime of opposite parity. In this section \(n\) is a Euclid parameter, distinct from the quartic parameter of §1. Then
\[
 \boxed{ R\in4E_N(\mathbb Q)\quad\Longleftrightarrow\quad
        W\text{ is a square and }m,\ m+n,\ m-n\text{ are all squares}. }
\]
The three tests on \(m,n\) are used only after \(W\) passes.

Indeed \(\bar X\) is a square and \(\bar X\pm N=N(d\pm e)^2/(2T)\) both have class \([W]\). By [split descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) this decides divisibility by two. Explicitly for a finite nontorsion point of abscissa \(X\), a double has \(X,X-N,X+N\) square by the tangent formulas. Conversely if these are \(u^2,v^2,w^2\) with positive roots, the point of coordinates \(((u+v)(u+w),(u+v)(u+w)(v+w))\) doubles to that abscissa. Change its sign if necessary.

For \(W\) square, the four possible halves have two positive abscissas
\[
 X_1=N\frac{c_0+d_0}{e_0}=N\frac{m+n}{m-n},\qquad X_2=N\frac{m}{n}.
\]
Substitution in the duplication map verifies the first, and translation by \((N,0)\) gives the second. Both exceed \(N\). Translation by \(S_0\) gives the two negative values, which cannot themselves be doubles. For the first positive one,
\[
 [X_1]=[mn],\qquad [X_1-N]=[2m(m+n)]
\]
because \([N]=[mn(m+n)(m-n)]\). If \(mn\) is square then each factor is square. The second class would require \(2(m+n)\) square, impossible for \(m+n\) odd. For the other one,
\[
 [X_2]=[(m+n)(m-n)],\qquad [X_2-N]=[m(m+n)].
\]
Since \(m+n,m-n\) are coprime, the two classes vanish exactly as claimed. The third class follows from the curve equation.

### Consequences for a relation and the search count

A primitive relation of [parity 111](cuboid_shared_rank.md#4-consequences-even-when-every-body-prime-is-covered) has three odd coefficients and right side \(S_0\). Choose each sign congruent to its coefficient modulo four. Then the signed sum plus \(S_0\) is four times an integral combination of the three points. The Lean lemma "choose_signs" gives this step. Thus **failure of all four tests excludes this relation at every height**. The other parity patterns already require \(r_o=1\). Consequently when \(r_o>1\) and all four tests fail the shared triple is independent. This is a test on the shared curve, separate from the three cosine pairs.

When a test passes, write
\[
 m=q^2,\quad m+n=A^2,\quad m-n=B^2,\quad n=N j^2 .
\]
The last equality follows by square classes. Here \(q,A,B\) are odd by parity and coprimality, and \(8\mid n\). In particular
\[
  N<q^2,\quad q<AB,\quad q^4<c_0,\qquad
  T=2N(LqjAB)^2>2N^3 .
\]
Indeed \(m\) cannot be even since the average of two odd squares is odd. The Lean size lemma verifies the inequalities from this integer data. Also
\[
 q<(3H^{3/2})^{1/4}\quad (D\le H)
\]
since \(|s_0|<3D,\ W\le D\). The coprime legs \((A+B)/2,(A-B)/2\) form a primitive right triangle of hypotenuse \(q\). Enumerating its Euclid parameters of squared norm at most \(3^{1/4}H^{3/8}\) takes at most that many positive ordered pairs. They determine \(n\) and hence \(N\). In fact \(N<H\) by \(2N^3<T\le H^3\). Use [the shared decoder](cuboid_seven_cover.md#1-a-budget-shared-by-four-labels) and at most three projections. The earlier per-label packing bound of \(\exp(259\ln H/\ln\ln H)\) gives at most
\[
                H^{3/8+520/\ln\ln H}\qquad(\ln\ln H\ge16)
\]
projected records in this branch. For \(W=1\) replace \(3/8\) by \(1/4\). This calculation allows independence of all three cosine pairs. It gives neither an endpoint for \(H\) nor the same saving when no test passes.

## 4. Stronger restrictions when the fourth root is generated by the three points

For parity 111 the relation supplies \(R=4V\) with \(V\) **in the subgroup generated by the three shared points**. This is stronger than merely passing the test in §3. By the [shared rank argument](cuboid_shared_rank.md) we have \(W=1\). Retain its edge notation \(o,l,h\) in order of increasing 2-adic valuation, \(a=v_2(l), b=v_2(h)\), \(u_i=\gcd(i,D)\), \(g_{ij}=\gcd(i,j)\) and \(r_i=i/(u_i g_{ij}g_{ik})\). Put
\[
    C=g_{ol}g_{oh}g_{lh},\qquad C_{\rm odd}=C/2^a,\qquad
    R_* = r_o r_l r_h,\qquad T=R_* C^2.
\]
Then a necessary condition for this relation is
\[
 \boxed{ v_2(L)=1,\qquad qAB\mid C_{\rm odd},\qquad
             R_*\,4^{a-1}<2C_{\rm odd}. }
\]
In particular \(C_{\rm odd}\) must contain distinct primes, one \(1\bmod4\) and another \(1\) or \(7\bmod8\).

To prove this, normalize the shared group to \(Y^2=X^3-X\) over the field with \(\sqrt N\) adjoined. By the proof of §3 the normalized abscissa of \(2V\) must be \(m/n\), since only the second half could be a double. At any odd prime of \(r_i\), the valuation of \(i\) exceeds the sum of those of the other edges and the body. From \(1/t_i-t_i=2jk/(iD)\), \(t_i\) is a zero or a pole and the other parameters are units congruent to \(1\) or \(-1\). Thus all three points reduce to two-torsion or infinity on the good fixed model. Consequently \(2V\) reduces to infinity. This proves \(p\mid n\) for **every** odd prime of \(R_*\), including those of even exponent. In particular \(qAB\) is coprime to \(R_*\), since it is odd and coprime to \(n\).

At 2 translate the three points by their respective two-torsion points as in [the formal group calculation](cuboid_shared_rank.md#2-two-tests-at-2). All three translated points are in the kernel at infinity at depth at least \((b-a-1)/2\). Therefore a translate of \(V\) by two-torsion is there at at least that depth. On this model doubling a point with pole order \(w>0\) in \(X\) gives pole order \(w+2\) directly from the duplication formula. Translation disappears on doubling. Hence \(v_2(n)\ge b-a+1\).

For each even edge of valuation \(j\), its two shifts \(D\pm f_i\) have valuations \(1,2j-1\). The odd edge gives two units. Thus \(v_2(d)\) is one of \(1,a,b,a+b-1\), the other valuation is complementary to \(a+b\), and \(k=v_2(L)\) is either \(1\) or \(a\). Since \(m=q^2\) is odd, \(v_2(n)=a+b-1-2k\). The pole bound forces \(k=1\). In particular the larger powers for both even edges must go to the same leg of the signed factorization.

Finally \(L\mid C\). For an odd prime present in a single edge after removal of the body gcd, the corresponding valuations in the two reduced shifts are supported on one side only. For a prime shared by two edges, the body is a unit there. Each edge sends its entire exponent to one side of \(d,e\), so the common minimum is either zero or the valuation in their pairwise gcd. The 2-part follows from \(k=1\). The identity \(R_*(C/L)^2=2n(qAB)^2\) and coprimality show \(qAB\mid C/L\). Writing \(C/L=2^{a-1}qABw\) gives \(R_*4^{a-1}\le 2n<2q^2<2qAB\le2C_{\rm odd}\).

Since \(q^2=(A^2+B^2)/2>1\) and \(A,B\) are coprime odd numbers, every prime of \(q\) is \(1\bmod4\). Every prime of \(AB>1\) sees 2 as a square. Their supports are disjoint. These deductions use the generated fourth root. They need not hold for a fourth root taken in the full rational group. Lean checks the terminal dyadic and size implications from the stated numerical hypotheses. The local reduction and valuation steps are written arguments.

## 5. Checks and remaining obstruction

The Z840 [receipt](cuboid_quartic_line_receipt.txt) records a clean Lean 4.29.1 build with axiom reports. The core existence equivalence, remaining discriminant, half and inverse-duplication identities, class-factor algebra, parity obstruction, group sign selection and integer size implications were checked. The twist interpretation, elliptic-curve descent theorem, integer factorizations from a box and counting argument remain written mathematics.

The first replay checked 1,476 finite-field line sections including 194 with a repeated root. All four possible outcomes of the two square tests occurred. It also compared the fourth-division criterion against both positive halves on 245,452 primitive Pythagorean triples, constructed all five passing examples in that range and checked an auxiliary gcd allocation model. It took 0.91 seconds wall and 11,476 KiB peak resident memory. The second replay and its precise limitations are described in the [quadratic control](cuboid_quadratic_control.md). To reproduce, stage the two Python files, Lean module, Lake declaration and runner in the existing Lean project and run "bash cuboid_quartic_line_run.sh".

At the prime 103 there is a unit configuration with trivial signed class but none of the four sums divisible by four in the finite group. This rules out a pointwise implication over arbitrary finite fields. The [quadratic example](cuboid_quadratic_control.md#2-one-small-example-with-every-pair-and-the-shared-triple-independent) also fails all four tests in its own group. Neither establishes what happens on rational perfect cuboids. A global argument still has to handle the rational case with three independent pairs, no such fourth multiple and no short point.
