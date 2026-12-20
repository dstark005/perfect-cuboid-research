# A common square class for the four signed sums of faces

**Further descent.** The [quartic line criterion](cuboid_quartic_line.md) gives a Lean equivalence for the rational cuboid problem and a test for each signed sum to be a fourth multiple. The latter yields a smaller count only when at least one sum passes.

16 December 2026 · [Lean algebra and finite obstructions](../CuboidSignedResidual.lean) · [Z840 verification record](cuboid_signed_residual_receipt.txt) · [Independent field arithmetic](cuboid_signed_residual.py) · [Cross-gcd control](cuboid_residual_control.py)

**Result for review.** In a primitive perfect cuboid with edges \(x,y,z\) and body \(D\), the following implications hold at every height. A flat row means the corresponding Paulsen–West parameter is a rational square. The [earlier integer sieve](cuboid_cutoff_100m.md) makes every denominator at most \(10^8\) a flat row.

| Hypothesis | Necessary divisibility |
|---|---|
| At least one flat row | \(4\,796\,496\,705\mid xyzD\) |
| Two flat rows, on edges \(j,k\), with remaining edge \(i\) | \(16\,639\,090\,238\,115\,345^2\mid(iD)^2jk\) |

In particular, **if any one of 17, 23 or 43 does not divide \(xyzD\), all three reduced denominators exceed 100 million.** The same hypothesis forces \(W\) nonsquare, so the earlier [shared rank argument](cuboid_shared_rank.md) would force rank at least three. No rank hypothesis is needed here. The second row adds 17, 23, 43 and 53 to the [previous nine-prime test](cuboid_cutoff_links.md). These results leave the branches with all large denominators open. They give no upper bound on the first mismatch.

## 1. Four exact factorizations and a test at every prime of the residual edge product

Write \(f,g,h\) for the faces opposite \(x,y,z\), and put
\[
 u_x=\gcd(x,D),\quad G=u_xu_yu_z,\quad W=D/G,\quad T=xyz/G.
\]
The \(u_i\) are pairwise coprime since a prime dividing three core lengths divides all four. Hence \(G=\gcd(D,xyz)\) and \(\gcd(W,T)=1\). A primitive perfect cuboid has odd body, one odd edge and two even edges. In this note \(T\) denotes the residual edge product, distinct from the signed rotation parameter in other files.

Choose any signs for the faces and put \(s=f+g+h\) with these signs. There are four sums up to overall negation. Both numbers
\[
 d^2=(D+f)(D+g)(D+h)/G,\qquad e^2=(D-f)(D-g)(D-h)/G
\]
are **integer squares**. Indeed, \((D\pm f)/u_x\) are squares for odd \(x\), twice squares for even \(x\), from the primitive triangle and the gcd of the shifts. There are two factors of 2. Take positive roots. Because \(f^2+g^2+h^2=2D^2\), expansion gives
\[
 de=T,\qquad d^2+e^2=W s^2,\qquad
               W s^2\pm 2T=(d\pm e)^2.                              \tag{1}
\]
This is also a direct way to recover \(W\) if four compatible factorizations of \(T\) are given. The gcd of the four signed face sums is 2. Any common odd prime divides every face and hence every edge. Two of the faces are odd, and the sums differ by twice an odd face. Consequently \(\gcd_\sigma(d_\sigma^2+e_\sigma^2)=4W\).

At **every odd prime dividing \(T\)** some \(s\) is a unit. Equation (1) forces \(W\) to be a square in \(\mathbb Q_p\). At **every prime dividing \(W\)** it forces both \(2T,-2T\) to be squares there. These conclusions are independent of the sizes of the prime factors. The first character also follows one edge at a time from the older cosine tests when the full allocation is supplied. Here it is recovered directly from the two rational inputs, without enumerating that allocation.

In the [two-parameter presentation](cuboid_cutoff_recovery.md), let \(R=ML,\ S=PQ,\ A=L^2-M^2,\ C=Q^2-P^2\). Then \(W=\operatorname{oddpart}\gcd(R,S)\). Any odd prime of either \(\gcd(R,C)\) or \(\gcd(S,A)\) divides \(T\), since these odd gcds are the corresponding edge residuals. Thus
\[
     \boxed{(W/p)=1\quad\text{at every odd prime of both cross-gcds}.}       \tag{2}
\]
This applies in particular when the two cancellations are both partial. The theoretical input is the exact integer gcd, including prime factors far from the two tested primes. Section 4 exhibits an obstruction missed by checking all three square equations locally at the same places.

## 2. What the four factorizations mean on the shared curve

Put \(N=\operatorname{sf}(xyzD/2)=\operatorname{sf}(WT/2)\). On \(E_N:Y^2=X^3-N^2X\), take \(S_0=(0,0)\) and the three points \(P_x,P_y,P_z\) of abscissas \(-Na,-Nb,-Nc\) for the [parameters \(a,b,c\)](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms). With positive ordinates, the following multiset equality holds for either \(\epsilon=\pm1\),
\[
 \left\{\frac{X(P_x+\epsilon P_y\pm P_z+S_0)}{N}\right\}
   = \left\{\frac{W(f+\epsilon g\pm h)^2}{2T}\right\}.                 \tag{3}
\]
The braces include both final signs. This identifies the sums on the shared curve with the **ordinary** signed faces. The earlier rotation work also uses signed faces of the reciprocal brick, which are different quantities.

For the calculation only, divide all lengths by \(D\) so \(x^2+y^2+z^2=1\). Use the abscissa \(X/N\), equivalently the model \(Y^2=X^3-X\) after scaling both coordinates over the reals. We have
\[
 a b+b c+c a=1,\quad(1-a^2)(1-b^2)=4abz^2,\quad
 z(1+c^2)=2c f g,\quad z(1-c^2)=2c x y.
\]
The ordinary chord rule and positive ordinates give the abscissa of \(P_x+P_y\) as
\[
 X_+=\frac{(a+b)(1-ab)-4abz}{(a-b)^2}=\frac{1+cz}{c+z}.
\]
For \(X_-\) replace \(z\) by \(-z\). Here \(a\ne b\) because equal edges are impossible and \(1/a-a=2yz/x\) cyclically. Also \(0<z<c\), since \(fg+xy<1\) by strict Cauchy on the distinct unit vectors \((f,x),(g,y)\). The translated point \(P_z+S_0\) has abscissa \(1/c\). The identity \(cX_+-1=-z(X_+-c)\) and its signed version ensure the next chord has nonzero denominator.

Given abscissas \(X,1/c\), the sum and product of the abscissas after adding and subtracting the points are
\[
 \frac{2(cX+1)(X-c)}{(cX-1)^2},\qquad
 \frac{(X+c)^2}{(cX-1)^2}.
\]
For \(X=X_+\) these reduce to \(2(1+fg)/(xyz)\) and \((fg+z^2)^2/(xyz)^2\). Hence the two roots are \((f+g\pm h)^2/(2xyz)\). For \(X_-\) replace \(z,fg,xy\) simultaneously by their negatives in the calculation. Restoring the scale gives (3). This proof uses only the chord rule and equations of the box.

A useful exact link is
\[
             \boxed{[(1+a)(1+b)(1+c)]=[W]}.                            \tag{4}
\]
Indeed the square class of \(X+N\) multiplies under the chords just used. Evaluate the line at \(-N\) and use its intersection cubic to see this directly. No abscissa used is \(-N\). The three original points contribute \([N(1-a)], [N(1-b)], [N(1-c)]\) and \(S_0\) contributes \([N]\). The resulting point has \(X+N=N(d+e)^2/(2T)\) by (1) and (3), of class \([W]\). Finally \(\prod(1-t^2)\) over \(a,b,c\) is square by the [three recovered square tests](cuboid_cutoff_recovery.md), so products of the plus and minus shifts have the same class. This proves (4) without the earlier dependence or rank restrictions.

## 3. What one or two flat rows force

The [residual identity](cuboid_shared_rank.md) gives \([t_i]=[W r_i/\epsilon_i]\) with \(W\) odd and coprime to \(r_i\). Thus one flat row forces \(W\) square. If an odd prime \(p\) divides no core length, the normalized faces \(F=f/D,\ H=g/D,\ J=h/D\) satisfy
\[
 F^2+H^2+J^2=2,\qquad 1-F^2,1-H^2,1-J^2\text{ nonzero squares}.
\]
Moreover \((1+F)(1+H)(1+J)=d^2/(W D^2)\). This must be a nonzero square if \(W\) is square. The Lean kernel enumerates the possible three face residues and finds no such triple for **17, 23, 43**. At **3, 5, 7, 11, 13, 19** the core cannot consist of units even without a condition on \(W\), as checked independently in the integer field script. This proves the first product above.

For two flat rows \(a,b\) use the [five nonzero square conditions](cuboid_cutoff_links.md#1-a-finite-calculation-on-the-three-linked-half-angles). With \(u=a+b,\ v=1-ab\), (4) adds a sixth,
\[
                        (1+a)(1+b)(u+v)u.
\]
At 53 the unit argument applies since \(53\equiv5\bmod8\) and a square \(a\) cannot have \(a^2=-1\). The sixth entry is \(u^2(1+a)(1+b)(1+c)\), a unit as well. The Lean kernel verifies that the six conditions are incompatible there. The earlier nine primes and these four give the second stated product. For each such \(p\) not dividing \(iD\), if \(p\) divides just one of \(j,k\) the corresponding valuation is even because the parameter is square and \(1/t_j-t_j=2ik/(jD)\). Otherwise both edges are divisible. Thus \(p^2\mid(iD)^2jk\).

## 4. A test that cannot be replaced by the local square checks on the two inputs

The [explicit control](cuboid_residual_control.py) produces a rational pair with the following properties.

* Both cross-cancellations are partial. The two valuation pairs are \((3,1)\) at \(p=1009\) and \(q=1033\), respectively.
* All three integer radicands of the reversible test and all six normalized squared lengths are local squares at all 168 primes through 997 **and at both additional primes**.
* The 8,801-bit odd gcd \(W\) is a square at the 168 earlier places. It fails (2) at both additional primes. This rules out the pair without testing the global square roots of the three enormous integers.

For reproducibility let \(r=8|q^5-p^7|\prod_{\ell\le997}\ell\) with the product over primes. Set \(k=8r|q^4-p^4r^2|,\ W=1+k^2,\ L=Wp^3,\ Q=Wq^3,\ M=L-qr^2,\ P=Q-pr^4\). The checks use exact integers, including equality of the gcd with \(W\). This is a control for a candidate test, not a nearly complete integer box. No assertion that the pair passes every other filter is needed.

## 5. Scope and reproduction

The [Lean module](../CuboidSignedResidual.lean) checks the shift expansions, sum and difference of squares, chord simplifications and finite obstructions. Valuations, normalization, chord law, the group interpretation and assembly of the argument remain written mathematics. The [independent program](cuboid_signed_residual.py) uses direct group arithmetic on integral residue fields for 5,400 signed unit triples and 21,600 sums, including 304 intermediate infinities and 528 final two-torsion occurrences. The signed samples are not claimed to be distinct global points. It also checks 392 shift factors from existing two-face controls.

A [differential harness](cuboid_residual_differential.cpp) compared the earlier binary elimination with direct placement and raw projective-line characters on 204 sampled first-pass positives, all eight common-content survivors and 1,200 synthetic inputs. The two methods agreed after 2,564,072 direct placement attempts. They share the good-prime matching code. This checks the binary elimination on these inputs only. No completed interval was rerun.

~~~sh
lake build CuboidSignedResidual
python cuboid_signed_residual.py
python cuboid_residual_control.py
g++ -std=c++20 -O3 -march=native -fopenmp -Wall cuboid_residual_differential.cpp -o residual_diff
./residual_diff
~~~

The shared class (4) and the test (2) apply even when all three rows are mismatches. With \(W=1\) they lose much of their force. The remaining issue is to force a failed character or a bound on a surviving denominator for arbitrary input, including the fully covered body and high-rank cases. None of the conclusions assumes the conditional height ceiling or gives a global count.
