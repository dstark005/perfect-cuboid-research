# What a failed rotation costs, and why another direction cannot supply its point by a map

15 December 2026 · [Checks in Lean](../CuboidCrossMaps.lean) · [Collision identities](../CuboidDirectPair.lean) · [Python](cuboid_cross_maps.py) · [Z840 record](cuboid_cross_maps_receipt.txt)

**Two results.** Each failed rotation of a perfect box forces a positive-rank elliptic curve over its associated real quadratic field. Its genus-two Jacobian is simple over the rationals and has positive rational rank. Also, no nonconstant algebraic map can carry the whole signed three-root curve of one direction to the target elliptic curve of another, even over the algebraic closure. The second result concerns maps. It does not exclude an arithmetic relation between particular rational points.

For computation the [direct pair sieve](cuboid_direct_pair.md) uses easier necessary conditions first. Neither the rank result nor the sieve asserts that a perfect box exists.

## One genus-two test for each direction

Keep the notation of the [fixed-center calculation](cuboid_archive_maps.md). Orient \(T>0\), put \(a=D^2/(2T),\ b=\sqrt{1+a^2}>0,\ k=a+b\), and let \(K=\mathbb Q(b)\). Then \(k-1/k=2a\), \(k^2>2\) by \(8a^2>1\). Let
\[
 U(y)=1+y^2,\quad V(y)=1+(2a-y)^2,\quad W(y)=4a^2U(y)-V(y).
\]
At each of the three different signed row slopes \(y_i\), all three values are nonzero rational squares by the [reciprocal frame](cuboid_reciprocal_frame.md). In particular \(W\) is nonzero by the formula involving the difference of the other two slopes. Consider
\[
 H:\ Z^2=UVW,\qquad t=\frac{y-a-b}{y-a+b}.
\]
This \(t\) denotes the quotient parameter in this section only. Substitution gives
\[
 (1-t)^2(U,V,W)=2b\left(k+t^2/k,\ k^{-1}+k t^2,\
       \frac{k^4(k^2-2)+(1-2k^2)t^2}{k^3}\right).
\]
Thus one elliptic quotient \(F/K\) has
\[
 X=t^2,\quad Y=(1-t)^3Z,\quad
 Y^2=c(X-\alpha)(X-\beta)(X-\gamma)
\]
with \(c=(2b)^3(1-2k^2)/k^3,\ \alpha=-k^2,\ \beta=-1/k^2,\ \gamma=k^4(k^2-2)/(2k^2-1)\). The other quotient uses \(1/t^2\). Their Jacobians account for the two differential directions. Conjugation in the nonsquare case sends \(b\) to \(-b\) and \(t\) to \(1/t\).

### Failure is equivalent to rational simplicity here

If the direction succeeds, both quotients are defined over the rationals. If it fails, the two conjugates are geometrically nonisogenous. Indeed choose a prime \(p\ge5\) dividing \(m^4-2q^2\), where \(4a=m^2/q\) in lowest terms. Its existence is established in the [fixed-center proof](cuboid_archive_maps.md#the-elliptic-factors). At a place above \(p\), \(k\) is a unit and exactly one factor in
\[
             (k^2-2)(2k^2-1)=k^2(8a^2-1)
\]
vanishes in the residue field. The two cross ratios \(k^4/(2k^2-1)\) and \(-1/(k^2(k^2-2))\) therefore give one pole of \(j\) and one integral \(j\). The finite cross ratio is \(4/3\). Isogenous elliptic curves cannot have this behavior. Thus a rational elliptic factor would have to be isogenous to both conjugates, impossible. This proves the simplicity assertion.

### A failed direction forces rank at least one

Suppose \(K\) is quadratic. Each rational row gives two points on \(F(K)\) differing by sign. Their three abscissas are distinct. The Möbius transformation \(t\) is injective and cannot have a pole at a rational slope. A collision after squaring would give \(zw-a(z+w)=1\) for two different row slopes \(z,w\). The [cubic fiber identities](cuboid_reciprocal_frame.md#the-three-pairs-must-be-in-one-cubic-fiber) then give \((y-a)^2=1+a^2\) for the remaining rational slope, a contradiction. Lean checks this last deduction.

All six points lie in a **single coset modulo doubles**. Indeed the monic cubic obtained by scaling \(X,Y\) to \(cX,cY\) has descent coordinates the classes of \(c(X-\alpha),c(X-\beta),c(X-\gamma)\). The three displayed transformed factors show that each is a fixed constant times a square, independent of the row. This uses the [full 2-descent criterion](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9).

There is no point of order four over \(K\). In the indicated real embedding \(c<0\), \(\alpha<\beta<\gamma\), so only \(c\alpha\), the greatest monic root, could have a rational half. The ratio of the two positive differences there is \(k^4/(2k^2-1)\). This is nonsquare in \(K\). To check this put \(t_0=T/D^2\) and \(e=v_2(t_0)\ge1\). The number \(1+4t_0^2\) is a square over \(\mathbb Q_2\), and one can choose its root \(s\equiv1\pmod4\). In the embedding \(b=as\) we have \(v_2(k)=-e\), hence \(v_2(2k^2-1)=1-2e\), odd.

By the [quadratic torsion classification](https://arxiv.org/abs/1103.5906), full rational 2-torsion over a real quadratic field gives torsion \(\mathbb Z/2\times\mathbb Z/(2n)\) with \(1\le n\le6\). Absence of order four makes \(n\) odd, so there are at most five torsion doubles. Any one coset modulo doubles contains at most that many torsion points, as a double that is torsion has a torsion half. Thus the six points force positive rank. Moreover at least one rational class \([P-\iota P]\) on \(H\), for \(\iota\) the hyperelliptic involution, maps to twice a nontorsion point. This gives positive rational rank on \(\operatorname{Jac}(H)\).

A rank-zero certificate on this quotient would exclude a proposed nonsquare center at **every height**. Finding such a certificate is not guaranteed. For a triple of failed growing directions at least two quadratic fields differ by the [joint gcd theorem](cuboid_companion_sieve.md#a-restriction-on-all-four-transformations). A proof still needs an upper bound or an incompatible joint condition.

## No maps from the signed curve in another direction

For a direction \(i\), use \(X_i\) for its complete ordered three-root curve including the three signed row square roots, and \(E_i\) for the rotation elliptic curve. Then for distinct \(i,j\)
\[
          \operatorname{Hom}_{\overline{\mathbb Q}}
              (\operatorname{Jac}(X_i),E_j)=0 .
\]
The [decomposition of its Jacobian](cuboid_archive_maps.md#the-elliptic-factors) reduces this to four checks. Its \(UV\) factor is \(E_i\), already [excluded](cuboid_archive_maps.md#the-four-rotation-curves-are-pairwise-nonisogenous). Its \(VW\) factor has a rational 3-torsion point and is also excluded. In fact the rational 3-kernel obstruction there works for geometric isogenies as well. The group of geometric homomorphisms would be cyclic because \(E_j\) is non-CM. A generator transforms by a sign, so the image of any stable line on 3-torsion is stable. A rank-one image also supplies a stable line, and a zero image contradicts primitivity.

### Which rational curves could be geometrically isogenous to a target?

The argument in the previous note gives a rational cyclic kernel on \(E_j\), with quotient a twist of the other rational curve. Twisting preserves the action on 2-torsion and the unordered ratio of consecutive real root gaps up to inversion. No odd prime can divide the kernel order. For an odd prime \(\ell\) its order-\(\ell\) subkernel would give a quotient with full rational 2-torsion. Extending at both ends would give degree \(4\ell\), allowing only \(\ell=3\) by [Mazur–Kenku](https://wrap.warwick.ac.uk/id/eprint/176222/1/WRAP-Mazur%27s-isogeny-theorem-Michaud-Jacobs-2023.pdf#page=16), and 3 was excluded.

In a cyclic chain of 2-isogenies every interior curve has full rational 2-torsion because the backward and forward kernels differ. The full-2 neighbors of \(E_j\), if any, have only one full-2 neighbor themselves, the reverse step, by the previous quotient calculation. Thus any other full-2 curve in this isogeny class must be a direct neighbor. Any curve with just one rational 2-torsion generator must have a full-2 neighbor that is either \(E_j\) or a direct full-2 neighbor of \(E_j\).

### Source parameters when the source succeeds

For the rest of the argument the nonsquare case and the square case must be separated. In the latter the [fourth-power identity](cuboid_companion_sieve.md#what-a-successful-rotation-costs) gives coprime \(p>q>0\) with prime factors all \(1\bmod4\), and
\[
 u=(p^2+q^2)/2,\quad v=(p^2-q^2)/2,\quad w=pq,\quad
 k=u/v,\quad u^2-v^2=w^2 .
\]
The three integers \(u,v,w\) are pairwise coprime, \(u,w\) odd, \(4\mid v\), \(3\mid v\). Three useful nonsquares are
\[
                 u^2-2v^2,\qquad u^2+v^2,\qquad uw .
\]
The first together with \(w^2,u^2\) would give three squares in arithmetic progression with square difference. The second would make \((p^4+q^4)/2\) square. This is impossible, since a square \(h^2\) equal to that average gives \(h^4-(pq)^4=((p^4-q^4)/2)^2\). Both contradictions use Fermat's square-area theorem. Finally if \(uw\) were square, then \(u,p,q\) would all be squares and the same average argument applies to \(\sqrt p,\sqrt q\).

### The \(UW\) factor

The [binary quartic Jacobian formula](https://www.dpmms.cam.ac.uk/~taf1000/papers/bq-ctp.pdf#page=2), checked symbolically, gives the model
\[
        Y^2=X(X^2+(1-2a^2)X+a^2(1+a^2)).
\]
Its quadratic discriminant is \(1-8a^2<0\). Its sole rational 2-isogeny gives a full-2 neighbor only if \(1+a^2\) is square. In that case the neighbor has roots \(2-k^2,0,2-1/k^2\). Its consecutive gaps have valuations \(-2v_2(v),1\), so it cannot be \(E_j\) up to twist. Nor can it have any full-2 neighbor. The total gap has valuation \(-2v_2(v)\), so its product with the upper gap is nonsquare. Its product with the lower gap has class
\[
                   [(u^2-2v^2)(u^2+v^2)] .
\]
The factors are coprime because a common prime could only be 3 and \(3\mid v\). Both are nonsquare by the preceding argument. This excludes the last possibility for \(UW\).

### The two elliptic factors from \(UVW\)

If the source fails, its nonisogenous conjugates cannot be isogenous to a rational elliptic curve, as proved above. If it succeeds, use the following rational root triples for the two quotients, up to twist. They follow from the displayed cross ratios.
 
| Roots | Roots of their unique full-2 neighbor, up to twist | Only possible positive \(|T_j|/D^2\) with odd denominator |
|---|---|---|
| \(0,2k^2-1,k^4\) | \(0,1,(2k^2-1)^2\) | \(v^2/(4uw)\) |
| \(0,1,(k^2-1)^2\) | \(-k^4,-(k^2-2)^2,0\) | \(vw/(u^2-2v^2)\) |

In the first row \(2k^2-1\) has odd valuation at 2. In the second row \(k^2-2\) is nonsquare by the progression argument. Thus neither starting curve has square gap ratio, and each has just one outer root with square product of differences. Taking the quotient there gives the middle column. The last column matches the ratio of consecutive gaps to \(4(T_j/D^2)^2\) up to inversion, using \(k^2-1=(w/v)^2\). In each case the other choice has even denominator. The two displayed fractions reduce to denominators \(uw\) and \(u^2-2v^2\), respectively, using \(4\mid v\) and pairwise coprimality. Both are nonsquare. The [rotation denominators](cuboid_rotation_walk.md#the-four-coordinates) of a perfect box must be squares. This finishes the exclusion.

## Verification boundary

The full build and symbolic controls are recorded in the receipt. Lean checks the shifted polynomial, the dual roots, the success substitution, the two neighboring cubics, the splitting identities, the two Fermat reductions, the projected collision implication and the last numerical torsion inequality. The Jacobian, rank, isogeny, group and number-theoretic arguments are mathematical proofs with the inputs indicated above. The Python checks exercise 12,722 abstract parameter pairs, without presuming that any comes from a box.

Reproduce with `lake build` and `python research/cuboid_cross_maps.py`.
