# A proposed length-eleven Witt construction on the cuboid surface

The [tangent derivation argument](cuboid_tangent.md) proposes a further reduction in the maximum degree of the forced equation, using additional hypotheses. The present construction can be checked separately.

17 December 2026 · [Lean](../CuboidEleven.lean) · [Exact moment and incidence controls](cuboid_eleven.py) · [Replay](cuboid_eleven_run.sh) · [Z840 record](cuboid_eleven_receipt.txt)

**Research proposal for independent review.** The new step is to impose normal vanishing on **32 conics as well as the 48 exceptional curves** in [Asiryan v2, §4](https://arxiv.org/html/2612.17510v2#S4). The 192 crossing points contribute a positive correction. Ignoring this correction would give the wrong sign at length eleven. There is a second issue. The new conics have positive degree, so the previous upper estimate for second cohomology does not suffice. Sections 3–5 give a replacement based on measuring tangency along the conics. These steps need geometric review.

The resulting proposed global height bounds, with \(T_0(n)=n,\ T_{j+1}(n)=2^{T_j(n)}\), are

| Obstruction input | Previous bound on a primitive body | Proposed bound |
|---|---:|---:|
| [Lemma 5.4 as stated](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf) | \(T_4(31\cdot10^{21})\) | \(T_4(45\cdot10^{20})\) |
| [Modified numerical proof](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54) | \(T_4(4\cdot10^{17})\) | \(T_4(71\cdot10^{15})<T_5(56)\) |

Both columns are conditional. The new column requires the argument below, the classification and height and arithmetic inputs identified in [Asiryan §§2–3](https://arxiv.org/html/2612.17510v2#S2), and the validity of their use. The second row requires an additional change to the obstruction proof. Section 8 adapts the search to the smaller limits. Four exponentiations remain. This construction does not imply dependence of an elliptic pair or nonexistence.

## 1. Marked curves

Use \(S,D\) as in [§4 of the preprint](https://arxiv.org/html/2612.17510v2#S4), over an algebraic closure of a sufficiently large prime field. Here \(D\) is a divisor. The body diagonal will be denoted by \(c\). The numerical data are \(K_S=D,\ D^2=16,\ c_2=80,\ \chi(\mathcal O_S)=8\). Write \(E\) for the sum of the 48 exceptional curves over the nodes. They are disjoint rational curves of self-intersection \(-2\) and \(D\)-degree zero.

Write \(C\) for the sum of the strict transforms of the conics in the four sections \(a_1a_2a_3c=0\). For instance, on \(a_1=0\) take the eight sign choices in \(b_1=\pm c,\ b_2=\pm a_3,\ b_3=\pm a_2\), leaving \(a_2^2+a_3^2=c^2\). On \(c=0\) take \(b_j=\pm\sqrt{-1}\,a_j\) and \(\sum a_j^2=0\). Thus there are 32 rational conics of \(D\)-degree 2, with self-intersection \(-4\) by adjunction.

Every two of the four marked planes downstairs meet in a triple point of the seven lines. Each conic meets six nodes, two for each other marked plane. Two conics over the same plane can only meet when one of their variable signs becomes immaterial, also at a node. In the three vanishing coordinates at a node the local equation is a nondegenerate diagonal quadric. Two of these coordinates are marked. Setting one or the other to zero gives four distinct lines in the cone, two for each choice. They give four different transverse crossings of the exceptional conic after blowing up. Thus the 32 strict transforms are disjoint, and \(E,C\) have **192** transverse intersections. These statements and the relative coordinate charts persist over the smooth Witt lift by taking the same equations and blowups away from the excluded primes. In particular \(D\cdot C=64\).

## 2. Euler characteristic with both conditions

Write
\[
 s=11,\quad m=10,\quad P=p^{10},\quad A=500000000,\quad t=50000,\quad
 B=AP,\quad\delta=t/A,\quad \lambda=3/20,\quad \mu=19/200 .
\]
Here \(B\) is the energy budget, distinct from the obstruction parameter used later. Use the Witt function bundle \(\mathcal J_B\) of [§4.2](https://arxiv.org/html/2612.17510v2#S4.SS2), of rank \(N\), with positive slot \(j\) having energy \(jp^j\). In \(\mathcal J_B(-tPD)\) impose normal weight at least \(\lambda B\) on every exceptional curve and \(\mu B\) on every marked conic. Call the result \(\mathcal K\). For a local lifted equation \(r\) of the divisor, slot \(r_j\) has normal weight \(p^j\), including \(j=0\). Other coordinates have normal weight zero. A change \(r'=ur\) with \(u\) a unit preserves the filtration by the Witt product rule, in both directions. At a crossing choose the two relative equations as étale coordinates. The two conditions on a positive-slot monomial are multiplication of its coefficient by the two required base powers. This proves local freeness and gives the intersection correction below.

For an array of nonnegative integers \(I_{j,l}\), \(1\le j\le10,\ l=1,2\), with \(\sum jp^j I_{j,l}\le B\), put
\[
 u=B^{-1}\sum p^j I_{j,1},\qquad v=B^{-1}\sum p^j I_{j,2}.
\]
There are \(N\) arrays. Use their uniform average. Write \(x_+=\max(x,0)\). The proposed leading contribution to \(\chi(\mathcal K)/(NB^2)\) is the average of
\[
\begin{aligned}
 F(u,v)={}&8(-9u^2+10uv-2\delta u+\delta^2)\\
 &+48(\lambda-u)_+(2v-\lambda-u)\\
 &+32(\mu-u)_+(2v-2(\mu+u)+2\delta)\\
 &+192(\lambda-u)_+(\mu-v)_+ .                                     \tag{1}
\end{aligned}
\]
The first two terms follow exactly as in [equations (5)–(6) and the curve filtration](https://arxiv.org/html/2612.17510v2#S4.SS2). The omitted Riemann–Roch terms have sum at least \(-8/B\) after normalization.

For one conic, write \(n=Bu,\ w=Bv\) and use normal weight \(l\), \(n\le l<\mu B\). The same refinement of the normal weight quotient, by highest positive level first and then the normal exponent at that level, gives one line of degree \(4l-2w-2tP\). Indeed the normal factors give the \(l\)-th power of the conormal bundle, the tangent factors give the \(w\)-th power of the cotangent bundle of the rational curve, and the twist has degree \(-2tP\). Summing degree plus one and subtracting gives the third term of (1) and a nonnegative correction \((\mu-u)_+/B\) per conic. The role of the two coordinates in these two single-curve averages can be interchanged by symmetry.

At a crossing the quotient by the sum of the two subsheaves has length \((\lambda B-Bu)_+(\mu B-Bv)_+\) per array, by the local monomial ideals in the two base parameters. The exact sequence for an intersection and a sum of subsheaves adds this length back. This proves the sign and the factor 192 in (1).

## 3. Tangent directions with a weight along the conics

The following strengthening of [the direction estimate in Lemma 3](https://arxiv.org/html/2612.17510v2#S4.SS1) is needed. Use normalized degrees \(\deg M=c_1(M)\cdot D/16\), dividing also by the degree of the map on finite covers. All directions are saturated in codimension one. At a prime above a component of \(C\), of ramification index \(e\), write a primitive local vector of a direction \(M\) in the pullback of \(T_S\) in an adapted frame. Write \(b\) for the valuation of its normal component, allowing infinity. For \(0\le\theta\le1\), add to its degree the normalized divisor with coefficients \(\min(b,e\theta)\) there. Denote the extra degree by \(d_\theta(M)\). It is intrinsic since a change of adapted parameter changes the normal component by a unit and a multiple of the base equation. Normalized degrees and these additions are unchanged under passage to further covers, by the sum of ramification times residue degrees at a discrete valuation. I obtain
\[
         \deg M+d_\theta(M)\le -1/2+2\theta+9/(4p).                  \tag{2}
\]

**Distinct directions.** For two different directions, their wedge vanishes at least to the minimum of their two normal orders at each prime over \(C\). The sum of the two truncated orders less this minimum is at most \(e\theta\). Since \(D\cdot C/16=4\), their two adjusted degrees sum to at most \(-1+4\theta\). This proves the stronger estimate without the last term of (2) if the direction has different conjugates on a common normal cover. On \(S\) a direction violating that stronger estimate would be unique and thus invariant under the sign group, which preserves the set of conics.

**Sign-invariant directions on \(S\).** Use \(T_S=\Omega_S^1\otimes\mathcal O_S(-D)\). As in the cited lemma the corresponding invariant cotangent direction descends to a saturated \(\mathcal O(-d)\subset\Omega^1_{\mathbb P^2}\) with \(d\ge2\). If it annihilates the tangents to \(e_0\) branch lines, of which \(e_1\) are marked, the adjusted tangent degree is at most
\[
                        -2d+e_0-1+\theta e_1 .
\]
For the extra term use the local model \(x=z^2\). A form whose tangential coefficient is a unit there gives a normal component of the upstairs tangent direction which is a unit. For a tangent branch the saturation divides out one \(z\) and the tangent direction has normal component divisible by \(z\). The total reduced ramification over one marked line has normalized degree one.

For \(d=2\) the tangent lines are concurrent, so \(e_0\le3,\ e_1\le2\). For \(d=3\) these are invariant lines of a nonscalar matrix. Its dual eigenpoints are contained in a line and a point, or consist of at most three points. At most three of the seven dual points are collinear, so \(e_0\le4\). For \(d=4\) a section is represented by a quadratic vector field modulo radial fields, by the Euler sequence. If it preserves all seven lines, the coordinate lines make the field \((Xl_1,Yl_2,Zl_3)\) for linear \(l_i\). The three pair sums force \(l_i-l_j\) to be multiples of the corresponding sums. The three sums are independent in odd characteristic, so the differences vanish and the field is radial. Thus \(e_0\le6\). For \(d\ge5\) use \(e_0\le7\). In every case the adjusted degree is at most \(-1/2+2\theta\).

**Inseparable directions.** If there are no distinct conjugates the direction is defined over a purely inseparable extension of the function field. As in the cited lemma, it suffices to work in \((F^j)^*T_S\) on \(S\) and divide by \(p^j\), now truncating normal orders at \(p^j\theta\). If the canonical connection preserves the line, its coordinate ratio is a \(p\)-th power, and both the degree and the extra order are \(p\) times those at the preceding level. Otherwise put \(P'=p^j,\ j\ge1\), with \(M\) the line and \(b_*\) the normalized sum of truncated orders before dividing by \(P'\). The second fundamental form is a nonzero map from \(M^2\) to \((F^j)^*\det T_S\otimes\Omega^1_S\). At a conic the connection is ordinary differentiation in the pulled-back adapted frame. For a primitive vector \((f,g)\) with \(f\) normal, \(f\,dg-g\,df\) vanishes to order at least \(\operatorname{ord}(f)-1\) when that order is positive. The case \(f=0\) identically would give a zero second fundamental form. Using the unweighted cotangent line bound \(1/2\) from Lemma 3 gives
\[
       2\deg M\le -P'+1/2-b_*+4,\qquad b_*\le4\theta P'.
\]
This proves (2), with the error from the first level where descent stops.

## 4. An upper bound for the dual sections

By Serre duality we must bound \(h^0(\mathcal K^\vee(D))\). This section and §5 contain the main new argument for review.

Filter first by the positive-slot symbols, ordered lexicographically from the top level by total exponent at that level. Before dualizing, these are the tensor products of symmetric powers of Frobenius pullbacks of \(\Omega^1_S\) in [Lemma 4](https://arxiv.org/html/2612.17510v2#S4.SS1). The filtration restricts to the imposed normal conditions. In an adapted chart the conditions are diagonal in the monomial basis. Thus in the **dual** symbol, with total degree \(q=\sum_j p^j u_j\le B\) for level exponents \(u_j\), the coefficient at normal exponent \(n\) may have a pole of order at most
\[
                       (\mu B-n)_+                                     \tag{3}
\]
at a conic. Here \(n\) counts normal slots with weights \(p^j\), as in §2. Poles at the exceptional curves can be bounded by the full \(\lambda B E\), of \(D\)-degree zero. The common twist is \((1+tP)D\).

Refine each untwisted dual representation by subquotients of the form
\[
              W\subseteq \operatorname{Sym}^{r}T_S\otimes(\det T_S)^i,
              \qquad  r=q-2i .
\]
Indeed a dual symmetric power embeds in a tensor power of the dual, and a Frobenius pullback of \(T_S\) embeds by powers in \(\operatorname{Sym}^{p^j}T_S\). Products of binary symmetric powers have the multiplication filtration with determinant kernels used in Lemma 4. Intersect that filtration with the subrepresentation. The resulting \(W\)'s can be proper submodules in positive characteristic. No complete reducibility is assumed.

These operations on the generic fiber give a filtration by saturated subsheaves using intersection. The subquotients inject generically into the indicated bundles. At a conic, projection to a subquotient preserves the coefficient bounds in an adapted basis. Indeed over the constant field all the representation inclusions and quotient maps preserve the two diagonal weights. Within one weight space, taking a constant linear subspace of the local lattice and projecting it cannot increase the pole allowance common to that weight. At the other prime divisors we use the regular lattices or the uniform exceptional allowance. A torsion-free quotient has no sections supported only in smaller dimension. In particular a possible deficiency of these images at isolated points only decreases the upper estimate. For the new symmetric power the allowance at ordinary normal exponent \(j\) is \((M-j)_+\), where \(M=(\mu B-i)_+\), because the determinant uses \(i\) normal factors.

Set \(\theta r=\min(M,r)\), taking \(\theta=0\) if \(r=0\). For all \(0\le j\le r\),
\[
                       (M-j)_+\le M-\theta j .                         \tag{4}
\]
I claim that a subquotient of rank \(h\) as above contributes at most
\[
  8h\, (S_i+1)_+^2,\qquad
  S_i=1+tP-q/2+4M-2\theta r+9q/(4p) .                                  \tag{5}
\]

**Bound on the determinant of any generically independent sections.** First take any positive number \(a\) of tensor copies, allowing also a twist by a divisor of normalized degree \(l\) on the tensor product, in place of the common twist. The pole bound for the product at normal index \(j\) is \(aM-\theta j\) by (4). Refine the symmetric power factors again. For a nonzero section, some first nonzero image has an additional determinant power \(b\), leaving symmetric degree \(R=ar-2b\). Its coefficient at index \(j\) has valuation at least \(-aM+\theta b+\theta j\) along a conic. Away from the conics there is at most an exceptional divisor allowance and the stated twist. These statements apply to tensor products of sections and sums of those products, including the alternating tensor of generically independent sections.

Split the resulting binary form into \(R\) primitive directions over a finite extension of the function field, using the normalization of \(S\). At a divisor over a conic take the minimum of the coefficient valuations minus \(e\theta\) times the normal exponent. This weighted valuation is additive on products by the Gauss rule, or by taking the leading terms in the associated graded polynomial ring. On a primitive vector it is \(-e\theta+\min(e\theta,b')\) for normal valuation \(b'\). Thus the scalar multiplying the primitive factors has valuation at least
\[
       -e(aM-\theta b-\theta R)-\sum_{\text{factors}}\min(e\theta,b').
\]
Equivalently its line bundle is the product of the direction lines with the indicated determinant and twist, with these further pole allowances. Taking normalized degrees, using (2) on each factor, gives the necessary inequality
\[
\begin{aligned}
 0&\le l-(ai+b)+(-1/2+2\theta+9/(4p))R
                           +4(aM-\theta b-\theta R)\\
  &\le l+a(-q/2+4M-2\theta r+9q/(4p)).
\end{aligned}                                                          \tag{6}
\]
This applies also when \(R=0\). In particular a section twisted down by \(kD\) requires \(k\le S_i\).

For a space of such sections twisted down by \(kD\), let \(\mathcal F\) be its generated subsheaf, of rank \(a>0\). The determinant of \(\mathcal F\), taking the double dual, maps generically into the tensor power above. In codimension one its local generator comes from an alternating product of sections generating the lattice there. This needs only the alternating injection on a free module, valid even when \(a!\) vanishes in the field. Apply (6) with
\(l=a(1+tP-k)-\deg\det\mathcal F\).
Thus \(\deg\det\mathcal F\le a(S_i-k)\).

**Restriction.** A general member of \(|D|\) is smooth and integral, avoids the exceptional and finite bad loci and has degree 16 against \(D\). This follows by taking a general hyperplane on the normal complete intersection and pulling back. The restriction of the generated sheaf there is generated and has ordinary degree at most \(16a(S_i-k)\). Its section dimension is at most degree plus rank, by taking \(a\) independent sections and bounding the quotient of finite length. This bounds the image of the original space on the member. The kernel is the space with one more \(D\) subtracted. Sum for \(k=0,\dots,\lfloor S_i\rfloor\), using \(a\le h\), to obtain (5). If \(S_i<0\) there are no sections.

## 5. From the ranks to two small integrals

One cannot count a proper submodule as a full symmetric power in (5). Here is the use of its actual torus weights. The expression in \(S_i\) after removing \(1+tP+9q/(4p)\) is
\[
       \max(-q/2,\ 2\mu B-2i-q/2,\ 4\mu B-5q/2).
\]
Put \(\eta=1/5000\) and take \(p>A\). We have \(2/B+\delta+9/(4p)+4/A<\eta\). In estimating \((S_i+1)_+^2/B^2\), the term \(-q/2\) cannot matter. It can dominate the second only if \(i\ge\mu B\), in which case it contributes zero. The positive maximum squared is bounded by the sum of the squares of the other two positive parts.

The third term is bounded after scaling by \(f(u,v)^2\), where
\[
             f=(4\mu+\eta-5(u+v)/2)_+ .
\]
For the second, put \(x=(2\mu-2i/B-q/(2B)+2/B+\delta+9/(4p))_+\). I claim that \(h x^2\) is at most four times the sum over the weights of \(W\) of
\[
             g(u,v)=(2\mu+\eta-(u+v)/2-2u)_+ .                         \tag{7}
\]
The weight of a monomial of normal exponent \(j\) in the symmetric factor has \(u=(i+j)/B,\ v=(q-i-j)/B\).

Indeed \(W\) is spanned by a subset of the monomials since it is invariant under the diagonal torus. In each occupied residue class modulo \(P\) it contains **every** exponent between 0 and \(r\) in that class. If \(j\ge P\), the coefficient of the exponent \(j-P\) under a triangular change is \(\binom jP\), nonzero since \(j\le r\le AP<pP\). This follows by expanding \((1+X)^j\) in base \(p\) in characteristic \(p\). The reverse move uses \(\binom{r-j}P\). Thus the occupied class has exponents \(w+kP\) for \(0\le k<M'\), with \(w<P\) and \((M'-1)P\le B\). In particular
\[
                    (w+kP)/B\le k/M'+2P/B.
\]
If \(x>0\), the mean of (7) on the string is at least the left endpoint sum for \((x-2z)_+\) on \([0,1]\), hence at least its integral \(x^2/4\) since \(x<2\). This proves the claim. The full multiset of weights over the subquotients equals the original multiset of arrays since the torus weight dimensions add under filtrations. Putting (5) together with (7) yields
\[
             h^2(\mathcal K)/(NB^2)\le \mathbf E(32g+8f^2).             \tag{8}
\]

## 6. A positive margin at length eleven

Use \(d=21,\ h=\sum_{i=1}^{10}1/i,\ h_2=\sum 1/i^2\). For the continuous calculation \(u=\sum z_{i,1}/i,\ v=\sum z_{i,2}/i\) on the uniform simplex of twenty coordinates and a slack coordinate. We have \(\mathbf E u=h/d,\ \mathbf E u^2=(h^2+h_2)/(d(d+1)),\ \mathbf E uv=h^2/(d(d+1))\).

The one-variable partial moments use the [divided difference formula in §4.2](https://arxiv.org/html/2612.17510v2#S4.SS2). For \(k=1,2\), the mean of the positive part to power \(k\) of a linear form in \(d\) barycentric coordinates with coefficients \(a_i\) is the divided difference at those knots of \(x_+^{d+k-1}\) divided by \(\binom{d+k-1}{k}\). Repeated knots use derivatives divided by factorials. This evaluates (8) directly, including the collisions among the coefficients of \(g\). A mixed moment with one factor \(v\) and a function of \(u\) uses one extra zero coefficient and the factor \(h/d\).

For the crossing term, expand the two lower excesses as \(\lambda-u+(u-\lambda)_+\) and \(\mu-v+(v-\mu)_+\). The missing product of upper excesses has mean
\[
 \frac1{d(d+1)}\sum_{i,j=1}^{10}(-1)^{i+j}
 \binom{10}{i}\binom{10}{j}
 \frac{(1-i\lambda-j\mu)_+^{d+1}}{ij}.                                  \tag{9}
\]
To see this, condition on the two group masses \(x,y\) with density \(20!x^9y^9/(9!)^2\) on \(x+y\le1\). The first group's conditional mean excess is
\(\sum_i(-1)^{i-1}\binom{10}{i}(x-i\lambda)_+^{10}/(10 i x^9)\)
by the same divided difference with knots \(1/i\). Do the same for the other group. The powers in the density cancel. Translating by \(i\lambda,j\mu\) and integrating the remaining two powers gives (9).

| Contribution | Continuous mean, rounded |
|---|---:|
| Original bundle | −0.0931937210 |
| Exceptional curves | +0.0885965282 |
| Conics | +0.0026269804 |
| Crossings | +0.0043578470 |
| Total Euler term | +0.0023876345 |
| Upper bound for dual sections | 0.0004692292 |

For the discrete comparison take the same half-open cells as the preprint, now of side \(jp^j/B\). The sum of all sides is at most \(\Delta=21/A\) for \(p>A\). Their union contains the simplex up to null sets and lies inside its dilation by \(1+\Delta\). The function \(F-32g-8f^2\) on \([0,1+\Delta]^2\) has absolute value at most 400 and Lipschitz constant at most 2000 for the maximum norm, by bounding the displayed products on each side of the break lines. Both \(u,v\) change by at most \(\Delta\) in a cell. The combined error including the lower order Euler term is at most
\[
                 2000\Delta+800((1+\Delta)^{20}-1)+8/A<0.0008 .
\]
[Exact rational calculations](cuboid_eleven.py) give \(\mathbf E_{\rm cont} F>0.00238\) and \(\mathbf E_{\rm cont}(32g+8f^2)<0.00047\). Therefore, subject to the geometric estimates,
\[
                h^0(\mathcal K)\ge\chi(\mathcal K)-h^2(\mathcal K)
                         > 0.001\, N B^2 .
\]
This gives a nonzero section in the original negative twist. It is essential that the conics only enter the dimension argument. A positive Witt slot of a multiple of a vector \(G\) need not be divisible by \(G_0\), so an added normal condition alone would not give extra contact in the arithmetic substitutions.

## 7. A smaller sign descent and the global cutoffs

In [Asiryan §4.3](https://arxiv.org/html/2612.17510v2#S4.SS3) the sign product initially uses all 64 translates of a section. Instead take a sign eigenvector in the nonzero section space. The sign action on the lift preserves the two sets of marked curves and their conditions, or one can work in the ambient bundle after proving nonvanishing. The tautological twist carries its natural linearization. Simultaneous negation acts trivially as \(tP\) is even. The projective sign group is an elementary abelian 2-group in odd characteristic, so simultaneous diagonalization applies. In the notation of the preprint \(F(y)^2\) is invariant under every sign. The expression is nonzero by dominance of the same open cover. Its weight after passing to the three squared coordinates is \(-tP\), and its pole on a branch line is at most \(2AP\).

Thus set
\[
                 r=2A,\qquad a=7r-t=6999950000<2^{33}.
\]
Multiplication by \(\prod L(X_0)^{rP}\) over the seven lines produces a polynomial of weight \(aP\). At a single substituted form or at a triple the regularity argument using the ordinary local lift or the resolved direction is unchanged. Squaring preserves regularity. This gives the required orders \(2rP,6rP\). The unit action follows by extracting a square root of the Witt unit as in the preprint. The eigenvector simplification can also be tested separately at length twelve.

For the translated contact construction in [§§5.3–5.4](https://arxiv.org/html/2612.17510v2#S5.SS3) keep the geometric \(t=50000\) distinct from the loss \(t'=1562\) used in \(b_{\nu j}=2rk_{\nu j}-t'\). We have \((s+2)(6s+1)=871<t'\). The lower bounds on single and double partial degrees are still \(r,3r\). The total degree changed, so in (12) the available gap in units of the logarithmic height is at least
\[
            2t\frac{\ln a_3}{\ln c}-7t'-7r/10^{12}>40t'
\]
for the largest edge \(a_3\), since \(a_3\ge c/\sqrt3\) and \(\ln c>100\). This suffices wherever (12) was used. The denominator restoration and the simultaneous elimination in [§5.5](https://arxiv.org/html/2612.17510v2#S5.SS5) give \(u_0=a,\ u_{j+1}=u_j(u_j+1)(u_j+2)/2\), now **ten** iterations. The restored degree is at most \(11^2(u_{10}+2)+\max(a,33)\). It has 1,901,663 bits. A convenient upper bound is \(L=2^b\), \(b=1950000\), since \(33\cdot3^{10}+10\le b\).

Use the [height bookkeeping](cuboid_witt_bound.md) with these replacements. Set \(n_0=2000020000,\ \chi=L^{-n_0},\ W_0=\binom{13}3=286\). Write \(h=\ln c\). The remaining size comparisons in [§§5.6–5.8](https://arxiv.org/html/2612.17510v2#S5.SS6) have the same slack. In particular \(92\cdot6r,\ 2^{92}s,\ 2^{4s^2}<L\), \(4\chi L^3<1/(2\cdot10^{12})\), and \(K>L^{100(n_0+300)}\). With \(C_0=L^{100},\ \rho=\zeta=\chi L^{-110}\), the transfer inverse and dimension constant are bounded by \(L^{n_0+221}\) and \(L^{(n_0+222)W_0}\). The two degree losses use \(K\chi/2>2L+2,\ K(1-\chi/2)>L^3\). The final target comparison uses \(\chi/4-3\rho C_0-2/K>(C_0+1)\zeta\). The prime contacts, helper construction, and representative arguments use the explicit arithmetic hypotheses of the preprint, now at \(s=11\). The one-target obstruction is stated for every integer \(s\ge2\).

For clarity, let \(R=L^{n_0+300}\). Use \(Q=K^2,\ n=K^{20},\ X=nB_{\rm obs}\) in each case.

* With the [pinned Lemma 5.4](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf), take \(M_{\rm thr}=R^{286},\ B_{\rm obs}=M_{\rm thr}^{1001},\ K=2^{2B_{\rm obs}^4}\). Then \(\log_2\log_2 K=4466106930525240000001\).
* With the [additional estimate in §4 of the previous note](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54), take \(B_{\rm obs}=R^{16},\ K=2^{R^{18}}\). That argument uses \(\ln C_{\rm dim}\le R\), retaining \(C_{\rm dim}\) itself in the packet ratios. Here \(\log_2\log_2 K=70200712530000000\). This use still needs verification of the modified proof.

In both cases \(c\ge T_4(\log_2\log_2 K+9)\) gives \(h>2^{X^3}\ge2L^{10^{17}}\). The desired arithmetic conclusion is a nonzero homogeneous equation of degree at most \(L\) on the squared edges, with coefficient log sum \(h_*\le4\chi h+3\ln L\). It does not follow from the printed Proposition 7 alone. Apply [the projection argument in §3](https://arxiv.org/html/2612.17510v2#S3) before the last rounding, which gives
\[
 h\le 3\big((960L)^{2\cdot10^9}(1+L^{16}(1+h_*))
                         +(960L)^{4\cdot10^{16}}\big).
\]
Here \(10\cdot 2\cdot10^9\le19000b\). The first summand inside the parentheses is bounded by \(L^{2000019017}(1+h_*)\), the other by \(L^{6\cdot10^{16}}\). Absorbing the coefficient of \(h\) gives \(h\le2L^{10^{17}}\), a contradiction. This proves the two conditional implications at the start. Neither one proves a height bound from the section calculation alone.

## 8. Candidate bounds over a supplied interval

The [earlier relative search](cuboid_witt_cover.md) for \(H\ge T_4(390000000000000000)\) cannot be directly cited at the smaller proposed ceiling. The following parameter choices restore coverage. In each case keep the entire interval \(c\le H\) in view, with \(H\) an integer. To cover all heights one separately needs the corresponding global cutoff.

**Using the original obstruction thresholds in a search at the smaller ceiling.** In the length-eleven transfer change \(n_0\) to 31000. With the first prescription in §7 the threshold index becomes \(69893864040000010\). Take \(H\ge T_4(7\cdot10^{16})\). For a primitive irreducible factor through the point apply the univariate substitution estimate of [§3 of the relative search](cuboid_witt_cover.md#3-a-factor-of-degree-greater-than-the-auxiliary-degree), giving log sum at most \(5\chi h\). If its degree were at most \(k=2^{20}\), use the last projection display with \(k\) in place of \(L\). Since \(960k<2^{30}\) and \(30\cdot 2\cdot10^9+20\cdot16+10<31000b\), the coefficient of \(h\) is less than \(1/2\). The constant terms are smaller than \(h/2\). Thus the degree exceeds \(k\). The dimension-33153 construction in [§7 of the relative search](cuboid_witt_cover.md#7-a-smaller-lattice-if-the-objective-is-one-sixteenth) works unchanged and gives \(H^{29/512}\) projected trials. Only the smaller global height proof itself needs the second obstruction prescription for this version.

**An even smaller exponent with large lattices.** Use \(n_0=1900000000,\ k=2^{900000}\). The two choices of obstruction give transfer threshold indices \(4242759189909240000010\) and \(66690010530000009\) respectively. Each has a gap of at least 900000 to its corresponding proposed cutoff index. Now \(900000\cdot 4\cdot10^9+4<bn_0\). Hence [Proposition 2, inequality (4)](https://arxiv.org/html/2612.17510v2#S3) excludes factors of degree at most \(k\) through the point under the same relative log sum bound. For each prescription, at any \(H\) at least its cutoff, put \(Y=\lfloor H^{1/2^{899998}}\rfloor\). Then \(Y\) reaches its transfer threshold, \(H^2\le Y^k\) and \(\ln H/L\le\ln Y\).

The [list and local lattice proof in §§4–6](cuboid_witt_cover.md#4-the-list-for-a-single-supplied-bound) uses only \(k<L\), the coefficient budget \(28L^3\chi<1\), the root and threshold inequalities, and the large size of \(Y\) compared with the fixed parameters. In more detail, the arrays number at most \(Y\), \(J=L^2+1\) primes in \((Y^8,Y^9]\) suffice since \(2+ke<8J\) for \(e\le L\), and the LLL vanishing proof uses \(4k^2\le8\binom{k+2}{2}\). Singular intersections and Cartesian products of rational resultant roots cost at most \(Y\) per array or per lattice respectively. Include the small edge triples and three row projections. The count becomes
\[
                \#\text{trials}\le Y^{24}\le H^{3/2^{899995}} .          \tag{10}
\]
The exponent is approximately \(10^{-270925}\) in size. Even this is much too large at these heights. The lattice dimension alone exceeds \(2^{1799999}\). These are upper bounds on candidate trials of a different procedure. They do not bound its bit complexity or the number of all survivors of the original sieve.

## 9. Review priorities and scope of verification

1. Check (2) on covers, in particular the loss at a conic for the canonical connection and the use of a sign-invariant direction when the estimate fails.
2. Check (3) through (6) in positive characteristic. The weight-space projection, extra determinants in tensor powers, and determinant of the generated subsheaf are essential. Using the entire unmodified dual with a blanket \(\mu BC\) twist would lose the estimate.
3. Check the intersection term, the weight strings and the use of the sign eigenvector, independently of the changed arithmetic thresholds. The higher-dimensional cover in (10) and the smaller-dimensional version are different algorithms.

[Lean](../CuboidEleven.lean) proves supporting algebra and inequalities, including the curve sums, the invariant-line cases given the tangency counts, wedge and Frobenius inequalities, pole and tensor estimates, the weight-grid comparison, the margin from the supplied bounds, the degree recurrence, and both implications from explicit equation and plane hypotheses to a cutoff and finite-search equivalence. It does **not** formalize the sheaf, existence of a section, characteristic-\(p\) arguments, integrals, arithmetic obstruction, or complete search construction.

The [Z840 replay](cuboid_eleven_receipt.txt) built the module with Lean 4.29.1. [Python](cuboid_eleven.py) used exact rational moments, including repeated knots, checked the 192 crossings and distinct directions over five prime fields, tested 115,974 weight strings, and computed the degree recurrence with GMP. The numerical controls took 0.22 seconds wall time and 14,520 KiB peak resident memory excluding the build. They do not test a global perfect cuboid search. No completed ratio, mismatch, rank or GPU campaign was rerun.
