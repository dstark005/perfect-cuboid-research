# Six genus-two rank conditions for a perfect cuboid

Keep both signs of the parameter that was squared in the [earlier face-ratio calculation](cuboid_edge_separation.md). This gives an unconditional necessary condition for all heights. For **each** of the three face denominators, **both** the sum and the absolute difference of the other two faces must give a genus-two Jacobian of rational rank at least two. The argument uses 2-adic integration and a local calculation below. It does not assume Vojta, a rank conjecture or a search limit.

For example, this excludes the ratio \(7/4\) at every size. It bypasses the unresolved 19-adic candidates on a different curve in the earlier calculation. It also identifies a limitation. Infinitely many ratios of unbounded denominator pass the new rank condition and the main elliptic rank condition in isolation. They need not come from boxes.

For the global cutoff, the [denominator calculation](#what-this-says-about-a-uniform-cutoff) gives \(D<4q_bq_c\). The [four-direction calculation](#four-gaussian-directions-recovered-directly-from-a-brick) identifies the Gaussian products from the edges and faces alone. The [unbounded example](#why-the-weighted-equation-alone-cannot-supply-the-cutoff) shows why the three reciprocal edge-square equations matter. No uniform bound on \(q_bq_c\) or on the four direction factors and their common cofactor has been obtained.

## The signed curve

Use the edges \(x,y,z\), faces \(a,b,c\) of \(xy,xz,yz\), and body diagonal \(D\). Choose either \(m=(a+c)/b\) or \(m=|a-c|/b\). Put

\[
 T=2xz/b^2,\qquad h=m^2-1,\qquad l=m^2+1.
\]

The three faces satisfy strict triangle inequalities, and equal faces would give equal edges and an irrational face. Hence \(m>0\), \(m\ne1\) and \(0<T<1\). The cuboid equations give

\[
 1\pm T=((x\pm z)/b)^2,\qquad
 h^2-T^2=(2my/b)^2,\qquad l^2-T^2=(2mD/b)^2.
\]

The last two identities hold for either choice of \(m\) because
\((a+c)(a-c)=x^2-z^2\) and \((a+c)^2+(a-c)^2=2(a^2+c^2)\).
Consequently

\[
 C_m:\quad Y^2=(1+t)(h^2-t^2)(l^2-t^2)
\]

has rational points at \(0,T,-T\). The five finite roots \(-1,\pm h,\pm l\) are distinct since \(m\ne0,1\) and \(m^2\ne2\). This is a smooth genus-two curve after projective completion. Write \(J_m\) for its Jacobian. For \(m=p/q\) in lowest terms the change \(X=q^2t,\ Z=q^5Y\) gives the monic integral model

\[
 Z^2=(X+q^2)(X^2-(p^2-q^2)^2)(X^2-(p^2+q^2)^2).
\]

## Why a box forces two independent classes

Let \(v=v_2\) with \(v(2)=1\). Reduce \((x,z,b)\) to a primitive Pythagorean triangle. Its hypotenuse is odd and its even leg is a multiple of four, giving \(v(T)\ge3\). Since \(v(l)\le1\), we have \(v(T/l)\ge2\). As \(1-(T/h)^2\) is a square, either \(v(T/h)\ge2\) or \(v(T/h)=0\). Indeed valuation one gives a unit congruent to 5 modulo 8. Negative valuation gives a unit congruent to \(-1\) modulo 4 after division by \((T/h)^2\).

Use \(dt/Y,t\,dt/Y\) as the two coordinates of the 2-adic abelian logarithm on divisor differences. On an analytic open disk these coordinates are given by power series integration, including at bad reduction. One way to see this is to lift the map from the disk to the Jacobian's analytic universal cover. Tropicalization is constant on the disk, so the correction between the two integrals vanishes. See [Katz, Rabinoff and Zureick-Brown, Propositions 3.16 and 3.21](https://arxiv.org/pdf/1504.00694#page=22). The series below converge on disks of radius strictly larger than one in the scaled parameter. Two independent logarithms of rational divisor classes imply rational rank at least two.

### Both points near the origin

Suppose \(v(T/h)\ge2\). Set \(t=Tu\) and choose the branch with \(Y(0)=hl\). Both endpoints \(u=\pm1\) on this branch are rational points, since both signs of each rational square root are rational. Expand

\[
 \frac{hl}{Y(Tu)}=(1+Tu)^{-1/2}
 (1-(T/h)^2u^2)^{-1/2}(1-(T/l)^2u^2)^{-1/2}
 =\sum_{n\ge0} c_n u^n .
\]

Here \(c_0=1,\ v(c_n)\ge n\), and \(v(c_1)\ge2\). Indeed the coefficient of degree \(k\) in \((1+s)^{-1/2}\) is \((-1)^k\binom{2k}{k}/4^k\). Each degree-one input has valuation at least three and each degree-two input at least four.

Let \(A,B\) be the even- and odd-index parts of \(\sum c_n/(n+1)\), respectively. Let \(C,E\) be the corresponding parts of \(\sum c_n/(n+2)\). Then

\[
 v(A)=0,\quad v(B)\ge1,\quad v(C)=-1,\quad v(E)\ge1.
\]

For \(C\) the constant term contributes \(1/2\), and for every even \(n\ge2\), \(v(n+2)\le n\). For \(B\) the improved bound at \(n=1\) handles the only borderline term.
After removing the nonzero coordinate factors \(T/(hl),T^2/(hl)\), the logarithms from the origin to the two endpoints are

\[
 (A+B,C+E),\qquad(-A+B,C-E).
\]

Their determinant is \(2(AC-BE)\), a unit. The classes are independent.

### Points near opposite Weierstrass points

Suppose \(v(T/h)=0\). Now \(v(h)=v(T)\ge3\), \(v(l)=1\). Take a nonzero rational \(W\) with \(W^2=1-(T/h)^2\). The odd square \((T/h)^2\) is 1 modulo 8, so \(v(W)\ge2\). Around each rational Weierstrass point \(t=\epsilon h\), for \(\epsilon=\pm1\), use

\[
 w=Wu,\quad R=\sqrt{1-w^2},\quad t=\epsilon hR,\quad
 Y=hw\sqrt{(1+t)(l^2-t^2)}.
\]

Take \(R(0)=1\). The other square root exists at zero since \(1+\epsilon h\) and \(1-h^2/l^2\) are squares in \(\mathbb Q_2\). These charts end at the two rational abscissas \(T,-T\) in some order. Their ordinates are rational by the original square identities. In each chart the first differential is a nonzero constant times \(F_\epsilon(u)\,du\), where

\[
 F_\epsilon=
 R^{-1}
 \left(1+\frac{\epsilon h(R-1)}{1+\epsilon h}\right)^{-1/2}
 \left(1+\frac{h^2W^2u^2}{l^2-h^2}\right)^{-1/2}.
\]

The second differential has the extra factor \(\epsilon hR\). Both \(F_\epsilon\) and \(RF_\epsilon\) have constant term 1 and only even powers. The coefficient of \(u^{2k}\) for \(k\ge1\) has valuation at least \(2k\). For \(R^{\pm1}\) this follows from \(v(W^2)\ge4\) and the binomial bound, using \(R=(1-w^2)/R\). In the middle factor each occurrence of \(R-1\) gains another three powers of 2 from \(h\), more than the two lost per binomial degree. The last input has valuation at least eight.

Integrating from 0 to 1 only divides by odd integers. Both normalized integrals are 1 modulo 4. Thus the ratio of the second logarithm coordinate to the first, divided by \(h\), lies in \(\epsilon(1+4\mathbb Z_2)\). The two signs give disjoint sets. These classes from the two rational branch points are independent as well.

This proves \(\operatorname{rank}J_m(\mathbb Q)\ge2\) in all cases, separately for all six ratios. It does not assert that the six Jacobians are independent of one another.

## Exact descent and an independent good prime for 7/4

The [integer script](cuboid_signed_face_descent.py) uses the split odd-degree [Schaefer–Stoll two-descent](https://www.impan.pl/shop/en/publication/transaction/download/product/83397). For a nonbranch point the descent coordinates are its differences from the five roots. At a branch point replace the zero coordinate by the product of the other four. The product of all coordinates is a square, so the first four suffice. Outside 2 and the primes dividing root differences the classes are unramified. The global basis in each factor consists of \(-1\) and the finite bad primes.

Since the two-torsion is rational of dimension four, the local group structure gives image dimensions 4 at odd primes, 6 at 2 and 2 over the reals. The two-torsion witnesses alone need not span those images. The script generates local classes until those dimensions are reached. A missing local condition is omitted, which can only raise the rank bound. The global linear system imposes membership in each computed image. Subtract four from the dimension of the surviving space to bound the rational rank. The [Sage verifier](cuboid_signed_face_verify.py) reuses the labels of the witnesses, checks their local existence, determines squareclasses by Hilbert symbols and solves a separate five-coordinate system with explicit local variables and the product constraint.

For \(7/4\) the roots are \(-16,\pm33,\pm65\). The real place and \(2,3,5,7,11,13,17\) give global dimension five, hence rank at most one. As a second way to check the rank requirement here, 19 is a good prime. The ratios \(x/b,z/b\) are 19-adic integers since \(-1\) is a nonsquare there. Modulo 19, the four squares \(1\pm T,33^2-256T^2,65^2-256T^2\) force \(T=0\) in the residue field. All three points can therefore be taken on one disk above zero. The central determinant calculation works there too, since \(v_{19}(c_n)\ge n\) and \(2\) is a unit. This gives the same contradiction using only good reduction.

The [Z840 output](cuboid_signed_face_descent.txt) covers the previous 693 reduced ratios \(1<m<1+\sqrt2,\ q\le40\). There are 144 upper bounds of one, 57 outside the previous 380 exclusions. The combined count is 437 exclusions and 256 unresolved ratios. Both descent computations checked the 144 low bounds. Each exclusion concerns every height at its ratio. The sample is not a bound on possible ratios.

## What this says about a uniform cutoff

For ordered \(x<y<z\) we have \(a<b<c\). For each of \(b,c\) choose either sign in its ratio, independently. Write \(q_b,q_c\) for the two reduced denominators. Then

\[
                     D < 4 q_b q_c .
\]

Indeed take \(S=|a\pm b\pm c|\) with the signs chosen to realize both ratios on reducing \(S\) modulo \(b,c\). It is positive by the triangle inequalities. The faces have gcd one for a primitive cuboid, since an odd common prime would divide \(2x^2,2y^2,2z^2\), and the faces cannot all be even. Thus \(\gcd(S,b)\) and \(\gcd(S,c)\) are coprime and their product is at most \(S\le a+b+c\). The inequalities \(2D<3b\) and \(4D<5c\) follow by squaring and using the order of the edges. Hence \(D(a+b+c)\le D(2b+c)<4bc\), giving the claim. One may use the smaller denominator at each face. A bound \(Q\) on those two minima gives an effective search through \(4Q^2\).

The six ratios must be tested together. Write \(r_i=f_i/(a+b+c)\) for \(f_i=a,b,c\). They are positive, sum to one and give the pairs \((1-r_i)/r_i,\ |r_j-r_k|/r_i\). A global argument could show that every such configuration satisfying the cuboid conditions above a uniform height has at least one rank defect. The present calculations do not prove that statement.

### Why bounding a single rank cannot finish the search

There are infinitely many \(1<m<1+\sqrt2\) for which the signed Jacobian has rank at least two and the main elliptic curve in the earlier notes has positive rank. To see this, take

\[
 V^2=15(5m^2-8)(3m^2+8),\qquad t_*=m^2/4-1.
\]

The quintic at \(t_*\) equals \((m^3V/32)^2\). The quartic is a smooth genus-one curve with base point \(O=(4/3,40/3)\). Its map \((m,V)\mapsto(225m^2,225mV)\) lands on \(Y^2=X(X-360)(X+600)\), sending \(O\) to \(P=(400,4000)\) and the point with opposite ordinate to \(-P\). The abscissa of \(3P\) is \(3022800400/3272481\). Translation of \(X\) by 80 gives an integral short Weierstrass model, so [Lutz–Nagell](https://www.jmilne.org/math/Books/EC2.pdf#page=70) proves \(P\) has infinite order. The difference of the two points on the quartic maps to \(-2P\) on the Jacobians and has infinite order as well.

At \(m=4/3\), the first four branch classes and the two point classes at \(t=0,t_*\) are independent locally modulo two. In the scaled model the roots are \((-9,-7,7,-25,25)\) and the last two abscissas are \(0,-5\). Encoding a 2-adic class by its valuation parity and the two unit bits for \(-1,5\), the first four coordinates of the six rows are

~~~
2 3 2 0
1 2 1 1
0 3 1 1
2 3 3 1
0 2 0 0
0 1 4 4
~~~

Reading each entry as three binary digits gives rank six over \(\mathbb F_2\), checked by the integer script. Scaling by a rational square leaves the classes unchanged. All these squareclasses persist in a 2-adic neighborhood of \(O\). The product of the real and 2-adic groups of the smooth projective quartic with origin \(O\) is compact. Differences of a convergent subsequence of distinct multiples of the infinite-order point give infinitely many rational points approaching \(O\) at both places. Their \(m\) values give infinitely many distinct ratios in the desired real interval. Local dimension six forces rational rank at least two because the rational two-torsion has dimension four.

Since \(1+t_*=m^2/4\), the main elliptic curve also gets a point at \(u=t_*^2\). Its abscissa differs from the torsion possibilities \(0,h^2,l^2,(m^2+1)(m\pm1)^2\) outside finitely many \(m\), by polynomial comparison and the torsion calculation in the earlier notes. This proves the two rank conditions can survive together with unbounded denominator. The construction imposes neither the reciprocal elliptic condition nor the other five signed ratios. In particular it supplies no perfect cuboid.

## Four Gaussian directions recovered directly from a brick

There is also a way to keep the signs on the [Gaussian allocation side](gaussian_block_coupling.md). It works before the body diagonal is known. For a primitive Euler brick put

\[
 H=\gcd(xy,xz,yz),\quad
 A=za/H,\quad B=yb/H,\quad C=xc/H,\quad
 G=\gcd(x,c)\gcd(y,b)\gcd(z,a).
\]

Here \(G\) uses only the three opposite pairs. For a perfect cuboid it equals the product of the three edge-body gcds. The numbers \(A,B,C\) are the faces of the primitive reciprocal brick with edges \(yz/H,xz/H,xy/H\). Set

\[
 (s_0,s_1,s_2,s_3)=\tfrac12(A+B+C,\ A+B-C,\ A-B+C,\ -A+B+C).
\]

All four are positive integers. The reciprocal brick has exactly one odd edge, so two faces are odd. The faces have gcd one and satisfy strict triangle inequalities. No prime divides three of the \(s_i\), since \(s_0=s_1+s_2+s_3\) and the faces are pair sums. Thus the six \(g_{ij}=\gcd(s_i,s_j)\) are pairwise coprime. Put

\[
 w_i=\prod_{j\ne i}g_{ij},\qquad R_i=s_i/w_i .
\]

The four \(R_i\) are pairwise coprime positive integers. In fact

\[
 \boxed{x^2+y^2+z^2=G^2 R_0 R_1 R_2 R_3}.
\]

**Proof.** Put \(U_x=x/(\gcd(x,y)\gcd(x,z))\), and define \(U_y,U_z\) by cyclic permutation. Their product is \(xyz/H^2\), since no prime divides all three edges. The three opposite pairs of gcds satisfy

\[
 g_{01}g_{23}=\frac{U_x\gcd(x,c)}{\gcd(2,U_x)},\quad
 g_{02}g_{13}=\frac{U_y\gcd(y,b)}{\gcd(2,U_y)},\quad
 g_{03}g_{12}=\frac{U_z\gcd(z,a)}{\gcd(2,U_z)}.
\]

To see this at an odd prime dividing some edge, relabel so the edge valuations are \(u\ge v\ge0\) on \(x,y\) and zero on \(z\), with \(u>0\). If \(u=v\), all the signed sums are units, by the product identity below and the unit body square. If \(u>v\), \(A,B\) are units, \(C\) has valuation \(u-v+w\) for \(w=v_p(c)\), and

\[
 (A+B)(A-B)=x^2(z^2-y^2)/H^2.
\]

Exactly one of \(A+B,A-B\) has positive valuation, at least \(2(u-v)\). If \(w>0\), then \(v=0\) and \(z^2-y^2\) is a unit, so the valuation is exactly \(2u\). Adding and subtracting \(C\) makes the minimum valuation in that pair \(u-v+\min(u,w)\), as claimed. If no edge is divisible by the prime, a shared factor would force two faces of the original brick to have equal squares modulo the prime and a third face to vanish. For example \(C=0,\ A^2=B^2\) would give \(y^2+z^2=z^2-y^2=0\), impossible for units at an odd prime.

At 2 put the larger even-edge valuation \(u\) on \(x\) and the smaller \(v\) on \(y\). Then \(u-v\ge2\) by reducing the even face triangle. The valuations of \(A+B,A-B\) are 1 and \(2(u-v)-1\), while \(C\) has valuation \(u-v\). The two even semiperimeters therefore both have valuation \(u-v-1\), and the other two are odd. Only \(U_x\) is even. This proves the three formulas and shows every \(R_i\) is odd.

Expanding the four linear forms gives

\[
  \prod_i s_i=\frac{(xyz)^2}{4H^4}(x^2+y^2+z^2),\qquad
  \prod_{i<j}g_{ij}=\frac{xyz}{2H^2}G .
\]

Dividing the first identity by the square of the second proves the boxed identity. It follows that the body diagonal is integral **if and only if every \(R_i\) is a square**. This is an exact reformulation of the body condition.

For a perfect cuboid write \(R_i=r_i^2\). Then

\[
 D=G r_0r_1r_2r_3,\qquad
 w_0 r_0^2=w_1 r_1^2+w_2 r_2^2+w_3 r_3^2.
\]

These four \(r_i\) are precisely the four products of the remaining powers \(p^{e-d}\) in the Gaussian direction calculation, up to a choice of row conventions. Indeed, for \(p^e\parallel D\) put \(d=v_p(G)\). At most one edge is divisible by this prime. If \(d=e\), the prime is absorbed by \(G\). Otherwise choose a square root \(i_p\) of \(-1\) in \(\mathbb Z_p\). As each edge has valuation below \(e\), there are signs for which

\[
 za\equiv \sigma_a i_p z^2,\quad
 yb\equiv \sigma_b i_p y^2,\quad
 xc\equiv \sigma_c i_p x^2 \pmod {p^{2e}}.
\]

For example \((a-i_pz)(a+i_pz)=D^2\), with the smaller valuation \(v_p(z)\). Multiplying the factor of higher valuation by \(z\) proves the first congruence. The unique signed row matching the three signs up to overall reversal has valuation at least \(2e\), since \(p\nmid H\). If \(d=0\) no other sum is divisible by \(p\). If \(0<d<e\), the shared valuation in the affected pair is \(2d\) by the gcd calculation. Thus exactly the matching \(r_i\) contains \(p^{e-d}\). This identifies the weighted equation as one simultaneous relation on all four directions regardless of the number of primes.

The [reciprocal-brick check](cuboid_dual_faces.py) tested the identities on all 65 primitive Euler bricks with longest edge at most 100,000. The [output](cuboid_dual_faces.txt) includes \((44,117,240)\) with \(G=5\) and residuals \((2929,1,1,1)\). Three square residuals can occur even when the fourth fails. For the 19 bricks through 10,000, the six signed Jacobian upper bounds detected a rank defect in three. For the other sixteen the upper bounds alone were inconclusive. Neither the exact factorization nor the weighted quadratic identity currently bounds the four factors and \(G\) simultaneously.

### A condition involving all four directions without knowing their sizes

For \(\{i,j,k\}=\{1,2,3\}\) put \(K_i=g_{0i}g_{jk}\). The weighted equation forces

\[
 -K_jK_k\text{ square modulo }g_{0i},\qquad
  K_jK_k\text{ square modulo }g_{jk},\qquad
  w_0\equiv w_1+w_2+w_3\pmod8 .
\]

For example, reducing modulo \(g_{01}\) leaves
\(g_{02}g_{12}r_2^2=-g_{03}g_{13}r_3^2\) after canceling the unit \(g_{23}\). Both \(r_2,r_3\) are units at every prime of the modulus, since no three \(s_i\) share a prime. Multiplying by \(g_{02}g_{12}/r_3^2\) proves the first condition. Reducing modulo \(g_{23}\) keeps the terms with indices 0 and 1, giving the positive sign. The last condition uses oddness of the four \(r_i\). In particular if \(K_jK_k\) is a square, a prime congruent to 3 modulo 4 in \(g_{0i}\) excludes the entire pattern, regardless of the direction sizes. These tests use only the six gcds. They reject 48 of the 65 control bricks and leave 17 inconclusive.

The reciprocal edge squares give a stronger condition. Put \(P_i=g_{0i}r_0r_i,\ Q_i=g_{jk}r_jr_k\) and \(L=r_0r_1r_2r_3\). Then

\[
 P_i Q_i=K_i L,\qquad
 X_i^2=s_0s_i-s_js_k=K_jK_k(P_i^2-Q_i^2),
 \qquad (X_1,X_2,X_3)=(yz,xz,xy)/H.
\]

The first equality for \(X_i^2\) follows by recovering the three face lengths from the semiperimeters and subtracting one face square from the sum of the other two. The second follows by substitution. Also \(\gcd(P_i,Q_i)=1\), since a common prime would have to appear in both pairs of semiperimeters after the pair gcds had been removed. More explicitly, the \(r_i\) are mutually coprime, the two \(g\)'s are coprime, and a prime of \(g_{0i}\) cannot occur in \(r_jr_k\), or vice versa. For every odd prime dividing \(L\) but prime to \(K_1K_2K_3\), the three \(K_i\) have equal quadratic character at that prime. Indeed exactly one of each \(P_i,Q_i\) is zero modulo the prime, and the prime divides \(D\), so \(-1\) is a square. This compares the directions and their coefficients even when the prime support grows.

### Why the weighted equation alone cannot supply the cutoff

All four \(r_i\) can grow together on the weighted equation, with correct pair gcds and primes restricted to 1 modulo 4. This example intentionally fails the reciprocal edge-square equations.

For \(t\ge2,\ t\equiv2\pmod{11}\), set

\[
 u=4t^2+1,\quad v=16t^2+1,\quad
 n=2uv(u^2+v^2)(41^2-20^2),\quad
 p=(41n)^2+1,\quad q=(20n)^2+1 .
\]

Take \(g=(p^2-q^2)/(u^2+v^2)\) and \(s=(p^2,q^2,gu^2,gv^2)\). The number \(g\) is an even integer and \(s_0=s_1+s_2+s_3\). All primes of \(p,q,u,v\) are 1 modulo 4, since each is one plus an even square. The gcd of \(u,v\) divides 3 and is therefore one. A common prime of \(p,q\) would divide \(41^2-20^2\), hence \(n\), which is impossible. Both \(p,q\) are coprime to \(uv\) and to \(g\). Thus \(g_{23}=g\) and every other pair gcd is one. The four direction factors are \(p,q,u,v\), all unbounded.

Even the three prospective edge squares are positive for all sufficiently large \(t\). Writing \(R=p/q\), \(V=v/u\), positivity reduces to \(R>V\), \(RV>1\) and \(V(R^2-1)<R(1+V^2)\). The limiting values \(1681/400,4\) satisfy all three strictly. Yet \(s_0s_i-s_js_k\) reduces to \(6,6,9\) modulo 11 in order. To compute \(g\) modulo 11 use the polynomial quotient obtained by canceling \(u^2+v^2\) in \(n^2\), or use the invertible denominator at \(t=2\). Since 6 is a nonsquare, these data cannot come from an Euler brick. The point of this family is to locate the missing constraint. Any cutoff proof using these variables must go beyond the weighted equation, the gcds and positivity. The simultaneous square equations for the three different partitions provide one concrete next target.

## Verification boundary

[CuboidSignedFaces.lean](../CuboidSignedFaces.lean) checks the signed polynomial identities, determinant algebra, the modulo-19 test, coprime cancellation and the numerical denominator inequality under the displayed arithmetic inputs. It also checks the four-factor product before normalization, the difference identity, the arithmetic of the remaining exponent, the cross-residue implications over fields and the reciprocal edge identities. The full Z840 build completed with 2,221 jobs. LeanDojo extracted 12 tactic transitions and 37 premise references for the isolated cancellation lemma. The 2-adic integration proof, descent theory, infinite-family arguments and prime-by-prime assignment are mathematical arguments outside Lean. The rank bounds are exact computations, with two implementations for the low bounds.

Run the following from this directory. The second command uses Sage's Python.

~~~sh
python cuboid_signed_face_descent.py
sage -python cuboid_signed_face_verify.py
python cuboid_dual_faces.py
~~~
