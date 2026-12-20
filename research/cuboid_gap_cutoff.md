# An effective cutoff when the smallest edge grows slowly

Let \((x,y,z)\) be the integer edges of a perfect cuboid, \((a,b,c)\) the face diagonals for \((x,y),(x,z),(y,z)\), and \(D\) the body diagonal. Write

\[
 p=a-y,\qquad q=b-z,\qquad r=D-c,\qquad d=q-r,\qquad
 \Delta=q^2r^2+p^2r^2-p^2q^2.
\]

Both \(d\) and \(\Delta\) are positive integers. The four square equations give

\[
 128d\Delta z^7 < x^{12}.
\]

When \(x\) is the smallest edge and \(z\) the largest, this already gives \(D^7<x^{12}\), since \(D<2z\). The bound below goes further. For every prescribed \(K\), the entire region \(x^{12}\le Kz^7\) has an effective upper cutoff on \(D\), with all prime supports and exponents allowed. Equivalently, every infinite sequence of distinct primitive cuboids would have \(x^{12}/z^7\to\infty\).

## The two integer gaps

Set \(v=c-z\). Expanding the diagonal equations gives \((b+c-z)^2-D^2=2qv>0\). Therefore \(d=b+c-z-D>0\) and \(qv>dz\). The triangle equations give \(2zq<x^2\) and \(2zv<y^2\). In combination,

\[
 4d z^3 < x^2y^2.
\]

On the other hand, \(2y=x^2/p-p\), \(2z=x^2/q-q\), and \(2c=x^2/r-r\). Substituting in \(y^2+z^2=c^2\) gives the exact relation

\[
 x^4\Delta=(pqr)^2(2x^2-p^2-q^2+r^2).
\]

The last factor is strictly between 0 and \(2x^2\), since \(p,q<x\) and \(0<r<q\). Thus \(\Delta>0\) and \(\Delta x^2 < 2(pqr)^2\). The gap bounds \(2yp<x^2\), \(2zq<x^2\), and \(2zr\le 2cr<x^2\) give \(32\Delta y^2z^4<x^{10}\). Combining with the first estimate gives the stated inequality.

## Explicit height bound for every bounded pair

Fix positive \(d,\Delta\) and put \(t=2q-d=q+r>0\). Since \(r=q-d\), the definition of \(\Delta\) gives

\[
 16dp^2t=(t^2-d^2)^2-16\Delta.
\]

If \(16\Delta\ne d^4\), an integer point \((t,4dpt)\) lies on the squarefree quintic

\[
 Y^2=d t\bigl((t^2-d^2)^2-16\Delta\bigr).
\]

Its polynomial discriminant is \(2^{16}d^8\Delta^2(d^4-16\Delta)^3\). In the remaining case \(16\Delta=d^4\), cancel \(t^2\) to get the squarefree cubic

\[
 (4dp)^2=d t(t^2-2d^2).
\]

For any fixed \(d,\Delta\), Bérczes, Evertse and Győry's effective integral-point estimate applies in both cases over \(\mathbb Q\), with only the infinite place in the set of places. If \(H\) is the maximum of 1 and the absolute coefficients of the chosen polynomial, Theorem 2.2 gives

\[
 \log t\le 20^{132500} H^{31250}.
\]

Next, \(\Delta>0\) implies \(p^2<q^2r^2/(q^2-r^2)\le q^4\), since \(q>r>0\). Hence \(D\le x^2<2(pqr)^2/\Delta<2t^8\), using the existing bound \(D\le x^2\) for any edge. Thus \(D<2\exp(8\cdot20^{132500}H^{31250})\). An integer upper bound can use \(3^m\) in place of \(\exp(m)\) for integer \(m\). [Effective hyperelliptic height bound, Theorem 2.2](https://publi.math.unideb.hu/paper/1797/download/10_5486_PMD_2013_5748.pdf#page=4)

In the region \(x^{12}\le Kz^7\), there are only the pairs \(128d\Delta<K\). For \(K\ge1\), both polynomial models have \(H\le17K^5\). The same formula therefore gives one cutoff for all cuboids in the region. It also gives an explicit universal lower bound on \(x^{12}/z^7\) of order at least \((\log D)^{1/156250}\) for large \(D\). This result leaves open the region where the ratio grows. For example, the inequalities on sizes are consistent with all three edges growing proportionally.

A finite search may enumerate the integral curve points instead of body diagonals. For each allowed pair \((d,\Delta)\), recover \(q=(t+d)/2\), \(r=(t-d)/2\) and \(p\) from the curve identity. For each positive integral choice, solve the relation for \(x^4\Delta\) as a quadratic in \(x^2\). The triangle gap formulas then recover \(y,z,c\), and \(D=c+r\), \(a=y+p\), \(b=z+q\). Check positivity, integrality, primitivity, the ordering, the region inequality, and the original four square equations on each reconstructed candidate.

## One curve for each normalized ratio

Set \(T=t/d>1\), \(P=4p/d>0\), and \(\delta=16\Delta/d^4\). The curve identity now reads \(P^2T=(T^2-1)^2-\delta\). For any fixed positive \(\delta\ne1\), the equation for \((T,TP)\) is a single squarefree genus-two model with rational coefficients. Faltings gives finitely many rational pairs \((T,P)\), even as \(d\) varies. At each such pair, \(p/d,q/d,r/d\) are fixed. Dividing the equation for \(x^4\Delta\) by \(d^8\) gives a quadratic in \((x/d)^2\) with nonzero leading coefficient. Each of its finitely many values determines \(y/d,z/d,c/d\) by the three triangle gap formulas, then \(D/d=c/d+r/d\). Each rational set of ratios gives at most one primitive positive integral cuboid. This reduces all cuboids with one normalized ratio to a single curve without bounding \(d\).

## Exact exclusion of the singular ratio

The remaining ratio \(\delta=1\) gives \(P^2=T^3-2T\). Completing the square in \(x^2\) gives

\[
 (\Delta x^2-(pqr)^2)^2=(pqr)^2(q^2-r^2)(p^4-\Delta).
\]

Put \(J=16(\Delta x^2-(pqr)^2)/(d^3pqr)\). Using \(q^2-r^2=d^2T\), the identity above becomes \(J^2=T(P^4-16)\). In the singular case this is \(J^2=T(T^2-4)(T^4+4)\). Hence \((X,Y)=(T^2,PJ)\) is a rational point on

\[
 C:\quad Y^2=X(X-2)(X-4)(X^2+4).
\]

The two-descent check uses the étale algebra \(\mathbb Q^3\times\mathbb Q(i)\). The model discriminant has prime support \(\{2,5\}\) and both number fields have class number one. Consequently the global descent classes lie in the squareclasses of the units away from those two primes. At 2 and 5 the local images have dimensions 5 and 4, respectively. The [certificate](cuboid_gap_singular_descent.py) generates them from the local Kummer images of the Weierstrass divisors and exact abscissas \(-117,-102\) at 2 and \(-117\) at 5. It imposes the norm-square condition and intersects with those full local images. The real condition also requires a positive first rational squareclass, since the real affine branches lie over \([0,2]\) and \([4,\infty)\). The resulting dimension is three, equal to the dimension of rational two-torsion. Thus \(\operatorname{Jac}(C)(\mathbb Q)\) has rank zero. [Stoll's two-descent](https://www.impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/98/3/83397/implementing-2-descent-for-jacobians-of-hyperelliptic-curves)

The finite-field Jacobian orders at 3, 7 and 11 are 8, 64 and 104. Good reduction bounds the rational torsion order by eight, already accounted for by rational two-torsion. Thus for any \(Q\in C(\mathbb Q)\), \(2(Q-\infty)\) is principal. The only nonconstant function with pole of order at most two at \(\infty\), up to an affine change, is \(X\). Its double zero can be only a Weierstrass point. The rational affine abscissas are consequently exactly 0, 2, and 4.

For \(X=T^2\) and \(T>1\), only \(T=2\) remains. Then \(P=2\), so \(p=r=d/2\) and \(q=3d/2\). The completed square is zero and gives \(x^2=q^2\). Since \(2zq=x^2-q^2\), this forces \(z=0\). This excludes \(16\Delta=d^4\) at every height.

Modulo two, \(b\equiv x+z\), \(c\equiv y+z\), and \(D\equiv x+y+z\), so \(d\) is even. In particular the least possible pair \((d,\Delta)=(2,1)\) was among the singular ratios. We now have \(d\Delta\ge4\), giving \(512z^7<x^{12}\).

## Z840 verification

The full Lean build passed with 2,217 jobs. [CuboidGapCutoff.lean](../CuboidGapCutoff.lean) checks the two integer-gap inequalities, the integral curve identity, the completed square, and the equation of the genus-two image. LeanDojo recorded 12 tactic transitions and 44 premise references for the three curve identities. PARI checked both polynomial discriminants symbolically. The [descent output](cuboid_gap_singular_descent.txt) records the Sage local computations and PARI good-reduction orders. The effective integral-point theorem and the inference from the verified Jacobian group to rational points are mathematical inputs outside the Lean module.
