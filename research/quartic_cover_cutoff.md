# A conditional cutoff from a quartic cover

**Update, 15 December 2026.** See [global finiteness of primitive perfect cuboids](cuboid_absolute_finiteness.md) for a direct application of the recent preprints. This note preserves the earlier conditional approach.

The fourth-root cover gives a strict gap between canonical height and discriminant for every primitive positive cuboid. It bypasses the proposed lower bound \(D^2\ll\lambda\). Converting the gap into a height bound uses the coefficient-one bounded-degree form of Vojta's conjecture for one fixed product of curves. Its exceptional set is a separate issue.

## The lift

Use the primitive Gaussian coordinates of [GaussianHeight.lean](../GaussianHeight.lean). Let \(D=N(\alpha)+N(\beta)\), \(t=\alpha/\beta\) and \(K=\mathbb Q(i)\). Write \(a,b,c\) for the three face diagonals and define

\[
 f(t)=2t(1-t^4),\qquad
 F=2\alpha\beta(\beta^4-\alpha^4)=\beta^6f(t).
\]

The three Gaussian face equations give \(|F|=abc\). The squareclass of \(F\) outside the prime over \(2\) is the rational odd squarefree number \(\lambda\) from the six core gcds. In particular, at each Gaussian prime above an odd rational prime \(p\), \(v(f(t))\bmod2\) is one if and only if \(p\mid\lambda\). This uses the squareclass identity in [the Gaussian twist notes](gaussian_twist_cutoff.md), and \(\beta^6\) does not affect the parity. Each \(p\mid\lambda\) therefore divides \(abc\).

Let \(C/\mathbb Q\) be the smooth projective curve with function field given by \(u^4=f(t)\). The map \(\pi:C\to\mathbb P^1\) has degree four and six branch points \(0,\pm1,\pm i,\infty\). The five zeros have multiplicity one and the pole at infinity has order five, giving ramification index four at every branch point. Riemann–Hurwitz gives \(2g(C)-2=4(-2+6\cdot3/4)=10\). As a divisor identity up to \(\mathbb Q\)-linear equivalence, \(K_C\sim_{\mathbb Q}(5/2)\pi^*\mathcal O(1)\).

Put \(s=\bar t\) and \(A=abc/N(\beta)^3\in\mathbb Q_{>0}\). Thus \(f(t)f(s)=A^2\). For \(u^4=f(t)\), choose \(v=\sqrt A/u\), so \(v^4=f(s)\). The pair of lifts \(P=((t,u),(s,v))\in C\times C\) is defined over

\[
 L=K(u,\sqrt A),\qquad [L:\mathbb Q]\le 2\cdot4\cdot2=16.
\]

Over \(K\), \(L\) is the splitting field of the two fourth-root polynomials. It also contains all their conjugate roots over \(\mathbb Q\) because conjugation interchanges the two polynomials. Thus \(L/\mathbb Q\) is Galois, with a power-of-two degree.

## An unconditional discriminant budget

At each odd prime, the local Kummer extensions are tame. The inertia above \(K\) has exponent dividing four and is cyclic, so its order is at most four. The base \(K\) is unramified at odd primes.

- If \(p\mid\lambda\), use the bound \(e_p\le4\).
- If \(p\nmid\lambda\), the two radicands have even valuation at every prime of \(K\) over \(p\). Their fourth roots lie in an unramified extension followed by adjoining at most a square root of a uniformizer, so \(e_p\le2\).
- If \(p\nmid2abc\), then \(F\) and \(\beta\) are both local units. The latter statement follows from \(\beta\mid F\). Both radicands are local units and \(e_p=1\).

For an odd prime in a tame Galois extension, the exponent in the root discriminant is \(1-1/e_p\). At 2 the usual different bound is \(d\le e-1+e v_2(e)\). Since \(e\le16\), the contribution at 2 to the root discriminant is less than \(2^5\). It follows that

\[
 \operatorname{rd}(L)^4
 \le 2^{20}\lambda\,\operatorname{rad}_{\rm odd}(abc)^2
 \le 2^{20}\lambda(abc)^2
 \le 2^{20}D^8 .
\]

The last step uses \(a,b,c<D\) and \(\lambda^2\mid xyzD\), hence \(\lambda\le D^2\). This holds uniformly over every prime and exponent. [Serre, *Local Fields*, chapter III, section 6](https://www.sas.rochester.edu/mth/sites/doug-ravenel/otherpapers/Serre-Local.pdf#page=65)

## How it gives a conditional cutoff

The absolute logarithmic height of \(t\) is \(\frac12\log\max(N(\alpha),N(\beta))=\frac12\log D+O(1)\). The two projections of \(P\) therefore give

\[
 h_{K_{C\times C}}(P)=\frac52\log D+O(1).
\]

Use \(H=\pi_1^*\mathcal O(1)+\pi_2^*\mathcal O(1)\) as the ample height, where \(\pi_j\) is the map to the \(j\)-th base line. This height is \(\log D+O(1)\). The coefficient-one bounded-degree Vojta inequality for \(C\times C\), degree at most 16, and \(\varepsilon=1/4\) then gives

\[
 \frac94\log D \le \log\operatorname{rd}(L)+O(1)
 \le 2\log D+5\log 2+O(1)
\]

outside its proper closed exceptional set. The point field can be smaller than \(L\), which can only decrease the root discriminant. In multiplicative form the first inequality is \(D^9\le C_{\rm ht}\operatorname{rd}(L)^4\). Consequently \(D\le 2^{20}C_{\rm ht}\) on this open part. [QuarticCoverCutoff.lean](../QuarticCoverCutoff.lean) checks the numerical implication from the stated ramification and height inputs. [Vojta's general conjecture and the coefficient-one variant](https://annals.math.princeton.edu/wp-content/uploads/annals-v170-n2-p04-p.pdf#page=44)

The projection of the exceptional set to the two base lines lies in a proper closed subset because the projection is finite. The map from the cuboid surface to these base lines is dominant and generically finite. On the chart \(D+x\ne0\), the two parameters \(t,s\) recover \(x/D=(1-ts)/(1+ts)\), \(y/D=(t+s)/(1+ts)\), and \(z/D=(t-s)/(i(1+ts))\), and the remaining face coordinates have finitely many choices. Exceptional cuboids are therefore confined to finitely many curves and isolated points. Faltings gives finiteness on the curves of genus at least two. The [positive-chamber argument](cuboid_positive_curves.md) handles genus zero and one. Thus the stated product-of-curves height inequality implies global finiteness. Obtaining a numerical cutoff by this route requires an effective height inequality and effective bounds for the positive rational points on its exceptional curves.

This route replaces the sharp lower bound on \(\lambda\) with a strict height comparison on one explicit genus-six product. The unconditional pieces are the lift, the discriminant bound, and the reduction to the stated height inequality. The needed product-of-curves height inequality is conjectural. The usual curve inequality applied twice counts the discriminant twice and loses the strict gap.

## Z840 verification

The Lean project built on the Z840, including the numerical discriminant and height lemmas. In PARI/GP, the [sample calculation](quartic_cover_discriminants.gp) checks the exact field discriminants of four zero-edge lifts. The [output](quartic_cover_discriminants.txt) covers composite fields of degrees 8 and 16, with examples of both tame ramification budgets.

The [double-cover comparison](cuboid_double_cover_cutoff.md) uses degree two and gives a larger gap. It charges the cusp counting term and field discriminant to the same product of core coordinates.
