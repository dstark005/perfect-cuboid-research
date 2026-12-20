# Which older cuboid arguments survive the new tests?

15 December 2026 · [Lean algebra](../CuboidArchiveBridge.lean) · [Z840 receipt](cuboid_archive_receipt.txt) · [Z840 inventory](cuboid_source_inventory_z840.txt) · [WSL inventory](cuboid_source_inventory_wsl.txt)

**Verdict.** The parameterization labeled open on the Z840 and its companion in the paper can both be excluded at every size. The three torsion groups in the early genus-three search can also be determined uniformly. These results do not prove nonexistence for general boxes. A separate [square-class argument](cuboid_archive_patterns.md) shows exactly why finite local tests leave a gap even on genuine Euler bricks.

**Direct application to forcing.** The [classification of maps on the ordered three-root curve](cuboid_archive_maps.md) applies the quotient method from Track F to the reciprocal frame. The extra half of the sum of the three rows and the desired half of the rotation point are incompatible over the rationals.

The old claims ledger and open questions were in the WSL snapshot under `~/perfect_cuboid_1000`. It ends in August. The Z840 contains later code, certificates and search output. I found Track D in OQ6 and Track F in OQ7. I did not find separately stated Theorem D and Theorem F in the indexed sources. Some September programs cite a later claims ledger reaching C414 that is missing from the August snapshot. Those citations alone do not certify those claims.

## Closing the sweep labeled open on the Z840

The archived program `~/cuboid_sieve/20260918/lab/hunt_dgh.py` says a sweep is the only route for the odd-odd branch of the second edge-cuboid family. The error was to consider the ranks of its individual factors without testing their products. The following argument covers both formulas in [de Grey, Gibbs and Helm, §7.4](https://arxiv.org/pdf/2401.06784#page=18), including the extension to odd-odd parameters. No height cutoff is required.

### A paired-factor theorem

For positive integers \(u,v\) define
\[
 A=20u^2v^2-(u^2+v^2)^2,\qquad B=(3u^2+v^2)(u^2+3v^2).
\]
**If \(AB\) is a square, then \(u=v\).** Common factors may first be canceled by homogeneity. Since \(B>0\), we have \(A\ge0\). The key identity is
\[
                     B+3A=64u^2v^2.
\]
Any odd common prime must divide \(uv\), hence also \(u^2+v^2\) by the formula for \(A\), contrary to coprimality. When just one parameter is odd, \(B\) is odd. When both are odd, both factors of \(B\) are 4 modulo 8. Thus the 2-part of \(B\) is square too. Unique factorization gives \(B=m^2\). This implication is checked in Lean as `paired_square`.

Write \(t=u/v,\ z=m/v^2\). Then
\[
 z^2=(3t^2+1)(t^2+3),\qquad
 (X,Y)=(3t^2,3tz),\qquad Y^2=X(X+1)(X+9).
\]
The only positive rational abscissa on this fixed curve is 3, as proved below. Hence \(t=1\). Conversely \(u=v\) gives a square.

**Second family.** Put \(u=p^2,\ v=q^2\). The archived third edge squared is \(4p^2q^2 AB\). For \(p>q>0\), the theorem excludes every perfect box. Equality would make the first edge zero.

**Third family.** Now put \(u=(p+q)^2,\ v=(p-q)^2\). Then \(AB\) is \(16^2\) times the product of the four quartics in the third edge squared in §7.4, whose other factor is \((p^2-q^2)^2\). Equality of \(u,v\) would require \(pq=0\). The direct polynomial comparisons are `dgh_factors` and `companion`. The second substitution can introduce a common factor, so cancellation by homogeneity is important.

### Proof of the two fixed point lists used in this note

Use the usual [2-isogeny descent formula](https://www.imsc.res.in/~anupdixit/rankproblem.pdf#page=2) on \(E:Y^2=X^3+aX^2+bX\). The other curve has coefficients \(-2a,a^2-4b\). The two images have sizes whose product is \(2^{r+2}\). Nonzero abscissas are taken modulo squares, and the exceptional images at infinity and \((0,0)\) are 1 and \(b\). A squarefree representative \(d\) divides \(b\) and requires
\[
              n^2=d s^4+a s^2t^2+(b/d)t^4,\qquad (s,t)=1.
\]

* For \(a=10,b=9\), the first image is contained in \(\{1,-1,3,-3\}\). The second curve is \(X(X-4)(X-16)\), so only 1 and 2 are possible. For 2, the equation is \(n^2=2s^4-20s^2t^2+32t^4\). Odd \(s\) is impossible modulo 8. For \(s=2r\), \(t\) odd, divide by 16 to get \((n/4)^2=2r^4-5r^2t^2+2t^4\), also impossible modulo 8.
* For \(a=-7,b=12\), the first curve is \(X(X-3)(X-4)\), so the first image lies in \(\{1,2,3,6\}\). The other curve has \(a'=14,b'=1\). Its only possible nontrivial class would require \(n^2=-s^4+14s^2t^2-t^4\). This fails modulo 16 as soon as either \(s\) or \(t\) is odd.

In each case the product of the sizes is at most four, giving rank zero. Both curves have good reduction with eight points at both 5 and 7. By injectivity of prime-to-residue-characteristic torsion under good reduction, the torsion order divides eight. The following lists, including infinity, attain the bound by substitution.

| \(a,b\) | All affine rational points |
|---|---|
| \(10,9\) | \((-9,0),(-3,\pm6),(-1,0),(0,0),(3,\pm12)\) |
| \(-7,12\) | \((0,0),(2,\pm2),(3,0),(4,0),(6,\pm6)\) |

Lean checks the modular contradictions, the split into coprime parts, the curve map and the implication from the first point list. It does not formalize the general descent or torsion theorems. The [PARI check](cuboid_archive_rank.gp) recomputes both rank bounds and reduction counts independently.

### Two independent square classes at each of the seven slopes

Suppose \(r\ne0\) and \(1+r^2\) is a rational square. Choose \(t=\sqrt{1+r^2}+r>0\), so \(2tr=t^2-1\). With \(u/v=t\), division by \(v^4\) gives
\[
 A/v^4=4t^2(4-r^2),\qquad B/v^4=4t^2(4+3r^2).
\]
Thus **both \(4+3r^2\) and \((4-r^2)(4+3r^2)\) are nonsquares**. Indeed the first alone would already give the point on \(X(X+1)(X+9)\), and the second would give the paired-factor equation. Either would force \(t=1\), hence \(r=0\).

Combine this with the [earlier rank-zero curve for a degenerate endpoint](cuboid_rotations.md#why-a-square-image-cannot-be-degenerate). If \(4-r^2\) were a square, then \(X=-r^2,\ Y=r\sqrt{1+r^2}\sqrt{4-r^2}\) would give a point on \(Y^2=X(X-1)(X+4)\). Its only rational points are the three roots and infinity. The endpoint \(r^2=4\) would make 5 a rational square. This rules out the third possibility as well.

Consequently **the two classes \([4-r^2]\) and \([4+3r^2]\) are independent** for every nonzero rational Pythagorean slope. This applies separately to the seven slopes in the [reciprocal frame](cuboid_reciprocal_frame.md) and to any successful center.

All seven slopes are nonzero. The first three are ratios of positive lengths. For the other four put \(P=xyz,\ F=fgh\) in the notation of the frame and clear scale to a primitive integer box. If \(S-2r_i=0\), then \(r_i^2=-4C,\ SP=-F,\ 64P^2C=-N^3\) give \(N^3=4F^2\). This is impossible since exactly one edge is odd, so \(N\) is odd. Lean checks the elimination and final parity contradiction. The independence proof supplies no independence between different slopes. A necessary condition for success cannot on its own force success.

## Uniform repair of the original torsion argument

Let \(U=m^2-n^2,\ V=2mn,\ W=m^2+n^2\) for \(m>n>0\) coprime of opposite parity. Write
\[
 P=V^2(t^2-1)^2+4U^2t^2,\qquad Q=W^2(t^2-1)^2+4U^2t^2 .
\]
The genus-three curve \(H:Y^2=PQ\) is necessary for the master tuple. The original problem still needs both factors separately square. The quotient formulas below agree with the archived `code/fiber_ranks.gp` and [Peschmann, §4](https://arxiv.org/pdf/2604.28072#page=8).

For these parameters neither \(U^2-V^2\) nor \(V^2-U^2\) is square in \(\mathbb Q\). Otherwise there are three rational squares in arithmetic progression with nonzero square common difference, contrary to Fermat's right triangle theorem. Likewise \(VW\) cannot be square. Since \(V,W\) are coprime this would make \(W^2-V^2=U^2\) a nonzero square difference of fourth powers, another form of the same theorem.

For \(Z^2=(r^2+A)(r^2+B)\), the substitution
\[
 X=2Z+2r^2+A+B,\quad Y=2rX
\]
gives \(Y^2=X(X^2-2(A+B)X+(A-B)^2)\). It is birational, with \(r=Y/(2X)\) followed by recovery of \(Z\) from \(X\). This supplies the models for two of the quotients.

### The quotient by \(t\mapsto-t\) has torsion of order two and positive rank

On \(E_{PQ}\) set \(s=t^2,\ r=U(s+1)/(s-1),\ Z=Y/(s-1)^2\). Here \(A=V^2-U^2,\ B=V^2\). There is exactly one nonidentity rational point of order two since \(AB\) is nonsquare. A half of \((0,0)\) would require \(X=\pm U^2\) by duplication. The corresponding right sides are \(4U^4(U^2-V^2)\) and \(-4U^4V^2\), both impossible.

Here is a short check excluding odd torsion. Exactly one of \(U,V\) vanishes modulo 3. The reduced cubic is either \(X(X+1)^2\) or \(X^2(X-1)\). In each case write it as \((X-e)^2(X-d)\) with \(e-d=-1\) modulo 3. Its nonsingular group over \(\mathbb F_3\) has four points. A point reducing to the node has a double reducing to the nonsingular locus. Indeed a nonintegral tangent slope gives infinity, and an integral slope \(M\) gives abscissa \(M^2+d\), different from \(e\). A vertical tangent gives infinity as well. The kernel of nonsingular reduction over \(\mathbb Q_3\) is torsion-free by the formal logarithm on \(3\mathbb Z_3\). Thus an odd torsion point cannot occur. This proves torsion \(\mathbb Z/2\).

At \(s=0,1,\infty\) there are six distinct rational points in the quartic model, so the rank is positive. This repairs C9 without assuming that a nonzero ordinate on a quartic certifies infinite order.

### The quotient by \(t\mapsto1/t\) has torsion exactly cyclic of order eight

Write \(r=t+1/t,\ Z=Y/t^2\). Its equation is
\[
 Z^2=(V^2r^2+4(W^2-2V^2))(W^2r^2-4V^2).
\]
Choose as origin the infinity \(O\) with \(Z/r^2\to VW\), and denote the other infinity by \(T\). The involution \(r\mapsto-r\) fixes both infinities and is negation. Thus \(T\) has order two. The hyperelliptic involution is \(P\mapsto T-P\), as the fibers of \(r\) have sum \(T\). Its two rational fixed points \(r=\pm 2V/W,\ Z=0\) are halves of \(T\). The other two are nonrational by the square-difference obstruction above. There cannot be full rational 2-torsion, since translating one rational half by that group would give four rational halves.

Put \(L(r)=VW r^2+2(W-V)^2r+4V(W-2V)\). Direct expansion gives
\[
 Z^2-L(r)^2=-4V(r-2)^2(V-W)^2(rW+2V).
\]
The function \(Z-L\) has poles \(O+2T\), since the leading terms cancel at \(O\) and the linear coefficient is nonzero. Its zeros are twice \(P=(2,4U^2)\) and once the branch point \(Q_0=(-2V/W,0)\). Hence \(2P=-Q_0\), giving order eight. [Mazur's classification](https://math.mit.edu/classes/18.782/2023sp/LectureNotes24.pdf#page=7) now gives exactly \(\mathbb Z/8\). The eight points are the two infinities, two rational branch points and four points over \(r=\pm2\).

### The quotient by \(t\mapsto-1/t\) has precisely its full 2-torsion

The quotient uses \(h=t-1/t\), with equation \(Z^2=(V^2h^2+4U^2)(W^2h^2+4U^2)\). Take \(r=2U/h\) and rescale the ordinate by \(1/h^2\), giving the even quartic with \(A=V^2,B=W^2\). The cubic is
\[
 Y^2=X(X-(W-V)^2)(X-(W+V)^2).
\]
No root has a rational half. At the lower two roots at least one difference is negative, and at the upper one the difference \(4WV\) is nonsquare. This uses the usual doubling criterion, obtained by evaluating the tangent line at each root. By Mazur it remains only to exclude order three.

Scale to \(Y^2=X(X-1)(X-\lambda)\), where \(0<\lambda=((W-V)/(W+V))^2<1\). A point of order three is a double, hence \(X\) and \(X-1\) are nonzero squares and \(X>1\). Equating its abscissa to that of its double gives
\[
 3X^4-4(1+\lambda)X^3+6\lambda X^2-\lambda^2=0,\quad
 (\lambda+2X^3-3X^2)^2=4(X(X-1))^3.
\]
Choose the sign of \(r^2=(X-1)/X\) to give \(\lambda+2X^3-3X^2=2X^3r^3\). Then
\[
 \lambda(1-r)(1+r)^3=1+2r.
\]
Writing \(\lambda=s^2\), the point \((2-2r,2s(1-r)(1+r)^2)\) lies on \(Y^2=X(X-3)(X-4)\). The second fixed list above leaves no \(0<|r|<1\) with \(1+2r\ne0\). This proves torsion \((\mathbb Z/2)^2\).

### Which old inferences survive?

The three torsion conclusions in C10 hold uniformly by the arguments above. The archived inference that a rational 2-isogeny requires full rational 2-torsion is false. A single rational point of order two supplies a rational kernel.

If either the plus or minus quotient has rank zero, its listed points lift only at \(t=0,\infty,\pm1\). For the plus quotient \(r=\pm2V/W\) gives no rational preimage since \(r^2<4\). For the minus quotient the four torsion points are the two over \(h=0\) and the two infinities. Thus **a candidate box requires positive ranks on all three quotients**, and the \(PQ\) test is automatic. The decomposition of the Jacobian up to isogeny follows from the three involutions, or by pulling back the differentials of the three quotients, which span the three differential directions on \(H\).

C11's converse fails. At \((m,n)=(4,1)\), PARI gives ranks \(1,1,0\) in \(PQ,+,-\) order. The minus quotient excludes the whole fiber despite rank one on the plus quotient. C12 used the finite-field \(p\)-rank in place of [Mordell–Weil rank in the Chabauty condition](https://www.sciencedirect.com/science/article/pii/S0764444200800415). At \((2,1)\) the three ranks sum to 1, below genus 3. At \((5,2)\) they sum to 4. The correction permits classical Chabauty in some already excluded cases. On fibers surviving both rank-zero tests the sum is at least three, so that particular sufficient rank inequality still fails. C14's lower bound zero is inconclusive when the upper bound is positive.

## What was recovered from the machines

The [archive audit](cuboid_archive_check.py) joins by the actual integer pair \((m,n)\). The later [Cipollini index](https://arxiv.org/abs/2609.14526) contains 968 distinct entries labeled closed. It includes all 297 Z840 Track B rows, all 482 Track F rows and all 45 K-route targets. These sets overlap and their counts must not be added. I checked index membership and the statements of the papers, without replaying all 968 external proofs.

* **Track F.** The progress counter reached 482. The actual JSON lines show 472 failures and only ten completed rows, none reporting complete elimination. The GP setup indexes the first returned generator without checking whether the point list is empty. Replaying \((16,9)\) produced bounds \([1,1]\) and an empty point list. The Python step then reads an infinity placeholder as a finite point. The [PARI documentation](https://pari.math.u-bordeaux1.fr/dochtml/html/Elliptic_curves.html) distinguishes bounds from the points it finds. The old good-reduction filter also uses incorrect coefficients for \(b_2,b_8\). For this model they are \(4a_2,4a_2a_6-a_4^2\). I would not certify a coset exclusion from these logs.
* **K-route.** The stop record reports no complete quadratic Chabauty pipelines among the 16 starts. The later index supersedes the need to find the missing large generators for this bounded list. The sieve certificates do not on their own prove completeness.
* **Track D.** The 25–50 trillion odd-edge ledger credits 12.5 trillion odd inputs with a configured body threshold and earlier exclusions. It is a bounded search. I did not revalidate all intervals or promote an unfinished successor campaign to a theorem. No stopped GPU work was restarted.
* **Other routes.** The three-block certificate summary still reports 428 residual profiles out of 8,192. The shadow and order-four scripts depend on a chosen fiber. C21 depends on a prime pair. The structured search, divisor, norm-power and near-miss pilots restrict parameters or rank candidates. The reciprocal frame gives no justification for identifying these support conditions with an exhaustive list of all four-center shapes. The two family exclusions above apply to their actual formulas, not to the separate HK or Bremner lists.

The inventories record directory counts, source hashes and text-label searches. They are an inventory, not a proof audit of every raw candidate record. All historical files were left unchanged.

### Reproduction

~~~sh
lake build
g++ -O3 -std=c++17 -fopenmp research/cuboid_prime_patterns.cpp -o prime_patterns
./prime_patterns > cuboid_patterns.txt
python research/cuboid_archive_check.py
python research/cuboid_archive_maps.py
gp -fq research/cuboid_archive_rank.gp
~~~

On the Z840 add `--archive` to the Python check for the index comparison. The [inventory script](cuboid_source_inventory.py) takes either `wsl` or `z840` on the corresponding machine. The printed Lean dependencies and file hashes are in the receipt. The algebra and finite congruences are kernel checked. The descent, group laws, general torsion and geometric inputs are written proofs using standard mathematical theorems. The code does not declare a theorem of global cuboid nonexistence.
