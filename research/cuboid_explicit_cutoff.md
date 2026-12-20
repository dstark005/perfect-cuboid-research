# One explicit cutoff for all primitive cuboids

**16 December update.** The [length-twelve argument](cuboid_witt_bound.md) uses Asiryan's revised preprint and gives a smaller conditional global ceiling, including for three independent pairs. The six-level ceiling here is retained for the earlier surface and exceptional-curve construction.

15 December 2026 · Research note and verification record

**Conditional search improvement.** The [degree-sensitive curve search](cuboid_curve_cover.md) uses the equations in the surface exception and the smaller degrees of their factors to cover the entire range in at most \(U^{24/L}\) candidate trials. It preserves the hypotheses of this note. It still requires primes too large for a direct computation.

**Follow-up on emptiness.** The [rotation argument and Z840 scan](cuboid_rotations.md) use a largest hypothetical box to derive restrictions on all four transformed bodies. A separate search excludes every primitive diagonal \(m p^e\) with \(m\le10^8\), for any prime and positive exponent. Existence remains open.

**Result, subject to the geometric and height inputs below.** Start with the integer \(590490000000000000001\) and replace it by \(2\) raised to that integer, six times. Every primitive perfect cuboid has body diagonal strictly below the resulting number. The more precise integer \(U\) below also suffices. Neither statement asserts that there is a cuboid. **Emptiness is unresolved.**

The construction adapts [Lawrence Sarsam, §§2–7](https://hexagonmath.org/pdf/2612.01758v1). Starting from his three charts, I reduce the number of algebra generators from seven to six, change two deleted conic parameters, bound the degree of a relevant plane factor by the degree of the curve, and count edge denominators with multiplicity. His six-level starting value is \(10^{21}+1\). [Valery Asiryan](https://arxiv.org/abs/2612.17510) gives another conditional bound. All these numbers are far too large for a search. Writing just the first power of two here as an uncompressed binary integer already takes over 73 decimal exabytes.

## Exact integer to be used as the inclusive ceiling

Write \(T_0(n)=n\), \(T_{i+1}(n)=2^{T_i(n)}\). Define

\[
\begin{aligned}
 n&=10^{16}9^5=590490000000000000000,\qquad L=T_5(n),\qquad \delta=16L,\\
 R&=\binom{L+10}{6},\qquad A_0=R(R+2L+\delta^2+20),\\
 W&=A_0+(A_0+3)R(R+2)+4,\\
 M&=(15\delta)^{2\cdot10^9}(1+W)+(15\delta)^{4\cdot10^{16}},\\
 H&=\max\{W,M,2R(W+6R+10)\},\qquad S=32L^2,\\
 U&=\left\lfloor\sqrt{3^{\max\{2S,3H\}}}\right\rfloor .
\end{aligned}
\]

The claim is \(D\le U<T_6(n+1)\). It covers all primitive positive integral boxes without restrictions on primes, factorization or aspect ratio. Scaling any solution down to a primitive one preserves integrality of the diagonals. The integer \(U\) is a sufficient ceiling. The least nonnegative ceiling is zero exactly in the empty case, and its value is unknown.

## Inputs and the exact boundary of the formal proof

Use hypotheses V, M and S in [Sarsam, §2 and Appendix A](https://hexagonmath.org/pdf/2612.01758v1#page=2). The letters in that paper refer to theorems and are separate from the numerical variables above.

* V is the explicit bounded-degree Vojta inequality, including its particular exceptional locus and local modulus. The [MIT copy of the statement](https://math.mit.edu/~drew/alpoge-anon-claude/project-06/logs/VojtaConjecture.lean) gives the relevant definitions in lines 218–239 and 274–345. Take the first part of VojtaConjecture.Statement, the first inequality, degree one, base and point field \(\mathbb Q\), empty boundary, empty set of places, \(\epsilon=1/2\), and big divisor equal to the specified canonical divisor.
* M is [EffectiveMordell.Statement and its JointStatement form](https://math.mit.edu/~drew/alpoge-anon-claude/project-03/logs/EffectiveMordell.lean), with field degree one and discriminant one. Both affine coordinates are bounded, even at singular zeros. The first function must be transcendental, and the two functions must generate the function field of a smooth projective model of genus at least two. This explains the projection and vertical-line cases below.
* S is the low-genus containment of [Shuma Sato, Theorem 2](https://hexagonmath.org/pdf/2612.00964v1#page=2). Every geometric curve through a strict positive rational point has genus at least two. A coordinate cannot vanish, an equality of absolute edge lengths would require a rational square root of two, and a nonzero real edge cannot be an imaginary multiple of the body diagonal. The classification is a recent preprint and remains an external mathematical input.

**What changed since the conditional papers.** [Andrew Sutherland's verification](https://math.mit.edu/~drew/alpoge-anon-claude/) reports receiving the proof sources on 12 December. The two statement files match the SHA-256 digests in Sarsam's Appendix A. The placeholder at the end of each statement file is excluded from the proof checks. [Project 06](https://math.mit.edu/~drew/alpoge-anon-claude/project-06/index.html#VojtaConjectureProved) and [project 03](https://math.mit.edu/~drew/alpoge-anon-claude/project-03/index.html#EffectiveMordellProved) report the challenge-to-solution comparisons. On the Z840 I checked the uncompressed solution hashes, replayed both proof exports with Nanoda allowing just the three standard axioms, and printed the target types. The checker accepted 187,654 and 169,975 declarations respectively. The bundled con-leche separately accepted the plane export and exhausted its step budget on the surface export. MIT records the same limit and successful checks with other kernels.

[The local Lean module](../CuboidExplicitCutoff.lean) proves the recovery identity, the signed direction check, the denominator result, the bound and finite-search equivalence from the explicit height alternative, and the numerical tower comparison. The project builds without a proof placeholder in this argument. The geometric application below is a mathematical argument. In particular, **HeightAlternative remains a premise of the Lean theorem**. The external proof replays do not prove that premise by themselves.

## A three-chart cover with six generators per chart

Here use Sarsam's notation. The edges are \(a,b,d\), the body is \(c=D\), and \(p^2=b^2+d^2,\ q^2=a^2+d^2,\ r^2=a^2+b^2\). Work on the resolution obtained by blowing up the 48 nodes of the degree-16 complete intersection. The canonical class pulls back the hyperplane class by adjunction and the zero discrepancy of these ordinary double points. Use the divisor \(c=0\) and sections \(1,a/c,d/c\).

In each row the nonzero denominator is \(h\). The symbols \(u,v,w,P,Q\) in the table name coordinates to **divide by \(h\)**. Put \(C=c/h\). The final column is a fractional linear coordinate change on the direction conic.

| \(h\) | \(u,v,w,P,Q\) before division | deleted \(t\) | \(t=n_h(z)/m_h(z)\) |
|---|---|---|---|
| \(r\) | \(a,b,d,p,q\) | \(-3\) | \((-3z-1)/(z-1)\) |
| \(q\) | \(a,d,b,p,r\) | \(-1/2\) | \((z-1)/(-2z)\) |
| \(p\) | \(b,d,a,q,r\) | \(\infty\) | \(z\) |

The direction is
\[
 [uv:wC:PQ]=[1-t^2:2t:1+t^2].
\]
On the chart downstairs the three products generate the reduced node ideal. At each node in the chart they are the three vanishing coordinates times units. Thus the blowup is the closed graph in the product with the conic. This is the graph construction of [Sarsam, Lemma 3](https://hexagonmath.org/pdf/2612.01758v1#page=6). Deleting one conic point leaves a closed subscheme of an affine product with the \(z\)-line. Every positive point has all face coordinates nonzero and positive finite \(t\) in each row.

**Coverage over the algebraic closure.** At least one face coordinate is nonzero. Away from nodes, if all faces are nonzero and the \(p\)-row misses a point, then \(ac=0\). This forces the first or second direction coordinate in the \(r\)-row to vanish, impossible at its deleted direction. If a face vanishes, every available row has last direction coordinate zero. Either available \(r\) or \(q\) then works. If only \(p\) is available, \(q=r=0\) gives \(b^2=d^2=c^2=-a^2\ne0\), so \(ac\ne0\).

At a node use linear parts of the three products on the exceptional conic. Exactly two rows are available. If \(p\) is available and misses the direction, the tangent coordinate of the vanishing member of \(a,c\) is zero. The other available row uses that tangent coordinate in its first or second entry, so it works. If \(p=0\), write \(s_r,s_q\) for the ratios of first to second entries. Simultaneous failure would give \(s_r=4/3,\ s_q=-3/4\), both finite and nonzero. When \(b=d=0\), the leading products give \(s_rs_q=a^2/c^2=1\). When \(a=c=0\), they give \(s_r/s_q=b^2/d^2=-1\). The deleted ratios have product \(-1\) and sum \(7/12\), contradicting both alternatives. Squaring would lose the essential sign in the first case.

**Recovery.** The equations are \(v^2=1-u^2,\ C^2=1+w^2,\ P^2=v^2+w^2,\ Q^2=u^2+w^2\). Keep only
\[
 u,\ w,\ A=v+C,\ B=v+P,\ E=v+Q,\ z.
\]
Indeed
\[
 2v=2A(A^2-u^2-w^2)-B(B^2-w^2)-E(E^2+1-2u^2-w^2)
       -4(1-u^2)(2A-B-E).
\]
Division by the constant two is allowed over \(\mathbb Q\). Subtraction recovers the other three coordinates, even at points where the sums vanish. This proves generation of the full affine algebra. None of these functions vanishes identically. In particular \(z\) varies on the direction conic. The atlas size contribution is \(2+6=8\).

## Size and height checks

Use \(x=a/r,\ y=d/r\) as independent coordinates in the first chart. The seven squares divided by \(r^2\), in order \(a,b,d,c,p,q,r\), are
\[
 (U_a,U_b,U_d,U_c,U_p,U_q,U_r)
 =(x^2,1-x^2,y^2,1+y^2,1-x^2+y^2,x^2+y^2,1).
\]
Independence follows by projecting to the plane of squared coordinates. The first affine chart generates the function field. As in the residue computation of [Sarsam, §3](https://hexagonmath.org/pdf/2612.01758v1#page=5), a form with the chosen divisor is \(dx\wedge dy/((b/r)(p/r)(q/r))\), up to a nonzero scalar. Its coefficient satisfies \(U_b U_p U_q Z^2-1=0\). The two nonconstant sections are algebraically independent by squaring, hence their monomials show bigness. Use \(c/h\) as local equation for both copies of the canonical divisor and 1 for the empty boundary.

Here \(U_j\) uses the **original label** of an entry in the table. For \(j/h\) use \(U_hZ^2-U_j\). For \((v_{\rm orig}+j)/h\) use
\[
 (U_h Z^2-U_{v_{\rm orig}}-U_j)^2-4U_{v_{\rm orig}}U_j.
\]
For the inverse stereographic coordinate \(z\), use
\[
 U_{w_{\rm orig}}U_c(m_h^2-n_h^2)^2
      -4U_{u_{\rm orig}}U_{v_{\rm orig}} n_h^2 m_h^2.
\]
All these are nonzero integer polynomials after clearing content. [Exact expansion](cuboid_chart_audit.py) gives maximum total degree 8. The three parameter polynomials have primitive coefficient one-norms 184, 148 and 12. The other polynomials have norms at most 28. Thus \(g=8\) meets the degree and \(2^g\) coefficient restrictions simultaneously.

For a place \(\nu\) use \(\lambda_\nu=\log\max_j|s_j/c|_\nu\) off \(c=0\) for the seven homogeneous lengths \(s_j\). Then \(\lambda_\nu+\log |c/h|_\nu=\log\max_j |s_j/h|_\nu\ge0\). If the generators are bounded by \(b_\nu(m)=\max(|m|_\nu,|m|_\nu^{-1})\), then \(u,w\) are so bounded. Every missing coordinate has square a signed sum of at most three terms from \(1,u^2,w^2\). The nonarchimedean bound for its absolute value is \(b_\nu(m)\). At a real place it is at most \(\sqrt3 b_\nu(m)\), and at a complex place with squared modulus at most \(3 b_\nu(m)\). Consequently \(b_\nu(3m)\) works simultaneously. This argument avoids any division by two in the local estimates. The primitive height equals \(\log D\) by the product formula.

For \(g=8\) the second size bound in V is \(T_5(2\cdot10^{15}\cdot10^5+1)<L\). Use modulus \(3(L!)\) and exceptional degree \(L\). Away from the exceptional equations, V gives
\[
 \log D\le 2L+17\log(3(L!))+4\log 2\le32L^2,
\]
where \(\log L!\le L\log L\) and \(L>240\) suffice. The positive point is in all charts, off the divisor, and the first section is 1. Thus the sole remaining possibility is a nonzero integer polynomial \(F(x,y)\) of degree at most \(L\) and coefficient one-norm at most \(2^L\) vanishing at the point.

## Why all exceptional equations have the same ceiling

Homogenize \(F\) as \(r^e F(a/r,d/r)\) for \(1\le e\le L\). It cuts a pure curve of degree \(16e\) by independence and the complete intersection property. The bound \(2^{2L}\) on its norm used by Sarsam still holds. For each edge \(s\) project to \((t,v)=(s/c,\ell/c)\). Apply [Sarsam, Lemmas 6–8 and Proposition 9](https://hexagonmath.org/pdf/2612.01758v1#page=9). These arguments apply unchanged to this homogeneous cut. In detail,

1. An integer linear form \(\ell\) with coefficients between 0 and \(\delta^2+\delta+1\) separates the points of the generic fibres on varying components, is nonconstant on constant components, and avoids the base points \(s=c=0\) on the surface. The bad linear conditions number at most \(\binom{\delta}{2}+\delta+16\), smaller than the grid side length. On varying components the projection is birational by separability.
2. A nonzero maximal minor of the degree \(e+4\) elimination matrix has degree at most \(R\) and norm at most \(2^{A_0}\). Its vanishing includes all affine images. The substitution \(v=t^{R+1}\) separates monomials of degree at most \(R\). The resulting univariate root bound gives coefficient magnitude at most \(2^W\) for a primitive representative of any rational irreducible factor.
3. A constant rational first coordinate gives a vertical linear factor and height at most \(W\). For a rational factor that splits geometrically, a rational zero is on every conjugate factor. The nonzero resultant with the derivative in \(v\) bounds the height by \(2R(W+6R+10)\), also when the specialized degree drops.
4. In the absolutely irreducible varying case, the chosen plane factor defines the image curve itself. Its degree is at most \(16e\). Indeed the projection has no base point on the component, and a general target line pulls back to a hyperplane section of it. Thus one can use \(\delta=16L\) in M, while retaining \(R\) for the determinant and resultant. The component contains a positive rational point, so S gives genus at least two. Birationality preserves geometric genus, and M bounds the height by \(M\), even at a singular image point.

This proves the same inequality \(\log \operatorname{den}(s/c)\le H\) for each edge at every exceptional point. No enumeration or choice of an exceptional curve is required. Together with the surface estimate this is exactly the premise HeightAlternative of the local Lean proof.

### How much of the low-genus classification is needed?

There is a weaker substitute for S. It suffices that **no real geometrically irreducible curve of genus at most one has a smooth positive rational point on the surface**. The [earlier positive-chamber argument](cuboid_positive_curves.md) aims at precisely this statement, using the geodesic equality case of the genus bound. The following reduction avoids needing the full enumeration of complex geodesics if that argument is accepted.

In case 4 consider a component through the positive point with varying first coordinate. Distinct geometric components with varying first coordinate have distinct projected image curves. Otherwise over a general \(t\) the same image point would have two preimages, contradicting separation across the entire generic fibre in step 1. Intersections of distinct source curves are finite and hence absent from that fibre. An absolutely irreducible rational plane factor is fixed by complex conjugation, so its unique source component is real. The projective map of that reduced integral component to the image is finite and birational. Indeed it is proper, and a nonconstant map of integral curves has finite fibres. Over the smooth locus of the image it is an isomorphism, by integral closedness of the local rings there.

Consequently a singular source point must project to a singular plane point. At that image the plane polynomial and its derivative in \(v\) vanish. The same resultant as in step 3 applies, since the polynomial is irreducible and has positive \(v\)-degree in characteristic zero. If the plane image point is smooth, the source point is smooth, so the weaker real statement gives genus at least two and M applies. This covers the possible singular low-genus points with the existing \(H\). It uses no estimate for the heights of singular points on a resolution. The weaker geometric statement itself also lies outside the local Lean formalization.

## Recovering the primitive body and testing emptiness

Let \(q_x,q_y,q_z\) be the three reduced denominators of the edge-to-body ratios in the Lean notation. For every prime dividing \(D\), at least two edges are units at that prime. Otherwise the sphere equation forces the third to be divisible too, violating primitivity. Hence
\[
 D^2\mid q_x q_y q_z.
\]
The Lean proof gives a separate integral identity using the cube of a Bézout combination. In the exceptional case this gives \(2\log D\le3H\). In the other case \(2\log D\le2S\). Since \(\log 3\ge1\), the ceiling \(U\) follows. The Lean comparison bounds \(2\max(2S,3H)\) by \(L^{10^{17}}\), then proves that increasing the seed by one dominates that power. These integer comparisons involve no numerical evaluation of a tower.

**Search result.** The [C++ program](cuboid_body_scan.cpp) exhausted \(1\le D\le100\,000\,000\) on the Z840. It found zero solutions in 7,618,315 nonempty groups containing 43,524,515 right-triangle pairs. There were 40,642,793 face targets in groups large enough to test. The 1,073 nonempty admissible groups through 10,000 were cross-checked by direct integer enumeration. This is a regression test below [larger reported searches](https://amral.evemisslab.com/en/perfect-cuboid/papers/search-to-1e12/). It does not establish a new search record.

The primitive body is odd by reducing the sphere equation modulo four, and there is exactly one odd edge by the face equations. A prime \(3\bmod4\) dividing the body would divide every edge, by applying the sum-of-two-squares obstruction to each edge and its opposite face. For each allowed body the program uses Euclid's parametrization and all allowed scale factors to generate the complete set of pairs (even leg, odd leg). Given an odd edge \(x\) its partner is the opposite even face \(c\). The two other edges must be distinct even legs \(y,z\) in this group with \(y^2+z^2=c^2\). They are smaller than \(c\), so three different entries are necessary. A sorted two-pointer scan decides this last equation. The opposite partners then supply both remaining faces. This is an exact finite prefix implementation with a 32-bit input guard. It cannot run to \(U\).

## Reproduction

See the [Z840 receipt](cuboid_cutoff_receipt.txt) for the source hashes, declaration counts, target types and scan totals. The first command uses the pinned local Lean toolchain. The external replay uses Python 3.10+, zstd and the Nanoda binary from Lean 4.36.0 on PATH, with about 8 GiB of cache space. The chart audit uses SymPy.

~~~sh
lake build
python research/replay_cutoff.py --cache /path/to/export-cache --jobs 16
python research/cuboid_chart_audit.py
g++ -std=c++17 -O3 research/cuboid_body_scan.cpp -o cuboid_body_scan
./cuboid_body_scan 100000000
~~~

**Remaining question.** No candidate above the tested range is eliminated merely because \(U\) is explicit. The highest-value next step for emptiness is an argument accounting for every admissible common hypotenuse in bulk. Fixed congruence tests have [known limitations in this workspace](cuboid_local_density.md). Improving the coefficient inside a six-level tower alone cannot make enumeration viable.
