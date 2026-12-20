# Four linked midpoints and the missing rational half

15 December 2026 · [Lean](../CuboidReciprocalFrame.lean) · [Python](cuboid_reciprocal_frame.py) · [PARI](cuboid_reciprocal_frame.gp) · [Z840 receipt](cuboid_reciprocal_frame_receipt.txt)

**What changed.** A perfect cuboid would supply seven rational slopes whose hypotenuses are rational when one leg is 1. Each of the four rotation tests asks whether a particular midpoint of these slopes has the same property. Each midpoint comes with three pairs. The three pairs have to give the three roots of one cubic, with a parameter shared by all four directions. Even infinitely many pairs about a midpoint can fail this requirement. An example below has no possible triple already at 7.

**Still open.** No argument here forces a rational hypotenuse at an increasing midpoint. The four-coordinate description below is an equivalence, so omitting any of its arithmetic conditions could make the problem easier without settling it. None of these calculations uses a height cutoff.

## An exact description using only four rationals

Use the convention of the [rotation walk](cuboid_rotation_walk.md) with positive edges and faces, but reverse the last three whole sign patterns. In order, the signs are \(+++,+--,-+-,--+\). Write \(N=x^2+y^2+z^2\), let \(f,g,h\) be the opposite faces, and use \(T_i=\pm xf\pm yg\pm zh\). Define
\[
              r_i=\frac{N}{2T_i},\qquad S=\sum r_i,\qquad C=\prod r_i.
\]
A **perfect** box up to signs and scale exists if and only if there are four nonzero rationals satisfying
\[
 \boxed{\sum 1/r_i=0,\qquad S^2-2\sum r_i^2=1,\qquad
          |\mathrm{num}(4r_i)|\text{ is a square for every }i.} \tag{1}
\]
Here num means the numerator after reduction. The factor 4 matters at the prime 2. For each direction, the [additional rational half](cuboid_rotation_forcing.md) exists exactly when \(1+r_i^2\) is a rational square. Indeed \(1+4(T_i/N)^2=(1+r_i^2)/r_i^2\). This is also the square class of the earlier [Gaussian norm](cuboid_rotation_ranks.md#which-constraints-remain-independent).

**From a box to (1).** The following algebra works for every Euler brick. Put \(u=f/x,v=g/y,w=h/z\). Then
\[
 \frac1{1+u^2}+\frac1{1+v^2}+\frac1{1+w^2}=1
 \quad\Longleftrightarrow\quad (uvw)^2=u^2+v^2+w^2+2.
\]
Form the four values \(4r_i=-uvw\pm u\pm v\pm w\) with the indicated signs. Expansion gives the first two equations in (1) and
\[
 S=-uvw,\qquad C=-\frac{(1+u^2)(1+v^2)(1+w^2)}{64}
                =-\frac{N^3}{64(xyz)^2}.
\]
In particular no entry is zero. Write \(a,b,c,d\) for \(r_0,r_1,r_2,r_3\). For \(u=a+b-c-d\), the quadratic and the cleared reciprocal equation give
\[
  1+u^2=4(ab+cd),\qquad \frac1{4a}+\frac1{4b}=\frac{u}{1+u^2}=\frac{xf}{N}. \tag{2}
\]
Permute the three pairings and use the zero reciprocal sum to obtain \(1/r_i=2T_i/N\), proving the formula for the original rotations. For primitive integral lengths \(T_i\) is even and \(N\) odd. Thus \(|\mathrm{num}(4r_i)|=N/\gcd(N,T_i)\). The [Gaussian prime allocation](cuboid_rotation_walk.md#the-four-coordinates) makes each of these a square for a perfect input. This last step uses that earlier arithmetic argument.

**From (1) back to a box.** Define \(u=a+b-c-d,\ v=a-b+c-d,\ w=a-b-c+d\). The two equations give \(S=-uvw\) and \((uvw)^2=u^2+v^2+w^2+2\), so none of the slopes is zero. The main issue is proving \(1+u^2\) square without assuming a box. Here is an argument at every prime, including 2.

Write \(A=4a,B=4b,F=4c,G=4d\). Each strictly positive valuation of any of these numbers is even. Suppose \(n=\nu_p(1+u^2)\) is odd. It must be positive and \(\nu_p(u)=0\), since otherwise the lower valuation of 1 and \(u^2\) wins. By (2),
\[
  A^{-1}+B^{-1}=\frac{u}{1+u^2}=-(F^{-1}+G^{-1}),
  \qquad AB+FG=4(1+u^2).
\]
If the valuations in the first pair differ, the larger must equal \(n\), impossible. When equal, both must be at least \(n\), hence at least \(n+1\). The same holds for the second pair. The left side of the product equation has valuation at least \(2n+2\). The right has valuation \(n+\nu_p(4)\le n+2\), a contradiction. Positivity and unique factorization now give a rational square. Apply this to all three pairings. Lean checks this argument from the reduced numerators through the rational square conclusions.

Take edges \(1/\sqrt{1+u^2}\) and faces \(u/\sqrt{1+u^2}\) and their two analogues. The three edge squares sum to 1. Taking absolute values and clearing denominators gives a nondegenerate perfect box. Restoring positive signs can permute the four tests and reverse all signs. It preserves their square and growth criteria.

**Identifying the growing directions without reconstructing any lengths.** Set \(m_i=\sqrt{|\mathrm{num}(4r_i)|}\). From the prime allocation, every body prime occurs to its full exponent in at least two \(m_i\). Consequently the primitive body \(D\) is the lcm of any three \(m_i\). Recover
\[
 H_i=(D/m_i)^2,\quad C_i=\sqrt{\prod_{j\ne i}\gcd(H_i,H_j)},\qquad B_i=H_i/C_i .
\]
At least three indices have \(B_i\le D\), since \(\prod B_i=D^2\). A successful test at any such index strictly increases the body. The [largest-point argument](cuboid_rotations.md) then applies if the stated common height bound is accepted.

## Seven slopes give twelve pairs

Call \(s\) a Pythagorean slope when \(1+s^2\) is a rational square. The three two-minus sums \(u,v,w\) have that property. So do **all four** one-minus sums \(S-2r_i\), since
\[
 r_i^2\bigl(1+(S-2r_i)^2\bigr)=-4C,\qquad
 -64C=(1+u^2)(1+v^2)(1+w^2).
\]
None of the four one-minus slopes can vanish. Otherwise \(S=2r_i\) gives \(N^3=4(fgh)^2\), impossible for a primitive integer box by parity. The [archive review](cuboid_archive_bridge.md#two-independent-square-classes-at-each-of-the-seven-slopes) shows that each of the seven slopes \(r\) has two independent square classes \([4-r^2]\) and \([4+3r^2]\). The same constraint would apply at a successful midpoint.

For any center \(a=r_i\) and any \(j\ne i\) this gives a pair
\[
 X_j=S-2r_j,\qquad Y_j=2(r_i+r_j)-S,\qquad X_j+Y_j=2a.
\]
There are three pairs for each of the four centers. The \(Y_j\)'s use exactly the same three slopes up to signs across the four directions. The all-plus sum \(S\) is different. In fact \(1+S^2=N(x^2y^2+x^2z^2+y^2z^2)/(xyz)^2\), so for a perfect box this last test asks whether the reciprocal brick has rational body. It is not one of the four midpoint tests.

For a fixed \(a\ne0\), a symmetric pair \(x+y=2a\) with \(u^2=1+x^2,v^2=1+y^2\) gives a point on
\[
 E_a:\quad Z^2=W\big(W^2+(4a^2+2)W+1\big).
\]
Take \(U=u+x,\ V=v-y,\ W=UV,\ Z=(U+V)(W+1)/2\). Then \((U-V)(W+1)=4aW\). Conversely, away from \(W=0,-1\),
\[
 U=(Z+2aW)/(W+1),\quad V=(Z-2aW)/(W+1),\quad
 x=(U-U^{-1})/2,\quad y=(V^{-1}-V)/2 .
\]
The midpoint test is precisely whether the quadratic factor of this cubic has rational roots, since its discriminant is \(16a^2(1+a^2)\). Hence we need extra rational 2-torsion on this model. This is another formulation of the original half test.

### Why counting points cannot suffice

At \(a=25/24\), the numerator of \(4a\) is \(5^2\), but \(1+a^2=1201/576\) is nonsquare. PARI on the Z840 found rank bounds \([1,1]\), torsion of order four and the infinite-order point \((2/3,35/18)\). Its first three multiples give
\[
 (3/4,4/3),\qquad (775/168,-425/168),\qquad
 (170396/1072797,2752797/1430396).
\]
There are infinitely many distinct pairs because the two slopes determine at most four choices of the hypotenuse signs. The example concerns a single center. It is not a perfect box.

## The three pairs must be in one cubic fiber

For each center \(a\), write \(y,z,w\) for the three \(Y_j\)'s. Their sum is \(4a-S\), their sum of squares is \(S^2-2\) and their product is \(-S\). Thus all three are the roots of
\[
 P_{a,S}(Y)=(S+Y)(Y^2-4aY+1)+8a^2Y.
\]
Every root determines the same \(S\) by the rational function \(-Y-8a^2Y/(Y^2-4aY+1)\). The denominator cannot vanish for a root when \(a\ne0\). This same \(S\) must also work at each other center.

Put \(L=y^2-4ay+1,\ U=1+y^2,\ V=1+(2a-y)^2,\ W=4a^2U-V\). The other roots satisfy
\[
 L(z+w)=4aL+8a^2y,\qquad Lzw=L+8a^2,\qquad
                \bigl(L(z-w)/2\bigr)^2=VW.
\]
In particular the **third square**
\[
 \boxed{W=(4a^2-1)y^2+4ay-1}
\]
is necessary in addition to the two squares \(U,V\) for the pair. Moreover \(L^2(1+z^2)(1+w^2)=16a^2UV\). After obtaining rational partners, it therefore suffices to check one of their two row norms. For a nonzero center these tests with \(L\ne0\) and \(yzw\ne0\) also reconstruct the box. The sum, pair sum and product of the three roots give \((yzw)^2=y^2+z^2+w^2+2\), and \(4a=-yzw+y+z+w\). Use the normalized reconstruction above.

**The infinite-pair example fails this third test everywhere over \(\mathbb Q_7\).** Its center reduces to 6 modulo 7. Write \(y=m/n\) in projective coordinates integral at 7 with at least one a unit. The three homogenized tests
\[
 m^2+n^2,\quad n^2+(12n-m)^2,\quad (4\cdot6^2-1)m^2+24mn-n^2
\]
are never simultaneously squares modulo 7, allowing zero as a square. Lean checks all residue pairs, including \(n=0\). Thus possessing infinitely many rational points on the symmetric-pair curve does not even guarantee one triple. The useful open problem is to control all four linked cubic fibers at once, including their common \(S\) and the square-numerator condition.

### The cyclic permutation and its limitations

The [archive follow-up](cuboid_archive_maps.md) analyzes this permutation and the full curve obtained by adjoining all three row square roots. It identifies exactly one extra half modulo translations over the algebraic closure. Its unshifted rational version would certify failure of the midpoint test.

The cubic makes a cyclic permutation of its roots available. For fixed \(a\) put \(V(y)=1+(2a-y)^2,\ W(y)=4a^2(1+y^2)-V(y)\) and \(L(y)=1+y^2-4ay\). On \(M^2=V(y)W(y)\), put
\[
 z=2a+(4a^2y+M)/L(y),\qquad w=2a+(4a^2y-M)/L(y).
\]
These are the other roots for \(S=-y-8a^2y/L(y)\). The map
\[
 (y,M)\ \longmapsto\ (z,L(z)(w-y)/2)
\]
cycles the ordered triple, so its third iterate is the identity wherever these expressions are defined. Substitution in the quadratic for \(z,w\) also gives
\[
 L(y)^2V(z)V(w)=16a^4(1+y^2)^2 .
\]
Thus the three values of \(V\) have one square class, even before imposing that they be squares. Counting them as independent tests would lose this structure. A useful next step is to analyze this order-three action and the separate lifts for the row norms while keeping \(S\) common to all four centers. An argument for one fixed center would still have to be made uniform.

## Which primes can witness two failures?

Write \(R_i=N^2+4T_i^2\) and call a prime a witness when its valuation in \(R_i\) is odd. The [previous gcd theorem](cuboid_companion_sieve.md) excludes three simultaneous witnesses at a prime. There is an additional restriction on two.

**No body prime can witness two failures.** For \(p\mid D\), odd valuation in \(R_i\) requires \(\nu_p(T_i)=2\nu_p(D)\). Otherwise the valuation is the smaller of two even valuations. Thus \(r_i\) is a unit with \(r_i^2=-1\bmod p\). For two such indices the other two \(T\)'s are units by the prime allocation, hence the other two \(r\)'s vanish modulo \(p\). The quadratic in (1) would give \(-(r_i-r_j)^2=1\), impossible for two roots of \(-1\) except possibly in characteristic 3, where no such root exists.

**Away from the body**, divide by \(D\). For \(p\equiv1\bmod4\) choose \(i^2=-1\) in the residue field. The following table is an exact criterion for two zero tests on a body-1 box over the field. Zero edges and faces are allowed in the reduction. The criterion concerns zeros modulo \(p\), without asserting odd valuation after lifting.

| Case | Necessary and sufficient condition, allowing zero squares |
|---|---|
| A zero edge | Both \(1+i/2\) and \(1-i/2\) are squares. |
| Opposite roots, all edges nonzero | There is \(s^2=3\) with \(is\) square. |
| Equal roots, all edges nonzero | Some \(q\) satisfies \((2q-1)^2=2\), with \(q-1\) and \(-8q-1\) squares. |

* At a zero edge, the other two edges satisfy \(y^2+z^2=1\) and \(yz=\pm i/4\). Taking the sum and difference proves both directions.
* Otherwise all signed sums are nonzero by their product, and we can use (1) and (2) over the field, without any numerator constraint. For opposite roots the four entries are \(i,-i,s/2,-s/2\) with \(s^2=3\). The three row norms are \(1,\pm4is\).
* For equal roots \(i,i,c,d\), set \(q=cd\). The equations give \(c+d=2iq,\ 4q(q-1)=1,\ (c-d)^2=-8q-1\). The three row norms are \(4(q-1),-8q,-8q\). Here \(q\) has the class of \(q-1\) and 2 is square. Conversely use the discriminant to recover \(c,d\). In both nonzero-edge cases all three row norms are nonzero squares under the stated conditions. Their inverse square roots and the corresponding slopes give normalized edges and faces just as in (2).

Consequently at least one of \(2,3,5\) must be square for a shared witness, with 5 arising from multiplying the two edge tests. In particular every prime **53 or 77 modulo 120** can witness at most one failure by quadratic reciprocity. Single witnesses remain possible. Even perfect control of all shared primes would leave that case open.

## Reproduction and limits

~~~sh
lake build
python research/cuboid_reciprocal_frame.py
gp -fq research/cuboid_reciprocal_frame.gp
~~~

The Z840 checked the rational identities on 65 primitive Euler bricks of longest edge at most 100,000, all with nonsquare body sum. For 147 primes \(1\bmod4\) through 2,000, it independently enumerated all 477,236 unordered triples of squared edges with square complements and body 1. It found 96 triples with two vanishing tests. The predicted cases agreed prime by prime, including the 70 primes permitting no shared zero. All 20 tested primes in the two indicated residue classes admitted a single zero.

Lean checks the frame identities, the valuation and unique factorization argument, the construction of all six nonzero rational lengths with the four signed sums, the rational-half criterion, the seven slope norms, the symmetric-pair map, cubic fiber and third-square identities, the example modulo 7 and the core shared-root calculations. The previous Gaussian allocation, passage between signed and positive lengths, geometric interpretation, infinite-order computation, finite-field case classification and enumeration are separate inputs or checks. The Z840 receipt records the full build, printed axiom dependencies, hashes and command results.
