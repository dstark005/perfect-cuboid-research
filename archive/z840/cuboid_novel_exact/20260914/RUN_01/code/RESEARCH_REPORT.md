# Correlated Gaussian rotations for an exact perfect-cuboid search

## Mathematical question

Can three compatible representations of the same highly composite square be
rotated through one rational angle so that two of their even coordinates and
the third even coordinate form a Pythagorean triangle? A positive answer,
with the remaining coordinates nonzero, supplies a perfect cuboid immediately.
This experiment solves for the angle algebraically. It does not seek a small
floating-point defect or assume that a limiting near miss reaches zero.

The production design emphasizes large prime exponents, rather than a larger
consecutive edge interval. Primitive support conditions can be applied while
generating the three representations, before most of the nominal divisor
triples exist. This makes an exact test of very divisor-rich cofactors feasible.
The evidence justifies an exploratory structural-domain search, not a stated
probability of discovery or an unrestricted nonexistence claim.

## Original equations and the completeness anchor

Write the primitive physical edges as \(X,E_1,E_2\), with \(X\) odd and
\(E_1,E_2\) even. Let \(E_3\) be the face diagonal between the two even
edges, and let \(D\) be the body diagonal. The original requirements are

\[
X^2+E_1^2=H_2^2,\qquad X^2+E_2^2=H_1^2,
\qquad E_1^2+E_2^2=E_3^2,
\qquad X^2+E_1^2+E_2^2=D^2.
\]

Equivalently, all three \((H_i,E_i)\) are representations of the **same**
\(D^2\) as an odd square plus an even square, and
\(E_1^2+E_2^2=E_3^2\). Then \(X=H_3\). The correspondence is exact:
for instance \(H_3^2+E_1^2=D^2-E_2^2=H_2^2\). Every edge and diagonal
must be positive. Primitive normalization divides the gcd of the three
physical edges, with all seven lengths divided consistently.

In a primitive cuboid, \(D\) is odd and every prime dividing it is
\(1\pmod4\). If a prime \(q\equiv3\pmod4\) divided \(D\), each equation
\(D^2=H_i^2+E_i^2\) would force \(q\) to divide both coordinates. All
three physical edges would then share that prime. These elementary facts
also appear in Korec's original search formulation.[^1]

The theorem-backed structural branch is

\[
D=mp,\qquad p\equiv1\pmod4\text{ prime},\qquad p\nmid m,
\qquad m=\prod_{j=1}^{r}q_j^{e_j},\quad q_j\equiv1\pmod4.
\]

There is no assumption \(p>m\), no bound on \(p\) imposed by the
enumeration, and no assumption about the factorization of the odd edge.
Bodies with no exponent-one prime remain outside this complete branch.

## One shared rotation, all physical partners

Enumerate every Gaussian integer

\[
\beta_i=U_i+iV_i,\qquad U_i^2+V_i^2=m^2,
\qquad U_i>0\text{ odd},\quad V_i\text{ even}.
\]

Both signs of \(V_i\) are retained. Global sign is removed by \(U_i>0\).
There are exactly \(N=\prod_j(2e_j+1)\) labels, including \((m,0)\).
They are generated from the known factorization, not by factoring a succession
of large integers or scanning the circle one coordinate at a time.

For a prime \(p=a^2+b^2\), put

\[
c=a^2-b^2,\qquad s=2ab,\qquad c^2+s^2=p^2.
\]

The Gaussian allocations above \(p\) are \((a+ib)^2\), its conjugate,
and \(p\). Thus every positive even partner at body \(mp\) has one of
two forms:

\[
\begin{array}{c|cc}
&E_i&H_i\\ \hline
\text{endpoint}&|V_i c+U_i s|&|U_i c-V_i s|\\
\text{central}&p|V_i|&pU_i.
\end{array}
\]

Conjugating the cofactor label covers the opposite endpoint allocation.
Central labels use only \(V_i>0\); \(V_i=0\) would be a zero edge and
the negative sign is a duplicate. For the prime branch there are exactly
\((3N-1)/2\) positive even partners at a fixed body. The independent
pilot checked entire partner sets against direct integer-circle enumeration.

This is the same-point coupling that was missing from separate squareclass
lists: one \((c,s,p)\) controls **all three chosen labels** by endpoint
rotation or central scaling, and their signed squares enter one equation.
Independently compatible angles are never joined.

## Primitive support before triple generation

Let \(g_i=\gcd(U_i,V_i)\). At a cofactor prime \(q\mid m\), a label's
resulting even leg is divisible by \(q\) exactly when \(q\mid g_i\),
because multiplication by the external Gaussian factor is invertible modulo
\(q\). If two of the three even legs share \(q\), their Pythagorean equation
forces the third to share it, and then the odd physical edge shares it too.
Consequently a primitive cuboid requires

\[
\gcd(g_1,g_2)=\gcd(g_1,g_3)=\gcd(g_2,g_3)=1.
\]

At \(q^e\Vert m\), there are \(2e+1\) Gaussian allocations. Two are
extreme, with no common coordinate factor \(q\); the other \(2e-1\) are
interior. At most one of the three labels may be interior. Therefore the
number of allowed **ordered cofactor allocation triples** at this prime is

\[
2^3+3(2e-1)2^2=24e-4,
\]

instead of \((2e+1)^3\). Across primes the counts multiply. Grouping
labels by the bitmask of their common prime support makes it possible to
generate only disjoint mask pairs and only compatible third-label groups.
Even the pair-generation count becomes \(\prod_j8e_j\), rather than
unconditionally forming \(N^2\) pairs.

At the external prime, at most one label may be central for the same
primitivity reason. Thus only endpoint/endpoint/endpoint,
central/endpoint/endpoint, and endpoint/endpoint/central need be tested,
with exchange of the two physical even edges handled explicitly. These
branch and sign choices are separate from the ordered cofactor-allocation
count above; the latter is **not** the final kernel operation count.

For \(m=(q_1q_2q_3)^8\), \(N=4913\). The naive ordered triple count is
118,587,876,497; support permits 6,644,672 ordered allocation triples.
This is a proved count of avoided generation, not a measured speedup over
the old native engine, which already used support restrictions in another
outer coordinate. Neither count measures distinct odd edges.

## Algebraic elimination of the unknown angle

Substitute the three partners into \(E_1^2+E_2^2-E_3^2=0\). For an
endpoint label with sign \(\epsilon_i\in\{1,1,-1\}\), add
\(\epsilon_i(V_i^2,U_iV_i,U_i^2)\) to \((A,B,C)\). For a central label,
add \(\epsilon_i(V_i^2,0,V_i^2)\). The exact equation is

\[
A c^2+2Bcs+C s^2=0. \tag{1}
\]

No admissible configuration leaves the angle free. Indeed

\[
A+C=\begin{cases}
m^2,&\text{three endpoints},\\
2V_1^2>0,&\text{one physical central label},\\
2U_3^2>0,&\text{the target label central}.
\end{cases}
\]

For \(c\ne0\), solve for \(q=s/c\). If \(C\ne0\), the discriminant
\(\Delta=B^2-AC\) must be a nonnegative integer square, and

\[
q=\frac{-B\pm\sqrt\Delta}{C}.
\]

If \(C=0,B\ne0\), there is one linear root \(-A/(2B)\). If \(C=B=0\),
the positive trace makes \(A>0\), so there is no finite root. Repeated
roots are processed once. Signed slopes are retained; neither a sign choice
nor one successful orientation substitutes for all orientations.

Write a root in lowest terms as \(q=s_0/c_0\), \(c_0>0\). The remaining
exact condition is

\[
H^2=c_0^2+s_0^2,\qquad H\in\mathbb Z_{>0}. \tag{2}
\]

The prime branch has \(c_0\) odd, \(s_0\) even and nonzero, \(H=p\)
prime and \(p\nmid m\). Its Gaussian half-angle lift follows from the
primitive Pythagorean parametrization; there is no independently selectable
twist at this step. The search first tries integer reconstruction for every
square norm, rather than using primality to discard a possible witness.
Thus composite \(H\) and shared factors may yield additional constructive
points after primitive normalization. These extra tests do **not** constitute
complete coverage of arbitrary composite-block allocations. They test only
label triples surviving the external-prime support masks; when \(H\) shares
factors with \(m\), a masked-out tuple could produce a primitive witness
after cancellation. No coverage of those omitted constructive tuples is claimed.

A zero slope has \((c_0,s_0,H)=(1,0,1)\) and tests the body \(D=m\)
itself. It is outside the external-prime branch, but not automatically a
physically degenerate cuboid. The reconstructed edges decide that question.
Omitting the infinite slope loses no additional physical witness: endpoint
even partners would become odd, so all three-endpoint and central-target
equations fail modulo four. In the physical-central branch, the equation is
\(V_1^2+U_2^2=U_3^2\), equivalently
\(V_1^2+V_3^2=V_2^2\). This is the same body-\(m\) cuboid already
represented by zero-slope three-endpoint labels \((1,3,2)\), after reordering
the physical edges. The external odd-prime coverage never needs this chart.

## What a completed cofactor receipt establishes

For each listed, fully completed cofactor \(m\), every primitive perfect
cuboid with body diagonal \(mp\), where \(p\nmid m\) is a prime, has
been represented and tested or rejected by a proved condition. That includes
all physical partner configurations at that body, not one convenient triple.
A failed or interrupted task establishes no complete-cofactor coverage.

The search has no prime-loop cutoff. This does not mean that arbitrarily
large bodies could occur for one fixed cofactor: equation (1), primitively
normalized, itself gives a finite height restriction. With \(A,C\ne0\),
divisibility gives \(c_0\mid C\) and \(s_0\mid A\). Since
\(|A|,|C|\le2m^2\), \(|B|\le3m^2/2\), this gives \(H<3m^2\).
If exactly one of \(A,C\) vanishes, the linear solution gives the uniform
bound \(H<4m^2\). Thus any finite-slope nonzero candidate has
\(D=mH<4m^3\). The implementation does not rely on this bound for rejection;
it is an explanation of scale, not a claim to search every body below it.

The uncovered complement includes unprocessed cofactors, bodies whose prime
exponents are all at least two, and arbitrary composite-block allocation
patterns not represented by the correlated rotation. All smaller odd edges
are emphatically not covered merely because some constructed dimensions have
hundreds of digits. Repeated normalized witnesses would be deduplicated by
their primitive edge triple, not counted as new cuboids.

## Historical scope and reasons for this experiment

Korec already derived the external-body-prime quadratic and used discriminant,
modular, and shared-prime tests. His reported completed cofactor domain was
\(m\le11,000,000\). Therefore neither prime elimination nor support masks
is claimed as a historical first here.[^1] The experiment instead tests a
high-exponent, large-cofactor structural domain with a separate exact
implementation and explicit whole-cofactor receipts.

The YoYo project reported completion through body diagonal \(2^{53}\) in
October 2018.[^2] That reported bound is a comparison coordinate, not a
historical computation reproduced by this run. Cofactors above that bound
make the complete primitive external-prime branch disjoint from that body
interval. This does not establish that every represented odd edge is new
relative to every project theorem or search; no such global overlap count
is available.

The mathematical justification is coverage and cost, not a heuristic that
divisor complexity must produce a cuboid. More representations provide more
ways to satisfy the equations, but those ways are arithmetically correlated.
No probability law for perfect cuboids follows from previous near-miss
experiments. A zero-hit run proves only its completed structural exclusions.

## Operation count and measured controls

For fixed prime-support size \(r\) and comparable exponents \(e\), the
unfiltered label-triple count grows like \(e^{3r}\), whereas direct generation
of support-compatible triples grows like \(e^r\). The worker groups labels
before forming pairs, caches compatible third-index lists, removes physical
edge exchange and global conjugation duplicates, and reuses each pair's
quadratic coefficients. It does not create the rejected \(e^{3r}\) objects.
This is the relevant algorithmic saving within this parametrization.

Let \(L=\lceil\log_2m\rceil\). Label coordinates have \(O(L)\) bits,
quadratic coefficients \(O(2L)\), and discriminants \(O(4L)\). Each retained
quadratic uses integer additions and multiplications; nonnegative square
possibilities pass exact residue tables modulo 64, 63 and 65 before integer
square root. Rational roots use a gcd to normalize the slope, followed by
the independent norm-square test. Only actual norm lifts build physical
coordinates. Input primes are small and proved by trial division; Cornacchia's
algorithm constructs their Gaussian representatives. There is no hidden
factorization of enormous discriminants or candidate bodies.

Storage consists chiefly of \(N=\prod(2e_j+1)\) exact Gaussian labels and
their quadratic data, plus compatible index lists of total size
\(\prod(2e_j+3)\). Sorting costs \(O(N\log N)\) comparisons. Integer
bit lengths and gcd/square-root costs still grow with exponents; fewer
combinatorial objects is not free arbitrary-precision arithmetic.

The local single-core pilots used primes 1009, 1013 and 1021:

| Exponents | Gaussian labels | Actual quadratics | Elapsed seconds | Exact norm lifts |
|---|---:|---:|---:|---:|
| 2,2,2 | 125 | 52,224 | 0.067 | 336 |
| 4,4,4 | 729 | 480,832 | 0.703 | 336 |
| 8,8,8 | 4,913 | 4,113,600 | 8.22 | 336 |
| 8,9,10 | 6,783 | 5,824,480 | 13.54 | 336 |
| 16,16,16 | 35,937 | 34,007,488 | 128.12 | 336 |

Every listed norm lift was reconstructed and had a zero-length physical
coordinate. They are neither near misses nor cuboids. Equal counts across
these few examples do not prove that larger exponents have no additional
lifts. The e=16 cofactor itself has 145 decimal digits; that is not a
145-digit complete edge frontier.

The small independent audit compared complete configuration and rational-root
orbits, including nonempty root sets, with the square sieve both enabled and
disabled. At exponents (8,8,8), a separate binomial-power implementation also
rebuilt all 4,913 Gaussian labels and their exact coordinate gcds and support
masks. Its complete label set and support counts agree with the worker.

The modular square cascade changed a matched e=4 pilot from about 0.873 to
0.685 seconds, with identical rational-root and norm-lift counts. That modest
constant factor is not the reason for this campaign; the larger saving is
eliminating the outer prime and never generating incompatible label triples.
No numerical ratio to the strongest historical odd-edge GPU search is
claimed: its coverage coordinate and domain differ, and its own support
restrictions must not be erased from the comparison.

For a fixed number of primes, increasing exponents makes the support rule
especially valuable. Increasing the number of distinct primes, however,
can make tasks more expensive even at a smaller label count. The production
manifest therefore records the full exponent tuple, not just \(N\), and
keeps partial work visibly separate from completed cofactor families.

## Other executed ideas and the production decision

The full genus-seven section from C465 has an exact additional quotient.
With \(w=(p+1)/(p-1)\), its curve becomes

\[
Y^2=17w^{16}-212w^{12}-138w^8+588w^4+1.
\]

Putting \(z=w^4\) gives an elliptic quartic, birational to
\(y^2=x^3-32x\), with

\[
z=\frac{4y+147x+104}{16x^2+23x+8}.
\]

The **same** \(z\) must be a rational fourth power. This is a real new
project derivation, not a claim that an elliptic quotient solves the full
curve. Exact small-prime tables resolved all 400,002 distinct subgroup points
\(n(8,16)+\epsilon(0,0)\), \(|n|\le100000\): only four degenerate
boundary lifts survived. Independent PARI arithmetic reproduced the periods,
exceptions and indexed survivors.

A separate Abel–Jacobi meet-in-the-middle pilot on the full genus-seven curve
represented 8,120,601 bounded coefficient words with 40,401 pair positions
and 6,432 target offsets. Three good primes left only the six known boundary
classes, and native Sage arithmetic reproduced the complete intermediate
lists. At coefficient bound 320, ten additional finite-field aliases survived;
they are not rational points. Such sieves are established arithmetic tools,
and full rational-point conclusions need additional group and lifting
hypotheses.[^3]

These ideas are retained with their exact certificates, but neither is the
chosen large witness run. An enormous elliptic index generally implies
enormous exact coordinates; local survivors could become impractical to lift.
The body-cofactor generator instead recovers its finite candidate coordinates
immediately. That makes its 16-hour output more directly interpretable as
completed structural exclusions or an exactly testable witness.

## Execution record

The independently verified kernels, production domain, timings, source pins,
launch receipt, dashboard address and operational deadline are recorded in
`RUN_RECORD.md` alongside this report once deployment is validated. No
unlaunched job is represented by this report as already running.

The dashboard distinguishes whole-cofactor completion from partial arithmetic
work. A candidate alert requires separate-process integer verification of all
four original square equations. Unverified findings are visibly marked
`AUDIT_REQUIRED`; a counter, quotient point, square discriminant, or near miss
cannot trigger a verified-cuboid claim.

## Sources and exact local evidence

[^1]: Ivan Korec, [“Lower bounds for perfect rational cuboids”](https://dml.cz/bitstream/handle/10338.dmlcz/132903/MathSlov_42-1992-5_4.pdf), *Mathematica Slovaca* 42(5), 565–582 (1992), Theorem 1, Lemma 2.1, and Section 3. Primary paper; historical computations are reported, not replayed here.
[^2]: Rechenkraft.net / YoYo, [official news archive](https://www.rechenkraft.net/yoyo/all_news.php), “Perfect Cuboid 3rd Batch has finished,” 17 October 2018. Primary dated completion announcement.
[^3]: Nils Bruin and Michael Stoll, [“The Mordell–Weil sieve: proving non-existence of rational points on curves”](https://arxiv.org/abs/0906.1934), *LMS Journal of Computation and Mathematics* 13, 272–306 (2010). General methodological context; it does not certify this project's subgroup or curves.

1. Korec. “Lower bounds for perfect rational cuboids.” Primary paper linked
   in footnote 1; used for attribution and comparison of cofactor domains.
2. Rechenkraft.net / YoYo. Official completion notice linked in footnote 2;
   used only for the reported body-diagonal interval.
3. Bruin and Stoll. Mordell–Weil sieve paper linked in footnote 3; used for
   the distinction between modular subgroup calculations and global points.
4. `research/body_cofactor_audit_20260913/PROOF_REFEREE.md` and
   `INDEPENDENT_PILOT.json`: local exact proof and nonempty intermediate
   comparisons, including body 697's missing partner.
5. `research/existence_lift_attack_20260913/SECTION_ELLIPTIC_REDUCTION_PROOF.md`
   and its independent certificates: exact fourth-power quotient, exceptional
   charts, subgroup domain and period compression.
6. `research/abel_jacobi_gate_20260913/INDEPENDENT_B100.json` and
   `PILOT_B320.json`: complete intermediate finite-field point-class tests and
   the unresolved larger-box aliases.
7. `CLAIMS.md` C464–C465, `FAILED_IDEAS.md` F81–F82, and
   `research/existence_lift_attack_20260913/COMPUTE_GO_NO_GO.md`: preserved
   limitations of closed fibres and the earlier divisor-intersection run.
