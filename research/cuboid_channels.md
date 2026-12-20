# Separate error counts in the cuboid height argument

18 December 2026 · [Lean](CuboidChannels.lean) · [Sage](cuboid_channels.py) · [runner](cuboid_channels_run.sh) · [Z840 record](cuboid_channels_receipt.txt)

**Proposed improvement for independent review.** In the obstruction used to bound the height of a perfect cuboid, one error estimate charges the largest output alphabet to every channel, even when very few channels contribute to the error. Changing the expansion makes it possible to charge each alphabet only where it occurs. This breaks the [previous limit on numerical retuning](cuboid_tail.md#6-why-retuning-these-inequalities-cannot-remove-a-tower-level). The price in the exponent of the digit parameter falls from a sixth power to a third power. The bound still has four exponentiations.

Use \(T_0(u)=u,\ T_{j+1}(u)=2^{T_j(u)}\). Each entry below gives the argument \(u\) of \(T_4\). The first three rows are conditional upper bounds on the primitive body diagonal. The other rows are starting thresholds for separate results.

| Application | Previous argument | Proposed argument |
|---|---:|---:|
| Height, length 11 with extra conics and the flag calculation | 3328128001545 | 1664064000777 |
| Height, length 12 with the flag calculation | 3763950001545 | 1881975000777 |
| Height, length 12 with ordinary elimination only | 126000202230001545 | 63000101115000777 |
| Integer center only | 1353225 | 676617 |
| Seven-length search cap for length 11 | 146460601592 | 73230300824 |
| Seven-length search cap for length 12 | 157248001592 | 78624000824 |

The change covers **all** boxes, including those with three independent pairs. The last two rows preserve the proposed \(H^{0.0174}\) bound on projected trials in the [seven-length algorithm §6.1](cuboid_length_lattice.md#61-crossing-the-earlier-dependent-pair-exponent) at the indicated caps \(H\) and above. There is no change to that exponent for a fixed cap. A single body at the scale of the first row could still require roughly \(T_3(1664064000777)\) bits. The calculation does not prove dependence, give a practical search or decide existence.

## 1. What changes

Equation numbers (4.x) and (5.x) refer to the [11 December obstruction proof, pp. 18–36](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf) at the pinned revision identified in the receipt. This is a proposed modification of its proof, outside the thresholds of the stated Lemma 5.4. Keep the quoted packet, interpolation, simulation and tensor functional results. The changes are confined to the initial common expansion in §4.5, the treatment of errors in Lemma 5.3, the ordinate in (5.4), and numerical choices.

Write \(L=2^b,\ \chi=L^{-n_0}\) as in [the earlier calculation §§4–5](cuboid_tail.md#4-from-the-identity-to-the-new-degree-budgets). Put
\[
 a_*=b(n_0+210),\quad A=2^{a_*},\quad R=2^{256}A,\qquad
 B=R^2,\quad K=2^{R^3},\quad Q=K^2,\quad n=K^{20},\quad X=nB.
\]
Here \(b\ge1024,\ n_0\ge10,\ a_*\le2^{55},\ s=11,12\). The height condition is \(\ln D_{\rm body}>2^{X^3}\). The earlier calculation uses \(B=R^5,\ K=2^{R^6}\). Keep the constants \(J=1000,\ \lambda^{-1}=128s\binom{s+2}3,\ \kappa=10J/\beta,\ C_{\rm mask},C_{\rm dim},\lambda_h=1/100,\ G_0=2C_{\rm mask},\ c_0=\lambda_h\beta\lambda/100\) of (4.1), (4.2) and (5.4). In particular \(\beta\) is the fraction of arbitrary factors allowed in the decoder. Set
\[
 t=2^{-64-\lfloor a_*/2\rfloor}.
\]
The old estimate on the vertical cut required \(t\) of order at most \(A^{-2}\). Here \(t^2\) has order \(1/A\). The small number \(t\) determines how much can be gained from detecting a position in the tensor comparison.

In the following \(D\) denotes a list length, \(b_p\) the packet dimension, \(d_V\) the ambient dimension, and \(r,d\) the probe dimensions. At any one certificate prime the raw actual map in a channel has the form \((R_{ij}\otimes I_V)F^-\) and the ideal map is \(F^+_{ij}(R_{ij}\otimes I_{b_p})\). The symbol \(i\) is the label. Suppress the channel index. As in (4.8) split \(R_i=Q_iP_0\), where \(P_0\) is independent of the label and ends in a list with masks at scale \(L_+\). The matrix \(Q_i\) here is unrelated to the integer \(Q\). Write \(F^m\) for the block diagonal of sections on that intermediate list. With identities on the appropriate packet or ambient space understood, write
\[
 T_i=Q_iP_0F^-,\qquad B_i=F^+_i Q_iP_0,\qquad
 E_i=Q_i(P_0F^- - F^mP_0),\qquad J_i=(Q_iF^m-F_i^+Q_i)P_0.
\]
Then \(T_i=B_i+E_i+J_i\). Both discrepancies separately have zero projection by the common packet projection. The common part is called common because it factors through a common quotient on the input. Its output can depend on \(i\).

## 2. Two counts and the exact cancellation

Put \(h=\lfloor\beta n/2\rfloor\). Mark the two errors independently in
\[
 \bigotimes_j(B_{ij}+zE_{ij}+uJ_{ij})
   =\bigotimes_j(T_{ij}+(z-1)E_{ij}+(u-1)J_{ij}).                    \tag{1}
\]
Retain the sum of coefficients of \(z^a u^v\) with \(a,v\le h\). On the left every retained word uses at most \(2h\le\beta n\) discrepancies. Thus (4.6) annihilates all these words for the helpers, and at the target recovers exactly the ideal output. Indeed a discrepancy has zero projection and the all-ideal word occurs once. This works for each fixed pair of list indices and probe column, before reassembling the stack. The actual map is the value of (1) at \(z=u=1\).

On the right set
\[
 c_h(a)=\sum_{l=0}^{\min(h,a)}(-1)^{a-l}\binom al .
\]
The error, actual minus retained, is a sum of words in \(T,E,J_i\). For a word with \(a\) common and \(v\) final discrepancies its coefficient is
\[
                 {\bf1}_{a=v=0}-c_h(a)c_h(v).                         \tag{2}
\]
Since \(c_h(0)=1\) and \(c_h(a)=0\) for \(1\le a\le h\), every contributing word satisfies
\[
        (a=0\ \text{or}\ a>h),\quad(v=0\ \text{or}\ v>h),\quad
                           \max(a,v)>h.                              \tag{3}
\]
In particular a charge for labels occurs only when **more than \(\beta n/2\)** final discrepancies are available to pay it. This need not be true for one total count. With total cutoff two, a word with three common errors and one final error has coefficient \(-3\). With separate cutoffs one and one it has coefficient zero. The calculation uses no division in the certificate field. Lean's **good** proves the two-variable truncated identity entry by entry over any commutative ring, and **support** gives (3).

## 3. Keeping the scales of the common path

Use (4.2), with \(W_0=\binom{s+2}3,\ L_-=B/(2W_0),\ r_0=1+1/(8s)\). There are \(d_0\) steps from \(L_-\) to \(L_+=C_{\rm mask}L_-\), with \(L_j=r_0^j L_-\), \(0\le j<d_0\). **On this path only**, use the single-step version of (4.11) with \(L_*=L_j,\ L_{\rm end}=r_0 L_j,\ \eta=0\) afresh at each step. Keeping the old path-wide \(L_*\) in the square-root term would not justify the following per-step estimate.

* The parameter lies between \(e^{-L_j/32}\) and \(2e^{-L_j/32}\). The hypotheses of (4.9) hold by §6 below. In (4.13) every error term then has exponential rate at least \(1/(8s)\) in \(L_j\), since \(s\ge11\). The prefactors together are below \(R^{10}\) as in the estimate on p. 35. Thus the step leakage is at most \(e^{-L_j/(32s)}\), using \(10\ln R<L_-/(64s)\). Their sum is at most \(2e^{-L_-/(32s)}\le e^{-\lambda B}\). We will use just \(e^{-\lambda B r_0^j}\) for each step.
* The sum of height costs is at most \(C_s e^{L_+/32}qL_+\), by summing \(90L_0U_s qL_j e^{L_j/32}\) on the grid. Thus the existing height allowance in (4.18) and (4.19) still works. All interpolation matrices on this path are identical across labels. The list length bound uses only \(m\nu\le H^3\) and the same boxes. The later skeleton and repairs are unchanged.
* Telescope \(P_0\) in \(E_i\) using (4.8). Denote the term from step \(j\) by \(E_{ij}^{\rm step}\) in this paragraph. It factors through the input quotient of its step discrepancy precomposed with the earlier common matrices, of dimension at most \(Db_p e^{-\lambda B r_0^j}\). The later matrices, including \(Q_i\), act only on the list index. Thus all its packet blocks are in the span of the endpoint sections for this step, independent of \(i\). The log dimension of that span is at most \(2B r_0^j\), using \(\ln\#X_L\le W_0 L+s^2\ln3\) at \(L_j,r_0L_j\). Intermediate masks inside a step are unnecessary for this bound.
* For \(J_i\) use (4.17) as before. Its rank for a fixed \(i\) is at most \(Db_p e^{-\kappa B}\), and its packet blocks for this label lie in the span of the two endpoint alphabets at \(L_+\), one translated. Their log dimension is at most \(2C_{\rm mask}B\).

## 4. Both cuts of the same word

After expanding the common errors in (2) by steps, fix one word. Include the helper label at the upper right corner of the rectangle of Lemma 5.3, or use the target alone. Omit masks, probes and decoding temporarily. The following ordering is important.

On each channel marked \(T_i\), initially use \(R_i\otimes I_V\) with an ambient packet input. Its vertical packet slices span **one line**, irrespective of the labels. Later move the input to the point called \(A\) in (5.4) and apply the transpose of the appropriate \(F^-_\alpha\) conditional on the input mask copied there. This gives precisely \(T_i\). On a discrepancy channel keep the map already specified, with input size \(b_p\). All output packets have size \(d_V\). This deferral is available because the input section depends only on the input mask and is independent of \(i\). Deferring an output section depending on \(i\) in the same way would not be justified.

Let \(x=B\sum r_0^j\), summing over occurrences of common errors with their own step indices, \(y=Bv,\ U=\lambda x+\kappa y\). Put \(z=0\) for \(v=0\), otherwise \(z=\ln N_{\rm lab}\) where \(N_{\rm lab}=\lceil e^{JX}\rceil\). Write \(r_h,r_v\) for the ranks of the two cuts. For a nonzero word,
\[
 \begin{aligned}
 \ln r_h &\le n\ln(D b_p)+n\ln C_{\rm dim}-U+z,\\
 \ln r_v &\le 2x+2C_{\rm mask}y+z .                                 \tag{4}
 \end{aligned}
\]
For \(v=0\), tensor the common input quotients with the full inputs of the deferred channels. The entire stack factors through this one space. For \(v>0\), take the ordinary product of rank bounds within a label and then sum ranks over labels. This proves the first line with \(d_V/b_p\le C_{\rm dim}\). For the second, tensor the packet spans in §3 and the single lines on the deferred channels. A sum over labels is necessary only when \(v>0\). These bounds apply to the very same pre-decoding tensor.

By (3), \(U>\lambda\beta X/2\). For \(v>0\), \(\kappa y>5000X\), so \(4z\le\kappa y\) in all cases. Since \(\lambda^{-1}\le2^{20}\) and \(C_{\rm mask}\le4\kappa/\lambda\), the second line of (4) is at most \(2^{24}U\). The choice of \(t\) gives \(2^{24}t\le1/800\). Thus
\[
        \lambda_h(U-z)-t\ln r_v\ \ge U/200 >25c_0 X.                  \tag{5}
\]
This is the replacement for the vertical estimate in Lemma 5.3. Charging the largest alphabet on every channel in (4) would invalidate (5).

Apply the rectangle bound. Move packet indices to the two test endpoints, copy the masks, perform the deferred input maps, attach the probes at \(M\), send their rows and decode at \(T_0\) as in that lemma. All terms now have the same format. The additional costs above \(P_{\rm id}\), before the saving (5), are at most
\[
                 n f,\qquad f=s_A\ln C_{\rm dim}+|MT_0|.
\]
Indeed the extra input dimension costs at most \(n\ln C_{\rm dim}\) on the unit left segment, at most \(\lambda_h n\ln C_{\rm dim}\) on the rectangle, and at most \(G_0 n\ln C_{\rm dim}\) on the output segment. The probe overhead uses \(\ln(r/d)\le n\).

There are at most \((d_0+2)^n\) words, since each channel chooses the actual map, one common step or the final discrepancy. The coefficients (2) act by local scalars. By (5.1) the sum costs at most \(nw\ln(d_0+2)\), with \(w\) the same four-point width as before. All lists are fixed before the certificate prime tends to infinity and all packet sizes are polynomially bounded in that prime. Thus the finitely many comparison errors are still \(o(1)\). Section 5 shows \(f+w\ln(d_0+2)\le R\le c_0B\). The resulting upper bound for both errors is at most \(P_{\rm id}-c_0X+o(1)\), as needed.

## 5. Position test and a limit of this change

The estimates from [the previous parameter calculation](cuboid_tail.md#5-reducing-the-digit-parameter-separately) give
\[
 A\le\beta^{-1}\le2^{28}A,\quad C_{\rm mask}\le2^{65}A,\quad
 c_0^{-1}\le 2^{62}A,\quad \ln C_{\rm dim}<2^{64}.
\]
For the new \(t\),
\[
             2^{-128}/A\le t^2\le 2^{-127}/A .
\]
The distance estimates (5.5) still hold by their proof for \(0<t<1\), including \(t^2/6\le e_{\rm gap}\le t^2/2\) and \(100e_{\rm gap}\le c_0\). In particular \(6e_{\rm gap} R\ge1\). Also \(d_0\le24s\ln C_{\rm mask}<2^{65}\), while \(w,s_A,|MT_0|\le2^{70}A\). Hence \(f+w\ln(d_0+2)<2^{140}A<R\). With \(L_c\le1+w\ln(400A)\), the left side of (5.14) is also below \(2^{140}A\). It is smaller than \(85 e_{\rm gap} B\). This closes the numerical position test.

**Factor of \(n\) in §5.5.** The packet wire in the upper estimate for the tested tensor costs \(s_A n\ln d_V\), whereas \(P_{\rm id}\) includes \(s_A n\ln b_p\). Carry \(s_A n\ln C_{\rm dim}\) through the upper estimate and the final comparison before dividing by \(n\). The pinned text displays \(s_A\ln C_{\rm dim}\) there. Retaining the larger term still gives exactly the sufficient condition (5.14) after division, using \(n\ge1\). No saving of this factor is used here.

**Remaining limitation.** Keep \(G_0=2C_{\rm mask}\), \(100 e_{\rm gap}\le c_0\), (5.14) and the test on the upper bound (4.18). Then \(10^6 e_{\rm gap} A\le1\) and the fee on the left of (5.14) is at least \(A\). Thus
\[
          10^6 A^2<85 B,\qquad
          L_+/32=C_{\rm mask}B/(64W_0)>A^3/2 .
\]
Here \(C_{\rm mask}\ge A,\ W_0\le364\). The target term alone in (4.18) requires \(\ln K>L_+/32\) for this sufficient test. With the same \(n,X\) and height requirement the starting index exceeds \(3a_*-1\). The proposed index is only 778 above that lower limit. This limit concerns those particular estimates with fixed \(b,n_0\). Further work could change the height cost of transporting the target, how much of the output alphabet must be copied, or the comparison of the position errors.

## 6. Other thresholds and application

For clarity, \(H\) in this paragraph is the obstruction height. With the new \(B,K\), we have \(R<L_-\le L_+\le R^3,\ 100RB<X,\ K<n\), and \(H>e^{10000X}\). Here are the checks against §5.6 of the pinned proof.

* The three scales for the skeleton, buffer and endpoint have the same ordering, since \(L_+<e^{-388X}H,\ K<n\). The signed sums use \(Q^2\mid n\) and the same label dimension. In (4.11) the square-root term in any path used is at least \(e^{-R^3/32}/\sqrt{20H}\ge H^{-2/3}\), and all parameters are at most \(2e^{-L_-/32}+e^{-X}<1/(2R^2)\). Thus \(q\sigma\ge H^{1/3}/(2n)>W_0,\ m\nu\le H^3\). The Taylor corrections use \(\ln C_{\rm dim}+\ln(8n)<X\).
* For the other paths \(10\ln R+\ln 2<L_-/(64s)\) and \(10\ln R+\ln(2X)+L_+/(64s)<X\) give the leakage bounds. The skeleton and repair terms of (4.17) have \(4e^{-B}<1/2,\ 20\ln R+\ln(2X)+\kappa B<X\). The division of the list-length estimate by \(H\) gives \(R^{10}(1/K+2e^{-300X}+L_+/H+(\ln H)^2/H)<1\). All powers of \(R\) here bound constants as in the earlier check, with the full dimension ratio retained separately.
* For the height estimates use
\[
    \ln(C_s/\gamma)+L_+/32\le2\ln R+R^3/32<(\ln2)R^3/2=\ln\sqrt K<X .
\]
Thus the bound (4.18) divided by \(TH\) is at most \(\sqrt K(20r_0/K+L_+/H+4e^{-300X})<1/(4R)\le\zeta/4\). The helper bound uses \(e^X(L_+/H+4e^{-300X})+R^{20}Xe^{-369X}<e^{-200X}\).

Apply the same [height and digit checks](cuboid_witt_bound.md#3-using-the-obstruction-lemma-as-stated) to \(j=2(a_*+256),\ u=3(a_*+256)\), so \(B=2^j,\ K=2^{2^u}\). We have \(K>L^{100(n_0+300)}\). The new index
\[
                           3(a_*+256)+9
\]
suffices for \(\ln D_{\rm body}>2^{X^3}\). This leaves the margins in [Asiryan v2 §§5.6–5.8](https://arxiv.org/html/2612.17510v2#S5.SS6) on the same side of each comparison, subject to the earlier checks of their application.

For the first two rows use [the tail calculation §§1–4](cuboid_tail.md) unchanged with \((b,n_0)=(108000000,4926),(575000000,881)\). These require the proposed shortening, partial rows, stationary projection, contacts, and for length eleven the additional geometry. The ordinary height row uses \((10500000,2000003000)\) and [the original elimination budget](cuboid_witt_bound.md#1-lowering-the-degree-without-changing-the-geometric-construction). All height claims require the arithmetic, classification and plane curve inputs of [Asiryan v2 §2](https://arxiv.org/html/2612.17510v2#S2). The integer-center row uses \((1024,10)\) and supplies no coefficient bound. For the last two rows use \((1950000,12308),(10500000,2286)\) and add 47 for the low range as in the search proof.

## 7. Reproduction and scope

[Lean 4.29.1](CuboidChannels.lean) checks the polynomial marking and truncation over arbitrary commutative rings, the support condition, splitting identity, scalar inequalities behind (4)–(5), position fee, floor and schedule arithmetic, and two conditional height implications. The latter take **LowFactor** and **Plane** as premises. Lean does not prove the tensor functional properties, packet construction, the rank estimates from the transported masks, the modified obstruction, geometric hypotheses or global height theorem.

The [Sage controls](cuboid_channels.py) tested 143,928 word occurrences through eight positions in characteristics 2, 3, 7 and 97 with noncommuting matrix products. Six interpolation examples used \(p=101,131,193\), dimensions five and six, two common moves, three labels and a deliberately perturbed final move. The two-common horizontal ranks were 1 and 4. With one final error they rose to 4 and 10, above the maximum for a single label. Deferral reduced the idle vertical rank from 2 or 3 to 1. These are ordinary polynomial packets, without the Witt interpolation theorem or a real high box.

The [Z840 receipt](cuboid_channels_receipt.txt) records 10.68 s wall, 17.06 s CPU and 2,941,016 KiB peak RSS for the Lean check with compiled dependencies, and 8.40 s wall, 17.17 s CPU and 201,524 KiB for Sage. The three source and runner files total 17,582 bytes. No previous rank campaign, interval search or GPU search was repeated. No search rate at any of the table's heights is inferred from these runs.
