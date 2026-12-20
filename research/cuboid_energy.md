# Keeping the slot energy in the global cutoff

18 December 2026 · [Lean](CuboidEnergy.lean) · [exact controls](cuboid_energy.py) · [runner](cuboid_energy_run.sh) · [Z840 receipt](cuboid_energy_receipt.txt)

**New conditional targets for review.** Let \(D\) be the body diagonal of a primitive perfect cuboid, and define \(T_0(a)=a,\ T_{i+1}(a)=2^{T_i(a)}\). I get the following proposed strict upper bounds.

| Witt length | [Earlier one-prime calculation](cuboid_prime.md) | New target |
|---|---:|---:|
| 12, exceptional curves only | \(T_3(21\,000\,128)\) | \(T_3(5\,360\,128)\) |
| 11, additional conics | \(T_3(3\,900\,128)\) | \(T_3(1\,760\,128)\) |

There are still three exponentiations. The numbers in the table are absolute height targets covering all three independent cosine pairs. No dependence conclusion is needed. In particular the lower target would bring the entire range below the previous \(T_3(2\,490\,370)\) starting threshold for one of the [shared-rank tests](cuboid_shared_abc.md). That test then cannot remove any of the remaining range. The binary expansion of even the smaller target needs \(1+2^{2^{1760128}}\) bits. No practical search or nonexistence follows.

The main change is to keep track of the energy of the positive slots **through** each elimination step. Clearing the seven branch divisors costs a lot of total degree and costs zero positive-slot energy. A second change gives smaller translation losses by distinguishing the positions of the increments. These allow smaller bundles. A new discretization estimate is needed to verify positivity there.

## 1. Inputs and parameter choices

Use the framework of [Asiryan v2, §§2–5](https://arxiv.org/html/2612.17510v2), with the arithmetic theorem and the single moment matrix of the [one-prime argument](cuboid_prime.md#1-the-external-arithmetic-rule) in place of the original transport after simultaneous elimination. Take \(m=n-1,\ P=p^m,\ B=AP\). In this note \(n\) is the Witt length. For the two rows use

| \(n\) | \(A\) | \(t\) | \(\lambda\) | \(\mu\) | \(b\) |
|---:|---:|---:|---:|---:|---:|
| 12 | 450000 | 410 | .140 | 0 | 2680000 |
| 11 | 350000 | 352 | .153 | .098 | 880000 |

The exceptional order is \(\lambda B\). Only at length eleven use the conic order \(\mu B\). Both are integral. Write \(\delta=t/A\). Set \(L=2^b,\ l=2L,\ k=l^{n_0+10}\) with \(n_0=2\,000\,030\,000\) for the upper bound. For the separate interval result use \(n_0=9000,28000\) at twelve and eleven respectively. The arithmetic criterion supplies one \(p>k\). It need not have a prescribed residue class. All the arguments at a prime must work for every such \(p\).

The conditional inputs include the classification and plane estimate, the uniform geometric setup on the resolved surface at these primes, the symbol and slope arguments in [Asiryan §4](https://arxiv.org/html/2612.17510v2#S4), and the interpretation and application of the pinned AAC arithmetic theorem. Both rows use the sign eigenvector construction from [§7 of the length-eleven note](cuboid_eleven.md#7-a-smaller-sign-descent-and-the-global-cutoffs). Only the second row uses its extra conic, crossing, direction, pole and dual-section estimates in §§1–5. The new estimates below, especially the energy and increment accounting, need independent review. The numerical Lean implication is given external hypotheses.

## 2. A sharper comparison between the arrays and the simplex

Use the arrays and \(u,v\) in [the Euler calculation](cuboid_eleven.md#2-euler-characteristic-with-both-conditions), with \(m\) positive levels. In simplex coordinates \(x_i,y_i\) for \(1\le i\le m\), write \(u=\sum x_i/i,\ v=\sum y_i/i\). The mesh in the two coordinates at level \(i\) is \(ip^i/B\). The total number of coordinates is \(d=2m\), excluding slack. The summand to be averaged for length twelve is
\[
 F=8(-9u^2+10uv-2\delta u+\delta^2)
            +48(\lambda-u)_+(2v-\lambda-u).
\]
At eleven add to \(F\) the following four terms, using \(\eta=(t+10)/A\):
\[
\begin{split}
 &32(\mu-u)_+(2v-2\mu-2u+2\delta)
       +192(\lambda-u)_+(\mu-v)_+\\
 &-32(2\mu+\eta-(5u+v)/2)_+
       -8(4\mu+\eta-5(u+v)/2)_+^2.
\end{split}
\]
Here \(s_+=\max(s,0)\). The last two terms pay for the dual symbols, since \(2/B+\delta+9/(4p)+4/A<\eta\). In the string estimate the \(-q/2\) term if dominant still gives zero after taking the positive part, since then \(i\ge\mu B\) and \(q\ge2i\) in the notation of [the dual estimate](cuboid_eleven.md#5-from-the-ranks-to-two-small-integrals). The linear positive-part argument is at most \(2\mu+\eta<1\). The lower-order Euler cost for either length is bounded by \(8/B\) per array after division by \(B^2\).

At length twelve charge the dual separately. If the energy of the positive slots is at least \(B/3\), their ordinary weight is at least \(B/(3m)\), and \(1+tP<5B/(36m)\). Thus [the vanishing argument following equation (6)](https://arxiv.org/html/2612.17510v2#S4.SS2) still applies. On the rest the cost is at most 500 per array in the same units.

### 2.1. Treat the two coarsest directions explicitly

The crude bound by the largest possible change times the entire boundary volume is too expensive at these values of \(A\). Put \(e=m/A,\ r=d-2\). At fixed last coordinates \(s,z\), with \(R=1-s-z\), integrate the remaining \(r\) coordinates first. Their integral is
\[
 \frac{R^r}{r!}\,\mathbf E F(RU+s/m,RV+z/m),
\]
with \(U,V\) on the uniform lower simplex, and the expression extended by zero for \(R\le0\). We normalize total mass by multiplying by \(d!\), so the remaining factor is \(d(d-1)\). Apply the one-dimensional left sum to both last coordinates.

For compactly supported continuous piecewise smooth \(g\) on the nonnegative half-line with derivative of bounded variation,
\[
 e\sum_{i\ge0}g(ie)=\int_0^\infty g+\frac e2g(0)+E_g,\qquad
 |E_g|\le\frac{e^2}8\operatorname{Var}(g').
\]
Indeed integrate the error of linear interpolation against the second derivative measure on each interval. The absolute integral kernel is \((x-a)(a+e-x)/2\le e^2/8\); a derivative jump is counted by its mass. The half-weight at the left end converts the trapezoid to the displayed sum.

Here are bounds for the integrand before taking the expectation and without the factorial. On the simplex \(|F|\le150\). On a last-coordinate line each argument of \(F\) has slope of absolute value at most 1. Away from the break lines the first and second directional derivatives are at most 1000 and 3000 in absolute value. For example the smooth quadratic part costs at most 225 and 304. The exceptional and conic terms together cost at most 210 and 544. The crossing costs at most 50 and 384. The two pole terms together cost at most 130 and 400. Across all break points on such a line the sum of derivative jumps is at most 1200. Each individual linear cutoff changes sign at most once, the squared positive part has continuous derivative, and for the product the two cutoff changes are charged separately. An identically zero cutoff gives a zero term.

With the other last coordinate fixed at \(z\), the variation for \(g=R^rF\) is therefore bounded by
\[
 (150r+2000+3000/(r+1)+1200)(1-z)^{r-1}
       \le 10000(1-z)^{r-1}\quad (0\le z\le1).
\]
The extension at \(R=0\) has no derivative jump. For the two-variable remainder apply the single-variable bound first with an exact left sum in the other argument, then with integral plus endpoint there. The decreasing envelope \((1-z)^{r-1}\) has integral \(1/r\), left sum at most \(1/r+e\), and integral plus endpoint \(1/r+e/2\). This bounds the combined error by
\[
        d(d-1)\frac{10000e^2}8(2/r+3e/2) <45\cdot10^{-6}.
\]

The two face terms left over have coefficient \(de/2\) apiece times the uniform mean with the corresponding top coordinate omitted. The vertex contribution has absolute value at most \(150d(d-1)e^2/4<12\cdot10^{-6}\). These terms explain why simply assuming a centered continuous mesh would be unsafe.

### 2.2. Exact integrals and the smaller mesh

The [rational script](cuboid_energy.py) evaluates the simplex means by the divided differences and mixed moment identities in [§6 of the length-eleven note](cuboid_eleven.md#6-a-positive-margin-at-length-eleven). In the full crossing term it uses the sum in (9) with \(10\) replaced by \(m\) and that note's \(d\) replaced by \(2m+1\). On either face delete the missing knot, adjust the dimension, and drop the nonnegative crossing term. No exchange of \(u,v\) on an asymmetric face is needed since we integrate the fixed displayed function. The original symmetry is needed only in the full discrete average.

| Length | Full mean | Lower bound on face 1 | Lower bound on face 2 |
|---|---:|---:|---:|
| 12 | .000458811946 | .044415297472 | −.052141194850 |
| 11 | .000394713204 | .054294590503 | −.072387275256 |

All entries round down. The face cost is less than \(de/10<58\cdot10^{-6}\).

For the other \(r\) coordinates the sum of mesh widths is at most \(\epsilon=2m^2/(10^{20}A)\), since \(p>10^{20}\). The half-open cells at fixed \(s,z\) cover the lower simplex and fit in its dilation in radius from \(R\) to \(R+\epsilon\). A boundary cell is charged the value at its lower corner. The absolute error, after summing and normalizing, is at most
\[
 (1+e)^2 d(d-1)\left[1000\epsilon+150((1+\epsilon)^r-1)\right]<10^{-12}.
\]
This includes \(R=0\). The derivative bound for the interior applies since the two changes in \(u,v\) are at most \(\epsilon\). The fully discrete volume in normalized units is at most \((1+2e+\epsilon)^d<2\), so the lower-order Euler cost is at most \(16/B\). The extra length-twelve dual cost is at most \(500(1/3+2e+\epsilon)^d<10^{-7}\). Thus after multiplying the sum by the mesh cell volume and \(d!\), the remaining positive margin exceeds \(0.00026\) in both cases. This proves the numerical positivity needed for a section, subject to the geometric input. The normalized sum here is not divided by the number of arrays.

## 3. Preserve energy from the section to the determinant

Choose a sign eigenvector section. Squaring its function gives sign invariance since \(t\) is even and \(p\) odd. In the notation of [Asiryan §4.3](https://arxiv.org/html/2612.17510v2#S4.SS3), use \(r_*=2A\) in the seven clearing factors. The resulting polynomial \(f\) has weight \(a_fP\), \(a_f=14A-t\), and **energy at most \(2AP\)**, where energy of slot \(i\) is \(ip^i\).

For the energy assertion work over the generic base after adjoining the seven base roots. Addition in Witt vectors uses in slot \(i\) only indices \(\le i\) with total weight \(p^i\). In a product, expanding each vector as the sum of single-slot vectors, the product of slots \(j,k\) starts at \(j+k\) in characteristic \(p\), with exponents \(p^k,p^j\) there. Its energy is \((j+k)p^{j+k}\). The addition rule gives the bound \(ip^i\) after assembling the product. For a square root or an inverse solve the slot equation in increasing order using the invertible base coefficient. Substitution thus preserves the bound. The same applies to normalized affine coordinates for the surface and the tautological frame, whose base contributes zero energy. A section of energy \(B\) then remains of energy at most \(B\) over that field. Squaring doubles it. Clearing base poles and descending cannot create any new positive-slot monomial, proving the assertion in the polynomial ring. The single and joint divisibility orders \(2r_*P,6r_*P\) use the same lifts as in the preprint; no extra order is claimed from marked curves.

Dehomogenize at the third vector and apply [the simultaneous elimination in §5.5](https://arxiv.org/html/2612.17510v2#S5.SS5). For two vectors ending at level \(j\), write \(U_jp^j,E_jp^j\) for bounds on ordinary weight and energy, with \(U_m=a_f,\ E_m=2A\). The top slots now have total polynomial degree at most \(q_j=\lfloor E_j/j\rfloor\). Put
\[
 N_j=\binom{q_j+2}2,\quad U_{j-1}=U_jN_j,\qquad
 E_{j-1}=j\binom{q_j+3}3.                                             \tag{1}
\]
The ordinary penultimate vector fields have iterates differentiating the last slots at the \(p\)-th power. The stable span over the lower field contains a constant in the top slots and a basis is attained in at most \(N_j-1\) iterations. This uses \(p>q_j,N_j\). The rows still have energy at most \(E_j p^j\), since extracting a translation coefficient cannot increase it. A coefficient in a column of total top degree \(d'\) has energy at most
\((E_j-jd')p^j\le j(q_j+1-d')p^j\).
A determinant uses each column at most once. Over all columns the sum of these upper bounds, after removing \(p^j\), is
\[
      j\sum_{d'=0}^{q_j}(d'+1)(q_j+1-d')=j\binom{q_j+3}3.
\]
The same bound suffices for any cofactor. Ordinary weight is bounded by \(U_j N_j p^j\). Splitting residues modulo \(p\) and taking a root of a nonzero component divides both weights by \(p\), proving (1). Only the polynomial being shortened needs the energy induction. The accumulating identity multipliers use the ordinary weights.

For clarity, the restoration estimate of §5.5 now uses \(R_0=n(U_0+2)\), since each level contributes at most \((U_{j-1}+2)P\) on the original scale. The final degree bound is
\[
             n^2(U_0+2)+\max(a_f,3n).
\]
It has **2,675,058 bits** at length twelve and **878,907 bits** at length eleven. In particular it is below \(L\). The largest \(N_j\) has bit length at most \(b-20\) by exact calculation. There is no unverified replacement of an ideal identity by an equation on reduced points here.

## 4. Charge the extracted increments by slot

The smaller twists would fail the old \(40t'\) slack test. The one-prime application only needs a gap of 1 in units of \(\log D\). For increments of either of the first two vectors separately, charge one occurrence of slot \(i\) the amount \((n+1-i)p^i\). There are no increments of the third vector. I claim that after restoration each invariant derivative used in the identity has charge bounded in each vector by \(CP\), with
\[
                   C=m(m+5)/2+1 .
\]

* Invariant derivatives compose by addition of increments. A monomial producing slot \(i\) uses lower or equal slots with weight \(p^i\), so its charge in the inputs is at least the charge in the output. The same holds for multiplication of the increment by the third vector in the restoration. This uses homogeneity in the increment slots alone. The product rule may send part of the charge to multipliers, which only decreases the bound for a derivative of \(f\).
* At the shortening ending at \(j\), the penultimate derivatives cost at most \((n+1)N_j/p\) in units of the current top weight. This uses the bound on the number of iterations, even if every iteration uses the same vector. The extraction of a \(p\)-power component uses translation coefficients with **each increment exponent below \(p\)** in the remaining slots, by the triangular basis argument modulo the individual \(p\)-th powers in §5.5. In each vector the cost in those units is at most
\[
    \sum_{i<j}(n+1-i)(p-1)p^{i-j}\le n+2-j+1/(p-1).
\]
* Returning to the original scale multiplies these increment exponents by \(p^{m-j}\) and **does not move their slot indices**. The charge normalized by \(P\) is unchanged. Sum \(n+2-j\) for \(1\le j\le m\). The result is \(m(m+5)/2\). All errors together are below 1 because \(p>k\), \(N_j\le2^{b-20}\). The usual derivative order bound through \(6nP\) also holds separately, by the original weight argument.

To see the relevance to contacts, let \(G\) denote a Witt factor with base \(g\) in a designated square divisor. Scale a free increment slot \(i\) by \(g^{(n+1-i)p^i}\). Its single-slot vector is now a multiple of \(G^2\). Indeed on length \(n-i\) the image of \(G\) under \(i\) iterations of Witt Frobenius has base \(g^{p^i}\). Subtracting the Teichmüller vector of that base leaves an element whose \((n-i)\)-th power is zero. Expanding the power \(n-i+1\) of the Teichmüller vector gives divisibility by the square of the image of \(G\). Apply \(V^i\) and use \(a V^i(b)=V^i(F^i(a)b)\). Summing the component vectors preserves divisibility. This proof occurs in the polynomial ring in all slots. It does not assume the divisors are units. For two factors one can use their product in the same argument.

### 4.1. Per-group losses

Use the [same contact table](cuboid_prime.md#3-inputs-at-the-two-steps). For any one of the seven forms \(M\), let \(s(M)\) count its nonzero coefficients in positions 1 and 2. Write
\[
        w(M)=n+1+C\,s(M).
\]
In the divisor polynomial \(U_{0\nu}\), use the exponent \(2r_* k_{\nu j}\) less the following loss for that entry.

* For a single or a double, use \(w(M)\) on the corresponding factor.
* For the common factor in a triple use \(n+1+2C\). For the extra factor on the largest form \(M\), use \(w(M)\).

For a single divisibility, only the original increments moving that form must be scaled for its factor. In a triple both retained forms must keep the common square, hence both vectors can be charged. An additional group-coordinate error \(\Delta\) of total weight through \(P\) costs at most \((n+1)P\) per factor, even with two simultaneous errors. This follows by the same slot scaling. The scaled substitutions meet the divisibility conditions, with the auxiliary integer-frame change interpreted by Witt addition. Extract the indicated coefficient and undo the base monomial used in scaling. Distinct base factors in the same group are independent variables, so the required divisibilities multiply before evaluating at the integers. There is no assumption of coprimality of the two factors of a triple. These bounds apply simultaneously to all derivative indices in the identity. The selected exponents are fixed before the prime is supplied.

Each common valuation unit in a triple is paid for by the three square roots. Indeed the sum of their support counts is at least 2 since the form rows are distinct and only one form avoids both directions. The extra valuation is paid by the largest form alone. Thus the total log loss divided by \(\ln D\) is at most
\[
       \sum_M w(M) = 7(n+1)+8C.
\]
Each of the two coordinates occurs four times. By the ordered-edge argument of [§4 of the one-prime note](cuboid_prime.md#4-the-geometric-input-and-first-step) the height advantage for each monomial is at least
\[
                  2t\frac{\ln a_{\max}}{\ln D}-7(n+1)-8C .
\]
This exceeds 1 since \(\ln a_{\max}/\ln D>0.99\) here. At twelve the loss is 803 and the lower estimate is 8.8. At eleven the loss is 692 and the lower estimate is 4.96. All exponents remain positive. This is the needed margin for the first null step. The second step still uses the single short vector and the determinant fixed over the integers.

## 5. Arithmetic and height checks

I checked the [pinned arithmetic formulas](cuboid_prime.md#6-accounting-for-the-exponential-level) again with the new sizes. The enlarged alphabet bound \(2^{12}L^2\), \(J=100L\ln D\), upper bound \(\log_2 k\le2^{55}\) and \(\log_2 J_0\le2^{2b+124}\) remain valid. All relation coefficients still cost zero. Terms of normalized error weight strictly above 1 use pure relation monomials, and the second step uses the closed lower endpoint 1. The identity is used with multipliers bounded in normalized degree, since the null spaces are not presumed to be ideals. The selected prime must avoid just the moment determinant, whose log height fits the budget. This scheme is conditional on the two-stage application to Witt slots and does not import a checked proof of that application into this project.

For \(D\ge T_3(2b+128)\), the proposed equation in squared edges has degree at most \(l\) and log coefficient sum \(h_F\le 4h/l^{2000030000}+3\log l\), \(h=\ln D\). Use the same plane hypothesis as before. Now
\[
 \begin{split}
 h&\le 3\big[(960l)^{2\cdot 10^9}(1+l^{16}(1+h_F))
                     +(960l)^{4\cdot10^{16}}\big]\\
  &\le 3\big[l^{2000024017}(1+h_F)+l^{6\cdot10^{16}}\big].
 \end{split}
\]
The change to the first exponent matters at \(b=880000\). We have \(10(2\cdot10^9)\le24000(b+1)\). Absorption gives \(h\le2l^{10^{17}}\), contradicting \(h>2^{2^{2b+124}}\). This proves the stated implications given the inputs.

The separate [interval cover](cuboid_length_lattice.md#61-crossing-the-earlier-dependent-pair-exponent) works under its other hypotheses at either proposed endpoint \(H\) or above. With the smaller \(n_0\) values of §1, \((b+1)n_0\ge24000000260\). The power comparison in [the previous §7](cuboid_prime.md#7-height-and-interval-consequences) applies since the expression \(2b+128\) is unchanged as a function of \(b\). Thus the relative equation applies above \(\lfloor H^{1/10000}\rfloor\). The proposed trial bound remains \(H^{0.0174}\) with the 1928-dimensional algorithm. It counts its own projected trials and does not bound all survivors of the original sieve.

## 6. Review boundary

The [Lean run](cuboid_energy_receipt.txt) checked the earlier abstract two-step contradiction again. The new file proves the column and energy sums, a slot charge inequality, the one-vector residue sum and bound, contact and quadrature arithmetic, and both cutoff implications with the new equation and plane hypotheses. The [Sage run](cuboid_energy.py) checked the 13 pinned source hashes, exact simplex and face means, the error margins, the six triple supports, large integer recurrences and arithmetic log bounds. Lean used 6.56 and 8.35 seconds wall for the two files, at most 2,899,372 KiB peak per process. The controls took 1.22 seconds wall, 212,636 KiB peak. These are verification costs only.

Still to check independently are the section inputs at the new parameters, the calculus for the two coarse mesh directions, the sign square and energy under dehomogenization, the slot indices under repeated powering, the factor losses after the group substitution, and the full arithmetic and plane applications. The [generic local power lemma](cuboid_prime_layers.md) is unnecessary for these estimates. A general identity of controlled degree through embedded components could lower the bounds much further.
