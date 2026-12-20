# Bounding one forced component by a tangent derivation

The [repeated version](cuboid_flag.md#9-extending-the-argument-to-every-slot) proposes a way to use this direction argument across all slots. The certificate induction there has additional proof obligations.

17 December 2026 · [Lean](../CuboidTangent.lean) · [Finite field controls](cuboid_tangent.py) · [Runner](cuboid_tangent_run.sh) · [Z840 receipt](cuboid_tangent_receipt.txt)

**Proposed elimination lemma and conditional application.** An individual high-degree component of the [common divisor obstruction](cuboid_common_form.md) can be attacked by choosing the elimination *after* fixing that component. I get a quadratic upper bound \(4u^2\) for its degree at the final step where the ordinary determinant bound is cubic in \(u\). The identity itself can be much larger. The proof uses the tangent direction at a generic point of the component. The principal question for review is whether the passage from identities modulo the component to the permitted global identities of [Asiryan v2, §5.5](https://arxiv.org/html/2612.17510v2#S5.SS5) and the partial-row argument work together.

Combined with [the length-eleven proposal](cuboid_eleven.md), this would change the two corresponding conditional bounds to \(T_4(31\cdot10^{20})\) and \(T_4(48\cdot10^{15})\). These depend on additional arguments. The local statement below can be examined independently of the cuboid assumptions. It does not require proving the order-37 or wider derivative versions of the common divisor test.

## 1. Local statement

Let \(u\ge4\) be an integer, \(p\) a prime sufficiently large in terms of \(u\), \(K=\overline{\mathbb F}_p\). Work with two length-two Witt vectors with slots \((x,U),(y,V)\), of weights \(1,p\) each. Let \(F\ne0\) have weighted degree at most \(up\). Set
\[
        D_x=\partial_x-x^{p-1}\partial_U,\qquad
        D_y=\partial_y-y^{p-1}\partial_V .
\]
These are the invariant first derivatives in the base increments. They commute, \(D_x^p=\partial_U,\ D_y^p=\partial_V\).

**Claim.** For each irreducible \(g\in K[x,y]\) of degree \(e>4u^2\), there exists an ordinary polynomial \(B(x,y)\) with \(g\nmid B\) and an identity
\[
                 B(x^p,y^p)=\sum_\alpha R_\alpha\partial^{[\alpha]}F,    \tag{1}
\]
where the derivatives are invariant Witt translations through weight \(8p\), and we use the uniform allowance \(\deg R_\alpha+up\le8u^6p\) in weighted degrees. This includes the products, and the allowance is invariant under invertible linear changes of the two Witt vectors. We may take \(p>100u^6\). Only large certificate primes are needed. In particular all the degree bounds below on ordinary direction equations are less than \(p\). The coefficients of \(B\) may depend on \(g\) and \(p\).

To avoid a labeling issue, the Frobenius component of a polynomial \(A(x,y)\) is denoted by \(A_{ij}\) when
\[
       A(x,y)=\sum_{0\le i,j<p}x^i y^j A_{ij}(x,y)^p .
\]
If \(g^p\nmid A\), at least one \(A_{ij}\) avoids \(g\). Its \(p\)-th power is of the form (1), with \(B\) the **coefficientwise** \(p\)-th power of \(A_{ij}\). This gives \(g\nmid B\) directly when \(g\) is defined over \(\mathbb F_p\), which suffices for the application. For general \(g\) run the construction below on its coefficientwise inverse Frobenius conjugate instead. The degree is unchanged.

## 2. A scalar modulo the curve is sufficient

Write \(R=K[x,y]\), \(k_g=\operatorname{Frac}(R/(g))\) and \(N=\binom{u+2}{2}\). Exchange \(x,y\) and the corresponding top slots if necessary to have \(g_y\ne0\bmod g\). For \(e>u^3\) this condition is unnecessary. Over the field of fractions of \(R\), the span of rows \(D_x^iD_y^jF\) with \(i+j<N\) contains 1. This is the ordinary argument of [the simultaneous elimination](https://arxiv.org/html/2612.17510v2#S5.SS5). The span stabilizes since the top-slot degree is at most \(u\) and equality at any two consecutive stages implies stability under both operators. Then ordinary top derivatives belong by the \(p\)-th iterate identities. A highest term gives a nonzero constant since \(p>u\). Choose independent rows and a nonsingular coefficient minor. Cramer's rule gives
\[
             0\ne A_0(x,y)=\sum c_{ij}(x,y)D_x^iD_y^jF,\quad
                   \deg A_0\le uNp\le u^3p .                           \tag{2}
\]
The minor includes the constant column since 1 belongs to the row span. The sum of each term's multiplier and row degrees is at most \(u^3p\). If \(e>u^3\), already \(g^p\nmid A_0\).

For the rest assume \(4u^2<e\le u^3\). It suffices that
\[
    1\in {\rm span}_{k_g}\{\overline{D_x^iD_y^j F}: i+j\le 3p\}
                  \subset k_g[U,V]_{\le u}.                           \tag{3}
\]
Indeed the same minor argument over \(k_g\), taking actual polynomial minors before reduction, yields a combination \(H_1=c_1+g W_1\) with \(c_1\in R,\ g\nmid c_1\). The degree budget is still \(u^3p\). A deficient rank here causes no problem. The lifted combination is allowed the error \(g W_1\).

To raise the order without increasing the polynomial degree by a factor of \(p\), recursively put
\[
 H_{j+1}=j g_y H_j-gD_y H_j,\quad
 c_{j+1}=j g_y c_j-g\partial_y c_j,\qquad 1\le j<p .
\]
Since \(D_y g=g_y\), if \(H_j=c_j+g^jW_j\) then \(H_{j+1}=c_{j+1}-g^{j+1}D_yW_j\). The residue of \(c_{j+1}\) is nonzero. Each step adds at most \(e\) to the degree bound and one to the derivative order, by the product rule. Thus \(H_p=c_p+E,\ E\in(g^p)\), has a representation through derivative weight \(4p\) with degree budget \((u^3+e)p\).

Write \(A_0=g^d a_0,\ g\nmid a_0\), and take \(n=u^3\), so \(d\le np\). Then \(a_0 E^n\) is a polynomial multiple of \(A_0\). Also \(c_p^n-(-E)^n\) is a multiple of \(H_p\). This gives a representation of the scalar \(a_0 c_p^n\), nonzero modulo \(g\), with the same derivative budget and degree at most \(n(u^3+e)p+u^3p\). This step uses multiplication of an identity by a polynomial, so there is no factor of \(n\) in the derivative order.

For either scalar, Frobenius extraction adds at most \(2(p-1)\) in derivative weight and multiplier degree by [§5.5, Frobenius descent](https://arxiv.org/html/2612.17510v2#S5.SS5), or by translating \(x,y\) and truncating each increment modulo its \(p\)-th power. This gives (1) with room in both allowances. It remains to prove (3).

## 3. Tangency supplies a free top-slot derivative on the residue field

Suppose (3) fails. In \(k_g\) put
\[
         \gamma=-g_x/g_y,\qquad \partial x=1,\quad\partial y=\gamma .
\]
The field is finite separable over \(K(x)\), so \(\partial^p=0\) there. Extend to
\[
            T=\partial-x^{p-1}\partial_U-\gamma y^{p-1}\partial_V .
\]
This is the restriction of \(D_x+\gamma D_y\) in the sense that applying it to a reduced row gives the sum of the corresponding reduced derivatives. One has
\[
                       T^p=\partial_U+\gamma^p\partial_V.               \tag{4}
\]
Indeed the \(p\)-th iterate is a derivation. Its value on \(V\) follows from
\(\partial^{p-1}(y^{p-1}\partial y)=-(\partial y)^p\).
To check this, form the truncated Taylor polynomial \(Y(t)=\sum_{j<p}\partial^j y\,t^j/j!\). The Taylor polynomial of \(\partial y\) is \(Y'(t)\) because \(\partial^p y=0\). In \(Y^{p-1}Y'\) the coefficient of \(t^{p-1}\) is \((\partial y)^p\). Expand about \(Y(0)\). All terms with fewer than \(p-1\) powers of \(Y-Y(0)\) are derivatives and contribute zero. Multiply by \((p-1)!=-1\). The value on \(U\) is the case \(y=x\).

Start with the span of reduced rows through order \(2(p-1)+u\). Close it under \(T\) by adding iterates. It stabilizes within \(N\) enlargements by the Leibniz rule and the dimension of the top-slot polynomial space. Each enlargement increases the needed ordinary row order by at most one, even when differentiating coefficients in \(k_g\). As \(2(p-1)+u+N<3p\), the stabilized space \(W\) is contained in the right side of (3). It is stable under (4) and does not contain a nonzero scalar. We have not paid \(p\) ordinary steps for each application of (4).

## 4. Finding the direction equation and retaining its multiplicity

Let \(d\le u\) be the largest total degree of \(F\) in \(U,V\), and \(F_d\) that homogeneous part. Use a direction indeterminate \(z\). Write
\[
              F_d(x,y,1,z^p)=\sum_{i,j<p} x^i y^j H_{ij}(x,y,z)^p .
\]
Every component has \(x,y\)-degree and \(z\)-degree at most \(u\). For \(0\le a,b<p\), apply (4) exactly \(d\) times to the reduction of \(D_x^aD_y^b F\). The scalar obtained is \(d!\) times the ordinary derivative in \(x,y\) of \(F_d(x,y,1,z^p)\), evaluated at \(z=\gamma\), since differentiating a top slot lowers its degree. This scalar must vanish. Hence
\[
                         H_{ij}(x,y,\gamma)=0\quad\text{in }k_g        \tag{5}
\]
for every \(i,j\). Indeed the derivatives of orders below \(p\) in each variable leave all \(p\)-th powers alone. Descending in the two exponents gives a triangular system with nonzero factorials on the diagonal. This argument also treats \(d=0\), where (5) would force \(g\) to divide a nonzero polynomial of degree at most \(u\).

Choose an irreducible factor \(A(x,y,z)\) of one nonzero \(H_{ij}\) vanishing under (5). It has positive \(z\)-degree since \(e>u\). If another nonzero component were coprime to \(A\), the nonzero resultant in \(z\) would vanish modulo \(g\) and have degree at most \(2u^2\), impossible. This uses the polynomial Bézout identity for a resultant, so a vanishing leading coefficient at the specialization is harmless. Put
\[
     m=\min_{H_{ij}\ne0}\operatorname{ord}_A H_{ij}\ge1,\qquad
     a=\deg_z A,\quad b=\deg_{x,y}A,\qquad ma,mb\le u.                  \tag{6}
\]

Pass temporarily to \(K(x,y)(\alpha)\) where \(A(x,y,\alpha)=0\). It is a separable extension since \(a\le u<p\). The top homogeneous polynomial \(F_d(x,y,1,Z)\) has root \(Z=\alpha^p\) of multiplicity **exactly** \(m\). For the lower bound substitute \(Z=z^p\) and use (6). For equality, after division by \(A^{mp}\) at least one coefficient of the component expansion survives at \(\alpha\). The monomials \(x^iy^j,\ 0\le i,j<p\), remain independent over the \(p\)-th powers of this separable field. One can apply the same descending ordinary derivatives, which extend over the field. Thus there is no cancellation at \(\alpha\), and substitution by \(z^p\) multiplies the root order by \(p\).

Write \(U=t,\ V=N'+\alpha^p t\) and let \(h\) be the largest exponent of \(t\) occurring in the **whole** polynomial \(F\) after this change. Its coefficient is \(B(N')\ne0\), of degree \(k\) in \(N'\). The top part supplies a nonzero term \(t^{d-m}(N')^m\) which no lower total degree can cancel. Therefore
\[
                          h\ge d-m,\qquad k\le d-h\le m.               \tag{7}
\]
Keeping \(h\) separate from \(d-m\) is necessary. Lower total degrees can supply larger powers of \(t\).

## 5. A small nonzero resultant

On the coefficient of \(t^h\) the two operators become
\[
    L_x=\partial_x+\alpha^p x^{p-1}\partial_{N'},\qquad
    L_y=\partial_y-y^{p-1}\partial_{N'} .
\]
In fact \(D_x\) also contains \(-x^{p-1}\partial_t\), which cannot affect the leading coefficient. Both operators kill \(\alpha^p\) and commute. On this field \(L_y^p=\partial_{N'}\) since the \(p\)-th iterate of \(\partial_y\) on the coefficient field is zero. Consequently the \(k+1\) rows
\[
                        B,L_y B,\ldots,L_y^k B
\]
in the powers of \(N'\) from 0 through \(k\) are independent. If the span stabilized earlier it would contain all ordinary \(N'\)-derivatives of \(B\) by iteration. Those already span the whole space as \(k<p\).

Make a polynomial matrix **before** specialization by using \(z^p\) in place of \(\alpha^p\), keeping exactly the coefficients of \(t^h(N')^j,\ 0\le j\le k\), and applying \(L_y\) to this truncated polynomial to construct the rows. Call the determinant \(\Delta(x,y,z^p)\). It is nonzero at \(\alpha\). Its \(x,y\)-degree is at most \((k+1)up\) and its degree in \(z^p\) at most \((k+1)u\). To see the first bound, the initial coefficients have degree at most \(up\) with a saving of \(p\) per top-slot factor. Each multiplication by \(y^{p-1}\) in \(L_y\) consumes one such factor.

The coefficients of \(t\)-degree \(>h\), or degree \(h\) and \(N'\)-degree \(>k\), discarded in constructing this matrix vanish in the extension. They are polynomials in \(x,y,z^p\) divisible by \(A^p\) in \(K[x,y,z]\). For this use separability in \(z\), which forces a zero at \(\alpha\) of a polynomial in \(z^p\) to have order at least \(p\), followed by Gauss's lemma. They therefore still vanish at \(z=\gamma\bmod g\) after any ordinary \(x,y\)-differentiations with \(z\) held fixed. Equivalently, one can first compute in the residue of the polynomial ring modulo \(A^p\), a differential ideal for these derivatives, then specialize.

All mixed ordinary derivatives \(\partial_x^i\partial_y^j\Delta\) with \(i,j<p\) vanish at \(z=\gamma\bmod g\). Here is why.

* In differentiating a determinant of these rows, replace the ordinary derivative of each row by \(L_x\) or \(L_y\). The extra terms in the sum cancel because the matrix of \(\partial_{N'}\) has trace zero. This identity is multilinear and also applies to singular matrices. Iteration gives sums of determinants with row orders at most \(k+2(p-1)\).
* At \(z=\gamma\) each of those rows, as a polynomial in \(N'\), is obtained by applying \((T^p)^h/h!\) to the corresponding reduced derivative of \(F\). Indeed (4) becomes \(\partial_t\), and all higher \(t\)-terms disappear by the preceding divisibility. Thus every such polynomial lies in \(W\), in the coordinates \(t=U,\ N'=V-\gamma^p U\).
* An invertible matrix on these \(k+1\) coefficients would put 1 in \(W\). This is excluded by the supposition that (3) fails.

Now expand \(\Delta\) into Frobenius components as for \(F_d\). The triangular argument gives their simultaneous vanishing at \(\gamma\bmod g\). Some component \(J\) is coprime to \(A\), because \(\Delta\) is nonzero at \(\alpha\). Both of its partial degrees are bounded by \((k+1)u\). Hence the nonzero polynomial \(\operatorname{Res}_z(A,J)\) is divisible by \(g\) and
\[
          e\le(a+b)(k+1)u\le 2(u/m)(m+1)u\le4u^2.
\]
This contradicts the choice of \(g\), proving (3) and the claim. The multiplicity in (6) pays for the size of the last determinant. Merely bounding \(k\) by \(u\) would lose a power here.

## 5a. One degree bound for the whole common factor, ignoring multiplicity

There is a stronger consequence. In the family of all identities (1) with the indicated budgets, **the sum of the degrees of the distinct irreducible factors common to every \(B\) is at most \(4u^2\)**. Work first with the corresponding inverse Frobenius conjugates of these factors as in §1. The family has a nonzero member by the ordinary determinant and Frobenius extraction. Each factor has degree at most \(u^3\). There are only finitely many, so we may arrange \(g_y\ne0\bmod g\) for all of them at once. Here are details of the coordinate choice.

Use an invertible linear substitution on the pair of Witt vectors with coefficients lifted from \(\mathbb F_p\) to length two. It is an additive group automorphism preserving slot weights, with linear base change. Translating by an increment commutes with applying the automorphism to that increment. Extraction of a coefficient of a given weight therefore gives a constant linear combination of invariant derivatives of the same weight. The budgets and the set of forced factors transform with the base coordinates, also after applying Frobenius. Each of the at most \(u^3\) factors forbids at most one direction over \(\mathbb F_p\) since its two derivatives do not both vanish. There are \(p+1\) choices.

Now (3) fails on every forced factor. Follow §§3–5, fixing **one** nonzero \(H_{ij}\) in §4 independently of \(g\). Factor this single polynomial with multiplicities \(d_A\). Assign each \(g\) to one factor \(A\) with \(A(x,y,\gamma)=0\bmod g\). Put \(a_A=\deg_z A,\ b_A=\deg_{x,y} A\). We have
\[
                    \sum_A a_A d_A\le u,\qquad \sum_A b_A d_A\le u.
\]
If \(a_A=0\), all assigned factors divide the same base polynomial \(A\). If some other component is coprime to \(A\), use one fixed such component. Every assigned \(g\) then divides a single nonzero resultant of degree at most \((a_A+b_A)u\). Otherwise \(m\le d_A\) in (6). The extension, leading tangent coefficient, determinant and choice of one component \(J\) coprime to \(A\) are all made over the generic base field using \(A\) alone. They require no choice of \(g\). Each assigned \(g\) then divides **the same** resultant in §5, of degree at most
\((a_A+b_A)(m+1)u\le2u(a_A+b_A)d_A\).
The same upper bound covers the first two cases. Summing gives \(4u^2\).

This establishes a bound on the radical of the common part. It gives neither a bound of \(4u^2\) on individual elimination identities nor a certificate that the radical itself lies in their ideal. Distinguishing these statements matters for another shortening.

## 6. Application to a large box

This part requires [the partial-row obstruction](cuboid_common_form.md#3-which-obstruction-hypothesis-is-required) for **all** identities within the allowances of (14), including the ones constructed here. It also requires the [length-eleven construction](cuboid_eleven.md), the external hypotheses there and the arithmetic transfer with the new parameters. None of these are asserted by the local lemma.

Use length \(s=11\), \(a=6999950000\) as in that note, and carry out nine ordinary shortening steps on the two vectors of [§5.5](https://arxiv.org/html/2612.17510v2#S5.SS5). At length two the bound is \(up\) with \(u=2^{650000}\) since \(33\cdot 3^9=649539\). Put
\[
 b=5000000,\quad L=2^b,\quad k=1300002,\quad 4u^2=2^k,\qquad
 n_0=530000000,\quad\chi=L^{-n_0}.
\]
The identity must be allowed a **larger** degree than the component. Raising (1) along the previous shortenings and composing derivatives costs at most \((8+9\cdot3)P\) in derivative weight on the original scale \(P=p^{10}\). The multiplier bound is at most \( (8u^6+9(u+2))P\), since at every prior step the next degree parameter is at most \(u\). Use \(R_0=32u^6\) to bound these multipliers and the base polynomial degree in the \(P\)-th powers. Restoring the third coordinate as in the preprint costs a base-slot power of degree \((sR_0+a)P\) and multiplier degree at most \((sR_0+35)P\). Both degree factors are below \(2^{6\cdot650000+20}<L\), the order is below \(6sP\), and the energy is at most \(sLP\) by the slot weights. Denominator clearing introduces powers only of the third base coordinate. These inequalities retain the label budgets of §5.7. A choice of polynomial, direction or derivative depending on \(p\) occurs only in the certificate, after fixing the integer labels.

Suppose the transfer threshold is met and take the small homogeneous equation through the squared edges, using the ordinary elimination first. A primitive rational irreducible integral factor \(G\) through this point has log sum at most \(5\chi h\), \(h=\ln c\), by the [factor estimate](cuboid_witt_cover.md#3-a-factor-of-degree-greater-than-the-auxiliary-degree). The proof of [the common form argument, §§1–3](cuboid_common_form.md) still works with these \(L,\chi\), since the ratio exponent is much larger than 6000 and the height dominates \(2L^{10^{17}}\). In particular for every sufficiently large certificate prime each permissible elimination is divisible by \(G\bmod p\). Only order one is used.

The factor is absolutely irreducible. Otherwise its distinct geometric factors would be conjugate and would all vanish at the rational point. A nonzero first partial derivative of \(G\) then vanishes too. Its log sum is at most \(5\chi h+\ln L\), contradicting the small-equation resultant bound in §1 of that argument. Absolute irreducibility persists away from finitely many primes. For example, in a fixed degree the reducible projective forms are a finite union of images of projective multiplication maps, closed over the integers. The inverse image at this primitive form is a closed set of primes omitting the generic point.

If \(\deg G>4u^2\), dehomogenize its reduction at the third coordinate. This gives an irreducible polynomial \(g\) of the same degree, since \(G\) is not divisible by that coordinate. For each sufficiently large certificate prime (1) and restoration give a permissible elimination avoiding \(g\). This contradicts the required common divisor. Thus the box would yield
\[
        \deg G\le 2^{1300002},\qquad \ln\|G\|_1\le 5\chi h.              \tag{8}
\]
In fact the **sum** of the degrees of all distinct such \(G\)'s forced by boxes in this range is bounded by \(2^{1300002}\). For any finite subcollection the reductions are simultaneously irreducible and distinct outside finitely many primes. Choose the same initial section and the same nine shortenings for all of them, then apply §5a. The fixed data of the partial-row obstruction may differ by box, since only finitely many exceptional prime sets have to be avoided. This bounds every finite subcollection, proving the assertion. No claim is made that the ordinary degree bound on *every* elimination has changed.

## 7. Consequence and checks

Use the projection inequality before rounding as in [§7 of the length-eleven note](cuboid_eleven.md#7-a-smaller-sign-descent-and-the-global-cutoffs), with \(L_{\rm plane}=2^k\) in place of the identity degree \(L\). The relevant inequalities are
\[
\begin{aligned}
 (k+10)\cdot 2000000000+16k+10 &< b n_0,\\
 (k+10)\cdot 40000000000000000+10 &< b\cdot10^{17}.
\end{aligned}
\]
Thus (8) contradicts the projection bound when \(h>2L^{10^{17}}\). The two prescriptions for \(\log_2\log_2 K\) in the same section give \(3034633317716000000001\) and \(47700027000000000\). Adding 9 and rounding up gives respectively
\[
                c<T_4(31\cdot10^{20}),\qquad c<T_4(48\cdot10^{15}).
\]
Only the second requires the proposed change to [Lemma 5.4](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54). Both require all other inputs, including the new geometry and §6.

For an interval search at either limit one can still use [§8 of the length-eleven calculation](cuboid_eleven.md#8-candidate-bounds-over-a-supplied-interval), with the corresponding prescription there. In the search only, use \(b=1950000,\ n_0=1250000000,\ k_{\rm aux}=2^{600000}\). The transfer threshold indices plus 600000 fit below the respective limits, and \(600000\cdot4000000000+4<bn_0\). Thus the same proof gives at most \(H^{3/2^{599995}}\) trials at each corresponding \(H\) or larger. Or keep the smaller dimension 33153 and \(H^{29/512}\) by the same argument using degree 256 on smooth disks. These interval counts do not use the tangent lemma. The separate assertion that such a search covers every height does. All bounds remain impractical.

**Scope.** [Lean](../CuboidTangent.lean) checks the cancellation identity, nonzero residue implication, ideal power argument, degree, resultant and summation arithmetic, and the two cutoff implications given (8) and the plane input. It does not prove the tangent lemma, partial-row obstruction, geometric inputs or arithmetic transfer. [Sage on the Z840](cuboid_tangent_receipt.txt) checked the tangent operator and scalar lift on examples over four prime fields, including a nonlinear direction equation and repeated roots. A useful control is \(g=y-x^l\) and the second Witt slot of \(Y-X^l\) to a power \(m\). The normal determinant in that test vanishes to order \((p-1)m(m+1)/2\) along \(g\). For \(m\ge2\) every Frobenius component is indeed divisible by \(g\). The lemma avoids **high degree** components, and cannot be extended to a claim that every such determinant has trivial common factors. The toy tests used 1.56 seconds wall time, 12.01 seconds user CPU and 207,992 KiB peak resident memory excluding the build.

The next question is whether the direction and multiplicity argument can run through more than one shortening. It currently bounds individual irreducible factors after the last shortening. A new shortening needs a polynomial identity of controlled total degree. Feeding the factor degree back into the preceding recurrence without such an identity would be unjustified.
