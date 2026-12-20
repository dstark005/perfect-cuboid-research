# A varying-index bound and a genus-two condition without dependence

**Extension.** For an independent pair, fixing any primitive nonaxis combination gives a [translated curve of genus one plus the squared coefficient norm](cuboid_short_lattice.md#4-the-missing-face-for-a-translated-pair). The same note gives a short-point alternative to dependence.

16 December 2026 · [Lean](../CuboidFaceGenus.lean) · [Sage calculations](cuboid_face_genus.py) · [Runner](cuboid_face_genus_run.sh) · [Z840 receipt](cuboid_face_genus_receipt.txt)

**What changes.** For a fixed pair of coprime unequal indices, the missing face gives a curve of genus at least three, with an explicit lower bound growing with the index norm. This yields three distinct conclusions for review.

* Unconditionally, the number of genuine primitive boxes of body at most \(H\) with at least one dependent pair is \(O_\epsilon(H^\epsilon)\) for every \(\epsilon>0\). This is ineffective and counts boxes.
* With only the [effective plane Mordell input, Assumption 1](https://arxiv.org/html/2612.17510v2#S2.SS1), there is an **enumerable** \(H^{o(1)}\) list of candidate records if at least one pair is dependent. No Vojta obstruction, global height ceiling or low-genus classification of the surface is needed here. The earlier \(48H^{1/29}\) record count is far better at accessible sizes. When **two** pairs are dependent, the [polynomial count in the bit length](cuboid_two_dependent.md) requires none of these assumptions.
* Even with three independent pairs the same plane input bounds the whole body in terms of **any one of the six cosine denominators** by (5) below. This forces every denominator to grow in a sequence of larger boxes. It supplies no absolute upper bound for any one denominator.

## 1. Branch points from a Gaussian endomorphism

Use the [index representation](cuboid_dependence.md) and [index-norm notation](cuboid_norm_descent.md). For a dependent pair take coprime \(a>b>0\), \(n=a^2+b^2,\ k=n\) in the mixed parity case and \(k=n/2\) otherwise. Use \(E:Y^2=X^3-X\), \(S=(0,0)\), \(I(X,Y)=(-X,iY)\). The reciprocal abscissa \(s=1/X(P)\) is the quotient by sign. Write \(F_j(s)=1/X([j]P)\). The generator has \(0<s<1\) with \(1-s^2\) square, so \(s=2t/(1+t^2)\) for \(0<t<1\) rational. The missing face requires a rational solution of
\[
                 y^2=1-F_a(s)F_b(s)=M(s).                              \tag{1}
\]

Over \(\mathbb C\) the two equations
\[
                        (a\pm bI)P=S
\]
each have \(n\) distinct solutions. Indeed, on the complex torus multiplication by \(a\pm bi\) is unramified with lattice index \(a^2+b^2\), as in the [degree formula for complex multiplication](https://thesis.unipd.it/retrieve/e9403c42-64f4-49a7-b42b-e1cb070c05af/Elliptic%20Curves%20with%20Complex%20Multiplication.pdf#page=36). A point solving both equations satisfies \(2aP=2bP=O\), hence \(2P=O\). Among the four points killed by two the solutions are precisely \(S\) for mixed indices or the two points of abscissa \(1,-1\) for two odd indices. Denote that number by \(e=1,2\) respectively.

At any remaining solution neither \([a]P\) nor \([b]P\) is killed by two. Otherwise both are, forcing \(2P=O\). Thus \(X([a]P)\) and \(X(S+I[b]P)=F_b(s)\) are finite and nonzero. Their difference vanishes simply. Indeed the equal-abscissa locus is locally one of the diagonal and antidiagonal there, with multiplicity one since \(X\) is unramified at both points. The group difference or sum is the translated isogeny above, also unramified. Division by \(X([a]P)\) gives a simple zero of \(M\).

Pairing signs leaves \(n-e\) distinct simple zeros on the \(s\)-line, away from \(0,\infty,\pm1\). Substitution of \(2t/(1+t^2)\) is unramified above them, giving at least \(2(n-e)\) simple zeros on the \(t\)-line. Thus (1) is geometrically irreducible after clearing denominators and removing content. Its smooth projective model has
\[
                        g\ge n-e-1\ge3                                \tag{2}
\]
by the degree-two Riemann–Hurwitz formula. Extra branch points could only improve the estimate. For fixed indices the curve has finitely many rational points by [Faltings' theorem](https://math.mit.edu/~poonen/papers/Qpoints.pdf#page=300). Singular points of an affine model add at most finitely many further points. Each input determines at most one box up to scale and permutation.

## 2. Making the fixed-index argument uniform

Write \(N=\lceil\log_2 H\rceil+1,\ u=\log_2 U\), where \(U\) is the hypotenuse of the gcd triangle. The exact height estimate in [the norm descent](cuboid_norm_descent.md#3-counting-all-dependent-records) gives \(k(u-2/3)\le N,\ k\le N\) since \(U\ge5\). For a fixed positive integer \(J\), the indices with \(k\le J\) therefore yield only finitely many genuine boxes independently of \(H\), by (2). For \(k>J\), \(U\le2^{2/3+N/J}\). Counting Euclid parameters for the triangle and the index norm, and the three roles, gives at most \(3N2^{2/3+N/J}\) such records. Choose \(J>2/\epsilon\) to obtain the ineffective first assertion. Faltings alone does not supply a list for the first part.

For an effective estimate, build unreduced numerator and denominator polynomials for \(F_j(2t/(1+t^2))\) by binary recursion. Use
\[
 F_{2m}=\frac{4F_m(1-F_m^2)}{(1+F_m^2)^2},\qquad
 F_{2m+1}=\frac{(F_{m+1}-F_m)^2}{s(1+F_mF_{m+1})^2}.
\]
These follow by duplication and the product of the two chord abscissas. Keep consecutive indices, starting with 1 and 2. At the actual input every positive multiple is nontorsion on the real identity component, so all denominators are nonzero.

For a pair of consecutive rational functions let \(d\) bound the degrees and the base-two logs of coefficient sum norms of all four polynomials. One may start with \(d=8\). A binary step takes \(d\) to at most \(4d+3\) by direct expansion, including the factors \(2t,1+t^2\) in the odd step. Thus for index \(j\) both quantities are at most \(9j^2\). Clearing (1) gives \(B(t)y^2-A(t)=0\), each univariate coefficient of degree at most \(9n\) and coefficient sum norm at most \(2^{9n+1}\). Remove the common polynomial content. Each remaining integral polynomial has norm at most \(2^{18n+1}\) by the univariate Mahler measure bound used in [Asiryan §3](https://arxiv.org/html/2612.17510v2#S3). Indeed the removed nonzero integral factor has measure at least one. The resulting absolutely irreducible plane equation has degree at most \(20k\) and coefficient logarithmic heights at most \(37k\).

Apply the plane height input to the nonconstant coordinate \(t\). With \(P=4\cdot10^{16}\) this gives
\[
    h(t)\le(300k)^{2\cdot10^9}(1+37k)+(300k)^P\le2(300k)^P .
\]
The reduced denominator of \(s\) is \(U\) or \(U^2\). Also \(h(s)\le2h(t)+\ln2\), whence \(u\le9(300k)^P\).

## 3. A record bound using integer roots

Set \(Q=\lfloor N^{1/(P+1)}\rfloor\), which is at least one. If \(300k\le Q\) then \(uQ\le9 Q^{P+1}\le9N\). Otherwise \(k(u-2/3)\le N\) implies \(uQ\le302N\). Consequently an explicit list uses
\[
               \boxed{\#\mathrm{records}\le 3N\,2^{\lceil302N/Q\rceil}}. \tag{3}
\]
Enumerate primitive triangles up to that power of two, three roles, and the opposite-parity Euclidean parameters of \(k\le N\). For the lower rows these are the half-sum and half-difference of the indices. Test the resulting multiples and all faces. This includes false positives and uses \(O(N)\) index choices per role and triangle. Since \(Q\to\infty\), (3) is \(H^{o(1)}\). It becomes useful only for enormously large \(H\). Use the smaller of this and the prior bound, preserving the hypotheses of the bound chosen.

## 4. An independent pair cannot have a bounded small member along an unbounded sequence

For any row choose either cosine \(c=A/B\in(0,1)\), and write \(v\) for its mate. Since \(cv\) is an edge ratio squared, \(v=c t^2\) for rational \(t\). Both \(1-v^2\) and \(1-cv\) are rational squares. Their product gives
\[
                      y^2=(1-c^2t^4)(1-c^2t^2).                        \tag{4}
\]
The six roots are simple because \(c\ne0,\ c^2\ne1\). This is a genus-two curve. Fixing a single cosine therefore leaves only finitely many genuine boxes by Faltings, regardless of dependence. The mate and its product with \(c\) recover the edges by the usual two-cosine formulas.

After clearing \(B^4\) the equation has degree six with integral coefficient heights at most \(4\ln B\). The plane input gives \(h(t)\le90^{2\cdot10^9}(1+4\ln B)+90^{4\cdot10^{16}}\). By the [exact two-denominator formula](cuboid_norm_descent.md#1-the-exact-height-on-all-three-rows), \(2\ln D=h(c)+h(v)\le2\ln B+2h(t)\). Hence
\[
         \boxed{\ln D\le(1+4A_0)\ln B+A_0+B_0},\qquad
          A_0=90^{2\cdot10^9},\quad B_0=90^{4\cdot10^{16}} .             \tag{5}
\]
The assertion holds simultaneously for all six choices, including three independent pairs. A lower bound on the size of the smaller cosine denominator is in the opposite direction from the small-denominator upper bound needed for a short enumeration. The indices \(a,b\) used in (1) need a dependence relation, and (4) does not supply one.

## 5. Scope of the checks

Lean checked the fixed-cosine identity, simplicity of the sextic, several degree and height implications and the balancing inequality. The isogeny and genus argument, external height theorem, construction of the unreduced fractions, their coefficient estimates and the enumeration remain written mathematics. The Z840 checked the recurrence through index 16 and used polynomial gcds and squarefree decompositions including the place at infinity for all 79 coprime pairs in that range. All met the branch lower bound with equality. It also checked 307 fixed-cosine sextics. These tests used 1.82 seconds wall time, 12.13 seconds user CPU and 200,976 KiB maximum resident memory in the Sage process. They are algebra checks, with no estimate of full search throughput.
