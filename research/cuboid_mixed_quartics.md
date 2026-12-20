# Every reduced edge denominator must exceed 100,000

**Follow-up.** The [torsion analysis of all 70 projections](cuboid_projection_ranks.md) removes the height condition in §4 for a hypothetical perfect cuboid. The new argument is computer-assisted and still needs independent review.

16 December 2026 · [Z840 verification record](cuboid_mixed_receipt.txt) · [Lean identities](../CuboidMixedQuartics.lean) · [Replay](cuboid_mixed_certify.py) · [Independent checks](cuboid_mixed_audit.py)

**Computer-assisted result for review.** Write \(A/B=x/D\) in lowest terms for any edge of a perfect cuboid with body diagonal \(D\). The exclusions below give \(B>100000\) on **each** edge. They cover every common scale \(w=\gcd(x,D)\), even if the other two reduced denominators are arbitrarily large. This removes all [2,374 previously surviving ratios](cuboid_cosine_ranks.md) in the interval, including all 261 with an earlier first-curve rank lower bound of three. A separate pass over the other 29,464 rows gave a proof route independent of every older rank cutoff. It uses the archived integer mismatch sieve, new allocation tables, and fresh elliptic-curve calculations.

This is a **lower** bound. In increasing order the three denominator bounds are now \(100000,\ 2080083,\ 40000000\), all strict. The [middle bound](cuboid_joint_ranks.md#4-joining-all-three-denominators) and [largest bound](cuboid_cosine_sieve.md) are earlier results with their own inputs. No new upper bound valid for all cuboids follows. The plausible objective is now quite precise. Proving **one** denominator must be at most 100,000 would suffice for nonexistence. Alternatively it would suffice to bound one compulsory class mismatch by 40 million.

## 1. Input and coverage

Use the [integer derivation](cuboid_cosine_sieve.md#2-an-explicit-pair-on-a-fourth-elliptic-curve). The edges are \(x,y,z\) and \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Put \(s/t=(D+k)/(x+g)\) in lowest terms with \(s>t>0\). Set
\[
 S=As-Bt,\qquad T=Bs+At,\qquad
 (L_0,\dots,L_7)=(s,t,s+t,s-t,S,T,S+T,S-T).
\]
All entries are nonzero. Their signs are \(+,+,+,+,-,+,+,-\). The two blocks have the same product class \(m=[(gk+yz)/D^2]\), where brackets denote rational square class. The [earlier first interval](cuboid_cosine_receipt.txt) excluded every \(m\ne [AB]\) through \(10^6\). Only its part through \(10^5\) is needed here. In particular no exceptional-row certificate above that range enters the new minimum. The restriction to \(m\mid AB\) and the exclusions of classes 1 and 2 are as in [the input argument](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case).

Every ratio has \(B^2-A^2\) square. Euclid's formula in both leg orders gives 31,838 choices. For \(m=[AB]\), write \(e=\gcd(S,T)\), so \(e\mid M=A^2+B^2\). The two *primitive* blocks have all odd class factors among the odd divisors of \(m\). Each such prime goes to exactly one position per block. At a prime of \(B\) the position is unchanged, and at a prime of \(A\) the two coordinates and the two sum/difference positions are interchanged. This follows by reducing the rotation modulo the prime. Include the possible valuation parities at 2 and multiply all four second-block classes by the same representative of \([e]\). These are the classes of the raw forms used here.

The [first writer](cuboid_mixed_allocations.cpp) divides the work into two disjoint parts using the old table. The [second program](cuboid_mixed_cover.cpp) uses neither its source nor any old rank table. It factors \(AB\) directly, derives allowed dyadic patterns from primitive pairs modulo 8 with both valuation parities allowed on zero residues, and constructs the local tests with positive magnitudes and the other projective coordinate. At odd \(A\), \(v_2(M)=1\), \(e\) is even exactly for two odd first coordinates, and the two primitive pairs have opposite parity patterns. At even \(A\) all combinations consistent with the block class are allowed. The odd-prime tests run through 997 away from \(BmM\). One zero entry permits either character, and a change of projective scale changes all characters together. Both programs gave the **same 66,636 signed assignments** after sorting. This is a superset of the realizable assignments.

## 2. Seventy projections for a single assignment

Choose any four different forms. Relabel them \(L_0,L_1,L_2,L_3\) in this paragraph only. Write \(L_i=a_i s+b_i t\) and \(d_{ij}=a_i b_j-a_j b_i\). The original eight lines have distinct roots for \(0<A<B\). Let \(K\) represent the product of the four known signed classes. A box gives a rational solution
\[
 y_0^2=K L_0 L_1 L_2 L_3,\qquad y_0\ne0.
\]
The determinant identity \(d_{01}L_j=d_{j1}L_0+d_{0j}L_1\) gives
\[
 X=K d_{02}d_{03} L_1/L_0,\quad
 r=-K d_{21}d_{03},\quad s_*=-K d_{31}d_{02},\quad
 Y=K d_{01}d_{02}d_{03}y_0/L_0^2,
 \qquad Y^2=X(X-r)(X-s_*).
\]
Thus each of the 70 choices has to support a rational point with nonzero ordinate. Different choices can give isomorphic curves. If just one has rank zero and torsion order four, its only rational points are infinity and the three roots. That excludes the assignment at **every** scale.

For verification translate the smallest root to zero and divide the other two differences by a common square, with the corresponding cube scaling of the ordinate. The verifier recomputes the determinants from the original coefficient pairs and the **unreduced** product of the signed entries. It checks that both differences were divided by the same exact square.

Sometimes a degree-two quotient gives the stronger descent bound. Translate a root to zero, giving \(Y^2=X(X^2+uX+v)\). The map
\[
 (X,Y)\longmapsto (X+u+v/X,\ Y(1-v/X^2))
\]
lands on \(Y'^2=X'(X'^2-2uX'+u^2-4v)\). This is a nonconstant rational map with finite fibers, extending to an isogeny. Finiteness on the quotient suffices. The torsion check always uses the **original** curve. The [PARI documentation](https://pari.math.u-bordeaux.fr/dochtml/html/Elliptic_curves.html#ellrank) explains the unconditional upper endpoint from descent and the Cassels pairing. Only an upper endpoint of zero was accepted. Neither an unsuccessful point search nor a root number certifies rank zero.

## 3. Resolving the last 36 ratios by a second change of coordinates

After the first projection, 74 assignments remained. Two at \(256/16385\) have first-block classes \((1,16385,2,2)\) and \((1,1,16385,1)\). In the former, \(t=0\bmod5\), so \(s+t=s\) is a nonzero square modulo 5 of class 2, impossible. In the latter \(s+t=0\bmod5\), hence \(s-t=2s\) gives the same contradiction. Primitivity ensures \(s\) is a unit.

The other 72 are the two orientations of a flat class on 36 rows. Equality of classes with a degenerate point does not imply degeneracy. Up to individual rational squares the two vectors are
\[
 (1,1,2,2AB,A-B,A+B,2A,-2B),
 \qquad (B,A,A+B,B-A,-ABM,M,M,-M).
\]
Interchanging \(y,z\) replaces \(s:t\) by \((T-S):(T+S)\). In the second orientation both new coordinates have class \(M\), so their ratio is square and the two coprime positive coordinates are squares. The divisor removed in reducing the pair consequently has class \(M\). Before this division the new sum and difference are \(2T,-2S\) and the rotated coordinates are \(M(t-s),M(t+s)\). This gives exactly the first vector. Hence only that vector needs further treatment.

Put \(z_0=s-t>0\), and for each \(h\ne3\) let \(\rho_h=a_h/(a_h+b_h)\). All seven quantities \(t+\rho_h z_0=L_h/L_h(1,1)\) are positive rational squares. Also \([z_0]=[2AB]\). Pick \(i,j\) with \(\Delta=\rho_i-\rho_j>0\) and write the two quantities as \(c u^2,c v^2\) with \(c\) a positive rational square, \(u>v>0\) coprime integers. Then
\[
 [(u-v)(u+v)]=[2AB\Delta],\qquad
 \frac{t+\rho_h z_0}{c}
    =\frac{\rho_h-\rho_j}{\Delta}u^2+
     \frac{\rho_i-\rho_h}{\Delta}v^2.
\]
Express the right side as \((a u^2+b v^2)/(a+b)\) with coprime signed coefficients and \(a+b>0\). Choose one index \(H\) for which the coefficients are opposite signed squares. Its numerator factors into two positive linear forms, with coefficients of magnitudes \(p,q\). The four linear forms are \(u-v,u+v\) and these two factors. The four remaining quadratic numerators each have class \([a+b]\).

Let \(C,D_0\) be the positive squarefree representatives of \(2AB\Delta\) and of the split denominator. The first factor class divides \(\operatorname{rad}(2C)\) since the gcd of \(u-v,u+v\) divides 2. The third divides \(\operatorname{rad}(2pqD_0)\) since a common prime of the split factors divides \(2pq\) by primitivity. The partners are then determined in square classes. At the odd primes through 113 the test enumerates the whole projective line. The quadratic characters are invariant under scaling and the four linear characters change by one common sign. Zero residues are allowed, but a target squarefree class divisible by the prime forces a zero residue. [Independent verification](cuboid_mixed_audit.py) derives the coefficients from determinants and tests both scale representatives by explicit sets of square residues. Both versions reduce 22,480 class choices to 206. The triples \((i,j,H)=(0,5,2),(1,4,2),(0,1,6)\) handle 29, 5 and 2 ratios respectively.

Finally take two of the four linear forms \(I=a u+b v,\ J=c' u+d v\) and one of the remaining quadratics \(Q=e' u^2+f v^2\). With \(\delta=ad-bc'\),
\[
 \delta^2 Q=c_0 I^2+c_1 I J+c_2 J^2,\qquad
 (c_0,c_1,c_2)=(e'd^2+f{c'}^2,-2(e'bd+fac'),e'b^2+fa^2).
\]
Choose \(K=[IJQ]\) and \(y_1^2=K IJQ\). The new point is
\[
 X=Kc_2 J/I,\quad Y=Kc_2\delta y_1/I^2,\qquad
 Y^2=X(X^2+Kc_1X+K^2c_0c_2).
\]
Here \(Y\ne0\). For each saved choice the cubic is nonsingular, the original torsion has order two, and descent on it or its explicit quotient has upper endpoint zero. For example, at \(17249/68449\) the two surviving labels both give \(K=94\) and coefficients \(-207411171855876,\,-133001112109667388975080964\). This avoided an extremely large central-value calculation. No numerical L-value enters the result.

## 4. A uniform consequence outside the tested range

For **any** assignment, including a mismatch, a rank-zero projection among the 70 implies
\[
                         D\le 103680 B^9
\]
for a primitive box on that assignment, even when rational torsion is larger than the four obvious points. Equivalently, above that scale **all 70 indexed projections must have positive rank**. The indices do not count independent curves or independent points.

To see this, choose the orientation so at least two selected forms are in the first block. Swapping exchanges blocks up to permutation and nonzero rational factors by the formulas in §3. Reordering the four forms, changing coordinates by an invertible binary linear map, and adjusting the twist by the product of the row factors preserve the rational quartic up to isomorphism. The map in §2 recovers \(L_1/L_0\) from \(X\) and recovers \(y_0/L_0^2\) from \(Y\). Thus finiteness of the rational points is preserved under these changes. Use the signed squarefree twist \(K\) in this orientation.

Take either selected first-block form as \(L_0\). On a finite rational group the projected point is torsion. Transforming the integral cubic in §2 to its integral short model uses abscissa \(9X-3(r+s_*)\). [Lutz–Nagell](https://www.jmilne.org/math/Books/EC2.pdf#page=70) gives \(9X\in\mathbb Z\). Consequently
\[
 L_0\mid 9K d_{02}d_{03} L_1,\qquad
 L_0\mid 9K d_{01}d_{02}d_{03}.
\]
The second statement follows by combining the first with the determinant relations and \(\gcd(s,t)=1\). Any odd prime of \(K\) outside \(AB\) must divide the rotation content, hence \(M\). Such a prime cannot divide \(L_0\). Indeed \(S=T=0\bmod p\) gives \(s^2+t^2=0\bmod p\) by solving \(As=Bt\) with \(A,B\) units and \(A^2+B^2=0\bmod p\). None of \(s,t,s+t,s-t\) can vanish there. Thus the part of \(K\) relevant to divisibility has magnitude at most \(2AB\). One determinant is at most 2 in absolute value, and the other two at most \(2B\) by inspection of the eight coefficient vectors. Each of the two selected first forms is at most \(H=144B^4\). This implies \(t\le H,\ s\le 2H\). The [Gaussian norm formula](cuboid_cosine_sieve.md#3-eight-integer-linear-forms-and-the-exact-common-scale) gives \(D=wB\le B(s^2+t^2)\le5BH^2\).

The same divisibility test shows that if an odd prime outside \(AB(B^2-A^2)\) divides one first form, **all 35 choices containing it** have positive rank. The cross determinants have odd prime factors only from \(AB(B^2-A^2)\), and the preceding argument removes any possible factor of the content. This is a moving-prime constraint. It does not prove there has to be a rank-zero projection.

## 5. What was actually checked

| Stage | Prior 2,374 rows still possible | All 31,838 rows still possible |
|---|---:|---:|
| Start | 2,374 | 31,838 |
| First elementary split descent | 1,110 | 8,755 |
| Additional direct PARI descent | 78 | 252 |
| Degree-two quotients | 12 | 36 |
| Modulo 5 and second projections | **0** | **0** |

The [elementary descent](cuboid_mixed_descent.py) serves as a fast selector. All positive exclusions, including its choices, were checked again in fresh GP processes. There were 66,562 first-projection assignment checks, two modulo 5 and 72 from the second construction. In total there were 32,728 distinct split and 62 additional rank-and-torsion queries after deduplication. All 32,790 replayed successfully in 77.138 seconds on the Z840. The code recomputed the explicit quotient coefficients, so the replay did not depend on the isogeny graph ordering in discovery. The other control run verified all 70 maps in both orientations of 98 boxes with just two required faces, totaling 13,720 substitutions. Those boxes are controls only.

The [Lean file](../CuboidMixedQuartics.lean) checks the algebra of both projections, affine passage and nonzero ordinates, the isogeny identity, the swap and interpolation identities, the key square comparison modulo 5, the denominator divisibility implication, and the last scale inequalities. Descent, Lutz–Nagell, class coverage, the local sieve, rank and torsion calculations, and the assembly into the cuboid statement are mathematical or computational inputs outside Lean. The build and axiom outputs are in the receipt.

### Reproduction

Run the build at the repository root. The remaining commands use the research directory with Python, SymPy, PARI/GP and a C++20 compiler with OpenMP. Keep assertions enabled. The sorted comparison reconstructs the entire flat allocation list from scratch. The prior mismatch result is a separate input.

~~~sh
lake build
cd research
g++ -O3 -std=c++20 -fopenmp -Wall -Wextra cuboid_mixed_cover.cpp -o mixed_cover
./mixed_cover > mixed_cover_rows.txt
export LC_ALL=C
sort mixed_cover_rows.txt | cmp - <(sort cuboid_mixed_allocations.txt cuboid_mixed_complement.txt)
python cuboid_mixed_certify.py --all --verify
python cuboid_mixed_audit.py
~~~

The [first witness table](cuboid_mixed_witnesses.txt) follows the [original](cuboid_mixed_allocations.txt) then [complement](cuboid_mixed_complement.txt) allocation order. Its columns give \(A,B\), four zero-based indices, the two normalized positive roots and the quotient code (0 for direct, 1–3 for the selected root). A marker of −5 invokes the small residue check and −1 invokes the [second table](cuboid_mixed_second.txt). Its columns give \(A,B,i,j,H\), four linear classes, two linear indices and a quadratic index, \(K,U,V\) for \(Y^2=X(X^2+UX+V)\), and the quotient flag. The saved descent tables are needed only to rediscover the witnesses with the extra flag --make. The preliminary central-value experiments are retained separately and are unnecessary for replay.

## 6. Size of the remaining question

The first global [conditional height estimate](cuboid_explicit_cutoff.md) used here has six iterations of \(x\mapsto2^x\) starting at \(590490000000000000001\). [Sarsam's starting value](https://hexagonmath.org/pdf/2612.01758v1) was \(10^{21}+1\). Both have six levels, and [Asiryan's paper](https://arxiv.org/abs/2612.17510) also identifies its height inputs as assumptions. The [three-level argument](cuboid_linked_extension.md) concerns two particular lower-rank rows. None of those height arguments is used to remove a single ratio here.

For an illustrative 30-day CPU budget, replay at the measured rate gives about \(1.1\cdot10^9\) similar **known** rank certificates. Finding them costs additional time. The [direct mismatch run](cuboid_cosine_sieve.md#5-z840-results) gives about \(3\cdot10^{10}\) comparable reduced ratios in 30 days. Both figures ignore increasing arithmetic costs. Neither estimates the global survivor count. The new result is an exclusion of entire unbounded families. It does not close the gap between the global upper ceiling and realistic computation.
