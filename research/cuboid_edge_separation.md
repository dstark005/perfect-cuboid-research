# Cutoffs and prime restrictions from differences of adjacent lengths

The [signed face analysis](cuboid_signed_faces.md) resolves the previously open ratio 7/4 on a different curve. It raises the combined total to 437 exclusions in the 693-ratio sample and proves a body bound in terms of two reduced denominators.

Let \(x<y\) be two edges of a perfect cuboid and \(z\) its third edge. Let \(a,b,c\) be the face diagonals of \((x,y),(x,z),(y,z)\), and \(D\) the body diagonal. Put \(k=y-x\), \(j=c-b\), and \(U=x+y\). The face equations give \(j(b+c)=kU\), with \(0<j<k<U\). In particular \(b=(kU-j^2)/(2j)\). Substitution gives

\[
 (2a)^2=2(U^2+k^2),\qquad
 (2jz)^2=(k^2-j^2)(U^2-j^2),\qquad
 (2jD)^2=(k^2+j^2)(U^2+j^2).
\]

## One effective bound for a bounded edge difference

For any \(K\) and every \(1\le j<k\le K\), the product of the first two equations gives an integral point on

\[
 Y^2=2(k^2-j^2)(U^2+k^2)(U^2-j^2).
\]

The quartic has four distinct roots \(\pm ik,\pm j\). Its largest absolute coefficient is at most \(2K^6\). Bérczes, Evertse and Győry's Theorem 2.2 over \(\mathbb Q\), with only the infinite place in \(S\), therefore gives \(\log U\le 16^{54272}(2K^6)^{12800}\). Since \((2jD)^2<4k^2U^2\), we have \(D<kU\). This is an unconditional effective body bound on the entire region where **any two** edges differ by at most \(K\), including when the third edge has arbitrary size relative to the pair. It restricts the smallest separation in an infinite sequence of primitive cuboids to grow at least as a constant times \((\log D)^{1/76800}\) for large \(D\). [Effective hyperelliptic height bound, Theorem 2.2](https://publi.math.unideb.hu/paper/1797/download/10_5486_PMD_2013_5748.pdf#page=4)

The fixed normalized ratio \(k/j\) gives a different reduction. Put \(g=\gcd(k,j)\), \(k_0=k/g\), \(j_0=j/g\), \(T=U/g\). Divide the three square identities by their respective powers of \(g\) and multiply them. This gives a rational point on the fixed curve

\[
 W^2=2(k_0^4-j_0^4)(T^2+k_0^2)(T^2-j_0^2)(T^2+j_0^2).
\]

The six roots are distinct because \(k_0>j_0>0\), so the curve has genus two. Faltings gives finitely many values of \(T\) at each fixed \(k/j\). The formulas recover the edge ratios and hence at most one primitive cuboid per value. This gives finiteness without bounding \(g\). Since \(j/k\in(0,1)\), every infinite sequence of primitive cuboids would have unbounded reduced denominators of \(j/k\) for each edge pair.

## Exclusions at all heights

Multiplying the last two square identities shows that \(((k/j)^4-1)((U/j)^4-1)\) is a rational square. Suppose \(j\mid2x\) and \(j\mid2y\). Equivalently, \(k/j\) and \(U/j\) are integers. Both exceed one, so they are two distinct positive integer solutions of \(X^4-nY^2=1\) with the same positive squarefree \(n\), obtained as the squarefree part of either fourth-power difference. Here \(n>1\), since \(X^4-1\) lies strictly between \((X^2-1)^2\) and \((X^2)^2\). The Cohn–Ljunggren theorem leaves only \(n=1785\) and \((k/j,U/j)=(13,239)\). The first face equation then requires \((a/j)^2=(13^2+239^2)/2=28645\), which is between consecutive squares. Thus **a face difference \(j\) cannot divide twice both corresponding edges**. Since \(j\equiv k\equiv U\pmod2\), this excludes \(j=1,2\) at all heights. [Cohn–Ljunggren theorem as stated in Bennett and Walsh](https://www.math.ubc.ca/~bennett/paper15.pdf#page=1)

There is also a prime-by-prime restriction, already for a primitive Euler brick. Let \(p\equiv3,5\pmod8\) be an odd prime dividing \(j\). Since \(j(b+c)=kU\), we have \(x^2\equiv y^2\pmod p\). If this common square were nonzero, \(a^2\equiv2x^2\pmod p\) would contradict the nonsquareness of 2. Thus \(p\) divides both edges. With \(m=\min(v_p(x),v_p(y))\), divide the face equation by \(p^{2m}\). The same argument shows that neither \(k/p^m\) nor \(U/p^m\) is divisible by \(p\). Because \(z\) is a unit by primitivity, so are \(b,c\), and \(b+c\) is a unit when \(p\mid c-b\). Consequently \(v_p(j)=2m\). In particular every prime inert in \(\mathbb Q(\sqrt2)\) appears in the face difference to even exponent. Such a prime can divide the difference for only one edge pair, since otherwise it divides all three edges.

If \(j\) is even in a primitive perfect cuboid, the two corresponding edges are the two even edges. They are divisible by 4 and have different 2-adic valuations: equal valuations would give odd valuation of \(x^2+y^2\). Write \(m\ge2\) for the smaller valuation. Then \(v_2(k)=v_2(U)=m\) and \(b,c\) are odd. Exactly one of \(c-b,c+b\) has valuation one. Thus \(v_2(j)\in\{1,2m-1\}\). This rules out \(j=4\), and the inert-prime restriction rules out \(j=3,5,6\). Every nonzero difference between face diagonals of a primitive perfect cuboid is at least seven.

The odd-prime condition implies that the odd part of each face difference is \(1\) or \(7\) modulo 8. In particular, label the odd edge \(o\), and let \(e\) be the diagonal of the face with two even edges. An odd face diagonal through \(o\) is congruent to \(o\) or \(-o\) modulo 8 because the even edge is divisible by 4. Its difference with \(e\) is odd and must be \(1\) or \(-1\) modulo 8, even after restoring the sign of the difference. This yields the global condition \(o\equiv\pm1\pmod8\) if \(e\equiv0\pmod8\), and \(o\equiv\pm3\pmod8\) if \(e\equiv4\pmod8\).

## Connection to the Gaussian allocations

Write \(y,z\) for the even edges with \(m=v_2(y)<v_2(z)\). Then \(v_2(e)=m\) and \(D^2-o^2=e^2\), so \(D\equiv\pm o\pmod8\). All body primes are \(1\pmod4\), so the preceding condition gives \(D\equiv5\pmod8\) exactly when \(m=2\); otherwise \(D\equiv1\pmod8\). Equivalently the sum of the prime exponents of \(D\) at primes \(5\pmod8\) is odd exactly when the smaller valuation of the even edges is two. [Korec, Lemma 2.1 on body primes](https://dml.cz/bitstream/handle/10338.dmlcz/132903/MathSlov_42-1992-5_4.pdf#page=3)

Let \(A=\gcd(o,D)\), \(B=\gcd(y,D)\), \(C=\gcd(z,D)\), and use \(\chi(n)=(2/n)\) for odd \(n\). A primitive right triangle with even leg of valuation \(r\) has hypotenuse of residue \(5\pmod8\) if \(r=2\), and \(1\pmod8\) otherwise. This follows from the parameterization \(s^2+t^2\), \(2st\) with \(s,t\) coprime and of opposite parities. Apply this to the three right triangles with hypotenuse \(D\), dividing out the odd gcd in each. The even legs are \(e,y,z\) with valuations \(m,m,v_2(z)\). It follows that \(\chi(A)=\chi(B)=1\) and \(\chi(C)=(-1)^{[m=2]}\). In the \(m=2\) case this forces a prime \(5\pmod8\) occurring to odd exponent in \(\gcd(z,D)\). That prime has an interior Gaussian allocation on the row for the even edge of higher 2-adic valuation. These character constraints complement the direction bounds in the [Gaussian coupling notes](gaussian_block_coupling.md).

An odd prime dividing two face differences makes \(x^2,y^2,z^2\) equal modulo that prime. They are nonzero by primitivity, so both 2 and 3 must be squares modulo the prime. Since body primes exclude 3, no body prime divides two face differences. Every odd prime in the common gcd of the face differences is \(1\) or \(23\pmod{24}\) by quadratic reciprocity.

At a body prime dividing a single face difference \(c-b\), the equations yield \(x^2=y^2\) and \(z^2=-2x^2\) modulo that prime. Again none of the edge or face squares is zero. Thus 2 is a quadratic residue, and the prime is \(1\pmod8\), since body primes are \(1\pmod4\). It has extreme allocations in all three Gaussian rows. A body prime \(5\pmod8\) cannot divide any face difference.

For any edge \(x\), the number \(D^2+x^2=a^2+b^2=c^2+2x^2\) is a norm both from \(\mathbb Q(i)\) and from \(\mathbb Q(\sqrt{-2})\). An odd prime inert in either quadratic field has even valuation in this number. Its odd squarefree part therefore uses only primes \(1\pmod8\).

## Comparing the two neighboring pairs

For ordered edges \(x<y<z\) write \(u=y-x\), \(v=z-y\), and \(\eta=u(b-a)-v(c-b)\). Exactly,

\[
 \eta(a+b)(b+c)=uv\bigl((z-x)(b+c)+(x+y)(c-a)\bigr).
\]

The right-hand side is positive. Since \(n^2\equiv n\pmod2\), the diagonal equations give \(b-a\equiv v\) and \(c-b\equiv u\pmod2\). Thus \(\eta\ge2\). The inequalities \(c-a<z-x\) and \(x+y<b+c\) bound the right-hand side by \(2uv(z-x)(b+c)\). Canceling gives \(D<a+b<uv(z-x)\), where \(D<a+b\) follows from \(a^2+b^2=D^2+x^2\). Hence

\[
 D<(y-x)(z-y)(z-x),\qquad 4D<(z-x)^3.
\]

The exact middle point \(y=(x+z)/2\) is impossible even for an Euler brick. Write \((x,y,z)=(s-w,s,s+w)\). Multiplying the two face equations through \(s\) gives \((ac)^2=4s^4+w^4\). Thus \((2s^2,w^2,ac)\) would be an integer right triangle of positive square area \((sw)^2\), contrary to Fermat's right triangle theorem. [Fermat's square-area theorem](https://www.math.utoronto.ca/~ila/Cox-Primes_of_the_form_x2%2Bny2.pdf#page=21)

## One elliptic rank obstruction for each choice of middle face

For the face diagonal \(b\) and the other two diagonals \(a,c\), set

\[
 m=(a+c)/b,\qquad T=2xz/b^2,\qquad u=T^2,\qquad
 A=(m^2-1)^2,\qquad B=(m^2+1)^2.
\]

Here \(m>1\), since \(a^2+c^2=D^2+y^2>b^2\). Also \(0<T<1\), since \(x^2+z^2=b^2\) and distinct positive edges are forced by the face equations. The cuboid equations give

\[
 1-u=((z^2-x^2)/b^2)^2,\qquad
 A-u=(2my/b)^2,\qquad B-u=(2mD/b)^2.
\]

The last two squares produce a point on \(E_m:Y^2=u(u-A)(u-B)\), with all three factors nonzero. Its squareclasses \((1,-1,-1)\) agree with those of \(T_0=(0,0)\) under two-descent, since \(A,B\) are rational squares. Thus the point belongs to \(T_0+2E_m(\mathbb Q)\). The point \(T_B=(B,0)\) can be halved rationally, because \(B\) and \(B-A=4m^2\) are squares. The other two nonzero points of order two have a negative difference from a root, so only \(T_B\) is rationally divisible by two. [Halving criterion for a split cubic](https://doczz.net/doc/7772114/elliptic-curve-handbook)

If a point of order eight existed, a half \(Q\) of \(T_B\) would itself be divisible by two. The formula for translating by \(T_B\), together with \(Q+T_B=-Q\), gives \(u(Q)=B\pm\sqrt{B(B-A)}=(m^2+1)(m\pm1)^2\). The minus choice has \(u(Q)-B<0\). For the plus choice, \(u(Q)\) and \(u(Q)-A=2m(m+1)^2\) would both be squares, so \(m^2+1\) and \(2m\) would both be squares. Then \((2,2m,2\sqrt{m^2+1})\) would be a rational right triangle with square area \(2m\). Fermat excludes this. Mazur's theorem now makes the torsion group \(\mathbb Z/2\times\mathbb Z/4\). If the rank were zero, the coset \(T_0+2E_m(\mathbb Q)\) would consist only of \(T_0\) and \((A,0)\), both excluded by the positive edge lengths. Hence **every perfect cuboid forces positive rank on \(E_m\) for each of its three face ratios**. [Mazur's rational torsion theorem](https://www.pdmi.ras.ru/~lowdimma/BSD/Silverman-Arithmetic_of_EC.pdf#page=257)

For \(m=2\), the curve is \(Y^2=u(u-9)(u-25)\). PARI certifies rank zero and torsion of order eight. Thus the three face diagonals cannot form an arithmetic progression. This conclusion uses all four diagonal conditions, unlike the edge arithmetic progression exclusion.

For any particular rational \(m>1\), multiplying the three square identities gives the curve \(W^2=(1-T^2)(A-T^2)(B-T^2)\). Its six roots are distinct because \(m=\sqrt 2\) is irrational and \(m>1\). Faltings gives finitely many rational \(T\). These determine \(x/b,z/b\) up to interchange via \(x^2+z^2=b^2\), and determine \(y/b\) from \(A-u\). Thus a fixed face ratio has only finitely many primitive cuboids. For the middle face in size order \(1<m<1+\sqrt2\), since \(a/b<1\) and \(c^2<2b^2\). Consequently a bounded reduced denominator for this ratio would already give global finiteness.

The same point gives a second all-height sieve. Multiply the product of the three square identities by \(u=T^2\), and use \(X=AB/u\) to map the quartic \(W_2^2=u(1-u)(A-u)(B-u)\) to

\[
 R_m:\quad Y_2^2=(X-AB)(X-A)(X-B).
\]

Here \(X>AB\). The three differences are squares because \(u,1-u,A-u,B-u\) and \(A,B\) are squares. The resulting point lies in \(2R_m(\mathbb Q)\). If \(R_m\) has rank zero, enumerating the doubles of its rational torsion gives an exact exclusion whenever none has abscissa greater than \(AB\). For example \(m=5/3\) has main-curve rank one, but its reciprocal curve has rank zero and only the identity as a torsion double, so the ratio is excluded.

The [Z840 calculation](cuboid_face_ratio_ranks.txt) checked all 693 reduced ratios \(1<m<1+\sqrt2\) with denominator at most 40. It excluded 252 by rank zero on \(E_m\) and 128 more using \(R_m\), for 380 all-height exclusions. Of the 313 surviving ratios, the main rank lower bound is positive for 285 and unresolved for 28. Testing more ratios this way gives more exclusions for fixed ratios. In particular, the primitive Euler brick \((1008,1100,1155)\) with faces \((1492,1533,1595)\) has main ranks \((1,2,1)\) for its three ratios, though its body square would be \(3560089\), which is nonsquare. This shows the simultaneous main rank condition alone leaves genuine Euler bricks with irrational body diagonals. [PARI `ellrank` returns lower and upper bounds](https://pari.math.u-bordeaux1.fr/dochtml/html/Elliptic_curves.html#ellrank)

## Verification and the remaining size question

The full Lean build passed on the Z840 with 2,219 jobs. [CuboidEdgeSeparation.lean](../CuboidEdgeSeparation.lean) verifies the integer and polynomial reductions, the spread bound, the square-area identity, the exceptional quartic Pell substitution, the prime residue implications, and the homogeneous face-ratio identities. LeanDojo extracted 13 tactic transitions and 57 premise references for the isolated face-ratio identities. The effective height theorem, quartic Pell uniqueness theorem, and elliptic group arguments are ordinary mathematical inputs outside Lean. PARI checked the polynomial discriminants and computed the rank bounds and torsion used in the exact face-ratio sieve.

An exploratory quadratic Chabauty run on \(m=7/4\) used the two actual elliptic quotients of the even sextic, both of proved rank one. At 19 the five square requirements \(1-T^2,A-T^2,B-T^2,1+T,1-T\) leave only \(T\equiv0\pmod{19}\). There is no infinite residue disk for a cuboid, since \(x/b,z/b\) must be 19-adic integers when \(-1\) is a nonsquare. Local corrections from doubled Mordell–Weil points and the necessary valuation bounds on \(T\) reduced the tested height list from 248,832 to 960 entries. The optimized run at precision 12 recognized the two zero-edge points and returned 1,816 unresolved \(19\)-adic entries, counting both signs. The separate signed quintic now excludes this ratio without resolving the individual entries. The exploratory script and the local-height patch are `face_ratio_qc_coeff_probe.sage` and `face_qc_coeff_filter.sage` in the isolated Z840 Lean project. [Bianchi and Padurariu, bielliptic quadratic Chabauty](https://arxiv.org/abs/2212.11635)

The [previous gap cutoff](cuboid_gap_cutoff.md) treats sufficiently unequal scales. The present bounds treat small edge separations and exclude several classes of face differences directly. The combined estimates still permit an unbounded sequence in which all three edges and both adjacent differences grow proportionally. For the face-ratio approach, the missing global step is control of the reduced denominators or of the simultaneous rational-point conditions as the ratios vary.
