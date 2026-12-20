# Two linked elliptic curves for one reduced edge ratio

The [three-curve test](cuboid_twin_ranks.md) also uses the first curve below. Its point from a flat configuration and two further points force ranks of at least 2, 2 and 1 on a minimum-denominator row.

**Follow-up.** The [joint rank argument](cuboid_joint_ranks.md) forces rank at least two for a minimum-denominator row. It also decides the remaining scale of each rank-one row and gives joint tests of all three denominators.

15 December 2026 · [Lean identities and inverse](../CuboidRowRanks.lean) · [PARI driver](cuboid_row_ranks.py) · [Rank bounds](cuboid_row_ranks_10000.txt) · [Z840 log](cuboid_row_ranks_receipt.txt)

**All heights for a fixed ratio.** For each edge fix \(r=x/D=A/B\in(0,1)\) in lowest terms. The opposite face requires \(1-r^2\) square. A perfect cuboid requires both curves
\[
       E_2:\quad Y^2=U(U+r^2)(U+1),\qquad
       E_3:\quad Y^2=U(U+r^4)(U+1)
\]
to have positive rank over the rationals. The subscripts match the program. These are essentially the same family evaluated at \(r\) and \(r^2\). The first is a translated version of a curve also occurring in the older face-ratio work. The tests here are applied to the same edge ratio and enforced jointly.

The Z840 found a rank upper bound of zero for at least one curve on **1,727 of 3,186** possible ratios with \(B\le10,000\). This rules out those ratios for every body diagonal and every choice of the other two edges, subject to the stated arithmetic inputs and PARI computations. The other 1,459 ratios have not been excluded by this calculation. The fraction excluded in this sample does not bound the fraction at larger heights.

## The coordinates have to match

Use unit body length throughout this section. The signed edges are \(r,y,z\), with opposite faces \(f,g,h\) respectively. Define
\[
 c=gh+yz,\quad v=gh-yz,\quad c v=r^2,\qquad
 w=yh-zg,\quad k=(yg+zh)/c .
\]
Then \(0<c,v<1\), \(c\ne v\), \(1-c^2=w^2\), \(1-v^2=k^2\). These follow from the [two triangles](cuboid_lcm.md) and unequal nonzero absolute edges. The identity \((g+h)^2=(1+c)(1+v)\) supplies the first point, while the two sines supply the second,
\[
   (c,c(g+h))\in E_2(\mathbb Q),\qquad
   (-c^2,c^2 k w)\in E_3(\mathbb Q).
\]
Thus both rank tests must use the **same** \(c\). In particular all nondegenerate inner-square hits of the lcm sieve already give a point on \(E_3\), before imposing the recovered body test.

Conversely, a rational \(c\) with \(r^2<c<1,\ c\ne r\), satisfying both point conditions on the abscissas and \(1-c^2\) a square, suffices. Set \(v=r^2/c,\ w^2=1-c^2\) and take \(a=Y_2/c,\ k=Y_3/(c^2w)\). These are nonzero and
\[
 a^2=(1+c)(1+v),\qquad k^2=1-v^2.
\]
Now set
\[
 e=k(1+c)/a,\quad b=w(1+v)/a,\quad d=wk/a,
 \qquad (y,z,g,h)=\tfrac12(e-b,e+b,a+d,a-d).
\]
Then \(ad=eb\), \(e^2=(1+c)(1-v),\ b^2=(1-c)(1+v),\ d^2=(1-c)(1-v)\). The [Lean inverse](../CuboidRowRanks.lean) gives \(y^2+g^2=z^2+h^2=1,\ r^2+y^2+z^2=1\). Since \(e^2-b^2=2(c-v)\ne0\), neither other edge vanishes. Take absolute values and clear all denominators. The excluded \(c=r\) gives a flat configuration. In particular a method that only allows the flat solution locally will need a global argument to rule out other rational points approaching it.

## Why the points are not torsion

Write \(E(t): Y^2=U(U+t^2)(U+1)\), with \(t=r\) or \(t=r^2\). It has full rational two-torsion. The duplication formula gives
\[
   U(2P)=\frac{(U(P)^2-t^2)^2}{4Y(P)^2}.
\]
Translating either other root to zero shows that all three quantities \(U(2P),U(2P)+t^2,U(2P)+1\) are squares for a finite double. Thus only the root 0 can be a double among the nonidentity two-torsion. Points of order four have abscissa \(t\) or \(-t\), and both values occur. By [Mazur's torsion theorem, Theorem 22.17](https://www.mathe2.uni-bayreuth.de/stoll/lecture-notes/IntroductoryNumberTheory.pdf#page=60) the remaining possibility beyond order eight for the whole torsion group would require a point of order eight. Such a point must double to abscissa \(+t\). It would force both \(t\) and \(1+t\) to be squares.

* For \(t=r\), write \(r=u^2\). The Pythagorean equation gives \(1-u^4=f^2\). The triangle with legs \(2u^2, f^2\) and hypotenuse \(1+u^4\) has nonzero square area \((uf)^2\), impossible.
* For \(t=r^2\), both \(1+r^2\) and \(1-r^2\) would be squares, say \(u^2,v^2\). The triangle with legs \(u+v,u-v\) and hypotenuse 2 has nonzero square area \(r^2\), likewise impossible.

Both use [Fermat's right-triangle theorem](https://kconrad.math.uconn.edu/ross2007/congnumber.pdf#page=3). The only nonzero, non-root torsion abscissas on the two curves are therefore \(\pm r,\pm r^2\) respectively. Our linked points avoid those because \(c\ne r\). This proves the simultaneous positive-rank requirement.

### A third curve that gives no rank-zero filter

For the program the integral models are \(E_1: V^2=U(U-A^2)(U+B^2)\), \(E_2: V^2=U(U-A^2)(U+B^2-A^2)\), and \(E_3: V^2=U(U+A^4)(U+B^4)\). Translate \(U\) in the second model by writing \(U=A^2+B^2 U_{\rm unit}\). Scale the third by \(U=B^4 U_{\rm unit}\). Both give the unit curves above.

Set \(F^2=B^2-A^2\). The first curve always has the point \((-F^2,ABF)\) from a zero edge. Its double has abscissa
\[
       (F^4+A^2B^2)^2/(4A^2B^2F^2)
\]
with odd numerator and even denominator since \(A,F\) have opposite parity. For a monic integral model \(Y^2=U(U+a)(U+b)\), if \(v_2(U)<0\), duplication changes that valuation to \(v_2(U)-2\), by the displayed formula with \(t^2\) replaced by \(ab\). The successive doubles are therefore distinct. The first curve always has positive rank. The program recorded it as a control. It cannot rule out a box by rank zero.

## Measured overlap and checks

The [driver](cuboid_row_ranks.py) generates every ordered primitive Pythagorean row with hypotenuse at most 10,000 by Euclid's parametrization. An independent direct square test on \(B^2-A^2\) with \(B\equiv1\bmod4\) confirmed the exact set of 3,186 fractions. The Z840 used 24 PARI/GP workers. Only an upper rank bound of zero from ellrank on the minimal model counts as an exclusion. In particular a lower bound of zero and a positive upper bound give no exclusion.

| Outcome | Ratios |
|---|---:|
| Only the second curve had upper bound zero | 798 |
| Only the third curve had upper bound zero | 598 |
| Both had upper bound zero | 331 |
| Neither had upper bound zero | 1,459 |

Among survivors, the two relevant curves have rank exactly one for 720 ratios. At \(56/65\) both ranks are one. The [lcm test](cuboid_lcm.md) left three integer scale ratios before requiring them to be squares. At \(336/3145\) and \(73920/157441\), the second curve alone rules out that edge ratio at all heights. At \(360/481\), the two ranks are 1 and 3. Its particular candidate fails because the required scale squared is 53. That failure does not exclude other choices with that edge ratio.

~~~sh
lake build
cd research
python cuboid_row_ranks.py 10000 24 cuboid_row_ranks_10000.txt
~~~

The [Lean module](../CuboidRowRanks.lean) checks the tangent and shift identities, the point identities, a square-area identity and the algebraic inverse. The characterization of torsion uses the two cited theorems and the elliptic group law as mathematical inputs. PARI rank bounds and the enumeration are external to Lean. The next problem is to rule out the **linked** rational abscissas away from the torsion solution, or derive a practical upper bound on at least one row denominator. Positive rank alone gives neither.
