# Comparing three points even when both second ranks are high

**Follow-up.** [The linked prime calculations](cuboid_linked_blocks.md) force three independent points on the row of any edge that shares a prime with the body to unequal exponents. The [two-lower-row extension](cuboid_linked_extension.md) uses the partial-power calculation below even with no rank restriction on the most even edge. The full problem remains open.

15 December 2026 · [Analytic comparison used here](cuboid_paired_halves.md#4-comparing-the-two-low-curves-at-each-body-prime) · [Lean identities](../CuboidPairBound.lean) · [Local checks](cuboid_paired_first.gp) · [Z840 record](cuboid_paired_receipt.txt)

This separate argument does **not** assume rank one on any second curve. It gives a restriction on how powers of the body primes can be split among the edges when the first curves have rank two.

For edge \(y\) put
\[
 u_y=\gcd(y,D),\quad I_y=\gcd(u_y,D/u_y),\quad L=\log D,\quad
 M=10^{15}(9L)^6\log^2(104613(9L)^2),\qquad K=2LM .
\]
The relevant primes of \(I_y\) have \(0<b=v_p(y)<a=v_p(D)\) and their contributions are \(p^{\min(b,a-b)}\). For \(L\ge10^9\), \(K\le L^{15}\). All logarithms are natural.

**Claim.** If at least two edges have \(I_y>2K^4\), some first curve has three independent specified points. Equivalently, if all three triples have rank two, at most one of the three gcds \(I_y\) can exceed \(2K^4\). The conclusion concerns the actual triples and applies even when the ambient curves have additional points. No global upper bound on \(D\) follows. For example a squarefree body has all three \(I_y=1\).

## The triples and their relation coefficients

As in the [height argument](cuboid_height_gap.md), use edges \(x,y,z\), opposite faces \(f,g,k\), and \(D^2=x^2+y^2+z^2\). On
\[
 E_x^-:\quad V^2=U(U-x^2)(U+D^2)
\]
take \(P,Y,Z\) of abscissas \(-f^2,-y^2,-z^2\) with ordinates \(xDf,ygk,z gk\). Each differs by two-torsion and possibly sign from twice one of \(F,H_y,H_z\). In particular \(P\) has infinite order and [the subgroup has rank at least two](cuboid_paired_halves.md#8-scope-of-the-rank-statements-and-checks). For the other row exchange \(x,z\), keeping the middle edge \(y\) fixed. Name the three points there \(P',Y',X'\).

Suppose each triple has rank two. There are primitive integer relations modulo torsion
\[
 mP+nY+rZ,\qquad m'P'+n'Y'+r'X'
\]
whose coefficients have absolute value at most \(K\). To check this, all six heights are at most \(L+0.35\le2L\) by the [real one-step bound](cuboid_height_gap.md#3-a-positive-determinant-when-1-holds) and nonnegativity of finite losses, using \(A+D^2 B=(s^2+2D^2s-x^2D^2)^2\) for \(-D^2\le s\le0\). This upper bound also works on the original equation before removing \(\gcd(x,D)\).

In the reduced model \(x_0/D_0=x/D\), the minimal discriminant is divisible by \(D_0^4\) because the primes of \(D_0\) are odd and have multiplicative reduction with unit \(c_4\). Here \(D_0\ge5\), and the integral discriminant is at most \(64D^{12}\). As \(L\ge4\), the Szpiro ratio is at most \(14L/\log5<9L\). [Petsche, Theorem 2](https://nyjm.albany.edu/nyjm/j/2006/12-16.pdf#page=3) gives the conservative lower bound \(2/M\) on every nonzero squared length in the free lattice. Its rank-two intersection with the rational span of the points has area at least \(\sqrt3/M\). Indeed take a shortest vector, extend to a basis and subtract a nearest multiple of the first vector from the second. The perpendicular component then has length at least \(\sqrt3/2\) times the shortest length. In that basis the signed two-by-two minors give relation coefficients, each at most \(2LM/\sqrt3\) by the area bound. Divide by their gcd. Multiplication by 12 kills the torsion here by the [rational torsion classification](https://www.mathe2.uni-bayreuth.de/stoll/lecture-notes/IntroductoryNumberTheory.pdf#page=60) and the absence of rational four-torsion on this curve.

## The first-curve comparison

We prove the exact divisibility
\[
                    I_y\mid (rn')^2+(r'n)^2.                    \tag{1}
\]
Take a prime of \(I_y\) with the exponents \(a,b\) above. It is at least five and split in the Gaussian integers, \(x,z\) are units, and \(v_p(g)=b\). Normalize the first curve via \(w=-U/x^2,\ v=V/(i x^3)\) for a local square root \(i\) of \(-1\). Then
\[
             v^2=w(w+1)(w-\lambda),\qquad \lambda=D^2/x^2.
\]
Translate \(P,Z\) by the root \(-1\). Their new coordinates are \(w_P=(x/D)^2,\ w_Z=(k/g)^2\). Leave \(w_Y=(y/x)^2\) alone. The translations do not affect the relations after multiplication by 12.

Use [the same Tate series](cuboid_paired_halves.md#4-comparing-the-two-low-curves-at-each-body-prime) with the sign of \(\lambda\) reversed. Again \(q'/q=1+O(p^{2b})\), \(v_p(q)=4a\), and \(w=\rho W+\kappa\) with \(\rho=4+O(p^{2a})\). The linear coefficient comparison now gives \(\kappa=\lambda/2+O(p^{4a})\). The two formal lifts are
\[
 t_P=1\pm 2D/x+O(p^{2a}),\qquad
 t_Z=1\pm 2g/k+O(p^{2b}).
\]
The primed versions use \(z,f\) in the two denominators.

For \(Y\), choose the sign with \(v_p(t_Y)=2b<2a\). We must keep **two** leading terms of the abscissa series, particularly when \(2b>a\). For \(t=t_Y\) they give
\[
                 t+q/t=(w_Y-\lambda/2)/4+O(p^{4b}) .
\]
Indeed the discarded terms have valuations at least \(\min(4b,8a-4b,4a)=4b\). The error from the unit scale is at least \(2a+2b\), and the error in \(\kappa\) is at least \(4a\). For \(s=t_{Y'}\) the corresponding right side is the negative of this one modulo \(p^{4b}\), since \(x^2/z^2\equiv-1\bmod p^{2b}\). Since \(v_p((q'-q)/s)\ge4a\), this yields
\[
              (t+s)(1+q/(ts))=O(p^{4b}).
\]
The factor in parentheses is a unit. Hence \(t_{Y'}/t_Y=-1+O(p^{2b})\).

The two relations in the Tate groups read
\[
 (t_P^m t_Y^n t_Z^r)^{12}=q^j,\qquad
 (t_{P'}^{m'}t_{Y'}^{n'}t_{X'}^{r'})^{12}=(q')^{j'} .
\]
The signs of coefficients can absorb the local choices of lifts. As \(4aj=24bn\) and \(4aj'=24bn'\), the powers of the two Tate parameters agree in the cross product of the relations raised to \(n',n\). The signs in the ratio of the \(Y\)-lifts disappear after the even power. Comparing to precision \(\min(a,2b)\) annihilates the \(P\)-terms. Expanding the remaining two units and dividing by \(24g\) gives
\[
                  rn'f\equiv\pm r'nk\pmod {p^{\min(b,a-b)}} .
\]
Both \(f,k\) are units and \(f^2+k^2=D^2+y^2\), so squaring gives (1) at this prime. The squared expression is independent of all local choices of signs.

## The zero case matters

If \(I_y>2K^4\), (1) forces \(rn'=r'n=0\). Neither \((n,r)\) nor \((n',r')\) can vanish because the flat point has infinite order. Thus either \(r=r'=0\) or \(n=n'=0\). In the latter case the relation on the first row after translation is between two formal points at depths \(a,b\), respectively. Comparing depths gives \(p^{a-b}\mid r\) at every prime under consideration, so \(I_y\le |r|\le K\), a contradiction.

Consequently if both triples have rank two and \(I_y>2K^4\), the flat point on **each** of the other rows is dependent with the point of abscissa \(-y^2\). Two different such exceptional edges would put all three points on one line on the remaining row. That contradicts the established rank-two lower bound. This proves the claim.

The [local PARI check](cuboid_paired_first.gp) verified the two-term lift comparison at 1,440 examples over six split primes through exponent 16. There were 672 cases with \(2b>a\). The [Lean module](../CuboidPairBound.lean) checks the translated abscissas, the cancellation identity, the sum of squares identity, and the zero-case alternatives. It does not formalize Tate uniformization, the rank and lattice inputs or the entire divisibility. The examples test local series, without assuming a global relation. Reproduce with the project build followed by `gp -fq cuboid_paired_first.gp` in the research directory.

**Next step.** At a body prime dividing no edge all three rows have a nodal reduction, and none of the six nonflat abscissas lies at the node. The leading torus coordinates for the same edge on two rows are inverse to one another up to sign. Compare their three relation equations simultaneously and keep the first-order contribution of the flat point. A complete reduction must also control triples that are independent and configurations in which the common powers above are small.
