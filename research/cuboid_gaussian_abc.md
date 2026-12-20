# A height obstruction to dependent cosine pairs

**Exact indices.** The [rotation lattice test](cuboid_rotation_index.md) computes the saturation index from three square tests when \(m^{15}>2^{46}D^6\). Applied with the estimate below, it covers at least two rows starting at \(T_3(1376258)\).

**Follow-up.** A [second radical estimate](cuboid_shared_abc.md) gives a complementary upper bound on the gcd product and a lower bound on the shared label. With the additional plane height and classification inputs, it forces independence of all nine points above a higher threshold.

17 December 2026 · [Lean](../CuboidGaussianABC.lean) · [exact tests](cuboid_gaussian_abc.py) · [runner](cuboid_gaussian_abc_run.sh) · [Z840 receipt](cuboid_gaussian_abc_receipt.txt) · [external theorem replay](gaussian_abc_replay.txt)

**Proposed result for independent review.** At sufficiently large primitive body \(D\), the argument points the other way from universal dependence. Every hypothetical perfect cuboid there has **three independent cosine pairs**. This gives a separate upper bound on the dependent branch. It says nothing about existence above or below that bound. In particular it supplies no counterexample to universal dependence.

Write \(T_0(a)=a,\ T_{j+1}(a)=2^{T_j(a)}\). The results below use the explicit number field inequality in §2 and the arithmetic arguments here. They do not need the [conditional global height proposal](cuboid_local_product.md), a plane height result, a rank estimate or a classification of curves on the surface.

| Starting at \(D\) | Consequence | Extra input |
|---|---|---|
| \(T_3(720898)\) | Every pair is independent | No previous index exclusions |
| \(T_3(393218)\) | Same | The two Fermat exclusions |
| \(T_3(327682)\) | Same | Also the prior Gaussian elliptic calculation |
| \(T_3(3670018)\) | On **each** row a shortest generated vector is one of \(P,Q,P+Q,P-Q\) up to sign. On at least two rows the full saturation index is a power of two at most eight. | No previous index exclusions |

We can truncate the old dependent list at a much lower three-level ceiling. It remains far too large to run. A proof of forced dependence would still need to exclude **every** cuboid above this smaller ceiling and would leave existence below it to decide. The large independent branch receives extra necessary conditions. A new global record count at exponent \(1/16\) does not follow.

## 1. A radical that uses all three faces

Take positive primitive edges \(x,y,z\) in order of increasing 2-valuation, body \(D\), opposite faces \(f,g,k\). Write
\[
 A_x=\gcd(x,D)\gcd(y,z),\quad
 \mu_x=\operatorname{sf}_{\rm odd}(A_x),\quad
 \lambda=\mu_x\mu_y\mu_z,\quad G_0=\operatorname{odd}(A_x A_y A_z)
\]
with cyclic permutations for the other indices. The operator \(\operatorname{odd}\) removes the power of two and \(\operatorname{sf}_{\rm odd}\) then retains just primes of odd exponent. The six gcds are pairwise coprime since no prime divides three core coordinates. In particular \(\lambda\mid G_0\).

Set \(t=(y+iz)/(D+x)=U/V\) with coprime Gaussian integers \(U,V\). Its modulus is strictly between 0 and 1. Write \(n\) for the Gaussian norm. The unreduced stereographic tuple
\[
 (n(V)-n(U),\,2\Re(U\bar V),\,2\Im(U\bar V),\,n(V)+n(U))
      =\delta (x,y,z,D)
\]
has a positive **integer** multiplier by primitivity. We need only \(\delta\ge1\). Define
\[
 F=2UV(V^2-U^2)(V^2+U^2)=2UV(V^4-U^4).
\]
The three factor norms are \(\delta^2 f^2,\delta^2 g^2,\delta^2 k^2\) respectively. For example the middle norm is \((n(U)+n(V))^2-4\Re(U\bar V)^2\).

The [three stereographic identities](gaussian_twist_cutoff.md#the-three-characters-and-the-global-finiteness-criterion) in [GaussianTwists.lean](../GaussianTwists.lean) give squares after multiplying \(2t,1-t^2,1+t^2\) by
\[
 (D+x)(f+y),\quad (D+g)(x+g),\quad (D+k)(x+k).
\]
The product of these multipliers has odd square class \(\lambda\). Indeed for an integral right triangle the hypotenuse plus either leg has odd square class given by the gcd of the two legs, by the primitive Euclid parametrization. Apply this to each of the six sums. Multiplication by \(V^6\) now shows that some \(\rho\in\{\lambda,2\lambda\}\) satisfies
\[
                 \rho F=w^2,\quad w\in\mathbb Z[i].
\]
The square root over the field is integral by integral closure. This step uses all three face equations.

Let \(\operatorname{Rad}(F)\) be a product of one generator for each distinct Gaussian prime ideal dividing \(F\). Since it divides \(w\),
\[
 n(\operatorname{Rad}(F))\le n(w)=\rho\delta^3 fgk\le 2\lambda\delta^3 D^3. \tag{1}
\]
This counts both primes above a split rational prime separately, inert primes at norm \(p^2\), and allows ramification at 2.

Use logarithms in bits. Set \(L=\log_2 D,\ d=\log_2\delta,\ W=\log_2\lambda,\ G=\log_2 G_0\). At \(\xi=t^4\), normalized absolute log height \(h\) and normalized log radical \(r\) satisfy
\[
 h=2\log_2 n(V)\ge2(L+d-1),\qquad 2r\le W+3(L+d)+1 .            \tag{2}
\]
Indeed \(\xi\ne0,1\), both complex moduli are less than one, and \(n(V)=\delta(D+x)/2\). All finite primes where \(\xi\) or \(\xi-1\) is a nonunit divide \(F\), by coprimality and the factorization of \(V^4-U^4\). The normalization divides the log norm by the field degree two. See the [number field formula for log height](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/NumberTheory/Height/NumberField.lean#L108-L113).

## 2. The explicit input and its cost

Use the second conjunct of **AbcInequalityRelative.AllDegrees**, called **SlopeOneExplicit** in the [published statement](https://math.mit.edu/~drew/alpoge-anon-claude/projects/02-sharp-mordell-faltings-bmy/logs/AbcInequalityRelative.lean). The [MIT comparison and verification](https://math.mit.edu/~drew/alpoge-anon-claude/projects/02-sharp-mordell-faltings-bmy/index.html) identifies **AbcInequalityRelativeProofB.theoremProved** as the solution. The [local replay](replay_gaussian_abc.py) checks the solution export separately. The field here is \(\mathbb Q(i)\), degree 2 and absolute discriminant 4.

At integer parameter \(j\ge3\), set \(p=j+1,\ a=65536(j+2),\ B=2^{8192(j+2)},\ C=2^{2^a}\). The statement in natural logarithms allows slope \(1+1/p\) and additive cost
\[
        B\ln 2+C(1+\ln 2)^B .
\]
The discriminant term uses \(\ln 4/2\), and the exponent of the last factor is \(B\). Since \(B\le2^a\), \((1+\ln 2)^B\le C\). Changing to bits costs at most \(K=8C^2\), using \(\ln 2>1/2\). Thus \(ph\le(p+1)r+pK\). Substitution of (2) and removal of the nonnegative term \((p-3)d\) give
\[
        \boxed{(p-3)L\le (p+1)W+(5p+1)+2pK.}                       \tag{3}
\]
This explains the gain from the fourth power. Its six factors carry almost all their Gaussian valuations in squares once the three shared classes are extracted.

For \(D\ge T_3(a+2)\) we have \(L\ge C^4\ge 100000K\), whence
\[
 \frac{G}{L}\ge\frac{W}{L}\ge
     \frac{p-3-(7p+1)/100000}{p+1}.
\]

| \(j\) | \(a+2\) | \(W/L\) strictly exceeds |
|---:|---:|---:|
| 3 | 327682 | 0.19 |
| 4 | 393218 | 0.32 |
| 9 | 720898 | 0.62 |
| 54 | 3670018 | 0.926 |

Any fixed lower exponent strictly less than one can be reached by first choosing \(j\) large enough in (3), then taking \(L\) large enough compared with \(K\). No limit of actual boxes is assumed.

## 3. Lower heights for both coefficient parities

Relabel \(x\) to be any chosen edge. On its [cosine curve](cuboid_cosine_sieve.md) put
\[
 c=(gk+yz)/D^2,\quad v=(gk-yz)/D^2,\quad m=\operatorname{sf}(c),\quad
 E_m:Y^2=X^3-m^2X,\quad X(P)/m=1/c,\quad X(Q)/m=1/v.
\]
Both points lie in the first split descent kernel. This kernel has no nonzero rational torsion for the labels here. Every nonzero combination \(R\) has square \(X\), hence \(s=m/X(R)=r_0/q_0\in(0,1)\) reduced with \(r_0^2+w_0^2=q_0^2\) for an integer \(w_0>0\). Use the [height comparison](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) and [exact row scale](cuboid_norm_descent.md#1-the-exact-height-on-all-three-rows)
\[
 \log_2 q_0\le2\widehat h(R)+2/3,\quad
 \widehat h(P)+\widehat h(Q)\le L+1=:T,\quad
 \operatorname{den}(c)\operatorname{den}(v)=D^2 .                 \tag{4}
\]
The second inequality follows from the last equality and the two individual height comparisons. Use odd parts in all four factors
\[
 A=\operatorname{odd}\gcd(x,yz),\quad B_0=\operatorname{odd}\gcd(D,yz),
 \quad U_0=\operatorname{odd}\gcd(x,D),\quad V_0=\operatorname{odd}\gcd(y,z).
\]
Thus \(G_0=AB_0U_0V_0\). The following divisibilities hold for **every nonzero** \(R=a_1P+b_1Q\) of the indicated parity, including negative coefficients.

| Coefficient parity | Compulsory divisors |
|---|---|
| One odd, one even | \(A\mid r_0,\ B_0\mid q_0,\ V_0\mid w_0,\ AB_0U_0^2\mid r_0q_0\) |
| Both odd | \(AB_0V_0^2\mid r_0,\ U_0^2\mid q_0\) |

Use the good model \(Y^2=X^3-X\) over the local extension adjoining \(\sqrt m\), dividing original coordinates by \(m,m\sqrt m\). Work at an odd prime with \(v_p(p)=1\). Modulo the subgroup at infinity of depth \(b>0\), equivalence to infinity means \(v_p(X)\le-2b\). Equivalence to \(S=(0,0)\) means \(v_p(X)\ge2b\) by translation. At the points \((\pm1,0)\) the corresponding test is \(v_p(X\mp1)\ge2b\). These are the [formal group tests](cuboid_dependence.md#1-coprime-multiples-and-their-reductions). They allow half-integral depths in a ramified extension. Only the subgroup property is used. Even multiples can go deeper without affecting the divisibilities.

* At \(p^j\Vert A\) both points are infinity at depth \(j/2\), by \(cv=x^2/D^2,\ c-v=2yz/D^2\). The smaller cosine valuation is at least \(j\) by the difference if unequal or equals \(v_p(x)\) if equal. At \(p^j\Vert B_0\) both are \(S\) at depth \(j/2\). Here \(x\) is a unit, so the larger cosine valuation is at most \(-j\) by the same identities. The odd-odd combination is infinity at both sets of primes.
* At \(p^j\Vert U_0\) the cosine valuations are \(2v_p(x),-2v_p(D)\) in either order. They represent infinity and \(S\) at depth \(j\). A mixed combination lands at one of the two. An odd-odd combination lands at \(S\).
* At \(p^j\Vert V_0\) both reduce to the same point \((\pm1,0)\) at depth \(j\). Their difference has valuation at least \(2j\), and the signed sines \((yk\mp zg)/D^2\) have valuation at least \(j\). A mixed combination retains that class, so \(q_0^2-r_0^2\) has valuation at least \(2j\). An odd-odd combination is infinity there.

The four sets of primes are disjoint. Multiplication now gives the table.

Put \(d_0=\log_2 U_0,\ e_0=\log_2 V_0\). Let \(a=2\widehat h(R)+2/3\) for a mixed combination, \(b=2\widehat h(R')+2/3\) for an odd-odd combination, both nonzero. From the table and \(r_0,w_0<q_0\),
\[
      2a\ge G+d_0-e_0,\quad a\ge e_0,\qquad
      b\ge G+e_0-d_0,\quad b\ge2d_0 .
\]
Consequently
\[
          3a\ge G,\qquad 3b\ge2G,\qquad 3(a+b)\ge4G.              \tag{5}
\]
Each individual inequality uses only its own parity. For the last, combine \(2a+b\ge2G\) with \(3b\ge2G\). This refines the earlier calculation with [common divisors of the denominators of doubles](cuboid_short_lattice.md) by distinguishing numerator and denominator before doubling.

## 4. The dependence contradiction

Suppose \(P,Q\) are dependent on some row. Since the first kernel has no nonidentity torsion, they are signed multiples \(a_1R,b_1R\) of a generator of their subgroup. The absolute indices are distinct, positive, relatively prime. Put \(n=a_1^2+b_1^2\). If both indices are odd, a Bézout expression for \(R\) has mixed parity. If exactly one is odd, the coefficient of that index is odd and one can make the other coefficient odd too by adding a multiple of the relation \((b_1,-a_1)\). Hence by (5)
\[
 \begin{array}{ll}
  n\ge 10,\quad \widehat h(R)\ge G/6-1/3 & \text{for both odd},\\
  n\ge 5,\quad \widehat h(R)\ge G/3-1/3 & \text{for mixed indices}.
 \end{array}
\]
In either case (4) implies
\[
           5(G/3-2/3)\le n\widehat h(R)\le L+1 .                  \tag{6}
\]
No common triangle or rotation argument is needed. Equation (3) at \(j=9\) already contradicts (6) beyond the first threshold since \(G>0.62L\) and \(L\ge100000\).

Using the [two Fermat exclusions](cuboid_cyclic_pairs.md#2-four-forbidden-index-ratios) removes \(2:1,3:1\). Now the lower norms are 13 for mixed and 26 for both odd. Using also the prior Gaussian elliptic calculation removes \(3:2,5:1\), raising them to 17 and 34. Thus one can replace 5 in (6) by 13 or 17 respectively and use \(j=4\) or 3 in (3). These improvements are stated separately because the old exclusions have their own proof obligations.

An alternate derivation from the [common triangle](cuboid_dependence.md) gives the same inequalities. If its hypotenuse is \(U\), then \(G_0\le U^3\) and the generator fraction has denominator \(U\) or \(U^2\). This gives the same lower heights by (4).

## 5. The remaining independent pairs

Take \(j=54\) and \(D\ge T_3(3670018)\), so \(W>0.926L\). In the generated lattice of any row every shortest nonzero vector is primitive and therefore fits one parity in §3. Its squared length \(t\) in the canonical height pairing satisfies \(t>3T/20\) by (5). For its coefficients \((a,b)\), complete it to a size-reduced basis. If the second squared length is \(u\) and pairing is \(z\), then \(u\ge t,\ |2z|\le t\). Writing \(P,Q\) in that basis and completing two squares gives
\[
           T\ge(u-z^2/t)(a^2+b^2)\ge3t(a^2+b^2)/4 .
\]
In particular \(a^2+b^2<9\). Up to signs and permutation the primitive choices are \((1,0),(1,1),(2,1)\).

For the last possibility change signs and order so \(t=\widehat h(2P+Q)\). Write \(u_0=\widehat h(P)\) and \(w=\widehat h(P+Q)\). By the quadratic identity and minimality,
\[
        T\ge3u_0-t+2w\ge 2t+2w\ge 4G/3-4/3>T
\]
using the **joint** part of (5). Thus there are only the four directions listed at the start. None of these generated points can be as short as the [fixed short-point tests](cuboid_short_lattice.md#1-counting-labels-from-short-points) require.

### Two large labels and odd divisibility

At odd primes [the cosine gcd formula](cuboid_cosine_sieve.md) gives \(\operatorname{odd}(m_x)=\mu_y\mu_z\). Hence any two labels multiply to at least \(\lambda\) and all three to at least \(\lambda^2\). The two largest have \(\log_2 m>0.463L\), the largest exceeds \(0.617L\) in bits.

For **any** rational nontorsion point on one of these curves let \(X/m=p/q\) be reduced and \(H_0=\max(|p|,q)\). The curve equation gives \(m=\operatorname{sf}(|pq(p^2-q^2)|)\le H_0^4\). For square \(X\) one has \(m=\operatorname{sf}(|pq|)\le H_0^2\). By the uniform height comparison, a shortest point in the full rank-two saturation has height \(t>289T/5000\). A shortest one in its first descent kernel has height \(u>289T/2500\). These lower bounds actually hold on the entire curve for the respective kinds of nontorsion points. On the largest label \(t>74T/1000\).

Write \(I,I_0\) for the indices of the generated lattice in these two saturations. The [reduced basis inequality](cuboid_short_lattice.md#2-what-must-happen-if-all-the-tests-fail) gives \(3t^2I^2,3u^2I_0^2\le T^2\). Thus \(I<10,\ I_0<5\), and \(I<8\) on the largest label. The index \(I\) is even since \(P\pm Q\) have rational halves by split descent and the pair is independent.

If \(3\mid I\), at least one of \(P,Q,P+Q,P-Q\) is a triple modulo torsion by the four lines over \(\mathbb F_3\). Its torsion shift is itself a triple since the rational torsion is killed by two. In the first two cases the preimage has square \(X\) by oddness and the first class homomorphism. This would give \(9u\le T\). In the last two cases the point is a sixth multiple since it is a double and a triple, giving \(36t\le2T\). Both are impossible. It follows that
\[
       I\in\{2,4,8\},\qquad I_{\rm largest}\in\{2,4\}.
\]
Here \(I_{\rm largest}\) refers to the row with the largest label. In particular on **both** rows the [odd Gaussian divisibility test](cuboid_short_lattice.md#2-what-must-happen-if-all-the-tests-fail) can have no nontrivial odd norm, since the norm would divide \(I\). This leaves at most one edge curve and the shared curve as sources of a short point at the scale of \(D\). It does not preclude small labels relative to an independently chosen, much larger search cap \(H\).

## 6. Scope of verification

* The Z840 [Nanoda run](gaussian_abc_replay.txt) checked 155,501 declarations of the **external** Lean export with the three standard axioms allowed and printed the target type. It used 165.26 seconds elapsed including download and 2,853,596 KiB peak resident memory as measured by GNU time. The comparison of definitions against the published statement relies on MIT's verification. The external export uses a different Lean version and was not imported into the cuboid build.
* [CuboidGaussianABC.lean](../CuboidGaussianABC.lean) checks 29 results. In particular **no_cyclic_row** proves the single implication from the Gaussian numerical inequalities at parameter 9, the two local height bounds for combinations, the trace bound, quadratic scaling and a normalized pair of coprime indices to a contradiction. The other lemmas include the combined square identity, the radical divisibility and norm implication in a factorization monoid, norm expansions, the slope and threshold inequalities, parity identities in additive quotients, height and coefficient bounds, the exclusion of \((2,1)\) and numerical index restrictions. It **does not** formalize the bridge from number field places to (2), the whole local elliptic argument, or the complete implication starting with a cuboid.
* [Exact checks](cuboid_gaussian_abc_receipt.txt) cover 9,136 Gaussian charts and the 98 archived two-face controls. The tests verify individual and paired face radicals and 2,348 nonzero point combinations in both parities. Four zero combinations were skipped. No archived sample has all three faces. The tests took 3.12 seconds elapsed and 206,392 KiB peak resident memory. They provide neither a new brute-force search limit nor evidence of how often an actual cuboid occurs.

To reproduce in the Z840 project directory with the Sage Python environment, Lean 4.29.1 and the existing Lake dependencies, first run the external replay with the Lean 4.36.0 checker on PATH, then the project checks.

```bash
set -eo pipefail
( export PATH="$PWD/../cuboid383/lean-4.36.0-linux/bin:$PATH"
  date -u
  hostname
  lean --version
  sha256sum replay_cutoff.py replay_gaussian_abc.py "$(command -v nanoda_bin)"
  /usr/bin/time -f 'wall=%es user=%Us sys=%Ss rss=%M KiB' python -u replay_gaussian_abc.py --cache ../cuboid383/aac --jobs 12
) 2>&1 | tee gaussian_abc_replay.txt
bash cuboid_gaussian_abc_run.sh
```
