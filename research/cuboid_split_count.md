# Removing the conics from the one-sixteenth solution count

18 December 2026 · [Lean](../CuboidSplitCount.lean) · [exact models](cuboid_split_count.py) · [runner](cuboid_split_count_run.sh) · [Z840 receipt](cuboid_split_count_receipt.txt)

**Proposed count for review.** All conics can be removed from the outstanding cases of the [curve reduction](cuboid_natural_lifts.md#6-a-vertex-restriction-from-the-three-elliptic-pairs). The proof on an individual conic uses no Witt transfer, no height ceiling and no hypothesis about dependence. With the earlier hypotheses the remaining degree range for that count is **3 through 64**, and the geometric square-class rank is at most four.

The key is a uniform point estimate on a varying cubic with three rational roots. We first subtract a representative in a large doubling coset. Then an interpolation determinant uses *both* a division point and its specified multiple. Only the height of the multiple has to be small compared with the degree of multiplication. This argument still counts genuine points. It does not provide the representatives or an enumerable search of this size.

## 1. Extract a split cubic from adjacent vertices

Write \(H\) for the body cap, \(L=\ln H,\ \ell=\ln L\ge2^{100}\), and \({\cal H}\) for the usual multiplicative rational height. Only smooth rational plane conics through two adjacent vertices need consideration by [§6 of the previous note](cuboid_natural_lifts.md#6-a-vertex-restriction-from-the-three-elliptic-pairs). A geometrically integral plane conic is smooth. With at most four primitive boxes the sparse estimate already covers it. Otherwise the degree-two interpolation there gives coefficient sum at most \(H^{2^{22}}\).

Permute the four signed squared lengths \(x^2,y^2,z^2,-D^2\) to \(A,B,C,E\) with \(A+B+C+E=0\). The vertices are \(A=B=0\) and \(A=C=0\). The conic in these coordinates has equation
\[
                     aA^2+bAB+cAC+dBC=0.
\]
The coefficients can be integral with absolute values at most \(H^{2^{24}}\) by linear substitution. Here \(d\ne0,\ ad\ne bc\), since either equality would give a factorization. With \(t=B/A\) write
\[
                (A:B:C)=(c+dt:t(c+dt):-(a+bt)).
\]
At a box \(A\ne0\) and \(c+dt\ne0\) by the equation, so \(t\) is sufficient to recover the squared point, and \({\cal H}(t)\le H^2\).

For \(\delta,\epsilon\in\{0,1\}\) use the product
\[
      (B+\delta A)(C+\epsilon A)
       =(t+\delta)(c+dt)((-a+\epsilon c)+(-b+\epsilon d)t) .          \tag{1}
\]
Both factors on the left are signed squares in the original coordinates. This uses the edge-face-body equations including the complement if the body occurs. Thus after a fixed sign the right side is a rational square, because changing the projective scale multiplies the product by a square.

If one choice gives a cubic with three distinct roots, absorb the sign into one factor and write it as \(\prod_{i=1}^3(\alpha_i t+\beta_i)=s^2\). With \(K=\prod_i\alpha_i\) set
\[
        X=Kt,\quad Y=Ks,\quad e_i=-K\beta_i/\alpha_i,\qquad
                       Y^2=\prod_{i=1}^3(X-e_i).                       \tag{2}
\]
The \(e_i\) are distinct integers. Both \(\max |e_i|\) and \({\cal H}(X)\) are at most \(H^M\) for \(M=2^{32}\). Each \(X\) gives at most one primitive box with the chosen ordering.

### Why one choice works at every box

On the conic the line \(A=0\) cuts two distinct points \(P,Q\), the specified vertices. The two other lines \(B,B+A\) through \(P\) each supply a residual point, possibly \(P\) for a tangent. Likewise \(C,C+A\) through \(Q\). Neither pencil's other lines meet the opposite vertex. Each pair has at most one tangent, and its residual points are distinct since the lines meet only at their common vertex.

Choosing one nontangent from each pencil gives four distinct rational zeros on the parameter line unless their residual points coincide. The zero at \(Q\) is infinity, giving precisely the split cubic in (1). If every choice fails there must be one tangent in each pencil and the two nontangents must have the same residual point. Let \(u,v\) be the tangent choices. In the parameter formula tangency means \(c=du,\ b=dv\), and the common residual is \(t=u-1\). Substitution into \(-(a+bt)+(1-v)(c+dt)\) gives
\[
                (B+uA)(C+vA)=(1-2u)(1-2v)A^2.                     \tag{3}
\]
For example \(B+uA=d(t+u)^2\) and \(C+vA=-a+vc\) in this chart. All four exceptional identities are incompatible with a positive box.

* For \(u=v=0\), \(BC=A^2\). Both \(B,C\) must be positive. The body is strictly larger in magnitude than either, so \(A\) is positive too. For the corresponding edge lengths write \(z_0=\sqrt{A/C}\). The face on \(B,C\) gives \(1+z_0^4\) square. The right triangle of legs \(1,z_0^2\) then has area in square class 2, impossible.
* For \(u=v=1\), if \(A\) is the negative body square both \(|A+B|,|A+C|<|A|\). For positive \(A\) the two sums either have opposite signs or are both strictly larger than \(A\). Their product cannot be \(A^2\).
* For \(u=1,v=0\) there is \((A+B)C=-A^2\), or \(C(C+E)=A^2\). If \(A\) is the negative entry, \(|A+B|\,|C|<A^2\). If \(C\) is negative this product is larger than \(A^2\). The sign rules exclude negative \(E\). Thus \(B\) is negative, so \(A,C,E\) are positive. Put \(z_0=\sqrt{A/C}>1\). Then \(z_0^4-1=E/C\) is a square. Use the point \((z_0^2,z_0\sqrt{z_0^4-1})\) on \(y^2=x^3-x\) with nonzero ordinate, giving a rational triangle of area one. Interchanging \(B,C\) handles \(u=0,v=1\).

Here the only fixed congruent-number exclusions are 1 and 2, also used in the [cosine argument](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case).

## 2. A uniform estimate on (2)

We claim fewer than \(H^{0.013}\) rational points of (2) have \({\cal H}(X)\le H^M\), for the above bounds on \(\ell,M,e_i\). This argument does not need a uniform lower bound for the canonical height.

**Cosets.** Let \(\Delta=\left|2\prod_{i<j}(e_i-e_j)\right|\le H^{4M}\). The [split descent](cuboid_seven_cover.md#4-uniform-point-count-on-every-label) gives
\[
        [E(\mathbb Q):2^{28}E(\mathbb Q)]
                       \le 2^{56(1+\omega(\Delta))}.                 \tag{4}
\]
Indeed the first two square classes of \(X-e_i\) are supported on the sign and these primes, since denominator valuations are even and outside the support at most one numerator has positive valuation. At a root replace its zero entry by the product of differences from the other two roots. The point at infinity has trivial classes. The chord law makes the classes multiplicative by evaluating the cubic minus the square of the chord at each root, with the root convention obtained by canceling the common linear factor. Trivial classes give a half by choosing \(r_i^2=X-e_i,\ \prod r_i=-Y\). With \(S=\sum_{i<j}r_ir_j\) the half has coordinates \(X+S,-Y-(\sum r_i)S\), as is checked by the tangent formula. This includes the zero ordinate case. Each successive quotient is an image of the first, giving (4). Primes up to \(\sqrt L\) cost at most \(\sqrt L\), the remaining ones at most \(8ML/\ell\). The log of (4) is at most \(2^{44}L/\ell<0.001L\).

Choose an actual counted point \(P_0\) in each occupied coset. For any counted \(P\) in it other than \(P_0,-P_0\), choose a rational \(Q\) with
\[
            [2^{28}]Q=P-P_0,\quad t=X(Q),\quad w=X(P-P_0).
\]
Here \(t\) is a fresh variable. The ordinates of \(P,P_0\) have height at most \(H^{4M}\) by (2). The slope of the subtraction line has height at most \(H^{11M}\) by the ordinary sum and product bounds. The addition law gives \({\cal H}(w)\le H^{64M}\), allowing the quadratic coefficient of the cubic.

**A rational map of high degree.** Write the cubic as \(x^3+a x^2+b x+c\), using fresh coefficients. Duplication on the abscissa is
\[
                 f(x)=\frac{x^4-2b x^2-8c x+b^2-4ac}
                              {4(x^3+a x^2+b x+c)}.
\]
The homogeneous pair of degree four has no common projective zero outside primes of \(\Delta\). At a root of the cubic the numerator is the square of its derivative, and the point at infinity has unit numerator. Hence \(F=f^{\circ28}\) has a coprime integral homogeneous presentation \(U,V\) of degree \(d=4^{28}=2^{56}\) over the rationals, still of full degree at all primes away from \(\Delta\). We have \(w=F(t)\).

The maximum coefficient sum of either coordinate of \(f\) is at most \(H^{16M}\) using the three roots. An upper bound \(H^S\) on each sum becomes \(H^{4S+16M}\) at the next step. Starting at zero exponent, the final exponent is at most \(16M(d-1)/3\). By the rational root theorem for \(U-wV\) after clearing \(w\), including removing any zero root separately, \({\cal H}(t)\le H^{32Md}\). This coarse estimate suffices.

**Interpolation.** Set \(k=d^2,\ m=d(k+1)\) and use the \(m\) functions
\[
                          F(t)^i t^j,\qquad 0\le i\le k,\quad 0\le j<d.
\]
They are independent. This follows by first working over \(\mathbb Q(F)\), where \(1,t,\ldots,t^{d-1}\) form a basis since a rational map of degree \(d\) has field degree \(d\). Equivalently the polynomial \(U(T)-W V(T)\) is irreducible over \(\mathbb Q(W)\) by coprimality and linearity in the indeterminate \(W\). Clearing gives independent polynomials of degree at most \(dk+d-1=m-1\).

Choose one auxiliary prime \(H^{0.01}\le q\le H^{0.011}\) outside \(\Delta\) by prime doubling, as the interval allows more than \(400M+1\) successive choices. Group by \(t\bmod q\) on the projective line. In each residue disk, use \(t\) or \(1/t\) as integral coordinate and \(w\) or \(1/w\) as integral value. Inverting merely reverses the corresponding block of columns after homogeneous row clearing. The map has good reduction, so the chosen expression for the value has unit denominator on this disk and has an integral power series. Use homogeneous evaluations at primitive integer pairs for \(w,t\), including zero and infinity. Each cleared entry has magnitude at most
\[
                    H^{64Mk+32Md(d-1)}\le H^{96Mk}.
\]
The [local determinant argument](cuboid_natural_lifts.md#5-counting-on-a-curve-by-keeping-independent-square-roots) gives divisibility by \(q^{m(m-1)/2}\) on any \(m\) rows in the disk. But \(m<2^{169}<H,\ 200(96Mk+1)<m-1\). Thus the determinant is zero. The polynomial degree bound forces at most \(m-1\) distinct parameters in each disk. For each \(t\) at most two \(P\)'s arise since \(w\) is fixed.

Including the removed points per coset gives at most \(2+2(q+1)(m-1)\) per coset. With (4) this is below \(2^{172}H^{0.012}<H^{0.013}\) altogether. The same method gives a subpower estimate for fixed polynomial height allowances by increasing the fixed number of doublings and decreasing the auxiliary prime exponent.

## 3. Consequence and checks

Multiply the uniform count by at most \(2^{259}\) components and three projections. Replacing the vertex term \(2^{44}H^{0.001}\) per component in the [earlier total](cuboid_natural_lifts.md#6-a-vertex-restriction-from-the-three-elliptic-pairs) by \(2^{44}H^{0.013}\) still gives the bound \(2^{2410}H^{0.0621}<H^{1/16}\). The remaining curves have degrees 3–64, and \(e2^r\le64\) forces \(r\le4\). This is a count outside the indicated curves. It gives no enumeration method for the global interval or proof that the exceptional curves do not carry boxes.

[Lean](../CuboidSplitCount.lean) checks the parametrization, product and monic identities, signed consequences, duplication polynomial, coefficient recurrence and numerical prices. The conic geometry, elliptic group theory, descent, height comparisons and interpolation proof are written arguments. [Sage on the Z840](cuboid_split_count_receipt.txt) verified the cubic choice on 12,212 primitive coefficient models, the four tangency identities on eight exceptions, 27 rational duplications, and six determinant valuations at degrees 4 and 16. The checks took 13.91 s wall, 22.51 s user CPU, 0.22 s system CPU and 204,660 KiB peak RSS. The degree \(2^{56}\) step used only scalar bounds. The corresponding determinant was never allocated.
