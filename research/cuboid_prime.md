# One prime and a matrix of moments for a global cuboid bound

18 December 2026 · [Lean](CuboidPrime.lean) · [Sage and source pins](cuboid_prime.py) · [runner](cuboid_prime_run.sh) · [Z840 receipt](cuboid_prime_receipt.txt)

**Proposed conditional reduction, for independent review.** For \(T_0(j)=j,\ T_{i+1}(j)=2^{T_i(j)}\), the new targets for every primitive body diagonal \(D\) are

| Witt length | Hypothesis on sections | Proposed strict upper bound |
|---|---|---|
| 12 | Uniform version of [Asiryan v2, Proposition 6](https://arxiv.org/html/2612.17510v2#S4.SS3) | \(T_3(21\,000\,128)\) |
| 11 | Uniform version of the [additional conic and eigenvector argument](cuboid_eleven.md) | \(T_3(3\,900\,128)\) |

Both use the arithmetic application below, simultaneous elimination, and the curve classification and plane height inputs of [Asiryan §§2–3](https://arxiv.org/html/2612.17510v2#S3). The length-twelve version can be checked separately from the conic argument. These are new conditional implications. Neither follows by quoting the preprint's final theorem. In particular the **uniformity in the prime** in §4 and the instantiation of the external Lean theorem need review. There is no combined Lean proof of the bounds.

The [next calculation on powers of the projection equation](cuboid_prime_layers.md) gives a generic local result and an example of the remaining obstruction to lowering this bound further.

The [last two targets](cuboid_channels.md) were \(T_4(1\,881\,975\,000\,777)\) and \(T_4(1\,664\,064\,000\,777)\) respectively. The new argument removes an exponential by changing which arithmetic theorem is applied. It uses neither the modified tensor estimates nor the partial-row or branch arguments. It covers three independent pairs as well as dependent cases. It does not establish dependence. Even the smaller target takes more than \(2^{2^{3900128}}\) bits to write in ordinary binary. Nothing here establishes nonexistence or a feasible full search.

## 1. The external arithmetic rule

I used the readable [Alpöge–Anonymous–Claude project 03](https://github.com/AndrewVSutherland/alpoge-anon-claude/tree/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/) at commit 91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14. [Sutherland's verification report](https://math.mit.edu/~drew/alpoge-anon-claude/) describes the statement and dependency checks. The [existing plane application](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/NumberFieldHouses/EffectiveCurveHeights/Transfer2.lean) combines two intermediate theorems for length two and one step. Their statements allow arbitrary positive length \(n\) and number of steps \(s\) within the size budget. Here take **two steps at length eleven or twelve**. This is a different use of those intermediate theorems. In particular I am not applying a plane-curve theorem to a surface.

* Apply [maxArithmetic](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/ResidueGeometry/ResidueBoundAssembly/ArithmeticCurveHeights.lean#L145) to the enlarged alphabets defined in [WeightInr](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/NumberFieldHouses/EffectiveCurveHeights/WeightInr.lean) with budget \(k'=1000 k^8\). Their sizes are \(I+1+4sF,\ C+2sF,\ F\), where \(I,C,F\) count the original integer variables, equations and divisor groups. Use \(a\) bounding all three enlarged sizes. Check \(1\le a\le k'\), \(I,C,F,n,s\le k,\ 1\le n\).
* Feed its conclusion to [cardConditionConstantTuple](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/NumberFieldHouses/EffectiveCurveHeights/CardConditionConstantTuple.lean) using [CardMaxCondition](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/NumberFieldHouses/EffectiveCurveHeights/Shift.lean#L77). The result is [IntegerPrimeVanishingCriterion](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/SubspaceAuxiliaryPolynomial/RulesDep.lean#L99). The budget is given in §6 below. The Z840's older export checks concern published statements with coded names. I did not use the export to certify this new instantiation.

Here is my transcription of the rule. Put \(h(z)=\ln\max(1,|z|)\) on integers. Fix \(J\ge J_0\), a tuple of integers \(z_i\), and \(\tau_i=h(z_i)/J\le1/4\). Supply integer polynomials \(\rho_c\) vanishing at \(z\) and \(U_{jf}\) for \(j=0,1\). The degree of each is at most \(k\) and every coefficient \(w\) satisfies \(Qh(w)\le J\). We only need exponents \(g_{jf}=1\). For each step separately the values \(U_{jf}(z)\) must be positive, pairwise coprime, and of log height at most \(J/4\). Choose
\[
 0\le\gamma_j,\qquad
 \gamma_j+1/k\le\sum_f h(U_{jf}(z))/J .
\]
Supply any integer \(M\ne0\) with \(h(M)\le kJ\).

The conclusion supplies **one prime** \(p>k,\ p\nmid M\). Write \(K=\overline{\mathbf F}_p,\ P=p^{n-1}\). In the ring of polynomials in Witt slots of the variables, slot \(i\) has normalized degree \(p^i/P\), starting at zero. Write \(A\) for the space of polynomials supported in normalized degree at most \(k\), and \(W_j\) for support in degree at most \(\gamma_j\) when the weights are additionally multiplied by the respective \(\tau\)'s. Write \(E\) for the image of the space of polynomials in **independent relation slots** supported between normalized degrees 1 and \(k\) inclusive, substituting the Witt evaluations of the \(\rho_c\). See [slot weights and evaluation](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/WittCoordinatePolynomials/DepRestrictSupport.lean) and [base substitution](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/DerivativeIdealElimination/GrpOver.lean#L18). Put
\[
 N_0=0,\qquad
 N_{j+1}=N_j+\left(A\cap W_j\cap
 \bigcap_f\left[(K\,U_{jf}(Z_0^P)+E+N_j)\,A\right]\right).       \tag{1}
\]
Products denote spans of products of two elements. Multiplication by arbitrary polynomials is **not** available. The rule says every member of \(N_2\) evaluates to zero at the Witt images of the integers \(z_i\). Its quantifiers allow all choices of polynomials in these spaces **after** the prime is supplied. Base slots at this evaluation are the residues of the integers and raising them to \(P\) fixes them. Coefficients of these polynomials can live in \(K\).

## 2. Fixed data and one short vector

Let \(x=(a_1^2,a_2^2,a_3^2)\) for a positive primitive box, with \(h=\ln D\). The seven forms are the three coordinates, their three pair sums and their sum. Put
\[
 b=10500000\ (n=12)\quad\text{or}\quad b=1950000\ (n=11),\qquad
 L=2^b,\quad l=2L,\quad \chi=l^{-n_0},\quad k=l^{n_0+10},\quad
 m_b=2^{2b+124}.
\]
Take \(n_0=2000020000\) for the height proof. The same argument through §6 works with \(n_0=2286\) for length twelve or \(12308\) for length eleven for the interval proof. Assume \(h>2^{m_b}\). We seek a nonzero homogeneous integral form of degree at most \(l\) vanishing at \(x\), of log coefficient maximum at most \(4\chi h\). Assume none exists.

Take \(t_0=D^{8L}\), \(q=\binom{2L+2}2\le4L^2\), \(d=\binom{L+2}2\), and \({\bf m}=(x^\delta)_{|\delta|=2L}\). Each entry has size at most \(D^{4L}\). For nonzero integer \(w\) of sup norm \(\le e^{4\chi h}\) we have
\[
             0<|w\cdot{\bf m}|\le q e^{4\chi h} D^{4L}<t_0.
\]
Thus the dual of \(\Lambda=\mathbf Z{\bf m}+t_0\mathbf Z^q\) has first Euclidean minimum \(>e^{4\chi h}/t_0\). By the opposite minima bound \(q^q\) from Minkowski's second theorem as in [Asiryan §5.6](https://arxiv.org/html/2612.17510v2#S5.SS6), there are \(q\) independent rows in \(\Lambda\) of norm at most \(t_0e^{-2\chi h}\). Here \(q\ln q<2\chi h\). Homogeneity lets us use the original \(x\) throughout.

Only one combination of these rows will be supplied to the arithmetic theorem. For a variable vector \(v\), consider the matrix
\[
                 C(v)_{\alpha\beta}=v_{\alpha+\beta},
                \qquad |\alpha|=|\beta|=L .                            \tag{2}
\]
Its determinant is a nonzero polynomial of degree \(d\). Indeed take \(v_\delta=\sum_{i+j\le L}(i,j,1)^\delta\), summing over nonnegative integers. Then \(C\) is the Gram matrix of evaluation on the triangular grid. The basis \(\binom{X}{i}\binom{Y}{j}\) ordered by total degree has triangular evaluation with ones on the diagonal, so the monomial matrix is invertible too. Composing with the invertible change of basis of short rows preserves nonvanishing. A nonzero polynomial of degree at most \(d\) in each variable cannot vanish on the whole grid \(\{0,\ldots,d\}^q\), by repeated univariate interpolation. Choose a combination there. Since \(\ln(qd)<\chi h\) we have
\[
 v_\delta=u x^\delta+t_0 w_\delta,\quad 0\le u<t_0,\quad
 |v_\delta|\le t_0e^{-\chi h},\quad |w_\delta|\le1+D^{4L}.
\]
Take \(M=\det C(v)\ne0\). This choice is made before knowing \(p\) or any output of elimination. Taking an arbitrary short row would be unsafe. The original monomial vector itself has rank one in (2).

## 3. Inputs at the two steps

Use the prime groups of [Asiryan §5.3](https://arxiv.org/html/2612.17510v2#S5.SS3). There are at most 46, padded by ones. Each retained form \(M_{\nu i}\) is written \(W_{\nu i}Y_{\nu i}\) at \(x\) with an integer quotient. The lower-case \(g_{\nu j}\) are products over the group's primes of the indicated local factors.

| Local orders on vanishing forms | Factors in \(G,J'\) | \(k_{\nu j}\) | Divisors \(W_{\nu i}\) |
|---|---|---|---|
| \(2v\) | \(q^v\) | 1 | \(G^2\) |
| \(2v,2w\) | \(q^v,q^w\) | 1,1 | \(G^2,(J')^2\) |
| \(2(v+w),2v,2v\) | \(q^v,q^w\) | 3,1 | \(G^2(J')^2,G^2\) |

In a triple the first form has largest order. Keep both factors in one group even when they share primes. Distinct groups have disjoint prime supports. Every prime occurs in at most three forms by primitivity and the seven forms, with the all-odd exception at 2 forbidden by a face square. Triple intersections are the six concurrent triples and the two smaller orders agree. Write
\[
 (r,t',a_f)=
 \begin{cases}
 (64\cdot10^{15},10^{12},7r-32\cdot10^{12})&n=12,\\
 (10^9,1562,7r-50000)&n=11 .
 \end{cases}
\]
Here \(a_f\) is the section degree after descent. At step zero put
\[
 U_{0\nu}=\prod_j g_{\nu j}^{\,2rk_{\nu j}-t'},\qquad
 D_d=\sum_\nu \ln U_{0\nu}(z)/h .
\]
At step one take a single \(U_{1\nu}=t_0\) and all others 1. No coprimality between different steps is used.

The tuple consists of the three \(x_i\), up to 92 factors and 92 quotients, \(t_0,u\), and the \(q\) entries each of \(v,w\). Treat all as separate variables. Take relations
\[
 M_{\nu i}(x)-W_{\nu i}Y_{\nu i},\qquad v_\delta-u x^\delta-t_0 w_\delta .
\]
These are integer relations at the selected tuple. There is no need to encode the definition of \(t_0\) as a relation. The coefficients of the relations and \(U\)'s have absolute value at most one, so the coefficient cost is zero. All degrees are at most \(\max(2L+1,8r,5)\). Put
\[
 J=100Lh,\qquad
 \gamma_0=(D_d-1)h/J,\qquad \gamma_1=(8L-\chi)h/J.
\]
Every letter has height \(\le J/4\), as does every divisor, since \(D_d\le14r\) by counting the factors of all seven square roots. The two margins follow from \(k\chi\ge100L\), \(\chi\le1\). Positivity at step zero follows from the next paragraph. Also \(h(M)\le\ln(d!)+8dLh<kJ\). With \(s=2,\ F=46\), the enlarged cardinalities in §1 are at most \(a=2^{12}L^2\).

## 4. The geometric input and first step

Here is the precise uniform input used. For **every prime \(p>k\)** require a nonzero Witt polynomial in the three vectors with weight \(a_fP\), unit action \(f(vX)=v_0^{a_fP}f(X)\) and base divisibilities of orders \(2rP,6rP\) for the single and concurrent-pair substitutions in [Proposition 6](https://arxiv.org/html/2612.17510v2#S4.SS3), using the corresponding \(r,a_f\). An explicit exceptional product could instead be included in \(M\) if its log size fits the budget.

This needs more than the words “sufficiently large”. My reasons for proposing the uniform statement at length twelve are as follows. The only nonzero determinants for triples of the seven binary rows have absolute value 1 or 2. Over odd primes the branch intersections are unchanged. At the six triple points the remaining coordinates are units, with étale square roots, and the singularity is locally the cone \(u^2+v^2=w^2\) after naming the retained pair. Blowing up the vertex resolves it over the base with 2 inverted, as can be checked in any of the three charts by dividing by the square of the exceptional parameter. The remaining chart equation is a smooth affine conic. This gives the smooth lift, directions and sign maps directly. The intersection numbers also follow from the complete intersection and the disjoint exceptional conics on each geometric fiber. The slope arguments in [§4.1](https://arxiv.org/html/2612.17510v2#S4.SS1) use \(p\ge3\), and the simplex error and cohomology estimates in [§4.2](https://arxiv.org/html/2612.17510v2#S4.SS2) use \(B=10^{15}P\ge10^{15}\). The section and sign descent are over the algebraic closure. In particular a square root of \(-1\) there does not require \(p\equiv1\bmod4\). At length eleven the [additional argument](cuboid_eleven.md) needs its own review over this range. I have kept the uniform section statement as an explicit input in both cases. The arithmetic rule does not let us impose a residue class or repeat the construction at arbitrarily many primes.

For a monomial let \(d_i\) denote degree in the \(i\)-th vector divided by \(P\). The single and joint tests give \(d_i\ge r,\ d_i+d_j\ge3r\), and \(\sum d_i=a_f\). Order the edges increasingly for the estimate. Summation by parts and the lower bound \(a_2a_3^3\) on the product of three faces and body give
\[
 D_d-\sum_i d_i\ln(x_i)/h
 \ \ge\ 2(7r-a_f)\ln(a_3)/h-7t' >40t' .
\]
We used \(\sum_{\nu,j}k_{\nu j}\ln(g_{\nu j})/h\le7\), \(a_3\ge D/\sqrt3\). Thus \(D_d>1\). Extracting coefficients of Witt increments does not increase any individual vector degree. Every invariant derivative \(d_\alpha=\partial^{[\alpha]}f\) of weight index at most \(6nP\) belongs to \(A\cap W_0\).

For each group, write the derivative in its unimodular coordinates and substitute the retained forms as \(WY+\Delta\) using Witt addition. By [§5.4](https://arxiv.org/html/2612.17510v2#S5.SS4), terms through \(\Delta\)-weight \(P\) are divisible by \(U_{0\nu}(Z_0^P)\). Indeed the two increment costs together are at most \((n+2)(6n+1)P<t'P\) in each base factor. Now substitute the actual Witt errors \(\Delta=M(X)-WY\). The terms of larger weight are sums of **pure error monomials** times polynomials. Before evaluating the errors these monomials alone have normalized weight \(>1\) and at most \(a_f\), so their images belong to \(E\). Each coefficient after inserting \(WY\) has normalized degree at most \(5a_f\), because the product uses at most five vector factors. The low part after inserting the errors also has degree at most \(5a_f\) by the same slot homogeneity, and division by the base monomial cannot increase degree. Even the loose cost \(25a_f\le175r\) fits \(k\). This proves membership in each product in (1), including the dummy groups, and hence \(d_\alpha\in N_1\). Merely knowing that the errors vanish at the integers would be insufficient.

## 5. The second step and contradiction

Use the ordinary simultaneous elimination of [§5.5, identity (14)](https://arxiv.org/html/2612.17510v2#S5.SS5). The degree iteration is \(u_0=a_f,\ u_{j+1}=u_j\binom{u_j+2}2\). The bound \(n^2(u_{n-1}+2)+\max(a_f,3n)\) has 10,298,657 bits at twelve and 1,901,663 at eleven. Both are below the respective \(L\) in value. Also \(\binom{u_{n-1}+2}2<k<p\), so the differentiation and determinant arguments meet their characteristic requirements. Restoring the denominator produces a homogeneous nonzero polynomial in base \(P\)-th powers of degree at most \(L\) in those powers, with multipliers of normalized degree at most \(L\). Pad to degree \(L\) by a monomial, preserving nonvanishing. Thus
\[
 B(X_0^P)=\sum_{|\beta|=L} b_\beta (X_0^P)^\beta
           =\sum_\alpha d_\alpha R_\alpha,\qquad
 \deg_{\rm norm} R_\alpha\le2L,\quad b\ne0.
\]
The vector \(b\) can depend on \(p\). For every \(|\eta|=L\) form
\[
 V_\eta=\sum_\beta b_\beta v_{\eta+\beta,0}^P .
\]
Its normalized degree is at most 1 and its \(\tau\)-degree at most \(\gamma_1\) by shortness of the entries. In the slot polynomial ring it equals
\[
 \sum_\alpha d_\alpha\big[u_0^P(X_0^P)^\eta R_\alpha\big]
 + t_{0,0}^P \sum_\beta b_\beta w_{\eta+\beta,0}^P
 + \sum_\beta b_\beta\rho_{\eta+\beta,0}^P ,
\]
where the last letters denote the row relations evaluated by Witt operations. This uses only the base slot and Frobenius, with the coefficients \(b_\beta\) outside all powers. The bracketed multipliers have normalized degree at most \(3L+1\). The last sum belongs to \(E\) because a base relation slot to power \(P\) has normalized degree **exactly one**. This is why inclusion of the lower endpoint in the source matters. The other multipliers have degree at most one. For a dummy group use \(1\cdot V_\eta\). Thus \(V_\eta\in N_2\) for every \(\eta\).

At the integer Witt center the evaluations are the entries of \(C(v)b\) over \(K\). They all vanish by the rule. But \(p\nmid\det C(v)\), so \(b=0\), a contradiction. This gives the form sought in §2, with no assumption on any elliptic ranks.

## 6. Accounting for the exponential level

The following are the constants I obtain by expanding the two source theorems. Use \(s=2,\ c=7a,\ Z=cn,\ K_1=2k'+2\) and put
\[
 R=K_1^{22Z+40},\qquad E_0=K_1^{20},\qquad
 v=2\left\lfloor\sqrt{\lfloor\log_2(6Z)\rfloor+1}\right\rfloor+3 ,
\]
\[
 W=4\,2^{c(\lfloor\log_2 n\rfloor+2)n^2v^2}
       (128 n^3v^2 Z^4 E_0^4)^Z,\qquad m=(R+1)W^2,
\]
\[
 Q_*=\big((100m^3)^{12}+1\big)R,\qquad
 J_*=\left[(100m^3)^{200}3^{100n^2}\right]^{530(84n+94+\max(n,10,2000))},
\]
\[
 Q=Q_*+1,\qquad
 J_0=\max\{J_*,Q_*,(10^4 k^8(Q_*+1))^2\}.
\]
See [TripleLogb](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/AbcOverRationals/TripleLogb.lean#L7), [DepthCondition](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/TowerConstants/DepthCondition.lean#L6), [ArithmeticCurveHeights](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/ResidueGeometry/ResidueBoundAssembly/ArithmeticCurveHeights.lean#L6), [AbcStatementTowerCondition](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/TowerConstants/AbcStatementTowerCondition.lean#L5), [DisjointUnion](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/ResidueGeometry/ResidueBoundAssembly/DisjointUnion.lean#L15) and [PrimesErr](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/ResidueGeometry/PrimeErrorTerms/PrimesErr.lean#L66). The last square is from CardMaxCondition.

For both lengths and both choices of \(n_0\),
\[
 \log_2 k\le2^{55},\quad \log_2 K_1<2^{60},\quad
 Z<2^{2b+19},\quad v<2^{15}.
\]
In particular \(\log_2 R\le2^{2b+85}\). For \(\log_2 W\) add 2, \(c(\lfloor\log_2 n\rfloor+2)n^2 v^2\), and \(Z\) times
\(7+3\log_2 n+2\log_2 v+4\log_2 Z+80\log_2 K_1\).
This is at most \(2^{2b+88}\). Hence \(\log_2 m\le2^{2b+90},\ \log_2 Q_*\le2^{2b+98}\) and \(\log_2 J_0\le2^{2b+124}=m_b\). The script bounds every log by integers and checks the inequalities without storing the towers. Thus \(J>h>2^{m_b}\ge J_0\). The norm margins follow already from \(m_b>\log_2 k+2\lceil\log_2(q+1)\rceil+10\) and \(q\ge2\).

## 7. Height and interval consequences

If \(D\ge T_3(2b+128)\), then \(h>2^{m_b}\). By §§2–6, with \(n_0=2000020000\) the log \(h_F\) of the sum of absolute coefficients of the equation is at most \(4h/l^{n_0}+3\ln l\). Use the [plane projection bound](cuboid_witt_bound.md#2-keeping-the-coefficient-of-the-variable-height-small) before rounding with \(l=2L\), which is above the minimum degree parameter of \(10^6\). It gives
\[
 h\le3\left[(960l)^{2\cdot10^9}(1+l^{16}(1+h_F))+
                 (960l)^{4\cdot10^{16}}\right]
 \le3\left[l^{2000019017}(1+h_F)+l^{6\cdot10^{16}}\right].
\]
Since \(10\cdot2\cdot10^9\le19000(b+1)\), the first exponent includes the factor 960. Absorption gives \(h\le2l^{10^{17}}\le2^{m_b}\), a contradiction. This is the proposed global height bound.

There is a separate interval implication with the smaller \(n_0\)'s of §2. For a supplied cap \(H\ge T_3(2b+128)\), put \(Z_0=\lfloor H^{1/10000}\rfloor\). Use the comparison
\[
             10000\cdot2^{m_b+1}<T_2(2b+128)=2^{16m_b}.
\]
Hence \(Z_0\ge2^{2^{m_b+1}}\) and \(D>Z_0\) implies \(\ln D>2^{m_b}\). Apply the [length lattice proof, §§1–6.1](cuboid_length_lattice.md#61-crossing-the-earlier-dependent-pair-exponent) with its degree parameter now \(l=2^{b+1}\). The factor height bound is \(5l^{-n_0}\ln D\), \((b+1)n_0\ge24000000256+4\), and \(28l^3\chi<1\). For \(C=\lceil\log_2 H\rceil\), \(C>l,\ 64(lC)^8l<Z_0\) follow from \(Z_0\ge2^{(C-1)/10000-1}\) and \(C\ge 2^{16m_b}\). Thus the old threshold is replaced throughout. Under the separate small-component and enumeration arguments there, \(h_{\rm aux}=16,\ m_{\rm lat}=1928,\ t=170\) give at most \(H^{174/10000}\) projected trials across the supplied interval. This count concerns that algorithm, including its failed trials. It gives no bound on the number left by the original modular sieve. A global application additionally needs the height implication above. A small constant power of this ceiling remains beyond computation.

## 8. Verification boundary

* The Z840 checked [CuboidPrime.lean](CuboidPrime.lean) with Lean 4.29.1. The theorem **joint** proves the abstract two-stage contradiction from the indicated submodule memberships, controlled product identities, center evaluations and determinant condition. It does not assume ideal closure. **cutoff** proves the numerical height implication and finite-search equivalence given **eqInput** and **Plane**. **root_margin** proves the exponent comparison for the interval. These are separate Lean results. The script checks for errors, warnings and sorryAx.
* The readable source files were pinned by SHA-256 on the Z840. The Python code checks upper bounds on logs, computes both actual elimination sizes with GMP, tests the Gram construction through degree 8, uses LLL on three synthetic lattices, checks reduction in six quadratic finite fields, includes singular controls, and splits toy Witt expansions in characteristics 3, 5 and 7. The [receipt](cuboid_prime_receipt.txt) reports 7.55 seconds wall and 2,892,604 KiB peak for Lean, 2.52 seconds wall and 241,692 KiB peak for Sage. These runs verify supporting calculations. No box search was run.
* Missing from the combined formal proof are the geometric section and its prime uniformity, the general elimination and contact argument, transference and grid existence, the identification of (1) with the externally proved rule in this particular application, all its size hypotheses in Lean, and the plane and list inputs. The first audit should independently check the expanded arithmetic constants, lower endpoint 1, the order of quantifiers, the rate of increase of relation weights, and the use of the single chosen prime. A way to lower this ceiling again would be to avoid the \(O(L^2)\) integer letters needed in (2) or to lower the simultaneous elimination degree. The arithmetic constants grow exponentially with the alphabet size.
