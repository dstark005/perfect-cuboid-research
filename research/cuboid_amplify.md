# Using a power of the short row in the second arithmetic step

18 December 2026 · [Lean](CuboidAmplify.lean) · [exact controls](cuboid_amplify.py) · [runner](cuboid_amplify_run.sh) · [Z840 receipt](cuboid_amplify_receipt.txt)

**New conditional argument for review.** Suppose the projection of the derivative zeros lies on a form \(B\) and the arithmetic certificate gives an identity only for \(B^M\). We can size the moment matrix for \(B\) itself. Write a short moment row as \(v=B y+t w+\rho\), with error \(\rho\) from the relations. Then
\[
             v^{M+g-1}\in (B^M,t^g,\rho).
\]
The multipliers have controlled degrees. Choosing \(g\) large enough recovers the height lost by the extra \(M-1\) factors of \(v\). The integer prime criterion allows an exponent on the divisor, and over the residue field vanishing of a power forces vanishing of the row. This shifts the cost of multiplicities out of the number of integer variables. It requires a uniform bound on the power and multipliers, for which I use [the global power lemma](cuboid_global_power.md).

For \(T_0(x)=x,\ T_{i+1}(x)=2^{T_i(x)}\), these are my proposed **conditional** upper bounds on every primitive body diagonal \(D\).

| Input | Joint power | Two increment ranges | This argument | \(b\) for \(L=2^b\) |
|---|---:|---:|---:|---:|
| Length 12, original section | \(T_3(3308)\) | \(T_3(1210)\) | **\(T_3(496)\)** | 200 |
| Length 11, extra conics, earlier parameters | \(T_3(1856)\) | \(T_3(1108)\) | \(T_3(534)\) | 219 |
| Length 12, smaller section and sign square | \(T_3(1694)\) | \(T_3(1042)\) | \(T_3(504)\) | 204 |
| Length 11, smaller section, conics and sign square | \(T_3(1544)\) | \(T_3(962)\) | **\(T_3(466)\)** | 185 |

The first row is particularly useful to check. It uses the parameters of [Asiryan v2, Proposition 6](https://arxiv.org/html/2612.17510v2#S4.SS3), avoids the conic and sign-square changes and now beats two of the other rows. The last row has more geometric assumptions. All rows require the uniform section at the selected prime, the new application of the arithmetic criterion and the plane height and classification inputs. They include three independent pairs. They do not prove dependence or settle existence. Even the last ceiling would have \(1+2^{2^{466}}\) bits.

## 1. Why the arithmetic step can use a power

Use the [pinned integer prime criterion](cuboid_prime.md#1-the-external-arithmetic-rule). A relevant detail of [RulesDep, lines 99 onward](https://github.com/AndrewVSutherland/alpoge-anon-claude/blob/91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14/projects/03-effective-mordell-skolem-ridout/src/P/AbcPolynomialMethod/SubspaceAuxiliaryPolynomial/RulesDep.lean#L99) is that \(g_{jf}\) can be any natural number at most \(k\). The ordinary height test \(J/4\) is on the positive evaluated integer divisor before applying its exponent. The sum bounding \(\gamma_j+1/k\) counts its log height with that exponent and the null space uses the corresponding power of its base polynomial. This is essential to the new argument. We use exactly two steps with the same integer letters as in [the one-prime note §§2–3](cuboid_prime.md#2-fixed-data-and-one-short-vector). All first-step exponents on the supplied divisor polynomials remain 1.

Write \(H=\ln D,\ x=(a_1^2,a_2^2,a_3^2)\) in order of increasing edge. Let
\[
 l=2L,\quad \chi=l^{-n_0},\quad k=l^{n_0+24},\quad J=100LH,\quad
 M=L^{16},\quad g=l^{n_0+18},\quad A=M+g-1.                          \tag{1}
\]
Use \(n_0=2200000000\) for the global height calculation and \(140000000\) separately for the interval argument. The letter \(M\) here is the power in an ideal membership. The excluded integer supplied to the arithmetic theorem is the determinant below.

Assume no integral homogeneous equation of degree at most \(l\) through \(x\) has log coefficient maximum at most \(4\chi H\). Use the opposite-minima construction and triangular evaluation grid of [the moment argument](cuboid_prime.md#2-fixed-data-and-one-short-vector) at degree \(2L\). Take \(t_0=D^{8L}\). Before the prime is known, select the one integer vector
\[
 v_\lambda=u_* x^\lambda+t_0 w_\lambda,\quad |\lambda|=2L,\qquad
 |v_\lambda|\le t_0 e^{-\chi H}
\]
with the matrix \(C_{\eta\beta}=v_{\eta+\beta}\) for \(|\eta|=|\beta|=L\) of nonzero determinant. Use that determinant in the excluded integer argument. This fixes the matrix before choosing any equation or prime-dependent coefficients. The bounds on \(u_*,w_\lambda\), all integer equations and step-zero divisors are as in the one-prime argument, changing only the loss per exponent to \(l_0\) of §3.

At the second step take \(t_0\) as the sole nontrivial divisor, with exponent \(g\). Pad all other groups by 1 with exponent 1. Set
\[
             \gamma_1=A(8L-\chi)H/J .
\]
Although this is a large weight allowance, it fits. Indeed \(g\chi=l^{18}\ge16LM\), and
\[
                A(8L-\chi)+1\le 8Lg,\qquad 1/k\le H/J .              \tag{2}
\]
The evaluated divisor still has log height \(8LH\), below \(J/4\). We have \(g\le k\) and
\[
                        3L(2M+g)\le k.                                \tag{3}
\]
The arithmetic rule supplies one prime \(p>k\) avoiding the determinant. Set \(P=p^{n-1}\) and work over \(\overline{\mathbf F}_p\).

## 2. The controlled algebra and the contradiction

Suppose we have a nonzero homogeneous polynomial
\[
              B=\sum_{|\beta|=L} b_\beta (X_0^P)^\beta
\]
and a polynomial identity \(B^M=\sum_j d_j R_j\) in the slot ring. Here the \(d_j\) belong to the first null space and all \(R_j\) have normalized degree at most \(LM\). Normalized degree is the ordinary Witt weight divided by \(P\). Sections 3–5 below supply this identity under the indicated geometric hypotheses.

For one \(\eta\) consider \(v=\sum_\beta b_\beta v_{\eta+\beta,0}^P\). Before evaluation, the base-slot relation gives
\[
 \begin{split}
 v&=B y+\tau w+\rho,\\
 y&=u_{*,0}^P(X_0^P)^\eta,\quad
 \tau=t_{0,0}^P,\quad
 w=\sum_\beta b_\beta w_{\eta+\beta,0}^P,\quad
 \rho=\sum_\beta b_\beta\rho_{\eta+\beta,0}^P .
 \end{split}
\]
The last slots are evaluations of the original relation polynomials \(v_\lambda-u_*x^\lambda-t_0w_\lambda\) on the Witt variables. In the independent relation letters their \(P\)-th powers have normalized weight exactly 1, hence \(\rho\) belongs to the relation space \(E\) in the criterion. This uses inclusion of the lower endpoint 1. The coefficients \(b_\beta\) are outside the powers.

For \(i\ge0\) write \(F_i\) for polynomials of normalized degree at most \(3Li\). Then \(v,y,w,By,\tau w\) are in \(F_1\), and \(1\in F_0,\ F_i F_j\subseteq F_{i+j}\). The filtered identity
\[
          v^{M+g-1}=B^M U+\tau^g V+\rho W,\qquad
                    U,V,W\in F_{M+g}                                  \tag{4}
\]
holds. For \(M=0\) or \(g=0\) use the corresponding unit term. Otherwise expand the outermost \(v\) only. On \(By\) use the identity with parameters \(M-1,g\), on \(\tau w\) use \(M,g-1\), and on \(\rho\) keep the remaining power of \(v\). Each recursion increases the multiplier filtration by at most one. This argument works in any characteristic and does not divide by binomial coefficients.

Insert the identity for \(B^M\). The new multipliers on the \(d_j\) lie in \(F_{2M+g}\) by multiplication, within degree \(k\) by (3). In the product defining the second null space, each term therefore uses just one \(d_j\), the permitted \(\tau^g\), or the single element \(\rho\) of \(E\), times a multiplier in the allowed degree subspace. For dummy groups use \(1\cdot v^A\). The polynomial \(v^A\) has normalized degree at most \(A\le k\) and its weighted degree fits \(\gamma_1\) by shortness of all \(v_\lambda\). Thus \(v^A\) belongs to the second null space. This is stronger than a formal computation modulo an ideal, since we need to bound the multipliers explicitly.

The arithmetic conclusion kills \(v^A\) at the integer Witt center. The evaluations are over a field, so \(v\) evaluates to zero there. The integer residues are fixed by the \(P\)-th power. We get \(C b=0\) for all rows simultaneously, contradicting the determinant choice and \(b\ne0\). This proves the short equation assertion given the inputs. In particular we have never taken a radical of the null space. Only at the final field evaluation do we infer vanishing from a power.

## 3. Reduced projection at moderate degree

Use the four geometric inputs and all three weight conventions of [the slot note §1](cuboid_slot_power.md#1-inputs-and-degree-conventions). Here the geometric inputs are listed as \((n,r,\delta)\), with \(u=7r-\delta,\ V=u+28r,\ l_0=\lfloor282\delta/1000\rfloor\). The three-vector \(f\) has ordinary weight \(uP\), energy at most \(rP\), and the stated unit action and contact divisibilities.

| \(n\) | \(r\) | \(\delta\) | \(b\) | \(\sum d_c\) | \(l_0\) |
|---:|---:|---:|---:|---:|---:|
|12| \(64\cdot10^{15}\) | \(32\cdot10^{12}\) | 200 | 8976732636453 | 9024000000000 |
|11| \(10^9\) | 50000 | 219 | 13046 | 14100 |
|12| 40000000 | 18000 | 204 | 4397 | 5076 |
|11| 40000000 | 20000 | 185 | 5053 | 5640 |

Normalize the third Witt vector to 1, writing \(F(X,Y)=f(X,Y,1)\ne0\). For slots \(i=0,\ldots,n-1\) put
\[
        w_i=(1+28i)p^i,\qquad t_i=(n+1-i)p^i,\qquad
        z_i=t_i/w_i=(n+1-i)/(1+28i).
\]
The generator degree for weights \(w_i\) is at most \(VP\). Use translations filtered by the increment cost \(t_i\). They compose in the required direction, since in the output slot \(i\) all input indices are \(\le i\) and their total ordinary weight is \(p^i\). Each equation of a lower step has all further translations up to the cost gap vanishing on the higher step.

For \(1\le c\le 2n\) define \(S_c\) as the elementary symmetric function of degree \(c\) in the list where each \(z_i\) occurs twice. Choose \(d_c\) as the smallest positive integer satisfying both
\[
 \left(\frac{V}{d_c}\right)^c S_c\le L^2/128,\qquad
 \left(\frac{V}{d_c}\right)^c\prod_{i=0}^{c-1}z_i\le L/32
                               \quad\text{when }c\le n .                \tag{5}
\]
The second test is absent for \(c>n\). The exact [gap lists](cuboid_amplify_receipt.txt) are also embedded in Lean. In all cases
\[
      \sum_{c=1}^{2n}d_c+(3n+1)(n+1)\le l_0,\qquad
      1.98\delta>7l_0+1.                                               \tag{6}
\]
The reserved part pays for \(3n\) further derivative steps on the full cone and one relation error. The height advantage and loss are those of [the contact calculation](cuboid_slot_power.md#6-contact-and-arithmetic-checks). We need no mixed truncation and no large ordinary simultaneous elimination here.

Let \(V_j\) test all invariant translation coefficients of \(F\) through cost \(P\sum_{c\le j}d_c\). In particular \(V_0\) tests \(F=0\). Each point of \(V_{2n}\) lies on some irreducible component \(W\) of codimension \(c\) common to \(V_{c-1}\) and \(V_c\). Indeed choose a nested chain from the last level backwards. At the first \(c\) where the codimension is at most \(c\), the previous and current codimensions both equal \(c\), so the two components coincide.

## 4. The component comparison needed for (5)

Here are the details of the weighted adaptation of [the exchange argument](cuboid_jet_rigidity.md#1-an-exchange-test-for-two-kinds-of-variables) and [the powers on a slice](cuboid_jet_branches.md#1-remove-a-factorial-by-taking-powers-on-a-slice). Only the first-order tangent result is needed. No conclusion concerning an entire lifted curve is used.

Fix \(2n-c\) ordinary coordinate indices \(I\) algebraically independent on \(W\), and choose any \(c\) invariant columns \(J\) transverse to the tangent space at its generic smooth point. On a general fiber over \(I\), sum the local intersection lengths \(h_x\) on the selected stationary components having these choices. Then
\[
                \sum_x h_x\ \le\
              (V/d_c)^c\,\frac{\prod_{j\in J} t_j}{\prod_{i\notin I} w_i}.       \tag{7}
\]
For the proof, avoid other components at the selected intersections by choosing generic values of \(I\). The rejected subsets have lower-dimensional images. At an intersection the formal parameters of \(W\) and the \(J\)-increments give ambient formal coordinates by the invertible derivative. In them all defining equations through the previous step belong to the monomial ideal of increment costs \(>d_cP\). This holds because their translations through the gap vanish along the entire reduced \(W\). On the slice the \(c\) increment parameters form a system of parameters since their zero set is isolated. The completed slice ring is regular, finite free over the power series ring in these parameters, of rank \(h_x\). Finiteness follows by lifting a basis modulo the parameter ideal and using completeness. The parameters form a regular sequence, giving freeness by successively lifting along the nonzero divisors.

Choose \(c\) generic constant combinations of the previous equations which keep all selected points isolated. For their local ideal of length \(\ell_x\), its \(m\)-th power has quotient of length at most \(\ell_x\binom{m+c-1}c\) by counting the generators on successive quotients. Its length is at least \(h_x(md_cP)^c/(c!\prod_{j\in J}t_j)\) by the monomial inclusion and rounding down in the simplex. Let \(m\) tend to infinity. In the opposite direction the sum of the \(\ell_x\) is at most \((VP)^c/\prod_{i\notin I}w_i\) by isolated Bézout after the power substitution in the slice. Every point above each selected point is counted, as required by [the degree argument](cuboid_slot_power.md#3-a-joint-upper-bound-with-new-weights). This proves (7).

If the sum of the slot indices in \(J\) is strictly smaller than that outside \(I\), the right side is at most \((V(n+1))^{2n}/p<1\). This is impossible at a selected point. The bound on \(p\) follows from \(p>k\). It gives the following two exchange rules.

* Retain a differential basis greedily in increasing order of slot index. The complementary invariant columns are transverse by the lower triangular increment differential. At each depth the transcendence degree of the prefix equals its differential rank. Otherwise one could keep more low coordinates in a greedy algebraic basis, reducing the sum of indices in \(I\) and increasing the sum outside \(I\) in (7), with the same \(J\).
* Any combination of invariant columns through a given depth whose projection through that depth is tangent must itself be tangent. Indeed the complementary columns through that depth are a basis modulo the projected tangent space, again by triangularity. A nonzero remaining class in the full normal space could then replace a strictly higher complementary column by a lower one in (7), now keeping \(I\) fixed.

The two invariant derivations at level zero cannot both be tangent since their successive restricted \(p\)-powers give every later invariant direction. The identity \(D_{X,i}^p=D_{X,i+1}\) follows from invariance and weights. On the two relevant slots the derivation is \(\partial_x-x^{p-1}\partial_y\), giving the coefficient \(-(p-1)!=1\) at the identity. The same holds for \(Y\). The exchange rules thus exclude two-dimensional base images.

For all curve images at once choose a generic Witt shear \(X'=X+[a]Y\) making projection onto \(X'_0\) separable and of degree equal to the plane degree on each. The field is infinite, with only finitely many bad directions. The shear and its inverse preserve the weighted degree bound and the filtered translation tests by the ordinary weight and energy inequalities. Rename the new vectors \(X,Y\). On a component over a curve the base tangent has slope \(\gamma\), so \(D_{X,0}+\gamma D_{Y,0}\) is tangent by the second exchange rule. On functions of \(X\) alone its iterates act as those of \(D_{X,0}\). The \(p^i\)-th iterates are derivations giving new independent \(X\) directions at each level. If two new directions enter at level \(i\) then \(D_{Y,i}\) is tangent by the second rule, and its iterates supply second directions at every higher level. Consequently \(c\le n\), and the common free projection can keep all \(X\) slots and the \(Y\) slots from \(c\) onwards, with \(J\) the first \(c\) slots of \(Y\). The degree over these free letters is at least the degree of the projected plane curve. Indeed the letters other than \(X_0\) retained in this projection are algebraically independent over the finite extension generated by the base coordinate \(Y_0\). Applying (7) bounds the total of the curve degrees at this height by the second expression in (5).

For components mapping to points the greedy complementary choices alone suffice. Sum (7) for those choices \(J=I^c\), obtaining the first expression in (5) as an upper bound on their number. We therefore cover the entire base projection by curves of total degree \(C\le12L/32\) and at most \(T\le24L^2/128\) further points. Since \(2T<(L-C)(L-C+1)\), interpolation of polynomials of degree at most \(L-C-1\) gives one nonzero polynomial vanishing at all these points. Multiply by the curve equations.

## 5. Supplying the power identity, including the boundary

Homogenize the plane product to degree \(L-1\) in the base letters and multiply by the third base slot. Call the resulting form \(G\), of degree \(L\). On the full three-vector cone it vanishes wherever the derivatives of \(f\) through cost \(P\sum d_c\) vanish. On the open chart the implication follows by multiplying the two free increments by the fixed third Witt vector, then using the unit action. This multiplication preserves ordinary weight in the increments and only uses input slots at or below each output slot, so the increment cost comparison suffices. The extra base slot covers the entire missing boundary.

Use [the global power lemma §§1–5](cuboid_global_power.md#1-a-polynomial-lemma-in-characteristic-p) in \(3n\) variables. In this application the initial ideal is the one just described. For step \(j\) take all derivatives through cost
\[
                     P\sum d_c+j(n+1)(P-1).
\]
Every generator still has ordinary weight at most \(uP\), and every further translation coefficient through **ordinary** weight \(P-1\) lies in the next ideal by the cost comparison. These are the only filtration properties needed in the proof. All ideals are homogeneous for ordinary weight. Thus \(G^{P A_{3n}}\) belongs to the last ideal, with
\[
                 A_0=0,\quad A_j=s A_{j-1}+(su)^j,\quad s=3n+3 .
\]
The proof of this step uses finite-length residual images at embedded primes and the ordinary power versus Frobenius power comparison. No deduction of bounded multiplicity from projection degree alone is being made.

By the exact schedules \(A_{3n}\le L^{16}=M\). Multiply by the additional power of \(G\) and take the homogeneous part of weight \(PLM\). With \(B=G^P\) this gives precisely the identity of §2 with all normalized multiplier degrees at most \(LM\). In the polynomial in the base \(P\)-th powers, coefficients of \(G\) must also be raised to \(P\). This does not affect nonvanishing. The loss budget (6) includes all the derivative steps plus the error cost, so the same step-zero null membership applies to the \(d_j\).

## 6. Arithmetic ceiling and remaining scale

The arithmetic application is the one in [the one-prime note](cuboid_prime.md), with (1)–(4) replacing the linear second step. The enlarged alphabet bound remains \(5L^2\). No new integer letters are needed for \(B^M\), the powers of the row or their multipliers. The exponent \(g\) is within \(k\), the only new nontrivial exponent budget. All integer polynomials in the input still have coefficients of absolute value at most one. The [number checks](cuboid_amplify.py) use the formulas for the two pinned theorems with \(k=l^{n_0+24}\), giving \(\log_2 J_0\le 2^{2b+92}\) for all eight schedules.

The resulting equation has log coefficient sum at most \(4H/l^{2200000000}+3\ln l\) in the global height schedule. Since \(b\ge160\), \(10\cdot2\cdot10^9\le140000000(b+1)\). Use exponent \(2140000017<2200000000\) in [the plane absorption](cuboid_witt_bound.md#2-keeping-the-coefficient-of-the-variable-height-small). The resulting \(H\le 2l^{10^{17}}\) contradicts \(D\ge T_3(2b+96)\). This is the proposed global ceiling. The interval version uses \((b+1)140000000\ge24000000260\) on the four actual rows, giving the [conditional projected-trial bound](cuboid_length_lattice.md#61-crossing-the-earlier-dependent-pair-exponent) \(H_{\rm cap}^{0.0174}\) for a supplied \(H_{\rm cap}\ge T_3(2b+96)\) with its separate lattice and small-component assumptions. This does not imply the same bound for every candidate surviving the original modular sieve.

Even after moving these multiplicities out of the matrix, the best row uses \(L=2^{185}\), so just the number of integer letters allowed is about \(5\cdot2^{370}\). This is a proof parameter. It is not a candidate count. A method compressing the short moments with degree and height control remains a priority.

## 7. Verification and audit priorities

The [Z840 receipt](cuboid_amplify_receipt.txt) covers the four Lean files and Sage. The new file took 8.79 seconds wall, 14.67 seconds user CPU, 1.19 seconds system CPU and 2,947,592 KiB peak. The dependencies took 19.64 seconds wall combined. Sage took 1.45 seconds wall, 11.00 seconds user CPU, 0.24 seconds system CPU and 214,220 KiB peak. No range of cuboids was enumerated.

* **distribute** proves (4) in a filtered commutative algebra. **power_step** uses that identity in the actual submodule product from the two-step model, taking the power certificate and height membership as hypotheses. **amplified_detect** proves the determinant contradiction from powered rows. **margin**, **budget** and **interpolation** prove the scalar inequalities. **schedules** verifies every gap, both tests in (5), (6) and the four bounds on \(A_{3n}\) with kernel reduction and packed coefficients. The packing is the product of \(1+28i+(n+1-i)T\) squared for all levels including zero, evaluated at \(2^{256}\). The sum of all its coefficients is below \(512^{24}<2^{256}\).
* **cutoff** and **endpoints** prove the numerical implication from the short-equation and plane inputs. **root_margin** checks the interval comparison. Sage independently computes the gap minima, degree bounds, power limits, simplex estimates and arithmetic logs. The 64 polynomial examples test membership and, when the characteristic is large enough, failure one power too early. Four primes test the invariant \(p\)-power formula on explicit two-slot polynomials.
* The stationarity, power and geometry arguments are paper proofs to review, particularly (7) for nontransverse slices, the exchange rules, and the passage through embedded primes in the global lemma. The first-step contact substitutions, the chosen prime's section, the transference construction, the new exponent in the external arithmetic criterion and the plane assumptions need independent verification. These Lean theorems have not been joined to an end-to-end proof of a height bound for cuboids. The direct [two-range calculation](cuboid_slot_power.md) is a fallback with separate estimates if this amplification fails.
