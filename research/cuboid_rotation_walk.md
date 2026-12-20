# A rotation changes only one of four integer factors

**Direct application.** Using the four square denominators, the [two-triangle sieve](cuboid_direct_pair.md) excludes any pair of reduced denominator roots at most 60,000. It does not require successful rotations.

**Follow-up.** The [one-step forcing calculation](cuboid_rotation_forcing.md) identifies two or fewer independent square classes preserved throughout the walk and an elliptic-curve criterion for a successful move.

15 December 2026 · [Lean](../CuboidRotationWalk.lean) · [Independent arithmetic audit](cuboid_rotation_walk.py) · [Z840 receipt](cuboid_rotation_walk_receipt.txt)

**Main consequence for the proof search.** Start at a perfect box and try a rotation whose body becomes irrational. No chain using only the other three directions can ever restore a rational body. In particular **two distinct rotations cannot go from perfect to imperfect to perfect**. A first return through imperfect bricks must have length at least three and repeat the opening direction. This is independent of the height bound.

The same argument gives a sieve for paths of arbitrary length. It does **not** force a successful rotation. The [one-step forcing question](cuboid_companion_sieve.md) is still open. The new results below apply to arbitrary primitive Euler bricks, including those with nonsquare body sum.

## The four coordinates

Keep the edge and face signs and the original ordering throughout a path. Write \(N=x^2+y^2+z^2\), with opposite faces \(f,g,h\) satisfying \(x^2+f^2=y^2+g^2=z^2+h^2=N\). Use the four choices of signs up to global reversal, writing
\[
 T_i=\pm xf\pm yg\pm zh,\qquad R_i=N^2+4T_i^2.
\]
For direction \(i\), the [rotation](cuboid_rotations.md) sends each row \((x_j,f_j)\) to
\[
 (N x_j-2\sigma_j T_i f_j,\ N f_j+2\sigma_j T_i x_j)/g_i,
\]
where \(g_i>0\) is the gcd of all six raw coordinates. Let \(B_i=\sqrt{g_i}\), an integer. Define
\[
 K_i=\prod_{j\ne i} B_j,\quad C_i=\gcd(B_i,K_i),\quad
 Q_i=B_i/C_i,\quad M_i=K_i/C_i.
\]
The \(B_i\) need no factorization to compute. Equivalently, set \(H_i=\gcd(N,T_i)\). Then \(C_i^2=\prod_{j\ne i}\gcd(H_i,H_j)\), \(B_i=H_i/C_i\), \(Q_i=H_i/C_i^2\) and \(M_i=N/H_i\). In particular \(M_i\) is just the reduced denominator of \(T_i/N\).

Here is the exact update law. Primes and exponents are unrestricted.

1. \(\prod B_i=N\). The \(Q_i\) are pairwise coprime. For \(G=\gcd(x,f)\gcd(y,g)\gcd(z,h)\) we have \(N=G^2\prod Q_i\).
2. A move in direction \(i\) leaves **all** \(C_j\) fixed, and leaves \(B_j,Q_j,H_j\) fixed for \(j\ne i\). In particular \(G\) is fixed.
3. With \(u_i=T_i/H_i\), the coordinate that can change satisfies
\[
       \boxed{Q_i Q_i'=M_i^2+4u_i^2},\qquad
       \gcd(M_i,u_i)=1,\qquad T_i'/N'=-T_i/N.
\]
4. A square body is equivalent to all four \(Q_i\) being squares. It is also equivalent to **any two distinct** \(T_i/N\) having square reduced denominators. Indeed
\[
                 M_i=(G/C_i)^2\prod_{j\ne i}Q_j.
\]
The possibilities for the number of square denominators are 0, 1 and 4. This provides a forcing target using only reduced fractions. For a perfect input, after a move the denominator of its own fraction stays square. A second square denominator at that new vertex would force success.

### Proof of the update law

Only odd split primes can divide a primitive squared body, by parity and the three norm equations. Fix one such prime \(p=\pi\bar\pi\) and let \(e=v_p(N)\), allowing \(e=0\) so that primes appearing for the first time are covered. In the orientation of the chosen move, the three Gaussian rows \(W_j=f_j+\mathrm i\sigma_j x_j\) have exponents \(k_j=v_\pi(W_j)\) and \(e-k_j\). At most one row is interior. Otherwise two edges, hence all three, are divisible by \(p\).

For each direction let \(t\) be the sum of the two minimum exponents in that orientation. The [content computation](cuboid_rotations.md#exact-product-of-the-four-scale-factors) gives \(v_p(B_i)=t_i\). The four values are \(0,0,d,e-d\) in some order, \(0\le 2d\le e\). Here \(d\) is the contribution to \(v_p(G)\) from the possible interior row. Thus the four exponents of \(C_i\) are \(0,0,d,d\) in corresponding order and those of \(Q_i\) are \(0,0,0,e-2d\). This proves claim 1 and the formula for \(M_i\).

The split valuations of \(N+2\mathrm i T_i\) also give
\[
 v_p(H_i)=\min(e,2t_i)=t_i+\min(t_i,e-t_i).
\]
For \(2t_i<e\) both valuations are exactly \(2t_i\) by the trace. For \(2t_i\ge e\) both are at least \(e\). This proves the gcd formulas, including the balanced case.

**Why the unchosen coordinates stay fixed.** For example, for the different direction obtained by flipping row one, its exponent is
\[
        t_{\rm flip\,1}=\frac{|k_1-k_2|+|k_1-k_3|-|k_2-k_3|}{2}.
\]
This follows by taking the minimum exponents after replacing \(k_1\) by \(e-k_1\) and using the two extreme rows. Lean checks the cases in `distance_formula`. The chosen move multiplies every oriented row by the **same** Gaussian rational number \((N-2\mathrm i T_i)/g_i\). Thus all \(k_j\) undergo the same additive shift, preserving all distances. These three flips account for the three unchosen directions. The formula still applies to a primitive output with a different \(e'\).

For the chosen direction write \(t=t_i,\ k=e-t\). The sum \(k\) of the other three exponents stays fixed. If \(t<k\), the two multiplier valuations equal \(2t\) before dividing out the content, so \(e'=e\) and \(t'=t\). The same argument applies in reverse since the move is a projective involution. Hence either \(t=t'\) or both \(t,t'\ge k\). In either case \(\min(t,k)=\min(t',k)\), and also \(\min(t,j)=\min(t',j)\) for every \(j\le k\). This proves invariance of the \(C_i\) and the pairwise gcds of the \(B_i\). Their product formula \(\prod C_i=G^2\) proves invariance of \(G\).

Finally \(N=C_i^2 Q_i M_i,\ N'=C_i^2 Q_i'M_i,\ T_i=C_i^2 Q_i u_i\). Substitute in \(N'g_i^2=N R_i\) to obtain the exchange equation. The signed ratio reverses by the previous rotation identity. The perfect-body and denominator tests now follow by coprime factorization. This also identifies the four changing factors with the earlier [reciprocal semiperimeter factors](cuboid_signed_faces.md#four-gaussian-directions-recovered-directly-from-a-brick) by the same prime assignment. The proof above can use the \(H_i\) alone.

## Consequences for the existence problem

At any intermediate brick every nonsquare \(Q_i\) must be changed before a perfect endpoint. Thus an imperfect brick has at most one direction to a perfect neighbor. If two or more \(Q_i\) are nonsquares, it has no perfect neighbor.

Consider a path between two perfect vertices. At any cut where the prefix and suffix use disjoint sets of directions, every coordinate at the cut equals either its initial or its final value. Thus the cut vertex is perfect. This proves the opening claim, and more generally rules out a first return across **any** such cut. For each separate direction, the product of the radicands at all its occurrences on a perfect-to-perfect path must be square, by \(R_i=H_i^2 Q_i Q_i'\) and cancellation of the internal coordinates. For instance a three-letter reduced first return could only have form \(iji\). Its middle move must have square \(R_j\) even though the two intermediate bodies are irrational.

### Lower bounds for an entire increasing branch

Suppose \(k\) of the starting coordinates are nonsquares. To bound the first possible perfect descendant, try each of the at most \(k!\) orders of their first appearances. Start at \(L=N\) and, using the **original** \(B_i\), update at those appearances by
\[
         L\ \longleftarrow\ \max\{L+1,\ \lfloor L^3/B_i^4\rfloor+1\}.
\]
Take the minimum over orders. This bounds the squared body from below for every strictly increasing path, however many other moves intervene. Indeed the chosen content has not changed before its first use, and \(N' > N^3/g_i^2\) for nondegenerate inputs. By [path growth](cuboid_rotations.md#why-longer-paths-help-and-a-limit-on-any-fixed-list-of-rotations) one increasing first step ensures growth along the entire reduced continuation.

If three directions are required and \(w\) is the remaining original content, then \(N_{\rm final}>N^3w^2\). Multiply the three first-visit inequalities, use that their first two output heights are at least \(N\), and that the product of the four original contents is \(N^2\). If all four are required, applying the fourth inequality gives
\[
 N_{\rm final}>N^9w^4\quad\text{where }w\text{ is the last first-visited content}.
\]
These inequalities are checked by `three_required` and `four_required`. For the brick \((1008,1100,1155)\) the four factors are \(181,13,89,17\). The order test gives **\(D>5.24\times10^{98}\)** for any perfect descendant on a strictly increasing path from it. It does not impose this bound on other components or smaller ancestors. For a hypothetical common bound \(B\) on primitive body lengths, every four-defect vertex with \(N^9\min g_i^4\ge B^2\) has its entire increasing descendant set excluded.

## Alternating two directions

There is an additional limitation on trying to force a return by alternating a fixed pair. Orient the moves as \(+++\) and \(-++\) by signing and permuting the input. Use
\[
 c=(gh+yz)/N,\quad V=(gh-yz)/N,\quad W=(yh+zg)/N,\quad
 t=(xf+yg+zh)/N,\quad s=(-xf+yg+zh)/N .
\]
The two moves preserve \(c\), the normalized dot product of the two rows on which they agree. Also \(0<|c|<1\). Indeed \(cV=x^2/N>0\), and equality in the dot-product bound makes the two edges equal up to sign. The complementary sine \((yh-zg)/N\) is rational, excluding \(c=\pm1/2\).

The two normalized sums satisfy
\[
 ts=c^2-x^2/N,\qquad t+s=2cW,\qquad V^2+W^2=1.
\]
After a move in the first direction the new pair is
\[
       t'=-t,\qquad s'=s+\frac{2t(1-4c^2)}{1+4t^2}.
\]
The other move is symmetric. Consequently consecutive signed values taken just before the alternating moves satisfy \(t_{n+1}+t_{n-1}=2(1-4c^2)t_n/(1+4t_n^2)\). Consecutive square denominators correspond exactly to a perfect intervening brick. Forcing an adjacent third square denominator on a growing side would force a larger perfect box. The recurrence alone has not been shown to do this.

### A finiteness result for each of the two changing coordinates

**Theorem.** On an infinite increasing alternating path, either active coordinate \(Q_i\) takes any prescribed rational square class only finitely many times. The same is true of the successive radicands \(R_i\). Thus after a finite, potentially unknown position, neither active coordinate is a square and no step preserves the square class of the body sum. This conclusion uses Faltings' theorem, independently of the newer global cutoff inputs.

For fixed \(c\) the normalized value \(t\) lies on
\[
 Y^2=F(t)=c^2-(t^2-c^2)^2,\qquad Y=c(2tV-W).
\]
The four roots are distinct since \(c\ne0,\pm1\). A given rational \(t\) gives finitely many primitive bricks. In fact
\[
 c^2(1+4t^2)V^2-2c(t^2+c^2)V+(t^2-c^2)^2=0.
\]
Then \(x^2/N=cV,\ (y^2+z^2)/N=1-cV,\ yz/N=(c-V)/2\) determine the edge ratios up to finitely many choices. Primitivity removes the free scale.

* **Radicand class.** If \(1+4t^2=\delta r^2\) for a fixed class representative \(\delta\), then \((\delta rY)^2=\delta(1+4t^2)F(t)\). The sextic has six distinct roots. A shared root would force \(4c^2=1\), already excluded. This gives a genus-two curve.
* **Denominator class.** Choose a number field \(K\) splitting \(F\), with roots \(\alpha_1,\ldots,\alpha_4\). Fix the rational square class of the reduced denominator of \(t\). Outside a finite set of primes of \(K\), the roots are integral with unit differences, and every negative valuation of \(t\) is even. At such a place with \(t\) integral, at most one factor \(t-\alpha_j\) has positive valuation, and that valuation is even since the product is a square up to sign. For nonintegral \(t\) all four valuations equal that of \(t\). Ignore the finitely many roots themselves. Thus \(t-\alpha_1\) belongs to finitely many square classes in \(K\). This follows from finiteness of the ideal class group and finite generation of the units outside a fixed finite set, as in [the weak Mordell–Weil descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=8). More explicitly the ideal of \(t-\alpha_1\) outside that set is a square. Its square root ideal represents a class of order dividing two. Choosing one representative for each such class leaves just a unit modulo squares.
* Write \(t=\alpha_1+\delta u^2\) for one of these finitely many \(\delta\). Then
\[
       (Y/u)^2=-\delta\prod_{j=2}^4(\alpha_1-\alpha_j+\delta u^2).
\]
Again the six roots are distinct and the curve has genus two. [Faltings' theorem over number fields](https://math.mit.edu/~roed/courses/18.782/LectureNotes33.pdf#page=1) gives finitely many \(t\) in each case. Along an alternating path \(M_i=(G/C_i)^2\prod_{j\ne i}Q_j\) has square class equal to the other active factor times a fixed class. Apply the argument to both signed sums. Strict height growth prevents repetition of any primitive vertex.

In particular **no fixed finite set of primes can account for the odd valuations of all subsequent radicands** even along one alternating ray. This does not imply that each step brings in a previously unseen prime. Nor does finiteness exclude a short return.

## Verification

The full Z840 Lean build passed with the new target. Lean checks the exponent-distance identities and their invariance under a common shift, the overlap argument using reversibility, the exchange algebra, the square and denominator tests under the stated coprimality inputs, the path and cutoff deductions, and the alternating identities. The Gaussian interpretation of the exponents and the Faltings and descent arguments are mathematical proofs outside the Lean kernel.

The Python audit forms the four factors by integer gcds and checks them against the reciprocal semiperimeters. It generates all 65 primitive Euler bricks of longest edge at most 100,000, then tests signed reduced paths through depth four, stopping at degenerate endpoints. There were 10,127 steps, 30,381 quartic and recurrence checks and 10,185 nondegenerate semiperimeter comparisons including seeds and repeated vertices. No tested step preserved the body square class. The computations are checks of the identities and give no statistical inference about perfect points.

~~~sh
lake build
python research/cuboid_rotation_walk.py 100000 4
~~~

**Next proof target.** A two-step detour cannot supply the missing growth. For a shortest nontrivial return behind a failed first move, test the repeated-letter condition together with the signed recurrence. For a direct step the remaining question is whether the four starting square denominators and the six interlinked values of \(c\) force any second square denominator after a growing move. A proof excluding successful pairs would still go in the wrong direction.
