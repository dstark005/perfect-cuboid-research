# Two distinct rows cannot both contain their proposed generators

16 December 2026 · [Lean](../CuboidRowCollision.lean) · [Z840 record](cuboid_row_collision_receipt.txt) · [Exact controls](cuboid_row_collision.py) · [Gcd triangle](cuboid_dependence.md) · [Index descent](cuboid_norm_descent.md)

**A restriction on the actual three rows.** In any positive perfect cuboid, pick either cosine in one row, say \(u\), and either cosine \(v\) in a different row. Put \(b=\sqrt{1-u^2}>0\). Then
\[
                        \boxed{v\ne b,\qquad v\ne 2ub.}                  \tag{1}
\]
This applies whether the pairs are dependent or independent. It uses the rational opposite face, which is missing in the [earlier independent controls](cuboid_dependence_controls.md).

Consequently, when the [common gcd triangle](cuboid_dependence.md) holds, **at most one row** can contain its corresponding value from
\[
                      B/U,\quad C/U,\quad 2BC/U^2.
\]
The first two are complementary, and the last is twice their product. In particular two dependent rows cannot both have an index equal to one. A dependent row may have both indices larger than one, and an independent row may contain its proposed value. This result does not force dependence.

## 1. A joint equation with the signs retained

Normalize the lengths by the body. Write \(x,y,z\) for signed edges, \(f,g,k\) for their positive opposite faces. Then
\[
 x^2+y^2+z^2=1,\qquad f^2+x^2=g^2+y^2=k^2+z^2=1.
\]
By choosing the signs of \(x,y\) independently with \(z>0\) we can realize any of the four choices on the first two rows as
\[
 u=gk+yz,\qquad v=fk+xz,\qquad w=fg+xy .
\]
All three entries are positive and strictly below one. The third entry is now fixed. The three unit vectors \((f,x),(g,y),(k,z)\) in a plane have Gram determinant zero. The [signed-sum identity](cuboid_rotation_ranks.md) also uses the sphere equation. Together they give
\[
 u^2+v^2+w^2-2uvw=1,\qquad 2uvw=(xf+yg+zk)^2.                    \tag{2}
\]

## 2. Complementary entries would give a point on a rank-zero curve

If \(u^2+v^2=1\), then \(w=2uv\) by (2). Let \(r=fg-xy,\ t=gx+fy\). Expansion gives
\[
 0=2uv-w=(1-2z^2)r+2zkt,\qquad r^2+t^2=1,\qquad wr=z^2 .
\]
Since \((1-2z^2)^2+4z^2k^2=1\), squaring the first relation gives \(r^2=4z^2k^2\). As \(z\ne0\), we obtain \(4w^2 k^2=z^2\), so \(1+4w^2=1/k^2\). Also \(1-w^2=(gx-fy)^2\). This gives a rational point
\[
 (X,Y)=(-4w^2,4w(gx-fy)/k),\qquad Y^2=X(X-1)(X+4),\qquad -4<X<0.
\]
The [earlier endpoint descent](cuboid_rotations.md#why-a-square-image-cannot-be-degenerate) rules this out. Briefly, the first 2-isogeny image has order two since class 2 fails modulo 8 and class \(-1\) occurs. The dual image has order two from positivity, support on 5 and \((5,10)\). Rank is zero. Good reduction at 3 and 7 gives four points at each, bounding rational torsion by four. The three roots and infinity account for them. The [new Z840 check](cuboid_row_collision.py) verifies the primitive obstruction and recomputes both reduction orders, the rank bounds and torsion in PARI.

## 3. The other possibility fails at 3

If \(v=2ub\) with \(u^2+b^2=1\), the Gram equation factors as
\[
                 (w-b)\big(w-b(4u^2-1)\big)=0 .
\]
The first case contradicts §2 applied to \(u,w\). In the second case let \(S=xf+yg+zk\). Equation (2) gives
\[
              \left(\frac{S}{2u^2 b}\right)^2+
              \left(\frac{b}{u}\right)^2=3 .
\]
This is impossible over the rationals. In a putative integer equation \(A^2+B^2=3C^2\) with \(C>0\), reduction modulo 3 forces \(3\mid A,B\), then \(3\mid C\), giving infinite descent. This proves (1).

## 4. What this rules out among the previous controls

The three separate two-face boxes in the [previous example](cuboid_dependence_controls.md) contain \(21/29,20/29,840/841\) respectively. The new restriction rules out any two of those entries appearing together on their indicated rows in the same positive perfect box.

There is also a strengthened control showing what remains open. Keep the same twists and independent points \(W,G\) from the previous note. For the lower two rows use \(P=W+2nG,\ V=W-2nG\). For the high row use \(P=W+2nG,\ V=4nG\). The coefficient determinants are \(-4n,-4n,4n\), so each pair is independent for \(n\ne0\). In all three rows **\(W\) is absent even from the generated subgroup**. On a lower row a representation \(W=aP+bV\) would give \(a=b,\ a+b=1\). On the high row it would give \(a=1,\ a+2b=0\). But \(2W\) belongs to the subgroup in each case.

| Role | Twist | \(n\) | Body bit length |
|---|---:|---:|---:|
| Odd | 609 | 8 | 1,242 |
| Less even | 145 | 2 | 128 |
| Most even | 210 | 20 | 10,832 |

These are three distinct boxes. Each has two rational adjacent faces and an irrational opposite face. The powers of two on their edges are \(0,2,6\), and the six gcds in the previous ordering are \(1,21,20,1,1,29\) in all three. They pass the twelve comparisons of values on different rows, in both directions for the second inequality of (1). They cannot be assembled into a perfect cuboid since their primitive bodies already differ. These small checks do not estimate the fraction of survivors.

The previous approximation argument also extends to these pairs. Replace \(nG\) by a variable \(R\) near the identity. For the lower rows the two functions \(m/X(W\pm2R)\) have nonzero opposite derivatives, so their difference has a simple zero in the local parameter. On the high row \(m/X(4R)\) starts with \(16m\) times the parameter squared, giving a simple zero in the recovered edge. The rational choices of square roots follow from the same chord products as in the previous note. Thus the simple-zero argument still permits a common sufficiently large 2-valuation and agreement to any prescribed finite local precision at the boundary. Include in the prescribed finite set the primes dividing the numerator or denominator of \(s_2(1-s_2^2)\), for \(s_2=m/X(2W)\) in each row, as well as the former exceptional primes. At any remaining prime a new common gcd would put **both** points at reductions killed by two, by the [valuation identities](cuboid_dependence.md). This would put \(2W\) there as well, contradicting the choice of the finite set. If desired, the finitely many cross-row equalities in (1) can be avoided when selecting the rows successively. Each entry being varied is a nonconstant rational function on an elliptic curve, with finite fibres, and there are infinitely many suitable multiples. This is a written argument about three separate approximations.

## 5. Verification boundary

[Lean](../CuboidRowCollision.lean) proves the rational Gram and signed-square equations, the map to the endpoint curve, the descent at 3 over the rationals, and the combined theorem **forbid_pair** for signed normalized inputs with the explicit endpoint point-list hypothesis. The latter hypothesis is proved separately by the archived descent. The interpretation of the three roles, the construction of the controls and the approximation argument are outside Lean.

Run [the Z840 script](cuboid_row_collision_run.sh) in the project root with the files from this note and the earlier dependence module available. The [receipt](cuboid_row_collision_receipt.txt) includes the Lean axiom report, hashes and exact PARI outputs. The endpoint checks and three controls took 0.50 seconds wall time with reported peak resident size 71,328 KiB, excluding Lean compilation.
