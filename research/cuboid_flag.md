# Repeated tangent steps in the Witt elimination

The [local product refinement](cuboid_local_product.md) proposes replacing the eighth power in §9.2 by a fifth power. It uses a separate inverse at each root and retains the full multiplicities in the last product.

The newer [multiplicity argument](cuboid_jet_count.md) replaces the direction estimate with a count of components. Its [companion note](cuboid_jet_rigidity.md) studies when those components are actual lifts of curves. The new height calculation still needs the certificate induction below.

17 December 2026 · [Lean](../CuboidFlag.lean) · [Exact tests](cuboid_flag.py) · [Runner](cuboid_flag_run.sh) · [Z840 receipt](cuboid_flag_receipt.txt)

**Proposed proof for audit.** [Section 9](#9-extending-the-argument-to-every-slot) gives the strongest version, with conditional height \(T_4(1.32\cdot10^{15})\) if all the new steps hold. Even this height is vastly beyond direct computation. [Section 10](#10-verification-scope) distinguishes the formal checks from the proposed argument.

**Eight-step version.** The obstacle in the [one-step argument](cuboid_tangent.md) is that a small common factor of many eliminations need not be an elimination itself. This note proposes a way to apply the tangent argument eight times. It keeps two separate estimates. The identities used for detection can have very large degree. The equation forced by a failed detection has a much smaller degree. No power of the radical of an ideal is presumed to be a generator.

| Geometric construction | With the quoted numerical obstruction | With the additional numerical modification |
|---|---:|---:|
| [Asiryan's length twelve](https://arxiv.org/html/2612.17510v2#S4) | \(T_4(16\cdot10^{20})\) | \(T_4(2\cdot10^{16})\) |
| [Proposed length eleven](cuboid_eleven.md) | \(T_4(24\cdot10^{19})\) | \(T_4(37\cdot10^{14})\) |

These are **conditional** upper bounds on the primitive body, with \(T_0(n)=n,\ T_{i+1}(n)=2^{T_i(n)}\). The first row can be examined without the proposed new geometry. Both require this elimination proof, the partial-row use of the obstruction, the transfer with changed parameters, and the external inputs of [Asiryan v2, §§2–3](https://arxiv.org/html/2612.17510v2#S2). Only the last column needs the further [modification of Lemma 5.4](cuboid_witt_bound.md#4-a-smaller-threshold-requiring-review-of-the-proof-of-lemma-54). The four levels of exponentiation remain. The argument does not decide the existence problem or the dependence of any cosine pair.

## 1. The local question

Take two length-nine Witt vectors over \(K=\overline{\mathbb F}_p\), write their slots as \(x_i,y_i\), \(0\le i\le m=8\), and put \(P_i=p^i,\ P=P_m\). Write \(x=x_0,\ y=y_0\). Slot \(i\) has weight \(P_i\). Use the additive Witt translation derivatives \(\partial^{[\alpha]}\), with the rules of [§§5.4–5.5](https://arxiv.org/html/2612.17510v2#S5.SS5). An identity of order \(bP\) means a polynomial combination of these derivatives through weight \(bP\). Translating such a combination and extracting weight \(w\) increases the order by at most \(w\), by the product rule and associativity. It does not multiply the order by the number of summands.

Let \(d=300\) or \(1600,\ u=2^d\). Let \(F\ne0\) have weight at most \(uP\). Use
\[
   D_r=(4u)^{12^r},\quad E=u^{3^8},\quad k=(d+4)(2^8+1)+3 .
\]
The letter \(E\) is an ordinary degree bound. All sufficiently large primes are allowed after fixing the budgets. One may take \(p>(D_8 E)^{1000}\) in the local argument. We only need the case of a fixed absolutely irreducible polynomial \(g\) over \(\mathbb F_p\), with \(e=\deg g\le E\). For \(e>E\) an ordinary eight-step simultaneous elimination already avoids \(g\). Exchange the two vectors so \(g_y\not\equiv0\bmod g\).

**Claim.** If \(e>2^k\), there is an identity
\[
          B(x^P,y^P)=\sum_\alpha R_\alpha\partial^{[\alpha]}F,\qquad
          g\nmid B,\qquad {\rm wt}(\alpha)\le59P,                       \tag{1}
\]
with weighted degrees of the products and multipliers at most \(D_8 E^{200}P\). Here \(B\) is a polynomial in two indeterminates. The main proof obligations are the bounds in §§4–6. We need a nonzero left side avoiding the single specified \(g\), so the choice can depend on \(g,p\).

Write \(K_0=K(x,y)/(g)\) in the sense of the function field of the curve, and \(\gamma=-g_x/g_y\in K_0\). A **flag** here is a sequence of extensions from \(K_0\). In step \(i\), choose \(\nu_i\) algebraic over the preceding field or an independent transcendental, then adjoin a new independent transcendental \(t_i\). Evaluate
\[
                 x_i=t_i,\qquad y_i=\gamma^{P_i}t_i+\nu_i.              \tag{2}
\]
The previous coordinates are retained. In particular \(\nu_i\) may depend on earlier \(t_j\)'s. Call a flag bad if all the derivatives through weight \(24P\), including \(F\), vanish in its last field. There are two separate assertions.

1. A bad flag forces \(e\le2^k\), by a sequence of small determinants with a formal direction.
2. If there is no bad flag, a larger polynomial combination gives (1). At this step one must handle multiplicities, denominators and the possible absence of a preferred branch.

## 2. Projecting a bad flag

Use \(z\) as a formal direction, specialized to \(\gamma\) only in the vanishing test. At level \(i\), a polynomial \(H\) is in the slots through \(i\) and the letter \(z^{P_i}\). Give this letter weight \(P_i\) and suppose the joint weight is at most \(M P_i\). The test is that
\[
        H(\mathbf X+\Xi,z^{P_i})\big|_{\rm flag,\ z=\gamma}=0
\]
through increment weight \(3iP_i\), **modulo \(\Xi_{x,0}^{P_i},\Xi_{y,0}^{P_i}\)**. This weaker rectangular truncation is important. When \(i=0\) it asks only for the value. A bad flag passes the test at \(i=m\).

Work either with generic \(z\) or with \(z=\alpha\) over \(K(x,y)\), for an irreducible \(A(x,y,z)\) of positive \(z\)-degree below \(p\) satisfying \(A(x,y,\gamma)=0\) on the curve. Thus \(\alpha\) is separable. Suppose \(H\) is nonzero in the chosen extension. Replace \(x_i=t,\ y_i=N+z^{P_i}t\). Let \(h\) be the largest \(t\)-degree in that extension, and let its coefficient have \(N\)-degree \(l\). Take the coefficient through \(N^l\) as a polynomial \(C(N)\) over the original polynomial ring, without reducing the powers of \(z\). In the algebraic case every discarded coefficient at \(t\)-degree greater than \(h\), or degree \(h\) and \(N\)-degree greater than \(l\), is divisible by \(A^{P_i}\). Indeed, it vanishes at \(\alpha\), is a polynomial in \(z^{P_i}\), and the root is separable over the field of the other variables. Use Gauss's lemma after division. Such terms still vanish in the test, since the only varying variables of \(A\) are the two base variables. This is why the truncation was specified.

For the penultimate slot in the second vector take the invariant first derivative
\[
             D=\partial_{y_{i-1}}-y_{i-1}^{p-1}\partial_N .
\]
Other earlier slots are fixed under this particular shift. The coefficient derivative extends over the separable field when \(i=1\), and \(D^p=\partial_N\) in every case. Consequently \(C,DC,\dots,D^l C\) are linearly independent over the field of the lower slots with the chosen direction. A stabilized span would be closed under \(D\) and contain all ordinary \(N\)-derivatives, which already span by \(l<p\). Form their coefficient determinant \(\Delta\) in \(1,N,\ldots,N^l\) before specialization. It is nonzero in the extension. Its weight is at most \(2M(l+1)P_i\) because each top \(y_i\) can acquire one extra factor \(z^{P_i}\). Each \(D\) lowers slot weight.

**Vanishing of the determinant as a jet.** First take the same \(D\)-derivatives of the full \(H\). They pass the test through \(3iP_i-lP_{i-1}\). This follows by differentiating in the increment coordinates using the invariant field. It preserves the truncating ideal even for \(i=1\), since an ordinary derivative kills a \(p\)-th power. Translate now by arbitrary lower increments, with top increments zero. The two top slots move by additions independent of those top slots. On the flag, the coefficient of \(t_i^h\) in each row is therefore its translated coefficient polynomial evaluated at **the same** argument \(N=\nu_i+\) the second top shift minus \(\gamma^{P_i}\) times the first. Higher \(t_i\)-terms are zero in the test by the preceding divisibility. The coefficient vanishes because \(t_i\) is free over the rest of the prefix, including \(\nu_i\). The matrix thus has a kernel vector \((1,N,\ldots,N^l)\) over the truncated increment ring. Its first entry is a unit. This makes the determinant zero in that ring by the adjugate identity. No differentiation of the *chosen value* \(\nu_i\) is involved.

Write \(\Delta=\sum_I X_{<i}^{I}H_I^p\), with every exponent in \(I\) below \(p\) and the \(H_I\) using \(z^{P_{i-1}}\). Extract each \(H_I^p\) by the coefficient change of basis in [Asiryan §5.5](https://arxiv.org/html/2612.17510v2#S5.SS5), costing at most \(2(P_i-1)\) in weight. To see that truncation is preserved, add a second Witt increment with each slot individually truncated at its \(p\)-th power. The base \(P_i\)-th powers remain zero and each term has the same joint weight as before. The two translation bases are triangular as in that proof. Thus \(H_I^p\) passes the test through at least \(3(i-1)P_i\), since \(l<p\). By Frobenius, \(H_I\) passes it at level \(i-1\), with the base cutoffs also divided by \(p\). Choose a component nonzero in the extension. Such a component exists by nonvanishing of \(\Delta\).

This step gives
\[
              M_{\rm next}\le2M(l+1)\le4M^2.                           \tag{3}
\]
In particular after at most eight steps the total degree of the final polynomial in \(x,y,z\) is at most \((4u)^{2^8}\). With generic \(z\) in the **first** step the coefficient of the highest \(t\)-power has \(l=0\), since \(F\) is independent of \(z\). Consequently the generic result has degree at most \((8u)^{2^7}\).

## 3. Closing the direction parameter

The generic run yields a nonzero \(J(x,y,z)\) vanishing at \(z=\gamma\) modulo \(g\). Choose one irreducible factor \(A\) vanishing there. If \(A\) is independent of \(z\) it gives the required degree bound already. Otherwise repeat §2 over its extension. The result \(J'\) is coprime to \(A\) and also vanishes at \(\gamma\) on the curve. The nonzero resultant in \(z\) is therefore divisible by \(g\).

If \(A\) does not divide the first leading coefficient \(F_{\rm top}(1,z^P)\) in the two top slots, the second run also starts with \(l=0\). Both degrees are then at most \((8u)^{2^7}\). If it does divide that coefficient, \(A^P\) divides it by separability. Its degree in \(x,y,z\) is at most \(2uP\), so \(\deg A\le2u\). Use \((4u)^{2^8}\) for the second degree. The two resultant bounds are at most
\[
           2\max\{(8u)^{2^8},\ 2u(4u)^{2^8}\}\le 2^k .                  \tag{4}
\]
This part of the argument only concerns bad flags. It does not yet yield bounded-degree certificates in their absence.

## 4. Extracting a polynomial in the next normal coordinate

Fix a prefix of (2) through slot \(i-1\), \(1\le i\le8\). Denote by \(S\) the perfect closure of the algebra generated by its actual values \(x,y,\gamma,t_j,\nu_j\) over \(K\), inside a perfect field. We use polynomial representatives with weight 1 on \(x,y,\gamma\) and \(P_j\) on \(t_j,\nu_j\). A root of order \(q=p^a\) divides the weight by \(q\). Write
\[
        T=x_i,\quad N=y_i-\gamma^{P_i}x_i,\quad Q=P/P_i,\quad
        h=\begin{cases}2^{16} E^{16}&i=1,\\2^{16}&i>1.\end{cases}
\]
For this section and §5, \(h\) is a cost factor. Slots from \(i\) onward are **polynomial variables with integer exponents**, with \(T,N\) of weight \(P_i\). Use raw slots above \(i\) or adapted coordinates as in (2) with indeterminate normal coordinates. Passage one way multiplies weights by at most two.

A certificate for \(H\) is a representation of \(H\) by the original invariant derivatives restricted on the prefix, with multipliers in this ring. A weight bound includes \(H\), the multipliers and the individual products, using the adapted coordinates. Their derivative order is measured in the original slots. All linear algebra over fractions below is cleared by **common prefix scalars**, and weights are upper bounds on polynomial representatives. There is no division by a polynomial involving an unresolved slot.

**Coefficient assertion.** Suppose a certificate of weight at most \(R P\) gives \(H(T,N)\ne0\) of total degree at most \(nQ\), \(1\le n\le R\). Suppose \(H(T,\nu)\ne0\) as a polynomial in \(T\) for \(\nu\) in a specified finite set in the algebraic closure of \({\rm Frac}(S)\), possibly empty. Then we can certify
\[
    \sigma\beta(N)^Q,\qquad 0\ne\sigma\in S,\quad
    0\ne\beta\in S[N],\quad \deg_N\beta\le n,\quad
    {\rm wt}(\beta)\le h R P_i,\quad \beta(\nu)\ne0                         \tag{5}
\]
for that entire set. The weight of the certificate is at most \(h^2 n^2 R P\). The additional derivative order is less than \(2P\) for the initial extraction and at most \(P/2\) thereafter. The sizes here need only hold for \(R,n\le D_8\).

### Four operations proving (5)

**Residues of the two free variables.** Translate at slot \(i\) in both vectors with increments \(a,b+\gamma^{P_i}a\), earlier increments zero. Work modulo \(a^Q,b^Q\). A triangular Taylor extraction gives each coefficient of \(T^jN^l,\ 0\le j,l<Q\), when \(H\) is written over \(S[T^Q,N^Q]\). This uses order at most \(2(Q-1)P_i<2P\). The shifts of higher slots in the multipliers are polynomial. In particular if a summand is a polynomial times an already certified \(\sigma_0\beta_0(N)^Q\), keep this factor fixed and apply the extraction **only to the polynomial**. Its representation by derivatives then costs no additional order at this operation. This saving will be used in §5.

Take one \(K\)-linear combination of the extracted polynomials, nonzero at every required specialization and nonzero identically. This is possible since each test is passed by at least one component and finitely many proper linear subspaces do not cover a vector space over \(K\). We use this rule at each splitting below. We now have a polynomial in \(T^Q,N^Q\) of degree at most \(n\) in these two letters.

**Making the preceding coordinate ordinary.** For \(i>1\) let \(t=t_{i-1}\). Its constants include the earlier prefix and \(\nu_{i-1}\), over which \(t\) is free. Split the coefficients of the whole identity into residues \(t^{j/q}\) over ordinary polynomials in \(t\), \(0\le j<q\), with one common power \(q\) of \(p\). The restricted original derivatives already have ordinary exponents. Projection to a generic combination removes all fractional powers of \(t\) without increasing weight.

For \(i=1\) set \(t=x\). We describe the analogous projection in detail since \(y\) cannot be held constant. If the weight of the identity entering this projection is \(V\ge1\), clear the occurrences of \(\gamma\) first by multiplying by \(g_y^{\lceil V\rceil}\) and substituting its rational expression. For this calculation express the free slots in raw variables, keeping the left side as a polynomial in \(T^Q,N^Q\) for coefficient extraction. It is enough to clear denominators for the coefficients on that side since \(\gamma^P\) in \(N^Q\) already belongs to \(K_0\). In the later jets keep \(N^Q\) as a separate letter through order \(Q-1\). In (6) one can clear any new powers of \(\gamma\) when writing the rows back in the adapted letters, once, using at most \(2enP\) extra weight. Put \(w=x^{1/q},v=y^{1/q}\) and \(l=\deg_y g\). Reduce powers of \(v\) in the equation obtained by taking the \(q\)-th roots of the coefficients of \(g\). The reduction is over \(K(w)\). The powers \(1,v^q,\ldots,v^{(l-1)q}\) give a basis too, since the extension by \(v\) is separable of degree \(l\) and hence is generated by \(v^q\). Express each entry in this second basis, clearing one determinant. One may pseudo-reduce all numerators and basis columns using a single power of the leading coefficient, then use the adjugate. With \(w,v\) of weight \(1/q\), at most \((4eV+e)q\) reductions adding at most \(e/q\) each suffice. The minors have at most \(e\) rows. Thus \(20(E+1)^4 V\) suffices for the cleared expressions, including the powers of \(y\). The common scalar can depend on \(w\). Split its products into the residues \(1,w,\ldots,w^{q-1}\) over \(K_0\) and project as above. They are independent since \(x\) is a separating variable, so \([K_0(x^{1/q}):K_0]=q\). In this projection the restricted derivatives, and also \(N^Q\), are defined over \(K_0\). After the projection all prefix coefficients have ordinary representatives. This calculation also applies to a certificate whose left side is just a prefix scalar.

**Taking jets along the preceding coordinate.** Write \(y_*=y_{i-1}\) and \(c=dy_*/dt=\gamma^{P_{i-1}}\). When \(i>1\) use \(t\mapsto t+\tau,\ y_*\mapsto y_*+c\tau\). For \(i=1\) use the unique formal lift of \(g(x+\tau,y_*(\tau))=0\) at the generic point, with \(y_*(0)=y\). Make these changes by Witt addition with just the increments in slot \(i-1\). The first coefficients of the induced changes of \(x_i,y_i\) are respectively
\[
                      -t^{p-1},\qquad -y_*^{p-1}c.
\]
Up to order \(Q-1\) the two letters \(T^Q,N^Q\) stay fixed. Even at order \(Q\) the factor \(\gamma^P\) stays fixed. For the coefficient field \(L\) use \(K_0\) at \(i=1\) and the rational function field of \(t\) over the perfect constants just used otherwise. In both cases \(1,t,\ldots,t^{Q-1}\) is a basis over \(L^Q\). Extract the coefficients in this basis by the same triangular Taylor rule through order \(Q-1\). Indeed for \(a=\sum_{j<Q}t^j a_j,\ a_j\in L^Q\), these jets are those of \(\sum(t+\tau)^j a_j\). Take one generic combination. Denominator clearing at this stage can be by a \(Q\)-th power, as quantified below.

**A stable space of derivatives.** Put \(U=x_i^Q,\ V'=y_i^Q,\ Z=N^Q=V'-\gamma^P U\). On \(L^Q[U,V']\) the coefficient of \(\tau^Q\) is a derivation \(\mathcal D\), since coefficients of orders \(1,\ldots,Q-1\) vanish. It differentiates \(a^Q\) to \((da/dt)^Q\), and has the two displayed first coefficients raised to the \(Q\)-th power on \(U,V'\). Thus
\[
                 \mathcal D^p=\partial_U+\gamma^P\partial_{V'}
                              =\partial_U\big|_Z .                     \tag{6}
\]
Indeed \((d/dt)^p=0\) on the separable function field. For any \(y_*\), the coefficient of \(\tau^{p-1}\) in \(y_*(\tau)^{p-1}y_*'(\tau)\) is \(c^p\), by taking the formal derivative of the \(p\)-th power over the integers and dividing by \(p\) before reduction. Since \((p-1)!=-1\), applying the ordinary derivative \(p-1\) times to \(-y_*^{p-1}c\) gives \(c^p\). This proves (6) on the generators.

In the polynomials of degree at most \(n\) over \(L^Q\) the span of the successive iterates stabilizes by iterate \(M-1\), \(M=\binom{n+2}2\). Equality at one step gives stability by the product rule. By (6) it contains every ordinary \(U\)-derivative at fixed \(Z\). Use one invertible pivot minor to express these derivatives in the basis of iterates, clearing the **same** scalar for all. Taylor evaluation at \(U=0\) uses also multiplication by powers of \(-U\), with factorials invertible since \(p>n\). It gives every coefficient polynomial of \(U^j\) in the polynomial before iteration, times the pivot scalar. A generic combination gives (5) on taking \(Q\)-th roots of the coefficients **before** the scalar. This is allowed in \(S\). This last extraction works without any rank assumption beyond choosing a basis of the actual span.

### Cost details

After the first extraction, the total remaining added order is at most \((M+1)QP_{i-1}<P/2\). The Taylor substitutions on the restricted identities are legitimate because they preserve the prefix equations. Only \(t\) and its prescribed partner vary. The coefficient of an increment of order \(j\) uses original derivatives of additional weight at most \(jP_{i-1}\), even for the nonlinear substitution at \(i=1\).

Here are more details on the generous weight margins in (5).

* For the initial extraction, passing to raw slots costs a factor two. The raw addition preserves joint weight with the increment variables. Substituting the adapted increment and returning to adapted slots adds at most one more copy of that joint weight. The two inverse triangular shifts add at most \(2P\) in adapted variables. One can use \(16RP\) including the products and the return to raw slots for the next projection.
* Keep raw variables throughout the preceding-coordinate jets, including all iterates. When \(i>1\), occurrences of \(c\) have weight \(P_{i-1}\). An extraction of order \(j\) can increase weight by at most \(jP_{i-1}\), and the inverse triangular shift by at most \(QP_{i-1}\) in total. There is no repeated coordinate conversion.
* When \(i=1\), the coefficient of \(\tau^j\), \(j\ge1\), in \(y_*(\tau)\) has denominator \(g_y^{2j-1}\) and numerator degree at most \((2j-1)e\). To see the induction, a term of the Taylor equation has \(a\) explicit \(\tau\)'s and \(b\) positive coefficients of orders summing to \(j-a\), with \(2a+b\ge2\) after removing the linear unknown. Its denominator exponent including the implicit division is \(1+2(j-a)-b\le2j-1\). The numerator degree after padding satisfies the stated bound. For a polynomial of weight \(V_1\) in ordinary raw representatives, extraction to order \(j\) therefore allows a common \(g_y^{2j}\) and weight \(V_1+2ej\), also for the Witt substitutions. For the first triangular extraction use \(g_y^{2Q}\) throughout. For the following iterates use a common \(g_y^{2MQ}\). Indeed the substitutions along the curve can be composed with independent parameters. The new series for \(y\) is the series at the sum of the parameters by uniqueness. The increments are differences of these series and Witt addition is polynomial. In total parameter degree \(j\) the same exponent \(2j\) suffices. This avoids differentiating a fresh denominator separately at each iteration.
* Including conversions at the end, the unscaled polynomial used for the coefficient polynomials, and the cleared rows used for the pivot, cost at most \(h R P\) each. For \(i>1\) one can use \(128RP\), and for \(i=1\) one can use \(2^{13}(E+1)^5RP\) by the preceding bounds. The pivot computation and Taylor extraction use at most \((M+2)hRP+2nP\) per product, below \(h^2n^2RP\). The \(Q\)-th roots for the raw \(\beta\) divide the first weight bound by \(Q\). The pivot itself and any common clearing factors are charged to the certificate. Thus the prefix scalar in (5) has its own representative within that same bound, regardless of any cancellations in the product.

## 5. Joining all choices of the next normal coordinate

We prove by induction on \(r=9-i\) that a prefix with no bad extension admits a certificate for a **nonzero scalar in its ring** \(S\), of weight at most \(D_rP\) and derivative order at most \((24+4r)P\). For \(r=0\), one original derivative is nonzero on the flag. Its weight is at most \(2uP\) after adapting the slots.

Put \(D=D_{r-1}\), \(G=hD\). For the step with \(i=1\) we have \(r=8\), and at every step \(h^{16}\le D\). Extend first by independent \(N,T\). By induction the resulting scalar is nonzero. Split both free variables into residues modulo integral exponents as in §4. This descends to a certificate of weight at most \(DP\) for a nonzero \(H(T,N)\) of degree \(\le DQ\). Apply (5) with \(n=R=D\). Obtain a nonzero certificate
\[
        \sigma\beta(N)^Q,\qquad {\rm wt}(\beta)\le G P_i,\quad
        b=\deg\beta\le D,\qquad {\rm wt}(\text{certificate})\le h^2D^3 P .
\]
If \(b=0\) we are done. Otherwise consider **all** distinct roots \(\nu\) of \(\beta\) over the prefix. These are algebraic choices allowed in (2). We next obtain for each such root an identity avoiding it. Coefficients need not be in the original field of constants, but all descended identities must have coefficients in \(S\).

### 5.1. Descent from one root

Use the induction hypothesis on the extension by \(\nu,T\), and split off the fractional exponents of \(T\). The nonzero scalar is now a polynomial in \(T\), and the identity is allowed coefficients in the perfect ring generated by \(S,\nu\). Lift these coefficients as follows.

Let \(f\) be the squarefree part of \(\beta\), up to nonzero scalar from the prefix. It has a representative in \(S[N]\) of weight at most \(4G^2P_i\). Indeed, in the relation \(A\beta+B\beta'=0\) over the fraction field, the nonzero relation with minimal degree of \(B\) has \(B\) proportional to \(\beta/\gcd(\beta,\beta')\). Take \(\deg A\le b-1,\ \deg B\le b\) initially. The minimal kernel is one-dimensional with these minimal bounds, and minors of size at most \(2b\) suffice. Here \(p>b\).

For a common power \(q\) of \(p\), express the coefficients by powers of \(w=\nu^{1/q}\). Pseudo-reduce modulo the polynomial whose coefficients are the \(q\)-th roots of those of \(f\). In this quotient the powers \(w^{qj}\), \(0\le j<\deg f\), give a basis over \({\rm Frac}(S)\), by evaluation at the distinct roots and injectivity of Frobenius. Thus one common nonzero determinant allows replacement by polynomials in \(N\) of degree below \(b\), specializing to the desired coefficients times the common scalar at \(N=\nu\). This does not require knowing the minimal polynomial of \(\nu\). The reductions for the input and basis columns take at most \(2DQq\) steps adding at most \(4G^2P_i/q\) each. Including \(b\)-row minors, initial weights \(DP\) and new \(N\)-powers gives at most \(10G^4P\).

Lift the multipliers and scalar this way, and apply the lifted multipliers to the actual original derivatives. Their sum equals
\[
                 C(T,N)+W(T,N,\text{higher slots}),\quad
                 C(T,\nu)\ne0,\quad W(T,\nu,\cdot)=0 .                 \tag{7}
\]
Here \(C\) is the lifted scalar, of \(T\)-degree \(\le DQ\) and \(N\)-degree \(<b\). The weight bound, including the error, is \(20G^4P\). There is no requirement on \(W\) at roots not conjugate to \(\nu\).

### 5.2. Increasing the order of the error

Let \(\delta^{[a]}\) denote extraction at increment order \(a\) in the second vector at slot \(i\) only. It translates \(N\) by that increment and keeps \(T\) fixed. For \(L'=1,p,\ldots,Q/p\), and successively \(j=1,\ldots,p-1\), apply to both (7) and its scalar part the operator
\[
                  H\longmapsto j(f')^{L'}H - f^{L'}\delta^{[L']}H .   \tag{8}
\]
The list is empty if \(Q=1\). Locally at \(N=\nu\), \(f\) has a simple zero. If the error is \(f^{jL'}W_1\) there, the new error is \(-f^{(j+1)L'}\delta^{[L']}W_1\). This is the Hasse product rule, because the positive orders below \(L'\) on a power of exponent \(L'\) vanish. Local denominators that are units at the root remain units in the formal increment ring. The scalar part remains nonzero at that root. After all steps \(W\) is divisible by \((N-\nu)^Q\), and likewise at all conjugates. We continue to denote the two parts by \(C,W\). The added order is \((Q-1)P_i<P\), weight at most \(100G^4P\), and the degrees of \(C\) are at most \(DQ,2DQ\) in \(T,N\). The weight bound follows by summing \(L'\) with repetitions to \(Q-1\). Use raw slots from \(i\) onward throughout (8). Converting once at entry costs a factor two, the powers of \(f,f'\) add at most \(8G^2P\) in total and the return to adapted slots costs another factor two. Translation in raw slots is homogeneous. Repeatedly converting each separate carry would not justify the estimate.

### 5.3. Removing the error without a degree bound for a minimal polynomial

There is a polynomial \(\lambda\) of degree at most \(b\) in one letter, over the fraction field of \(S\), such that
\[
             \lambda(\nu^Q)\ne0,\qquad
             \beta(N)^Q\mid\lambda(N^Q)W^b .                           \tag{9}
\]
For existence remove from \(\beta\) every copy of the irreducible factor of \(\nu\), then take its \(Q\)-th power in the letter \(N\). The missing roots have multiplicity at most \(bQ\) in \(\beta(N)^Q\), supplied by \(W^b\). To control coefficient weights, solve (9) by linear equations instead of bounding this particular factor.

Use the \(b+1\) unknown coefficients of \(\lambda\). Split powers of \(N\) by residues modulo \(Q\) and collect all monomials in other free variables. In every channel require zero remainder on division by \(\beta(N)^Q\) as a degree-\(b\) polynomial in \(N^Q\). Pseudo-division needs at most \(102G^5\) steps since \(W^b\) has weight at most \(100G^5P\) and the letter \(N^Q\) has weight \(P\). Each step adds at most \(GP\). A basis of solutions given by minors of at most \(b+1\) rows contains one with nonzero evaluation at \(\nu^Q\). After multiplication by the common leading coefficient power for pseudo-division, both \(\lambda(N^Q)\) and the quotient in (9) have representatives of weight at most \(600G^7P\). This bound follows by charging \(100G^5P+bP+102G^6P\) to each row, then allowing another row for the quotient and the leading coefficient power.

Multiply the finite geometric identity for \(C^b-(-W)^b\) by \(\sigma\lambda(N^Q)\). Use (7) after (8) for the factor \(C+W\) and the first certificate \(\sigma\beta^Q\) for the remaining term, using (9). We have obtained a certificate for
\[
                         \sigma\lambda(N^Q)C(T,N)^b
\]
which is nonzero at \(\nu\) as a polynomial in \(T\). Its total degree in \(T,N\) is at most \(5D^2Q\), and the weight bound including all multipliers is \(1500G^7P\).

### 5.4. One final extraction and a resultant

Take a single generic combination over \(K\) of these last certificates, one for each distinct root. It passes **every** nonvanishing test simultaneously. Apply (5) once with \(n=5D^2,\ R=1500G^7\). This gives \(\tau\Delta(N)^Q\) with \(\Delta\) coprime to \(\beta\), \(\deg_N\Delta\le5D^2\), and \({\rm wt}(\Delta)\le1500h G^7P_i\). The whole certificate costs at most \(37500h^9D^{11}P\). Take the nonzero resultant of \(\beta,\Delta\) in \(N\). The Bézout multipliers from a Sylvester matrix of size at most \(6D^2\), and the resultant, have weight at most \(10^4h G^7D^2P_i\). Raise that identity to \(Q\), multiply by \(\sigma\tau\) and use the two certificates, each multiplied by the other scalar. The result is a nonzero scalar, of certificate weight at most \(h^{16}D^{11}P\le D^{12}P=D_rP\).

Track orders separately. In the last application of (5), at the extraction modulo \(a^Q,b^Q\), keep \(\sigma\beta(N)^Q\) fixed in the term from (9). Thus the summands coming from the **first** application of (5) cost at most \(2P+P/2\) up to this point. The summands from (8) cost at most \(P+2P\). After that both can use the remaining \(P/2\) for jets and iterates. The maximum fits in \(4P\). Counting both full extractions serially on the first certificate would not give this estimate. This proves the induction.

## 6. From the generic curve to the polynomial ring

Apply the induction with \(r=8\) and the base prefix alone. We have a nonzero scalar over the curve at order at most \(56P\). Clear \(\gamma\), return to raw coordinates and remove perfect roots of the base by the projection of §4. Choose polynomial representatives. The certificate now has the shape \(c(x,y)+gW\), with \(g\nmid c\), and weight bounded by \(E^{10}D_8P\) (here \(E\) is large). This follows because the kernel on raw polynomials is the principal ideal \((g)\), so the error can be divided by \(g\) without weight increase.

Run (8) with \(f=g,\ f'=g_y\), at the base of the second vector, through \(L'=P/p\). The result at order at most \(57P\) is \(c'+g^P W'\) with \(g\nmid c'\). Independently, ordinary eight-step elimination gives a nonzero scalar \(A_0\) of degree at most \(EP\) at order at most \(24P\). Indeed \(v\binom{v+2}2\le v^3\) for \(v\ge4\), so the eight successive degree factors starting at \(u\) end at most at \(E\). The accumulated multipliers cost at most \(8(E+2)P\). Write \(A_0=g^a a_0,\ g\nmid a_0\). Since \(a\le EP\), \(a_0(g^P W')^E\) is a multiple of \(A_0\). The geometric identity now certifies \(a_0(c')^E\). Finally extract residues of the two base powers modulo \(P\) with order at most \(2(P-1)\). At least one component in \(x^P,y^P\) is nonzero modulo \(g\), since otherwise the scalar would vanish there. The polynomial \(g\) has coefficients in \(\mathbb F_p\), so \(g\mid B\) would imply \(g\mid B(x^P,y^P)\). The cost of (8) is at most \(EP\) in added weight, exponentiation costs a factor at most \(E\) and the final extraction at most another \(2P\). In particular \(D_8E^{200}P\) suffices. This proves the proposed implication (1).

## 7. Conditional height calculation

Here \(h\) again denotes \(\ln D_{\rm body}\). Start from the three-vector section and the two-vector polynomial of [§5.5](https://arxiv.org/html/2612.17510v2#S5.SS5) as in the earlier notes. Make \(s-9\) ordinary shortenings before using the length-nine argument. The preceding budgets and choices are as follows.

| \(s\) | Initial log degree bound | \((s-9)\) steps give | \(d\) | \(k\) | \(b=\log_2 L\) | \(W_0\) |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 33 | \(33\cdot3^2=297\) | 300 | 78131 | 135000000000 | 286 |
| 12 | 59 | \(59\cdot3^3=1593\) | 1600 | 412231 | 720000000000 | 364 |

In either case take \(n_0=1200,\ \chi=L^{-n_0}\). On the original scale \(P_*=p^{s-1}\) the order of (1) after composing the earlier eliminations is at most \((59+3(s-9))P_*\le6sP_*\). The multipliers cost at most \((D_8 E^{200}+(s-9)(u+2))P_*\). Use \(R_0=4D_8E^{200}\) in restoring the third vector. The cost factors \(sR_0+a,\ sR_0+6s\), with \(a\) the original weight parameter, are below \(L\), because
\[
                    (d+2)12^8+200d\,3^8+30<b .
\]
Restoration adds a power of just the third coordinate on the left. The energy of each multiplier is at most \(sLP_*\) by the slot weights. In particular there is no additional pole along a candidate common curve after dehomogenizing in that coordinate.

Require the partial-row obstruction precisely as in [the common form argument](cuboid_common_form.md#3-which-obstruction-hypothesis-is-required), with fixed integer labels and all the identities within (14), after the parameter changes. The factor argument of [§6 of the tangent note](cuboid_tangent.md#6-application-to-a-large-box) then gives a rational irreducible form through the squared edges with log sum at most \(5\chi h\). The absolute irreducibility test and the reduction argument there are unchanged. Here \(8\chi L^3<1/(2\cdot10^{12})\), \(54L\chi<1/2\) and the transfer regime \(h>2^{X^3}\) still dominates \(2L^{10^{17}}\). Thus the scalar count, the gap for the short rows and the two-resultant height contradiction have ample margin even with \(n_0=1200\). A larger degree than \(2^k\) is impossible by (1) applied to the dehomogenized reduction of that form at all sufficiently large certificate primes. This would give the low-degree equation hypothesis used in the Lean calculation.

For the transfer use the two prescriptions of [the length-eleven note, §7](cuboid_eleven.md#7-a-smaller-sign-descent-and-the-global-cutoffs) with the indicated \(W_0=\binom{s+2}3\), including its new contact choices only in the first row. The numerical inequalities there use \(K>L^{100(n_0+300)}\), \(C_0=L^{100}\), \(\rho=\zeta=\chi L^{-110}\), and a dimension constant at most \(L^{(n_0+222)W_0}\). The comparison with the unrounded plane bound uses the degree of the forced factor, **not** the degree budget \(L\) of the identities. Both rows satisfy
\[
 (k+10)\cdot 2\cdot10^9+16k+10<bn_0,\qquad
 (k+10)\cdot 4\cdot10^{16}+10<b\cdot10^{17}.
\]
For \(r_b=b(n_0+300)\) the two values of \(\log_2\log_2 K\) are as follows.

| \(s\) | \(4r_b W_0\cdot1001+1\) | \(18r_b\) |
|---:|---:|---:|
| 11 | 231891660000000000001 | 3645000000000000 |
| 12 | 1574052480000000000001 | 19440000000000000 |

Add 9 and round up to obtain the four conditional limits at the head of the note. The transfer and geometric steps remain separate hypotheses. The derivation of (1) alone would not imply any of these height bounds.

### Search over a supplied interval

For the relative-equation algorithm change the parameters again. No bad-flag argument or partial-row assertion is needed for this part. Use ordinary elimination throughout and \(n_0=10^8\). Here \(k_{\rm aux}=2^j\) denotes the auxiliary degree of the lattice method.

| \(s\) | \(b\) for search | \(j\) | Threshold index with the regular transfer | With the modified transfer |
|---:|---:|---:|---:|---:|
| 11 | 1950000 | 45000 | 223303749909240000010 | 3510010530000009 |
| 12 | 10500000 | 250000 | 1530333390986400000010 | 18900056700000009 |

In each case \(4\cdot10^9j+4<bn_0\), and the appropriate index plus \(j\) is below the corresponding rounded cutoff index. Thus [the earlier interval calculation](cuboid_eleven.md#8-candidate-bounds-over-a-supplied-interval) applies for every integer \(H\) at least that limit, with \(Y=\lfloor H^{1/2^{j-2}}\rfloor\). In particular the root remains above the transfer threshold and the small-factor contradiction from Proposition 2 applies. This gives at most \(H^{3/2^{j-5}}\) candidate trials. Alternatively the dimension-33153 lattice and \(H^{29/512}\) remain available using degree 256. Neither argument presupposes elliptic dependence. These are candidate counts, not bounds on total bit operations, actual survivors of the old sieve or practical feasibility. The smaller ceiling does not make either version computable on the Z840.

## 8. Checks and open audit points

* Check the determinant on the truncated increment ring in §2, especially the separable direction and the passage to the next \(p\)-th root. The proof must not differentiate a branch chosen over earlier free coordinates.
* The main new risk is the certificate induction in §§4–6. Check preservation of the order at (9), the two projections of fractional powers, the clearing costs, and that the scalar used for a pivot is nonzero **on the prefix**. The error lift needs all powers \(1,p,\ldots,Q/p\). Ordinary first derivatives alone would stop at \(p\).
* Independently audit the geometric, arithmetic and obstruction hypotheses. In particular a successful computation at finitely many primes cannot establish the quantifier in the partial-row test. The dependence question and a practical enumeration remain open.

## 9. Extending the argument to every slot

Here is a further proposal with additional bookkeeping, kept separate from the eight-step version. In this section take \(m=s-1\), so \(m=10,11\) for lengths 11,12. Start directly from the two-vector polynomial before any ordinary shortenings. Use respectively \(d=33,59\), \(u=2^d,\ E=u^{3^m}\). There are three changes to check.

### 9.1. Orders and direction degrees

Use the test in §2 through weight \(13iP_i/6\) at step \(i\), keeping the same rectangular truncation. The largest of these numbers is less than \(24P\). Take \(p\) sufficiently large for \(6l<p\) in every projection. The charge \(lP_{i-1}+2(P_i-1)\) fits in \(13P_i/6\), so the proof still gives the next test. In §5.4 the actual maximum is \(7P/2\) per step. The full order, with §6, is at most \((27+7m/2)P\le6sP\).

Separate the slot weight and the degree in \(z^{P_i}\). Bound them by \(M P_i\) and \(Z\) respectively. Initially \(M=u,\ Z=0\). In the Wronskian the entry in column \(N^a\) has slot weight at most \((M-a)P_i\) if we disregard \(z\), since passing to \(N+z^{P_i}t\) preserves slot weight with this convention. The derivation cannot increase slot weight. Each entry has direction degree at most \(Z+M\). Hence the determinant and extraction allow
\[
 M'=(M+1)M/2,\qquad Z'=(M+1)(Z+M).
\]
Indeed \((l+1)M-l(l+1)/2\le M'\) for \(0\le l\le M\). When the first step has \(l=0\) take \(M'=Z'=u\) at that step. With \(j\) ordinary updates of these **bounds**, \(Z'/M'=2(Z/M+1)\) and \(M'+1\le(M+1)^2/2\). Starting at \(M=u\), the slot bound after \(j\) updates is at most \(2^{(d-1)2^j+2}\), since \((1+1/u)^{2^j}\le2\) by the binomial theorem and \(2^{j+1}\le u\).

Thus a run with first \(l=0\) has final total degree at most \(2^{m+2+(d-1)2^{m-1}}\), and an unrestricted run at most \(2^{m+3+(d-1)2^m}\). Use §3, separating out \(\deg A\le2u\) when the second run loses its first-step saving. Both resultant bounds fit in \(2^k\) for
\[
                     k=(d-1)2^m+d+m+6 .
\]
In particular the two values of \(k\) are 32817 and 118860. The bound on a single forced factor is all that is needed here.

### 9.2. Smaller certificate costs

Replace \(D_r\) by the following budgets, taking \(p>(D_m E)^{1000}\) throughout.
\[
 D_0=4u,\quad D_1=2^{40}u^3,\qquad
 D_r=2^{200}D_{r-1}^{8}\begin{cases}
  1&r<m,\\ E^{160}&r=m
 \end{cases}\qquad(2\le r\le m).
\]
The proof for \(r=1\) is direct. The original restricted derivatives have \(T,N\)-degree at most \(u\) and weight at most \(2uP\). Choose one nonzero derivative and apply (5). At each root of its output \(\beta\) at least one original derivative is nonzero as a polynomial in the free \(T\), or there would be a bad flag. A generic combination of those original derivatives passes all the tests. Apply (5) independently to that combination. The two certificates each cost at most \(2h^2u^3P\) with \(h=2^{16}\) since \(m>1\). The resultant multipliers cost at most \(4hu^2P\). Combining with both scalar factors as in §5.4 fits in \(D_1P\).

For \(r\ge2\), write \(D=D_{r-1},\ G=hD\) as before. Here \(Q\ge p>D\). The following savings are simultaneous.

1. **Two denominators in §5.1.** Pseudo-reduce the input with one common leading coefficient power and the basis columns with another. The input requires at most \(2DQq\) steps, the columns at most \(2Dq\). In solving the system multiply the reduced right side also by the basis clearing power. The determinant of the cleared basis is multiplied by the input clearing power just **once** in the common scalar. Indeed for a matrix \(A\) and column \(v\), write \(B=cA,\ w=av\). Then \(a\det(B)A^{-1}v=c\,{\rm adj}(B)w\). Thus the cost is at most \(8DG^2P+8D^2G^2P_i+DP+DP_i\) up to one extra basis clearing power. Since \(D\le Q\), \(30G^3P\) suffices. This changes the bound on (7) to \(40G^3P\), and after (8) to \(200G^3P\).
2. **Count the degree in unresolved variables separately.** In that lift all denominators and minors just used depend only on the prefix. Before multiplying by the original derivatives the lifted multipliers have free-slot weight at most \(DP+DP_i\), ignoring all prefix weights. The original derivatives add at most \(uP\). Changes to and from adapted coordinates preserve free-slot weight under this convention. Operation (8) adds at most \(DP\) by \(\deg f\le D\). Thus \(W^b\) has \(N\)-degree at most \(4D^2Q\). Each pseudo-division in §5.3 now uses at most \(6D^2\) steps. The input weight is at most \(200G^4P+bP\), and the added cost at most \(6D^2GP\). Minors, quotient and clearing therefore fit in \(1000G^5P\), and the pure certificate after the geometric identity in \(2000G^5P\).
3. **Reduce before the second extraction.** After the generic combination in §5.4, pseudo-divide in \(N^Q\) channel by channel by \(\beta(N)^Q\), padding to a single clearing power of its leading coefficient. Multiply the result by \(\sigma\) and use the first certificate to subtract the quotient term. This preserves every nonvanishing test since the clearing scalar is nonzero and the subtracted polynomial vanishes at all the tested roots. There are at most \(6D^2\) steps. The weight now fits in \(R P\) with \(R=5000G^5\). The degree in \(T\) is at most \(5D^2Q\) and the degree in \(N\) is **less than \(bQ\)**. At the residue extraction the first certificate can still be held fixed, including in the new subtraction.
4. **Use the rectangle.** In (5) the post-extraction monomials in \(U,Z\) are now restricted to exponents at most \(5D^2,b-1\) respectively. The preceding-coordinate derivative preserves this rectangle, since the derivatives of the two letters are in the coefficient field. In particular do not expand \(Z\) in terms of \(U,V'\) for the rank bound. Use \(M\le(5D^2+1)b\le6D^3\) in the pivot calculation. The cost, including Taylor multipliers, is at most \(10hD^3RP\) by the last paragraph of §4. The raw output has \(N\)-degree below \(b\), weight at most \(hRP_i\), and the last resultant uses at most \(2D\) rows. Combining the two scalar factors and the resultant fits in \(2^{20}h^8D^8P\). This is at most \(D_rP\), since \(h\) is \(2^{16}\) or \(2^{16}E^{16}\).

These changes are only to the numerical bounds and the specified choices of division and minors. In particular a smaller degree of an individual factor has never been substituted for a degree bound on a generator. In §6 the ordinary elimination at \(m\) steps costs at most \(3mP\) in order. It enters only for the geometric identity so the higher of the two orders suffices. Its multiplier costs at most \(m(E+2)P\).

### 9.3. Resulting conditional limits and interval counts

Allow \(D_m E^{200}P\) in §6 and apply the same restoration as in §7. The logarithm of the restored degree budget is bounded by
\[
               (3d+40)8^{m-1} +200(8^{m-1}-1)/7+360d\,3^m+30.
\]
The two values are 23192558542 and 267442915918. Use the following parameters in precisely the two transfer comparisons of §7, still requiring the same additional hypotheses. The displayed indices already include the final 9.

| \(s\) | \(b\) | \(n_0\) | Regular index | Modified index |
|---:|---:|---:|---:|---:|
| 11 | 24000000000 | 2750 | 83824540800000000010 | 1317600000000009 |
| 12 | 270000000000 | 885 | 466313047200000000010 | 5759100000000009 |

The proposed bounds at length eleven are therefore \(T_4(84\cdot10^{18})\) and \(T_4(132\cdot10^{13})\). At length twelve they are \(T_4(47\cdot10^{19})\) and \(T_4(58\cdot10^{14})\). For an interval at least as large as the corresponding rounded bound one can use these **different search parameters**, still with ordinary elimination and no partial-row requirement for the count alone.

| \(s\) | \(b\) | \(n_0\) | \(j\) | Regular search index | Modified search index |
|---:|---:|---:|---:|---:|---:|
| 11 | 1950000 | 37000000 | 17500 | 82622809509240000010 | 1298710530000009 |
| 12 | 10500000 | 30000000 | 75000 | 459103230986400000010 | 5670056700000009 |

The index plus \(j\) and \(4\cdot10^9j+4<bn_0\) comparisons hold again. The counts remain \(H^{3/2^{j-5}}\) or \(H^{29/512}\) as in §7. The proof needs no assumption on any of the three elliptic pairs. The lowest proposed index has fallen from \(48\cdot10^{15}\) in the previous one-step note to \(132\cdot10^{13}\), about a factor of 36. This measures the input to the four powers of two. It does **not** measure an observed speedup. Even the bit length of one general integer at the new limit is on the scale of three exponentiations.

### 9.4. One bound for all the forced curves

The argument also gives a sum bound. Fix the input \(F\) before selecting any component. Consider the distinct irreducible polynomials over \(K\) dividing **every** output \(B\) allowed by §9 on the two-vector chart. Their degrees sum to at most \(2^k\). Here the outputs are the polynomials before substitution of \(x^P,y^P\), using the §9 order and product allowances. This conclusion concerns the radical, with no estimate on multiplicities.

Indeed one ordinary elimination ensures the list of factors is finite and each degree is at most \(E\). Work with their inverse coefficientwise \(P\)-power conjugates \(g\). Then \(g\mid B(x^P,y^P)\) whenever the corresponding original factor divides \(B\). The scalar proof of §§4–6 through the last extraction works for arbitrary coefficients of \(g\), so each such \(g\) must have a bad flag. Split the list according to the choice of the two possible vector orders ensuring \(g_y\ne0\bmod g\).

For a fixed order let \(A_1,A_2\) be the two final degree bounds in §9.1, respectively with first \(l=0\) and without that saving. Choose the generic polynomial \(J\) **once**. Assign every \(g\) to one factor \(A\) of \(J\) vanishing at its slope. If \(A\) is independent of \(z\), the sum assigned to it is at most \(\deg A\). For each factor involving \(z\), the second run over the extension defined by \(A\) can also be chosen once for the entire assigned group. Hence the assigned factors divide a single nonzero resultant, of degree at most \(2\deg(A)A_1\) or \(2\deg(A)A_2\) as appropriate.

For the exceptional factors their distinct \(A^P\) divide the same first leading coefficient \(F_{\rm top}(1,z^P)\). Its ordinary total degree is at most \(uP\), since the replaced top variables originally had weight \(P\) each. Thus the sum of the exceptional degrees is at most \(u\). The sum of all the degrees of factors of \(J\) is at most \(A_1\). Counting both orders, the claimed bound follows from
\[
                   4 A_1^2+4u A_2\le2^k .
\]
Each summand fits in \(2^{k-1}\) for both rows. The same argument with simultaneous good reductions applies to any finite collection of characteristic-zero forms forced by the partial-row argument at common parameters. The allowable section can be chosen independently of this collection, while the finite exceptional sets of primes for the forms and their associated labels may differ. This bounds the sum over the entire collection even when the individual heights are different. The argument does not produce that collection as an explicit searchable list.

## 10. Verification scope

[Lean](../CuboidFlag.lean) checks the vanishing determinant with a unit entry in the kernel over a commutative ring, stability under iterates given the operator equality, the algebra of one Hasse lift given the product rule, two ideal combinations, the separate denominator identity, degree and cost inequalities, and the numerical implications for all eight proposed ceilings. In each height implication the small-factor conclusion and the plane estimate are explicit **hypotheses**. Lean does not establish the existence of the bad flag, the dichotomy, the Witt derivative constructions, the geometric or arithmetic inputs, or a perfect cuboid decision.

The [Z840 record](cuboid_flag_receipt.txt) includes the Lean 4.29.1 build and [exact Sage controls](cuboid_flag.py). Checks at primes 5, 7 and 11 covered a nonlinear separable curve, two different denominator powers in a quotient, jets at \(Q=1,p,p^2\), a stable rank-five example, and twelve lifts in total with repeated roots and a higher Witt carry. At 5 and 7 a length-three example from \(Y-X^2\) exercises two consecutive normal Wronskians and two Frobenius reductions. That example tests the local operations only. In particular the square used for those determinants is not asserted to satisfy the full order-\(24P\) hypothesis. The arithmetic checks use the exact recurrences and the logarithms of the power-of-two allowances. The controls took 2.90 seconds wall time, 13.30 seconds user CPU, 0.25 seconds system CPU and 247380 KiB peak resident memory excluding the build. No exhaustive cuboid search, rank replay or GPU run was performed.
