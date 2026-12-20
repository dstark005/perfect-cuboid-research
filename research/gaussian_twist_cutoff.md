# A global cutoff through the cuboid's Gaussian twists

**Update, 15 December 2026.** The [global finiteness note](cuboid_absolute_finiteness.md) uses the new strong Bombieri–Lang proof and Sato’s classification, covering all twists at once. The calculations below remain relevant to explicit point determination.

The [double-cover argument](cuboid_double_cover_cutoff.md) develops a second global approach. It uses the full product of the six core gcds in a single quadratic-field height comparison.

## What the local Z840 research covers

- The archived three-block run in /home/researcher/cuboid_r3cert has 32 completed shards. Its exact Farkas recheck records 7,764 exclusions and 428 residual cases out of 8,192 embedded profiles. The driver assigns one type to each of the three selected elements and branches on size and difference cases. The residual cases still need arithmetic arguments.
- The scripts al_shadow.py, al_mu4.py, and al_mu4h.py in /home/researcher/cuboid_theory/glob compute covering Selmer conditions at a fixed fiber parameter. The output for 11/47, for example, records four shadow classes and two joint classes for each. The large-prime Weil argument gives a finite local test within each fiber. The bad places still depend on the fiber parameter.
- The C21 run in /home/researcher/cuboid_c9c15 solves a discriminant test at each supplied prime pair. It leaves the pair itself unbounded. The norm-power pilot reports repeated timing samples with no new coverage. The partner atlas orders exact searches and records their bounds.
- The published bounded-fiber theorem of Cipollini combines with Peschmann to close all 2,040 admissible master-tuple fibers through 100. This is the external counterpart to the archived fiber-by-fiber strategy. [Cipollini's paper](https://arxiv.org/abs/2609.14526)
- The publicly advertised Lean nonexistence proof by Reed assumes a torsion predicate and a proposed perfection equation in its final theorem. The file supplies no theorem deriving those two hypotheses from the four diagonal equations. Its modular lemma covers square residues \(4,0,1\). The face equation through an odd edge forces the even leg to be a multiple of four, as checked in GaussianHeight.lean. [Claimed proof's Lean file](https://raw.githubusercontent.com/AEjonanonymous/Non-existence-of-Perfect-Cuboids/main/NoPerfectCuboids.lean)

## The three characters and the global finiteness criterion

Let \(x\) be the odd edge of a primitive perfect cuboid, label the two even edges \(y,z\) so \(v_2(y)<v_2(z)\), and write \(D\) for the body diagonal. Let \(a,b,c\) be the face diagonals of \((x,y),(x,z),(y,z)\). With \(K=\mathbb Q(i)\) and \(t=(y+iz)/(D+x)\), the following are squares in \(K\):

\[
 r_1(2t),\qquad r_2(1-t^2),\qquad r_3(1+t^2),
 \qquad
 (r_1,r_2,r_3)=((D+x)(c+y),(D+b)(x+b),(D+a)(x+a)).
\]

This is the \(X(8)\) construction of Stoll and Testa. The existing formalization by yachi derives the same characters and rules out duplicate odd characters using quartic descent. GaussianTwists.lean checks the identities in our stereographic convention, the recovery of the edge ratios, and the quartic map used below. [Stoll and Testa, section 4](https://www.mathe2.uni-bayreuth.de/stoll/papers/Cuboidi.pdf) [BeauvilleCharacters.lean](https://github.com/yachi/lean-playground/blob/main/LeanPlayground/PerfectCuboid/BeauvilleCharacters.lean)

Write \(\operatorname{sf}_{\rm odd}(u)\) for the product of the odd primes with odd valuation in \(u\). The three characters come from opposite pairs among the six gcds of \(x,y,z,D\):

\[
 \mu_1=\operatorname{sf}_{\rm odd}(\gcd(x,D)\gcd(y,z)),\qquad
 \mu_2=\operatorname{sf}_{\rm odd}(\gcd(y,D)\gcd(x,z)),\qquad
 \mu_3=\operatorname{sf}_{\rm odd}(\gcd(z,D)\gcd(x,y)).
\]

No odd prime divides three core coordinates by the body and primitivity equations, so the \(\mu_i\) are pairwise coprime. For a primitive right triangle, hypotenuse plus the odd leg is twice a square and hypotenuse plus the even leg is a square. First divide out the triangle's gcd, which also divides the hypotenuse. This gives the square classes of \(r_1,r_2,r_3\) over \(K\) as \(2^\eta\mu_1,\mu_2,\mu_3\), where \(\eta=v_2(y)\bmod 2\). The power of \(2\) in \(r_1\) includes \(v_2(\gcd(y,z))=v_2(y)\). The two even-leg valuations cannot coincide because that would make \(v_2(y^2+z^2)\) odd. [Formal Pythagorean squareclass rule](https://github.com/yachi/lean-playground/blob/main/LeanPlayground/PerfectCuboid/BeauvilleLambda.lean)

Let \(\lambda=\mu_1\mu_2\mu_3\). Multiplying the three square identities puts \(t\) on one of the two \(\lambda\)-dependent quadratic twists of the fixed genus-two curve \(Y^2=2(t^5-t)\), according to \(\eta\). The ratios \(x/D,y/D,z/D\) are recovered from the real and imaginary parts \(u,v\) of \(t\) by

\[
 (x,y,z)/D=(1-u^2-v^2,2u,2v)/(1+u^2+v^2).
\]

The positive primitive integral representative is unique. Any finite list of allowable \(\lambda\) for positive cuboids therefore gives finitely many cuboids by Faltings, with no bound needed on their prime powers. A numerical search bound would still require effective point determination on that list. At a body prime \(p^e\parallel D\), the odd-valuation part of \(\lambda\) records the small Gaussian allocation valuation \(d_p\) from the block analysis. Indeed \(d_p=\min(e,v_p(\text{edge}))\) at the corresponding interior row. At the other two rows the primes are extreme. A prime from a gcd of two edges lies outside \(D\). This locates the two separate inputs to the twist parameter.

## Uniform exclusions and certified audits

The pair products of the three square identities map to \(E_n:Y^2=X^3-n^2X\) over \(K\), with parameters

\[
 n_{12}=2^{1-\eta}\mu_1\mu_2,\qquad
 n_{13}=2^\eta\mu_1\mu_3,\qquad
 n_{23}=\mu_2\mu_3 .
\]

For the last map put \(w^2=n(1-t^4)\) after removing a rational square from \(r_2r_3\). Then \(X=i n(1+t)/(1-t)\) and \(Y=(1-i)nw/(1-t)^2\). The cubic maps for the first two have \(X=-n_{12}t\) and \(X=-i n_{13}t\). The quadratic twist of \(E_n\) by \(-1\) is \(\mathbb Q\)-isomorphic to \(E_n\), so zero rational rank gives zero rank over \(K\). For \(n>1\) squarefree the torsion over \(K\) is its full two-torsion. The criterion for halving a two-torsion point is that the nonzero differences from the other roots \(0,\pm n\) are squares. This excludes order four because \(n\) is not a rational square and \(2\) is not a square in \(K\). Odd torsion of prime order \(\ell\) is excluded by reducing at an inert prime \(q\nmid 2n\ell\) with \(q\not\equiv-1\bmod\ell\). The trace over \(\mathbb F_q\) is zero by pairing \(x\) and \(-x\), so the order over \(\mathbb F_{q^2}\) is \((q+1)^2\). Such primes exist by Dirichlet. The three maps above have nonzero \(Y\) because \(0<|t|<1\) for a positive cuboid. Thus all three \(n\) must be congruent numbers over \(\mathbb Q\).

For example \(\mu_2\mu_3\) cannot be a prime \(3\bmod8\), or a product of two such primes, regardless of the primes in \(\mu_1\). This excludes infinitely many prime choices outright. The Z840 rank script uses only certified PARI rank upper bounds and split-prime reductions for the torsion certificates. Among 403 odd squarefree inputs from 3 to 999, it finds 152 exclusions at the odd parameter, 158 at the doubled parameter, and 46 at both. [Noncongruent prime and two-prime families](https://www.impan.pl/shop/en/publication/transaction/download/product/86818#page=1)

There is also a character restriction at 2. Changing the chart by \(t\mapsto-1/\bar t\) if necessary makes \(v_2(D+x)=1\). This preserves the square classes of \(1\pm t^2\) in \(\mathbb Q_2(i)\). If \(v_2(y)=2\), then \(t^2\equiv4\bmod 8\) in \(\mathbb Z_2[i]\) since the larger even-edge valuation is at least 4. If \(v_2(y)>2\), then \(t^2\equiv0\bmod 8\). Units congruent to 1 modulo 8 are squares in \(\mathbb Q_2(i)\) by Hensel. A rational odd unit is square over \(\mathbb Q_2(i)\) exactly when it or its negative is square over \(\mathbb Q_2\). Consequently \(\mu_2,\mu_3\) must both lie in \(\{3,5\}\bmod8\) with \(\eta=0\), or both lie in \(\{1,7\}\bmod8\).

At an odd split prime \(p\mid\mu_j\) the corresponding factor has odd valuation and \(t\) reduces to a branch of that factor. With \(s_1=2^\eta\mu_1\), the necessary square residues are as follows.

| Ramified factor | Reduction of \(t\) | Square residues |
| --- | --- | --- |
| \(p\mid\mu_1\) | \(0\) or \(\infty\) | \(\mu_2,\mu_3\) |
| \(p\mid\mu_2\) | \(\pm1\) | \(2s_1,2\mu_3\) |
| \(p\mid\mu_3\) | \(\pm i\) | \(s_1,2\mu_2\) |

For the last row, \(2t=(1+t)^2\) when \(t^2=-1\). At infinity in the first row divide \(1\pm t^2\) by \(t^2\). This introduces only signs, which are squares at a split prime. The two finite-branch calculations are checked in Lean. At good split primes at most 100 the audit also checks all residues on the genus-five cover, including the chart at infinity. Larger good primes have points by the Weil bound. An odd unramified inert prime has the point over \(t=0\) because rational unit coefficients are squares in the quadratic residue field.

One consequence uses no size cutoff. If every prime of \(\lambda\) is \(5\bmod8\), then \(\mu_2,\mu_3\) each contain a positive even number of primes and \(\mu_1\) is nontrivial. To see the parity, multiply the reciprocity conditions between \(\mu_1,\mu_2\) when \(\eta=0\), or between \(\mu_1,\mu_3\) when \(\eta=1\). This forces one of \(\mu_2,\mu_3\) to contain an even number of primes, hence both by the condition at 2. A prime in either of those products requires a nonsquare residue from the other, so neither product can be 1 unless both are 1, already excluded by the duplicate-character theorem. A prime from \(\mu_2\) if \(\eta=0\), or from \(\mu_3\) if \(\eta=1\), also requires \(\mu_1\) to be a nonsquare residue. Thus at least five primes are needed in this family, with the primes themselves unrestricted.

## A simultaneous Mordell–Weil test

The rank tests ask whether each elliptic curve has any non-torsion point. The stronger test compares the Kummer classes of their \(X\) and \(X+n\) coordinates. Over \(K\) the classes of \(X\) in the three images are \(\mu_2,\mu_3,2\mu_3\), respectively. Given the second coordinates of any matching Kummer classes, the first two images determine \(B=[1-t]\) and \(U=[t-i]\). The third must give \([X_{23}+n_{23}]=[n_{23}(i-1)]BU\). This follows by substituting the three \(X\) coordinates. The common factors are verified in Lean.

For each curve with enough rational generators to meet the rank upper bound, PARI saturates those generators at 2. Add their images under \([i](X,Y)=(-X,iY)\) and the full two-torsion. The trace and anti-trace of a point over \(K\) show that this subgroup has quotient whose 2-primary part is killed by 2. Enumerate its cosets modulo twice the subgroup and take every half that exists over \(K\). A half exists exactly when the three differences from \(0,n,-n\) are squares in \(K\). The program computes each such half explicitly and checks its double. The resulting generators give the full Kummer image even if their subgroup has odd index. The image size is checked against \(2^{2\,\operatorname{rank}_{\mathbb Q}(E_n)+2}\). Curves without a complete certificate remain unresolved.

For \(\lambda\le999\), the 404 odd squarefree values yield 3,382 assignments of primes to the three characters. After the local and rank tests, 102 values and 213 assignments remain. The joint Kummer computation removes another nine values and 34 assignments, leaving 93 values and 179 assignments. There were 229 parity-specific tests in the second pass, with 38 individual-coordinate obstructions, four joint compatibility obstructions, and 20 unresolved certificates. These are all-height exclusions for 311 of the 404 \(\lambda\) values. The numerical cutoff 999 is on the gcd invariant used for this audit.

## Why the global cutoff still requires a new argument

The smallest surviving value is 15, with characters \((1,3,5)\) and \(\eta=0\). Its full cover already has the rational parameter \(t=1/2\), producing normalized edges \((3/5,4/5,0)\). More generally, for every odd prime \(p\), take \(t=1/(2p)\) and the coefficients \(p,4p^2-1,4p^2+1\). The three square roots are \(1,(4p^2-1)/(2p),(4p^2+1)/(2p)\). The associated primitive integer edges are \(4p^2-1,4p,0\) with body diagonal \(4p^2+1\). The class product is divisible by \(p\) exactly once. This gives unbounded distinct \(\lambda\) with genuine points on all three compatible elliptic quotients. The square identities and the exact divisibility are checked in Lean.

Even at an individual completion, small perturbations of these parameters can give nonzero edge coordinates because all three square roots at the given point are nonzero and the local square conditions are open. Therefore the class-level tests by themselves cannot give a uniform cutoff. The next question is a global one about off-axis rational points on the covers. Among positive normalized boxes, \(0<|t|<1\) and both coordinates of \(t\) are positive. For the class 15, one can try to certify all \(\mathbb Q(i)\)-points of the associated genus-two twist or sieve the three elliptic images simultaneously using their actual reduction images. Every such certificate would close a whole class. A universal bound still needs an argument uniform in the twist or in the Gaussian gap cofactor.

The Z840 descent for the class 15 uses the monic model \(Y^2=X^5-30^4X\). The algebra for two-descent is \(\mathbb Q^3\times\mathbb Q(i)\). Its bad finite places are 2, 3, and 5. The script finds local Kummer images of dimensions 5, 3, and 4, the full dimensions, using rational torsion points and two additional local points at 2. The global candidates form a dimension-five space, giving rank at most two over \(\mathbb Q\). Split-prime Jacobian reductions at 13 and 29 have orders 144 and 784, which bound the \(\mathbb Q(i)\)-torsion by 16. The rational point \((-15,3375)\) has a non-torsion class because it is off the Weierstrass locus and all 16 torsion classes are already accounted for by two-torsion. In the model \(y^2=30(t^5-t)\), the rational automorphism \((t,y)\mapsto(-1/t,y/t^3)\) induces an action on the Jacobian whose square is \(-1\), so the rational rank is even and hence exactly two. The quadratic twist by \(-1\) is isomorphic over \(\mathbb Q\) by \(t\mapsto-t\). The rank over \(\mathbb Q(i)\) is therefore four. That exceeds the standard Chabauty rank bounds for this genus-two model. [Stoll's two-descent](https://www.impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/98/3/83397/implementing-2-descent-for-jacobians-of-hyperelliptic-curves)

## A uniform height formulation

GaussianHeight.lean proves that every primitive cuboid admits coprime Gaussian integers \(\alpha,\beta\) with

\[
 D=N(\alpha)+N(\beta),\qquad x=N(\beta)-N(\alpha),\qquad
 y+iz=2\alpha\bar\beta.
\]

Use the rank-one Hermitian matrix with entries \(U=(D+x)/2\), \(V=(D-x)/2\), \(Z=(y+iz)/2\). Divide the pair \((Z,U)\) by its Gaussian gcd. The norm of a Gaussian Bézout relation for the reduced pair gives an integral Bézout relation on \(N(\alpha),N(\beta),\Re(\alpha\bar\beta),\Im(\alpha\bar\beta)\), which makes the residual scale integral. Primitivity forces it to be 1. The result covers all primes and allocation directions. It measures the reduced height exactly, since \(t=\alpha/\beta\) and \(\max(N\alpha,N\beta)\) lies between \(D/2\) and \(D\).

Lean also verifies that the three face constraints are the norms of \(2\alpha\beta,\beta^2-\alpha^2,\beta^2+\alpha^2\) being squares. Thus the six linear forms on the stereographic parameter combine to

\[
 F=2\alpha\beta(\beta-\alpha)(\beta+\alpha)(\beta-i\alpha)(\beta+i\alpha),
 \qquad |F|=abc.
\]
The theorem exists_perfect_iff_gaussian proves both directions, including the reduction to a primitive witness and the choice of an odd edge.

Each odd Gaussian prime can divide only one of the six linear factors. The odd rational squareclass \(\lambda\) gives exactly the Gaussian prime ideals of odd valuation in \(F\), apart from the prime above 2. The radical norm of \(F\) is therefore at most \(2\lambda abc\). The binary-form radical inequality expected from \(abc\) over \(\mathbb Q(i)\) would give the lower bound \(\lambda abc\gg_\epsilon D^{4-\epsilon}\). This still allows \(\lambda\) to grow, and exhibits the quantitative upper bound that would be needed from the cuboid-specific arithmetic. [Granville's binary-form argument](https://dms.umontreal.ca/~andrew/PDF/hyperelliptics.pdf)

The two adjacent faces also give a strict gap for every edge. In the above notation \((ab)^2-(xD)^2=y^2z^2>0\), hence \(a+b>D+x\). The two sums have the same parity, so \(a+b\ge D+x+2\). Combining this with \((a+b)^2\le2(a^2+b^2)=2(D^2+x^2)\) gives
\[
 4(D+x+1)\le(D-x)^2,\qquad 4D^3<c^4.
\]
Both estimates are checked in GaussianHeight.lean. They limit how closely positive solutions can approach a zero-edge boundary and give an explicit body bound from a bound on any one face diagonal.

There is a second invariant \(N_0=\operatorname{sf}(xyzD/2)\), the congruent-number parameter in the Paulsen–West model. CuboidCongruent.lean checks all three positive half-angle points and their compatibility equation. The preprint by Asiryan applies Mordell–Lang to show finiteness at each fixed \(N_0\), using positivity to exclude real abelian cosets that could contribute infinitely many points. This is a different finite-fiber criterion from the fixed-\(\lambda\) one. The two parameters obey the unconditional bound

\[
 2N_0\lambda^2\mid xyzD,\qquad
 2N_0\lambda^2\le D^4.
\]

Indeed each odd prime of \(\lambda\) divides a pair of the four core coordinates and contributes its square to the product. Removing this square leaves the same squarefree part in \(xyzD/2\). For an exact decomposition, let \(U,V,W\) be the odd squarefree gcd factors for the pairs \(xD,yD,zD\), and \(u,v,w\) the factors for the opposite pairs \(yz,xz,xy\). They are pairwise coprime. Then

\[
 (x,y,z,D)=(Uvwx',\,uVwy',\,uvWz',\,UVWD').
\]

With \(r=u/U,\ s=v/V,\ k=w/W\), the exact body equation becomes
\[
 (skx')^2+(rky')^2+(rsz')^2=D'^2,
 \qquad xyzD=\lambda^2 x'y'z'D'.
\]
The remaining face equations say that \(r/x',s/y',k/z'\) are the edges of a rational Euler brick. The body equation supplies the additional condition on the three pair products of these edges. This is a formulation in which a lower bound for the four cofactors can be investigated without choosing the six prime supports. [Asiryan, the fixed-parameter result](https://arxiv.org/html/2609.38650v2#S4)

A sharp estimate \(D^2\le C\lambda\) with a single constant for all positive cuboids would bound \(N_0\) by \(C^2/2\). The implication is checked in Lean. Proving this sharp estimate would be a global finiteness route distinct from putting a direct upper cap on \(\lambda\).

Positivity, the body equation, and a single face equation cannot give that sharp estimate. For even \(n\ge18\) coprime to 5, take
\[
 (x,y,z,D,c)=(n^2-25,\,6n,\,8n,\,n^2+25,\,10n).
\]
These are primitive positive core lengths with the indicated body and face diagonals. The gcd of \(y,z\) is \(2n\), the gcd of \(x,y\) divides 3, and the other four core gcds are 1. Thus \(\lambda\le3n\), while \(D^2\) grows like \(n^4\). In this family the other two face squares would need to be \((n^2-7)^2+576\) and \((n^2+7)^2+576\). Each lies strictly between successive squares. Any sharp global estimate has to exploit more of the face equations.

The two projections of a cuboid to \(X(8)\) also give a conditional restriction on any difficult infinite sequence. The parameters \(t,\bar t\) lift over the same field \(L=\mathbb Q(i,\sqrt{r_1},\sqrt{r_2},\sqrt{r_3})\) of degree at most sixteen. Away from 2, every ramified prime divides \(\lambda\) and tame inertia has order 2. The root discriminant is at most a fixed constant times \(\sqrt{\lambda}\). On \(X(8)\), Riemann–Hurwitz gives \(2K\sim 2\pi^*\mathcal O(1)\) for the degree-eight map \(\pi\) to the stereographic line, because all six branch fibers have index 2. The canonical height on the product of the two curves is therefore \(\log D+O(1)\) at the lifted cuboid. The bounded-degree form of Vojta on this product would imply \(\lambda\gg_\epsilon D^{2-\epsilon}\) outside its proper exceptional subset. Consequently \(N_0\) and the product \(x'y'z'D'\) would be \(O_\epsilon(D^{2\epsilon})\) there. This gives a specific two-parameter target. Even a small fixed positive exponent in an unconditional lower bound for \(N_0\) or for the cofactor product would contradict this concentration. The inequality from Vojta is conditional, and its exceptional image also requires analysis. [Vojta's stated inequality and current proof status](https://www.math.uwaterloo.ca/~mrubinst/alpoge_41_statements/#sec-vojta)

## Verification

The Z840 ran the full Lean build. The LeanDojo extractor recorded 18 source tactic transitions and 82 premise references for the isolated core factorization and height bound. The extractor records proof states. The Lean kernel checks the proofs.

To reproduce the squareclass audit from the files in this directory, use the verified PARI rank receipt to generate the queries, then apply the Kummer receipt to the same profiles.

~~~sh
gp -q gaussian_twist_ranks.gp </dev/null > gaussian_twist_ranks.txt
python gaussian_twist_profiles.py gaussian_twist_ranks.txt --kummer-queries > twist_kummer_queries.gp
gp -q <<'GP' > gaussian_twist_kummer.txt
read("gaussian_twist_kummer.gp");
emit_kummer_profile_receipt(read("twist_kummer_queries.gp"));
GP
python gaussian_twist_profiles.py gaussian_twist_ranks.txt --kummer-receipt gaussian_twist_kummer.txt
~~~
