# Three independent pairs with matching gcds and arbitrary finite local agreement

**A single box over a real quadratic field.** The [quadratic control](cuboid_quadratic_control.md) realizes all three independent pairs and the independent shared triple on the same two-face box. The remaining face is irrational. In an infinite construction its square can have a square root at every place in any prescribed finite set.

**Follow-up.** A [cross-row obstruction](cuboid_row_collision.md) rules out any two of the displayed initial fractions occurring together on their intended rows in one perfect box. The same note constructs three new independent controls that pass this test and omit the proposed points even from their generated subgroups.

16 December 2026 · [Common triangle argument](cuboid_dependence.md) · [Z840 receipt](cuboid_dependence_receipt.txt) · [Construction](cuboid_dependence.py) · [Independent replay](cuboid_dependence_replay.py)

**Scope.** These are three separate rational boxes with two required faces each. They do not give a perfect cuboid or disprove the proposed dependence theorem. They test the possibility of forcing that theorem from weaker information.

The three edge roles can simultaneously have independent rational point pairs with exactly the same six pairwise gcds of the primitive core lengths and the same valuations at 2. This holds even with the [necessary triangle](cuboid_dependence.md) satisfied. A family of such examples can approach a common boundary configuration to any prescribed finite set of local precisions, with the missing face locally soluble there. The exact global identity of the three boxes is the missing condition.

## 1. An exact finite certificate

The boundary data are \((o,l,h,D)=(21,20,0,29)\). For each role take the congruent-number curve \(E_m:Y^2=X^3-m^2X\) in the table. The two columns \(A,G\) are points, with \(W\) and \(V\) defined in terms of them.

| Role | \(m\) | \(A\) | \(G\) | \(W\) | \(V\) |
|---|---:|---|---|---|---|
| \(o\) | 609 | \((841,16820)\) | \((-567,5292)\) | \(A\) | \(-3W+4G\) |
| \(l\) | 145 | \((841/4,17661/8)\) | \((-144,204)\) | \(A\) | \(-3W+4G\) |
| \(h\) | 210 | \((490,9800)\) | \((-150,1800)\) | \(-2A\) | \(20G\) |

On the high row \(W=(841/4,1189/8)\). The respective values of \(c=m/X(W)\) are \(21/29,20/29,840/841\). For each \(v=m/X(V)\), order the two values decreasingly and take
\[
     x/D=\sqrt{cv},\quad (y+z)/D=\sqrt{(1+c)(1-v)},\quad
     (y-z)/D=\sqrt{(1-c)(1+v)}.
\]
Clear denominators to primitive lengths. In all three cases, sorting by powers of two gives
\[
 (v_2(o),v_2(l),v_2(h))=(0,2,4),\qquad
 (g_{ol},g_{oh},g_{lh},u_o,u_l,u_h)=(1,21,20,1,1,29).
\]
Here \(g_{ij}=\gcd(i,j), u_i=\gcd(i,D)\). The selected edge is respectively \(o,l,h\). All three bodies are different. The two faces involving the selected edge are integral and the remaining face is irrational in each case.

**Independence.** For [split descent](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) record \(([X],[X+m])\). In the following table the representatives are signed and squarefree.

| \(m\) | \(A\) | \(G\) | \(A+G\) |
|---:|---|---|---|
| 609 | \(1,58\) | \(-7,42\) | \(-7,609\) |
| 145 | \(1,29\) | \(-1,1\) | \(-1,29\) |
| 210 | \(10,7\) | \(-6,15\) | \(-15,105\) |

All three images in each row avoid the [four torsion classes](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/congnumber.pdf) \((1,1),(-1,m),(m,2m),(-m,2)\), taken modulo squares. This proves independence of \(A,G\) modulo torsion. Indeed a nontrivial primitive relation would give a nonempty binary subset with torsion image. The two-by-two coefficient matrices taking \(A,G\) to \(W,V\) have nonzero determinant, giving the required independence.

The [first implementation](cuboid_dependence.py) used PARI for exact elliptic arithmetic and took squarefree parts. The [second](cuboid_dependence_replay.py) used rational chord addition and direct square comparisons for all 36 combinations of subset and torsion class. It recovered the cosines from the printed lengths. Neither test used a numerical regulator or an analytic rank.

## 2. Why arbitrary fixed local tests can still match

Fix any finite collection of primes and desired precisions. For each of the three curves keep the same \(W\) and replace the second point by
\[
      V=W+2R\quad(o,l),\qquad V=2R\quad(h),\qquad R=nG,\quad n\ne0 .
\]
Independence persists for every nonzero \(n\). At \(R=O\) the values of \(v=m/X(V)\) are \(c,c,0\) respectively, taking \(1/X(O)=0\). The three rows then give precisely the same degenerate configuration in §1 after permutation and normalization by \(D\).

### The square roots can be chosen coherently

Use a local parameter \(t=-X(R)/Y(R)\) at \(O\). The reconstruction roots in §1 are rational functions of \(R\) near \(O\), with signs chosen at the real place. To see this over the function field, at any of the three roots \(e=0,\pm m\) use the chord identity
\[
       (X(P)-e)(X(Q)-e)(X(P+Q)-e)=\mathcal L(e)^2
\]
where \(\mathcal L\) is the line through \(P,Q\), with the tangent for \(P=Q\). Thus \(X(2R)-e\) is square, and \((X(W)-e)(X(W+2R)-e)\) is square. In the lower rows this makes \(cv,(1+c)(1+v),(1-c)(1-v)\) squares, since \(X(W)\) and \(X(V)\) are squares. The other choices of sign follow from \(1-c^2\) square. In the high row \(X(V),X(V)\pm m\) are squares and \(mc,1+c,1-c\) are squares of rationals. This gives the same assertions there.

Choose the two roots \(S=\sqrt{(1+c)(1-v)}, T=\sqrt{(1-c)(1+v)}\) positive at the boundary. Then \(y/D=(S+T)/2,\ z/D=(S-T)/2\). The two adjacent faces are recovered by half the sum and half the difference of the positive-at-boundary roots of \((1+c)(1+v),(1-c)(1-v)\). The rational functions have no poles at \(O\) because their squares are regular there. Their rational boundary values fix the choices at all places simultaneously.

For the lower rows the vanishing coordinate is \(z/D=(c-v)/(S+T)\). The derivative of \(v\) in \(t\) at zero is \(-4mY(W)/X(W)^2\ne0\), using \(dX/(2Y)\). For the high row \(v=4mt^2+O(t^3)\), so the vanishing coordinate \(x/D=\sqrt{cv}\) has leading coefficient \(\pm2\sqrt{mc}\ne0\). In all cases the coordinate which becomes \(h/D\) has a **simple zero**. A real one-sided neighborhood therefore gives the required positive edges. The other coordinates limit to \(21/29,20/29\) in their respective roles. Any exceptional zeros or poles away from the boundary can be avoided.

### Multiples can enforce the finite precisions

Include \(2\) and every prime of \(21\cdot20\cdot29\cdot41\) in the chosen list, where \(41=21^2-20^2\). For each role take a positive integer multiple of \(G\) sufficiently near the identity at every listed prime and in the real identity component. Such a multiple exists since the open formal subgroups have finite index in the compact local groups. Multiplication by further integers preserves the specified depths. In a sufficiently deep subgroup at 2, the [formal logarithm](https://pub.math.leidenuniv.nl/~strengtc/mthesis.pdf#page=19) preserves valuation, so multiplying by powers of two increases \(v_2(t)\) by any desired integer. Since \(h/D\) has a simple zero, a common arbitrarily large \(v_2(h/D)=J\) can be arranged on the three rows, with \(v_2(l/D)=2\) and \(o/D\) a unit. Additional odd multiples keep that depth. They are dense in the real identity circle because the starting multiple has infinite order, so one can enter the chosen real one-sided neighborhood.

The normalized edge and face coordinates are now arbitrarily close at the chosen primes to those of the same boundary point. Equivalently, the primitive vectors agree projectively to the requested precisions, allowing a local unit multiplier after integral normalization. At 29 the normalized nonvanishing coordinates have denominator valuation one, thus the primitive body still has 29-valuation one there. At any other selected prime the normalized coordinates are integral, and the primitive body is a unit. The valuations of the three nonvanishing core lengths stabilize. The fourth can be made arbitrarily divisible. Therefore all six pairwise gcd valuations agree with those of the boundary vector at these primes. The missing face squared is as close as desired to a nonzero square at each selected place, hence is a local square. A completed local solution can consequently be chosen with the same finite precision.

### There are no new gcd primes

At every other odd prime \(p\), \(c\) and \(1-c^2\) are units for the indicated fixed \(c\). This is why 41 was included. If \(p\) divided both \(x\) and another edge, both cosines would have positive valuation. If it divided \(D\) and an adjacent edge, both would have negative valuation. If it divided \(x,D\), one would have positive and one negative valuation. These are the three parts of [equation (2)](cuboid_dependence.md). If \(p\) divided the two other edges, the cosines would both be \(1\) or \(-1\) modulo \(p\). All four possibilities contradict the unit conditions. Thus no new common prime appears, and all six gcds agree exactly.

This proves the local approximation assertion in the written argument. It does not require a full rational solution. It rules out deducing dependence from the stated two-face conditions, common gcds, parity and agreement to fixed finite precisions alone. A test using primes chosen from the residual lengths, the rationality of the missing face, or exact coincidence of all three rows could still distinguish these examples. The finite examples in §1 were verified separately. The approximation argument has not been formalized in Lean.

## Reproduction

Stage the two Python files, [run script](cuboid_dependence_run.sh), archived cuboid_joint_controls_500000.txt, [Lean module](../CuboidDependence.lean) and its existing project dependencies in the Z840 project root. With the Sage Python environment and Lean on PATH, run the following command.

~~~sh
bash cuboid_dependence_run.sh
~~~

The receipt contains the complete primitive rows, hashes, versions and resource use. The approximately one second of CPU time covers only small verification examples. It supplies no throughput estimate for the full search.
