# A smaller conditional global cutoff using the length-twelve construction

Two further proposals use the [32 conics and the exceptional curves](cuboid_eleven.md) and a [tangent direction at the last shortening](cuboid_tangent.md). Both require new proof steps. Neither is used below.

The [new conditional search](cuboid_witt_cover.md) uses a different choice of parameters for the relative equation. Its count is below one sixteenth in the exponent at each proposed ceiling, subject to the two inputs there.

16 December 2026 · [Lean](../CuboidWittBound.lean) · [Exact calculations](cuboid_witt_bound.py) · [Runner](cuboid_witt_run.sh) · [Z840 record](cuboid_witt_receipt.txt)

**Status.** The reduction from six exponentiations to five comes from [Valery Asiryan's revised preprint of 15 December, version 2](https://arxiv.org/abs/2612.17510v2). Its Theorem 1 gives \(D<T_5(80)\), where \(D\) is the primitive body diagonal and \(T_0(n)=n,\ T_{i+1}(n)=2^{T_i(n)}\). It replaces the route used in the [earlier six-level bound](cuboid_explicit_cutoff.md). The heights here are conditional on the classification, effective plane Mordell and arithmetic inputs in [Asiryan §2](https://arxiv.org/html/2612.17510v2#S2), and the validity of their application. The standing question about dependence remains open.

**Refinement for review.** Keeping the sufficient thresholds of the cited obstruction lemma, I obtain
\[
                  D<V=T_4(31\cdot 10^{21})<T_5(75).                   \tag{1}
\]
A further modification of the proof of that lemma would give
\[
                  D<V'=T_4(4\cdot10^{17})<T_5(59).                    \tag{2}
\]
The second estimate requires an extra argument in §4 below. Use (1) when relying only on the lemma as stated. Since \(T_5(80)=T_4(2^{80})\), the refinements reduce the input to the same four exponentiations. Neither removes another full level from Asiryan's result. All three bounds apply to the case of three independent pairs as well.

## 1. Lowering the degree without changing the geometric construction

Keep the Witt construction of [Asiryan §4](https://arxiv.org/html/2612.17510v2#S4) unchanged. In his notation
\[
 s=12,\quad A=10^{15},\quad t=10^{12},\quad r=64A,\quad
 a=7r-32t=447968000000000000<2^{59}.
\]
Use the simultaneous elimination of [§5.5](https://arxiv.org/html/2612.17510v2#S5.SS5), including its recovery of the third vector. Its actual recurrence is
\[
 u_0=a,\quad u_{i+1}=u_i(u_i+1)(u_i+2)/2,\quad R_0=s(u_{11}+2).
\]
For \(u\ge4\), \((u+1)(u+2)\le2u^2\), so \(u_i\le2^{59\cdot3^i}\). Both \(sR_0+a\) and \(sR_0+3s\) are below \(2^{59\cdot3^{11}+10}\). Take throughout
\[
 b=10500000,\qquad L=2^b,\qquad n_0=2000003000,\qquad \chi=L^{-n_0}.
\]
In particular \(59\cdot3^{11}+10=10451683<b\). The actual maximum has 10,298,657 bits. The proof only requires sufficiently large certificate primes after the integer data are fixed. There is no bound on those primes in this computation.

The contact rules and their slack are unchanged. In particular \(92\cdot6r<L,\ 2^{92}s<L,\ L>2^{4s^2}\), \(7r/10^{12}<2t\), and \((s+2)(6s+1)<t\). For the choice of scalar in §5.6, \(4\chi L^3<1/(2\cdot10^{12})\). In each choice below \(K>L^{100(n_0+300)}\) and \(H=\ln D>2^{X^3}>K^{100}\) in the contradiction regime. These are more than sufficient for the scalar count, successive minima, rounding and label estimates. In §§5.7–5.8 the powers of \(L\) used for entries, energy, dimension and the representative degree losses are unchanged. In particular \(C=L^{100},\ \rho=\zeta=\chi L^{-110}\), \(2\rho C<\chi/4\), \(K\chi/2>2L+2\), and \(K(1-\chi/2)>L^3\).

## 2. Keeping the coefficient of the variable height small

For the same nonzero integral homogeneous equation \(F\) in the three squared edges, let \(h=\ln\|F\|_1\). Substitution of squared variables preserves this norm. The map of the surface to the projective plane of squared edges is surjective over the algebraic closure. Thus such an equation cuts the surface properly. The projection in [Asiryan §3](https://arxiv.org/html/2612.17510v2#S3) gives
\[
 H\le 3\big((960L)^{2\cdot10^9}(1+L^{16}(1+h))+(960L)^{4\cdot10^{16}}\big).
\]
The rational root and resultant cases have the smaller bound \(L^{20}(1+h)\) per edge. The factor three uses the least common multiple of the three reduced edge denominators. That step does not presume any single fraction is primitive with denominator \(D\).

Keep \(960<2^{10}\) separate in the first power. Since \(10(2\cdot10^9)\le2000b\), the first term within the parentheses is at most \(L^{2000002017}(1+h)\). The second is at most \(L^{6\cdot10^{16}}\). These estimates are valid for the reduced \(b\). The small-equation conclusion of the arithmetic transfer is \(\ln\|F\|_\infty\le4\chi H\), hence \(h\le4\chi H+3\ln L\) by counting monomials. Since \(2000002017+1\le n_0\), substituting this into the projection bound gives
\[
                              H\le2L^{10^{17}}.                         \tag{3}
\]
The change in \(n_0\) requires this recalculation. Using just the coarser displayed conclusion of the original proposition would leave an uncontrolled multiple of \(H\).

## 3. Using the obstruction lemma as stated

Write \(W_0=364,\ R=L^{(n_0+300)W_0}\). The constants of [Asiryan §5.8](https://arxiv.org/html/2612.17510v2#S5.SS8) satisfy the required upper bounds with the new \(L,n_0\). In particular
\[
 \gamma^{-1}\le L^{110},\quad a_{\rm tr}^{-1}\le L^{n_0+221},\quad
 C_{\rm dim}=(8s^2/a_{\rm tr})^{W_0}\le L^{(n_0+222)W_0}.
\]
The other constants \(\beta^{-1},\kappa,\lambda^{-1},C_{\rm mask},\zeta^{-1}\) are at most \(L^{n_0+250}\), using \(\beta=a_{\rm tr}/(4s^2)\), \(\kappa=10^4/\beta\), \(\lambda^{-1}=128sW_0\) and \(C_{\rm mask}\le(1+1/(8s))(\kappa+1)/\lambda\). All factors depending only on \(s\) in the lemma are below \(L\).

Take \(B=R^{1001},\ K=2^{2B^4},\ Q=K^2,\ n=K^{20},\ X=nB\). This meets the strict thresholds \(B>R^{1000}, K>2^{B^4},n>K,Q^2\mid n\) of [OpenAI, Lemma 5.4, pp. 34–36 of the 11 December version](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf). The required \(H_{\rm obs}=(C+1)H>2^{X^2}\) follows below. The paper was checked against the pinned PDF with SHA-256 beginning b99aba8023154463. The full hash is in the receipt.

Here and in §4 write \(B=2^j,\ K=2^{2^u}\), and suppose \(j\le u,\ b+60\le u,\ u+9\le M\). Then
\[
            X^3=2^{60\cdot2^u+3j},\qquad X^3+2\le T_2(M).
\]
If \(D\ge T_4(M)\), then \(H\ge(\ln2)T_3(M)>2^{X^3}\ge 2L^{10^{17}}\). The arithmetic transfer produces the equation in §2, contradicting (3). Here
\[
 j=b(n_0+300)364\cdot1001=7651656625212600000000,\quad
 u=4j+1=30606626500850400000001 .
\]
Thus \(M=31\cdot10^{21}\) suffices. This gives (1) with no change to Lemma 5.4.

## 4. A smaller threshold requiring review of the proof of Lemma 5.4

The following is a proposed modification of the numerical proof in the pinned preprint, beyond the range warranted by quoting its statement. Keep the full packet dimensions, interpolation parameters and target construction. Use instead
\[
         R=L^{n_0+300},\quad B=R^{16},\quad K=2^{R^{18}},
         \qquad Q=K^2,\quad n=K^{20},\quad X=nB .
\]
Here is my check of the places in §5.6 where the much larger thresholds entered.

1. Retain \(C_{\rm dim}\) itself in every dimension ratio. In the functional comparison (5.13) and (5.14) it is only \(\ln C_{\rm dim}\) that must be at most \(R\). This follows from \(\ln C_{\rm dim}\le b(n_0+222)364\). The other numerical constants are at most \(R\) by §3. For the Taylor correction of §4.3 use \(8C_{\rm dim}n e^{-9X}\le e^{-8X}\) directly since \(R+\ln(8n)<X\). Bounding \(C_{\rm dim}\) by this new \(R\) would be incorrect.
2. The bounds on \(c_0^{-1},t^{-1},e_{\rm gap}^{-1},L_c\) in §5.6 remain \(R^3,R^5,R^{11},R^3\). Its functional lower bounds on \(B\) are less than \(R^{15}\). We have \(R^{15}/2\le L_-\le L_+\le R^{17}\), \(100R^{17}<X\) and \(H_{\rm obs}>e^{10000X}\). These give (5.16), the grid rounding and interpolation margins, including \(2e^{-L_-/32}+e^{-X}<1/(2R^2)\le a_{\rm tr}/(2W_0)\). The lower bound on \(q\sigma\) follows from \(H_{\rm obs}^{1/3}/(2n)>W_0\).
3. For \(L_-\le L_*\le L_+\), \(10\ln R+\ln2<L_*/(64s)\) and \(10\ln R+\ln(2X)+L_*/(64s)<X\). These give the required leakage sum. The repair bounds use \(20\ln R<10X\). For total leakage, \(4e^{-B}<1/2\) and \(20\ln R+\ln(2X)+\kappa B<X\). The bounds on layer and path counts use (5.16) as before.
4. In the list bound after division by \(H_{\rm obs}\), each of \(1/K,2e^{-300X},L_+/H_{\rm obs},(\ln H_{\rm obs})^2/H_{\rm obs}\) is below \(1/(5R^{10})\). The large \(K\) is used for the cost of the target. Explicitly
\[
        \ln(C_s/\gamma)+L_+/32\le2\ln R+R^{17}/32
             <(\ln2)R^{18}/2=\ln\sqrt K<X .
\]
Thus \(\sqrt K(20r_0/K+L_+/H_{\rm obs}+4e^{-300X})<1/(4R)\le\zeta/4\). The helper bound \(e^X(L_+/H_{\rm obs}+4e^{-300X})+R^{20}Xe^{-369X}<e^{-200X}\) follows from the same comparisons. These use \(R>10^6,\ s=12,\ r_0=1+1/(8s)\).

Subject to that replacement, the proof of §3 uses \(j=16b(n_0+300)=336000554400000000\), \(u=18b(n_0+300)=378000623700000000\), hence \(M=4\cdot10^{17}\). Lean has **no proof of the modified obstruction lemma**. Its hypothesis for (2) explicitly requires an equation under this smaller threshold.

## 5. What was actually checked and what this saves

[Lean](../CuboidWittBound.lean) uses explicit polynomial predicates for the arithmetic and plane hypotheses. It proves the degree recursion bound, projection power estimates, absorption, tower arithmetic and conditional equivalence with bounded search. The homogeneous equation, projection inequality, and both sources of the arithmetic transfer remain external. No Lean theorem here establishes the classification, the Witt section, the analytic obstruction, or the existence or absence of a cuboid.

The [Z840 checks](cuboid_witt_receipt.txt) recomputed the three simplex moments by both the direct finite sum and divided differences with repeated zero knots. With the cell error and the upper bound for second cohomology subtracted, the residual lower bound divided by the common normalization exceeds 0.0001542. They checked 21 pairs of linear forms and 82,135 residue vectors as controls, and computed all eleven degree recursions exactly using GMP. The script used 19,128 KiB peak resident memory and 0.43 seconds wall time, excluding Lean. These are costs of the numerical checks alone.

At the published reference ceiling \(V_0=T_5(80)\), Lean verifies \((3V^3)^{29}<V_0\). Thus even the crude loop over all ordered triples through (1), allowing three row projections each, falls below \(V_0^{1/29}\). This compares **two different ceilings**. It provides no \(H^{1/16}\) estimate at variable \(H\). The [coupled interval cover](cuboid_moment_cover.md) gives fewer than \(V^{0.569445}\) records at (1), since \(\ln\ln V>2^{32}\). That record bound includes independent pairs and is separate from the cost of enumerating the records. The tiny exponent of the [earlier exceptional-curve search](cuboid_curve_cover.md) used a bounded list of equations even for smaller heights. The argument here supplies a relative coefficient estimate only above the obstruction threshold. It does not justify transferring that exponent to \(V\).

Even \(2^{4\cdot10^{17}}\) in (2) would take about 50 decimal petabytes to store as an uncompressed binary integer. Three exponentiations would still remain. The formula itself is short. Neither that storage figure nor the old 74 exabytes is a minimum first-pass memory cost. A practical complete search, a witness and nonexistence all remain unresolved.
