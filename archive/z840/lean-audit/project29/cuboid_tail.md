# Shortening the remaining slots and a limit of the transport estimate

18 December 2026 · [Lean](../../../../CuboidTail.lean) · [Sage](../../../../research/cuboid_tail.py) · [runner](../../../../research/cuboid_tail_run.sh) · [Z840 receipt](../../../../research/cuboid_tail_receipt.txt)

**Conditional research proposal.** Let \(T_0(t)=t,\ T_{j+1}(t)=2^{T_j(t)}\). The table gives the **innermost index \(N\)** in proposed upper cutoffs \(D_{\rm body}<T_4(N)\) for the primitive body diagonal. All three cosine pairs are allowed to be independent.

| Construction | Quoted obstruction thresholds | Earlier modified thresholds | New modified thresholds |
|---|---:|---:|---:|
| 11, extra geometry | 646328434752000010 | 10159344000009 | 3328128001545 |
| 12, original geometry | 989721933200000010 | 12223350000009 | 3763950001545 |

There are two independent changes.

* **Elimination.** With the prefix fixed, use ordinary elimination on the remaining slots to get the first normal polynomial. Recurse only at its roots. The derivative calculation then has two quite different degree limits. Keeping both gives a logarithmic cost growing on the scale of \(3^m\) for \(m\) positive levels. The previous [local product](../../../../research/cuboid_local_product.md) used \(5^m\). This change applies even in the first column.
* **Transport.** The last column takes a digit parameter \(K=2^{R_*^6}\) with a smaller \(R_*\) than before. It requires a modification of the numerical proof of the obstruction. With the arithmetic degree and saving parameters fixed, the last column is within **1,565 index units** of a lower limit for retuning the same estimates. That limit applies to a specific chain of sufficient inequalities. It gives no lower bound on cuboid heights or on the cost of all possible searches.

The second change also applies separately. With ordinary elimination, no partial-row argument and the [length-twelve height calculation](../../../../research/cuboid_witt_bound.md) at \(b=10500000,\ n_0=2000003000\), it gives a proposed ceiling \(T_4(126000202230001545)\). For the [seven-length search](../../../../research/cuboid_length_lattice.md#61-crossing-the-earlier-dependent-pair-exponent) the \(H^{0.0174}\) trial count at length twelve would apply for \(H\ge T_4(157248001592)\), including the new proposed endpoint. **No complete enumeration is feasible at these sizes.** There is no proof here of universal dependence, existence or nonexistence.

## 1. Inputs and notation

For the main table use [Asiryan v2 §§2–5](https://arxiv.org/html/2612.17510v2#S2), including the classification, plane height bound and arithmetic inputs. Length eleven additionally uses [the proposed conic calculation](../../../../research/cuboid_eleven.md). Use the [partial-row implication](../../../../research/cuboid_common_form.md#3-which-obstruction-hypothesis-is-required), absolute irreducibility as in [the tangent argument](../../../../research/cuboid_tangent.md#6-application-to-a-large-box), the [stationary component estimate](../../../../research/cuboid_jet_branches.md#1-remove-a-factorial-by-taking-powers-on-a-slice) and the contact allowances in that note. The calculation retains the local algebra of [the flag argument §§4–6](../../../../research/cuboid_flag.md#4-extracting-a-polynomial-in-the-next-normal-coordinate) and [the local product §§2–6](../../../../research/cuboid_local_product.md#2-the-first-extraction-then-a-choice-at-each-root) with the changes below. These remain proof obligations. The first column uses the quoted obstruction lemma for its numerical thresholds only.

Write \(p\) for a sufficiently large certificate prime, \(s=m+1,\ P_i=p^i,\ P=P_m\). All budgets are fixed before choosing \(p\). A nonzero polynomial \(F\) on two length-\(s\) Witt vectors has weighted degree at most \(uP\).

| \(s\) | \(u\) | \(d\) with \(u<2^d\) | Initial order factor \(R_{\rm test}\) | \(\log_2 E=d3^m\) |
|---|---:|---:|---:|---:|
| 11 | 6999950000 | 33 | 928 | 1948617 |
| 12 | 447968000000000000 | 59 | \(2^{39}\) | 10451673 |

Ordinary elimination handles any proposed common irreducible component of degree greater than \(E\). For a component \(g(x,y)=0\) over \(\mathbb F_p\) with degree \(e\le E\) and \(g_y\ne0\) generically, put \(\gamma=-g_x/g_y\). Exchange the vectors first if necessary. A flag extends the generic point by choosing at each level \(i\) a normal value \(\nu_i\) algebraic or independent over the preceding field, then a fresh transcendental \(t_i\). The slots are \(x_i=t_i,\ y_i=\gamma^{P_i}t_i+\nu_i\). A bad flag kills all invariant derivatives of \(F\) through weight \(R_{\rm test}P\), including \(F\). We need an identity avoiding \(g\) in the absence of a bad flag.

For a prefix through \(i-1\), let \(a=s-i\). A certificate is a polynomial combination of the original derivatives restricted to this prefix. It must be polynomial in every unresolved slot. Its output for induction must be nonzero and depend only on the prefix. Allow perfect roots in the prefix with weight divided by the root order. The bound \(D_aP\) pays for products, multipliers and output, including all prefix scalars. Here \(D_a\) denotes a cost, distinct from the body.

## 2. A fresh polynomial before considering particular roots

Use
\[
 Q=P/P_i,\quad T=x_i,\quad N=y_i-\gamma^{P_i}T,\quad U=T^Q,\quad Z=N^Q,
\qquad J_a=2^{d3^{a-1}},\quad M=2^{10}J_a,
\]
and \(h=2^{16}E^6\) for \(i=1\), \(h=2^{16}\) otherwise.

The prefix has no bad extension. Thus **some** derivative through the test order is a nonzero polynomial in the raw remaining slots. Indeed take all remaining normal values independent. Together with the fresh tangent letters they are an invertible triangular coordinate change. Even if \(F\) vanishes identically on the prefix, we may use that derivative.

Apply the ordinary shortening of [Asiryan §5.5](https://arxiv.org/html/2612.17510v2#S5.SS5) to just this polynomial over the perfect prefix.

1. Increments zero below \(i\) leave the prefix fixed. Each vector is the sum of its disjoint single-slot vectors, as is seen first on ghost components over a torsion-free polynomial ring. Inserting \(i\) initial zeros is additive. The remaining slots therefore translate by the shorter Witt law, with weights multiplied by \(P_i\). Their invariant derivatives can be taken on the original unrestricted identity and then restricted. No derivative of an arbitrary root is needed.
2. The weight in free slots alone starts at most \(uP\). Including the prefix it starts at most \(2uP\) since \(\gamma^{P_j}t_j\) has weight \(2P_j\). With free degree factor \(v\), the determinant uses at most \(\binom{v+2}2\) rows. It changes this factor to \(v'=v\binom{v+2}2\) and leaves \(2v'\) sufficient including the prefix. The two penultimate derivations have \(p\)-fold iterates the last-slot partials. Their stable span contains a nonzero constant in the last letters. The chosen minor is nonzero over the earlier field and polynomial cofactors clear the pivot.
3. Split exponents of the remaining free letters modulo \(p\), leaving the prefix in the coefficients. Taking roots divides their representative weights by \(p\) since the prefix ring is perfect. No fractional free letter is needed. Raise the shorter identity, including its tags, to the \(p\)-th power on returning. Each step costs at most two top weights for extraction and one for differentiation. Since \(v'\le v^3\), on the original scale \(2(a+1)(J_a+2)P\) suffices before adapting the free coordinates, by summing the cofactor and extraction allowances. A factor two for conversion still fits in \(MP\).

After \(a-1\) steps the output is nonzero of degree at most \(MQ\) in \(T,N\), in fact in their \(Q\)-th powers. The order charge beyond the test is at most \(3(a-1)P\). Apply [flag §4](../../../../research/cuboid_flag.md#four-operations-proving-5) to obtain
\[
              \sigma B(Z)=\sigma\beta(N)^Q,\qquad
              \sigma\ne0,\quad b_0=\deg\beta\le M,\quad
              \operatorname{wt}\beta\le hMP_i .                       \tag{1}
\]
This costs at most \(h^2M^3P\) and another \(5P/2\) of order. If \(b_0=0\) this gives the desired scalar. Keep both \(B\) and the pivot tag over the \(Q\)-th powers of the separating parameter field as in the earlier proof. The normal degree in (1) is independent of the cost of a certificate at a particular root.

For \(i>1\) the constants are perfect and the preceding coordinate is free. At the base, [flag §4, cost details](../../../../research/cuboid_flag.md#cost-details) gives \(2^{13}(E+1)^5\) per raw row before rounding. This fits \(2^{16}E^6\). It includes clearing the slope, changing the separable basis in the curve field and clearing the implicit series. Compose the independent shifts first so \(g_y^{2j}\) is one common denominator through total order \(j\). The number of preceding-coordinate iterations is bounded independently of \(p\), so their total order times \(P_{i-1}\) can be kept below \(P/2\). These estimates explain the reduction from \(E^{16}\) in the old allowance.

## 3. Keeping both degree limits at the roots

Use
\[
 D_1=2^{40+3d},\qquad D_a=2^{180}h^6D_{a-1}^{\,2}M^3\quad (2\le a\le m).   \tag{2}
\]
At \(a=1\) use [local product §1](../../../../research/cuboid_local_product.md#1-local-objective). A nonzero restriction supplies the first normal polynomial. At each of its roots some original derivative remains nonzero as a polynomial in the last tangent letter. A generic combination works at all these roots. Extract from both and take a resultant, charging each scalar tag once. Here \(i=m>1\). The two extractions cost at most \(2(2^{16})^2(2^d)^3P\) each and the resultant uses minors of size at most \(2\cdot2^d\) on the raw polynomials. These fit \(D_1P\).

For \(a\ge2\) put \(D=D_{a-1}\). We have \(M\le D\) at every such step, checked in Lean. At a root \(\nu\) of \(\beta\) put \(\alpha=\nu^Q\). Use the [preceding-slot connection](../../../../research/cuboid_local_product.md#2-the-first-extraction-then-a-choice-at-each-root). On the coefficient field and \(U,Z\) it is the order-\(Q\) Taylor coefficient after restriction to \(Q\)-th powers. It satisfies
\[
 \mathcal DU=(-t^{p-1})^Q,\qquad
 \mathcal DZ=(-y_*^{p-1}y_*')^Q-\gamma^P(-t^{p-1})^Q,\qquad
 \mathcal D^p=\partial_U|_Z .
\]
Here \(t\) is the preceding free coordinate and \(y_*\) its partner. Both displayed single derivatives are independent of \(U,Z\). Since \(b_0<p\), the root extension is separable over the coefficient field of \(B\). If \(\mathcal D(Z-\alpha)\ne0\), differentiate the whole of (1) as many times as the multiplicity of \(\alpha\). The result is nonzero there by the product rule, has degree at most \(M\) in \(Z\), and costs at most \(2^{14}h^3 M^3P\). These extra derivatives add at most \(MP/p<P/2\) of order.

For the other roots use (2) at the prefix extended by \(\nu,T\). The following changes to the previous estimates are needed.

**Lifting.** Remove fractional powers of \(T\). Reduce the normal coefficients first by the \(q\)-root equation of \(\beta\), then by that of its squarefree part \(f\). Here \(q\) is a common \(p\)-power clearing the fractional exponents in \(\nu\). The input powers of \(\nu^{1/q}\) require at most \(2DQq\) reductions. The basis columns require only \(2Mq\). The squarefree equation has weight at most \(4h^2M^2P_i\) by the minors for \(\beta,\beta'\). As in [local product §3](../../../../research/cuboid_local_product.md), use ordinary powers of \(N\) as an output basis **only in the squarefree quotient**. Common leading powers and one adjugate suffice. For \(Q\ge M^2\) the cost in units of \(P_i\) is at most
\[
 2DQhM+4h^2M^3+M(2MhM+4h^2M^3)\le 12h^2DMQ.
\]
This charges the large input clearing once. The resulting scalar part \(C\) has degrees at most \(DQ\) in \(T\) and \(b_0-1\) in \(N\). Its value at \(\nu\) is a nonzero polynomial in \(T\). The error vanishes there but may involve higher slots.

**Raising the order.** Apply the successive Hasse operators \(j(f')^l-f^l\delta^{[l]}\), \(l=1,p,\ldots,Q/p,\ j=1,\ldots,p-1\), of that same section. They act in the second vector at the current slot, keeping \(T\) fixed. Their total degree charge in \(N\) on \(C\) is at most \(b_0(Q-1)\). The error becomes divisible by \((N-\nu)^Q=Z-\alpha\). With the same conversions the combined weight fits \(R_1P,\ R_1=2^{12}h^2DM\), since the added \(4h^2M^2P\) fits by \(M\le D\). The scalar degrees now satisfy
\[
                    \deg_T C\le DQ,\qquad \deg_N C\le MQ.
\]
These two separate degree limits are needed only on the scalar.

**Extraction.** Split the two letters modulo the \(Q\)-th powers and use the preceding-parameter projection and jets of [local product §4](../../../../research/cuboid_local_product.md#4-extract-on-the-scalar-while-propagating-the-error). The scalar lies in the rectangle \(0\le\deg_U\le D,\ 0\le\deg_Z\le M\). Splitting prefix coefficients and clearing a common denominator preserve this rectangle. The error stays divisible by \(Z-\alpha\). The free shifts are truncated at their \(Q\)-th powers, the purely inseparable coefficient basis stays independent over the separable root field, and the preceding shifts fix \(Z-\alpha\) through order \(Q-1\). At order \(Q\) the needed extra equality is precisely \(\mathcal D(Z-\alpha)=0\). The argument requires no derivation on the higher-slot error ring.

On the scalar the rectangle is invariant under \(\mathcal D\). Successive derivatives span a stable space after at most \((D+1)(M+1)\) rows. This holds even for a connection that differentiates its field of scalars. The Lean lemmas **span_closed**, **stop** and **rectangle** prove that any iterate of \(\partial_U|_Z\) belongs to this span given the connection rule and \(p\)-fold identity. Clear a common pivot and use Taylor multipliers in \(-U\) to obtain the desired coefficient polynomial \(\Delta(Z)\) of degree at most \(M\). Select a coefficient nonzero at \(\alpha\). It need not be the top one. Including the pivot, at most \(6DM\) row costs are needed, each bounded by \(hR_1P\), with an additional \(2DP\) for Taylor multipliers. This gives
\[
              H_\nu=\sigma_\nu\Delta_\nu(Z)+(Z-\alpha)W_\nu,
              \qquad \sigma_\nu\Delta_\nu(\alpha)\ne0
\]
of cost at most \(2^{18}h^4D^2M^2P\). The raw \(\Delta_\nu\) here costs at most \(hR_1P\). For both kinds of roots use \(2^{14}h^3DM^2P\) for the raw polynomial, absorbing the moving-root tag into it in that case.

**Joining roots.** The local inverse of [local product §5](../../../../research/cuboid_local_product.md#5-a-polynomial-inverse-on-just-the-required-roots) uses only the normal degree. The equation
\[
 \Delta_\nu(q_\nu\Delta_\nu-c_\nu)=f_Q J,\qquad f_Q(Z)=f(N)^Q
\]
has a solution with \(c_\nu\ne0,\ \deg q_\nu<b_0\), by inversion on the squarefree factors where \(\Delta_\nu\) is nonzero. Its pivot has at most \(12M\) rows with entry weight at most \(2^{16}h^3DM^2P\), including the product terms. Clear the solution over the prefix. Set \(a_\nu=\sigma_\nu c_\nu\) and \(w_\nu=a_\nu-q_\nu H_\nu\). Each local cost including all certificates fits \(2^{40}h^4D^2M^2P\), since \(DM^3\le D^2M^2\). Each \(a_\nu\ne0\), and \(Z-\alpha\) divides \(w_\nu\). No other root test on \(w_\nu\) is needed.

Multiply over the roots with full multiplicities. The error product is divisible by \(B(Z)\). The telescoping difference of the two products is certified. In free slots alone the earlier \(100DP\) allowance per factor still holds. All basis and pivot tags are prefix scalars, each normal degree allowance fell from \(D\) to \(M\), and the Taylor multipliers use at most \(DP\). After splitting \(N\)-powers modulo \(Q\), a single common leading power for the final division costs at most \((100DM+1)hMP\). This yields a nonzero prefix scalar. The joint cost in units of \(P\) satisfies
\[
   M\,2^{40}h^4D^2M^2+(100DM+1)hM+h^2M^3
           \le 2^{180}h^6D^2 M^3 .
\]
Take the maximum of derivative orders since the identities are combined using polynomial multipliers. In units of \(P\) beyond \(R_{\rm test}\) it is at most
\[
          \max\{3(a-1)+5/2+1/2,\ 4(a-1)+1+2+1/2\}\le4a .
\]
This closes the proposed recurrence, subject to the local lifting and coefficient arguments above.

## 4. From the identity to the new degree budgets

Use [local product §6](../../../../research/cuboid_local_product.md#6-returning-to-ordinary-polynomials). For clarity, the final return to the polynomial ring there allows \(E^{10}D_mP\) for the raw representatives after projection off perfect roots. The normal lift adds at most \(EP\). The original independent elimination of degree factor \(E\) is used only once to clear an error divisible by \(g^P\), costing at most a factor \(E\) on those enlarged weights plus the old multipliers \(m(E+2)P\). The last residue extraction adds \(2P\). Thus \(E^{12}D_mP\) suffices before restoration. Taking \(4E^{12}D_m\) in the [denominator restoration](https://arxiv.org/html/2612.17510v2#S5.SS5), even \(s\) times this quantity plus \(u+R_{\rm test}+4m+3\) fits \(2^{30}E^{16}D_m\). Only the last coordinate line is added to the left. The combined order bound \((R_{\rm test}+4m+3)P\) fits the old contacts.

Write \(L=2^b,\ \chi=L^{-n_0}\). The actual budgets for (2), including restoration, are

| \(s\) | \(\log_2 D_m\) | \(\log_2 D_m+16d3^m+30\) | \(b\) | \(n_0\) | \(k\) |
|---|---:|---:|---:|---:|---:|
| 11 | 76071533 | 107249435 | 108000000 | 4926 | 256 |
| 12 | 407606749 | 574833547 | 575000000 | 881 | 243 |

For \(k\) use the first \(s\) gaps of [the two schedules in §7](../../../../research/cuboid_length_lattice.md#7-a-second-consequence-without-an-upper-endpoint). Their sums are \(917\) and \(549755813876\), within the corresponding test budgets. The [single-vector estimate](../../../../research/cuboid_jet_branches.md#2-unequal-increments-and-the-two-kinds-of-projection) gives \(\sum_{i=1}^s\lceil u/g_i\rceil^i<2^k\) for those gaps. This eliminates the point-discard issue here because the bad flag has a generic first vector. For the height argument the partial-row implication forces the reduction of one small equation through the point to divide all admissible eliminations. An ordinary elimination first bounds its degree by \(E\). If there were no bad flag, §§2–3 and restoration would give an admissible identity avoiding that reduction. Hence its degree must be below \(2^k\) by the single-vector estimate and good reduction. We never substitute the degree of the projected curve for the cost of the identity.

For the projection and absorption use [the earlier height calculation](../../../../research/cuboid_witt_bound.md#2-keeping-the-coefficient-of-the-variable-height-small) with the new, smaller equation degree. The coefficient sum has logarithm at most \(5\chi\log D_{\rm body}\). Both rows satisfy
\[
 (k+10)2\cdot10^9+16k+10<bn_0,\qquad
 (k+10)4\cdot10^{16}+10<b\,10^{17}.
\]
The first two columns of cutoff indices in the introduction are \(4004\binom{s+2}3 b(n_0+300)+10\) and \(18b(n_0+300)+9\). Both follow the [previous prescriptions](../../../../research/cuboid_witt_bound.md#3-using-the-obstruction-lemma-as-stated). Section 5 treats the third column.

## 5. Reducing the digit parameter separately

This is an adaptation of the proof of [the pinned obstruction, §§4–5, especially Lemma 5.4](https://github.com/openai/math/blob/0a7d702ba75d/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf), beyond the range guaranteed by its stated thresholds. The receipt identifies the PDF and its local text. All equation numbers in this section and §6 refer to that PDF. The letter \(A\) below is a number, unrelated to the point called \(A\) in its geometric functional.

With \(s\in\{11,12\},\ b\ge1024,\ n_0\ge10,\ a_*=b(n_0+210)\le2^{55}\), set
\[
   A=2^{a_*},\quad R_*=2^{256}A,\quad
   B=R_*^5,\quad K=2^{R_*^6},\quad Q=K^2,\quad n=K^{20},\quad X=nB .
\]
Here \(K\) is the paper's digit parameter, and \(Q\) is now the coordinate bound. Retain \(C=L^{100},\ C_*=C+4,\ \rho=\zeta=L^{-n_0-110}\). The resulting sufficient index for the contradiction regime is
\[
                   N=6(a_*+256)+9.                                  \tag{3}
\]
Indeed \(B=2^j,\ K=2^{2^v}\) for \(j=5(a_*+256),\ v=6(a_*+256)\). We have \(j\le v,\ b+60\le v\), so \(D_{\rm body}\ge T_4(N)\) gives \(h_D=\ln D_{\rm body}>2^{X^3}\) by [the tower calculation](../../../../research/cuboid_witt_bound.md#3-using-the-obstruction-lemma-as-stated). In particular \(H=(C+1)h_D>e^{10000X}\) for the obstruction. Also \(K>L^{100(n_0+300)}\) and \(h_D>K^{100}\), as required for the scalar, label, helper, digit expansion and rounding checks in [Asiryan §§5.6–5.8](https://arxiv.org/html/2612.17510v2#S5.SS6). The dimension and height margins used there require no comparison of \(K\) with \(2^{B^4}\) separate from the obstruction.

**Constants.** Write \(W_0=\binom{s+2}3\le364,\ L_0=4s^2\). From (4.1)–(4.2), \(\gamma^{-1}=40000(C+4)\), the aperture is \(\rho\gamma/4\), and the fraction of unrestricted channels is \(\beta=\rho\gamma/(4L_0)\). In this section \(\gamma,\beta\) are transport parameters. The inequalities
\[
  A\le\beta^{-1}\le2^{28}A,\qquad
  \lambda^{-1}=128sW_0\le 2^{20},\qquad
  \kappa=10000/\beta,\qquad C_{\rm mask}\le2^{65}A
\]
follow from \(C+4\le2C\) and \(C_{\rm mask}\le(1+1/(8s))(\kappa+1)/\lambda\). The logarithm of the packet dimension ratio is bounded by \(364b(n_0+222)<2^{64}\), since \(2L_0/\text{aperture}=2/\beta\). Keep the actual dimension ratio \(C_{\rm dim}\) in the correction. It need not be smaller than \(R_*\).

**Functional inequalities.** In (5.4), \(\lambda_h=1/100,\ G_0=2C_{\rm mask},\ c_0=\lambda_h\beta\lambda/100,\ t=c_0/(100(1000+C_{\rm mask}+5))\). Thus
\[
 c_0^{-1}\le2^{62}A,\quad t^{-1}\le2^{140}A^2\le R_*^2,\quad
 \max(w,s_A,|MT_0|)\le 2^{70}A .
\]
In particular \(6e_{\rm gap}R_*^4\ge1\) by (5.5). The first two nontrivial inequalities of (5.13) follow from \((\beta\lambda)^{-1}\le2^{48}A\) and \(G_0\ln C_{\rm dim}+|MT_0|<2^{132}A\). By (5.11), \(\alpha_0^{-1}\le82A\) and \(2^{\alpha_0}-1\ge\alpha_0\ln2\). Consequently \(L_c\le1+w\ln(400A)\), with \(\ln(400A)<2^{56}\). All terms on the left of (5.14) together cost at most \(2^{140}A<R_*\). This is below \(85e_{\rm gap}B\) by the fifth power choice. Condition (5.6) follows from the size of \(H\). This is the improvement over bounding every geometric constant by an unrelated power of a common majorant.

**Transport estimates.** The other threshold checks of the numerical proof can be made as follows.

* We have \(R_*^4<L_-\le L_+\le R_*^6,\ 100R_* B<X,\ K<n\). Thus the three grid scales have the ordering in (5.16) and the subsequent paragraph. The shift, permutation, skeleton and repair bounds use only constants depending on \(s\), bounded as there by \(R_*\), and the inequalities \(H>e^{10000X}\), \(n=K^{20}\). In particular \(L_+<e^{-388X}H\) and \(L_{\rm end}\le10r_0H/K\).
* In (4.11) the square-root term is at least \(e^{-L_+/32}/\sqrt{20H}\ge H^{-2/3}\). The total is at most \(2e^{-L_-/32}+e^{-X}\), below \(1/(2R_*^2)\). The packet requirements \(q\sigma\ge W_0\) and \(m\nu\le H^3\) follow with \(q\ge H/(2n)\), \(q\le2R_*H\), as in the pinned calculation. In the Taylor correction use \(\ln C_{\rm dim}+\ln(8n)<X\) directly to get \(8C_{\rm dim}ne^{-9X}<e^{-8X}\).
* The bounds for the leakage path use \(10\ln R_*+\ln2<L_-/(64s)\) and \(10\ln R_*+\ln(2X)+L_+/(64s)<X\). The final sum (4.17) uses \(4e^{-B}<1/2\) and \(20\ln R_*+\ln(2X)+\kappa B<X\). For the list length, after division by \(H\), each of \(1/K,\ 2e^{-300X},\ L_+/H,\ (\ln H)^2/H\) is below \(1/(5R_*^{10})\).
* The crucial target estimate is
\[
     \ln(C_s/\gamma)+L_+/32
            \le 2\ln R_*+R_*^6/32<(\ln2)R_*^6/2=\ln\sqrt K<X .
\]
Here \(C_s\) is the path constant (4.12). Hence the upper bound (4.18), divided by \(TH\), is at most \(\sqrt K(20r_0/K+L_+/H+4e^{-300X})<1/(4R_*)\le\zeta/4\). In (4.19) the helper cost in the same units is bounded by \(e^X(L_+/H+4e^{-300X})+R_*^{20}Xe^{-369X}<e^{-200X}\).

These checks retain the packet spaces and the signed-sum and tensor arguments. They support (3) conditional on those proofs and the application to the cuboid labels. The **integer-center only** version at \(b=1024,n_0=10\) would start at \(T_4(1353225)\). It yields a simultaneous equation with uncontrolled coefficients, not an upper endpoint.

## 6. Why retuning these inequalities cannot remove a tower level

Fix \(b,n_0\) and the parameters \(C_*,\rho,\zeta\) of §5. Keep the geometric placements and the sufficient comparison tests, including (5.14), and certify the target saving by making the **upper bound** (4.18) small. Even without the particular choices of \(B,K\) above, those choices of tests have a cost.

Since \(C_{\rm mask}\ge\beta^{-1}\ge A,\ c_0\le1/A\), (5.4) implies \(tA^2\le1\). Thus \(2e_{\rm gap}A^4\le1\). The left side of (5.14) is at least \(|MT_0|\ge G_0\ge A\), so \(2A^5<85B\). Substitution into \(L_+=C_{\rm mask}B/(2W_0)\) gives
\[
                       \frac{L_+}{32}>\frac{A^6}{2720W_0}.
\]
Even the term containing \(20r_0H/K\) in (4.18) requires
\[
             \ln K > L_+/32 > 2^{6a_*-20}
\]
to make that bound at most \(\zeta TH/4\), since \(2720W_0<2^{20}\). With \(n>K,\ X=nB,\ h_D>2^{X^3}\), the contradiction regime then starts above \(T_4(6a_*-20)\). The index (3) differs by 1,565. The Lean lemmas **transport_floor** and **floor_exponent** check the algebraic implication and constants.

This is a limitation on the proof strategy for **fixed** degree and saving inputs. It does not show that the target transport actually costs the full right side of (4.18). A new estimate for that cost could break the argument here. Another opening is to change the relation between the certificate order fraction and the coefficient saving. Simply optimizing the integer \(B\) in the same comparisons cannot do this.

## 7. What was verified on the Z840

[Lean 4.29.1](../../../../CuboidTail.lean) checks 15 supporting statements. They include stability for an additive connection obeying the field product rule, the dimension of the rectangular span needed for iterates, weighted arithmetic, order bounds, the log recurrence, part of the functional comparison, the limitation in §6 and the conditional reduction from a small factor and a plane estimate to a bounded search. Its ceiling theorem takes **LowFactor** and **Plane** as premises. Lean does not establish those premises, the new Witt elimination, the full geometric or obstruction proofs, or the existence or absence of a box.

[New Sage controls](../../../../research/cuboid_tail.py) tested a length-three polynomial vanishing on a fixed prefix with a nonzero first invariant derivative at \(p=7,11,13,17\). The tail determinant had 46 terms and 17 residue classes each time. Coefficients depending on the prefix were left out of the tail residue split. At \(p=29,37,47\) three rectangles had ranks 8, 10 and 12. In each the leading coefficient fails the required root test. A lower coefficient recovered modulo the stationary root, and the control moving error failed invariance. These are small tests of the local mechanisms. The earlier seven-length and local-product controls were rerun, with hashes checked. A [separate run](../../../../research/cuboid_dense.md) subsequently resolved the varying-graph tests at 168 and 248 dimensions with a different reducer. No new rank replay, high-height enumeration or GPU campaign ran.

| Timed process | Wall seconds | User + system CPU seconds | Peak RSS, KiB |
|---|---:|---:|---:|
| Lean build including cached dependencies | 12.56 | 19.54 + 1.74 | 2936116 |
| Seven-length controls | 20.04 | 28.62 + 0.25 | 238676 |
| Two small lattice controls | 25.98 | 34.49 + 0.28 | 277764 |
| Local product controls | 85.39 | 93.95 + 0.32 | 242240 |
| New tail controls and numerical schedules | 23.04 | 31.53 + 0.32 | 228132 |

The [receipt](../../../../research/cuboid_tail_receipt.txt) gives versions, hashes and the printed axioms. These are costs of the checks. Even one body-size integer at an endpoint in the table has bit length on the scale of \(T_3(N)\). The short expression for a bound is cheap to store. It supplies no estimate of feasible search throughput.
