# Using the next coefficient to count the cuboid projections

17 December 2026 (Central time) · [Lean](../../../../CuboidNextCoeff.lean) · [Exact controls](../../../../research/cuboid_next_coeff.py) · [Runner](../../../../research/cuboid_next_coeff_run.sh) · [Z840 receipt](../../../../research/cuboid_next_coeff_receipt.txt)

**Result for review.** Let \(H\) be an integer limit on the primitive body diagonal, \(L=\ln H\), \(\ell=\ln L\ge10^6\). The [coupled list of projected rows](../../../../research/cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) has at most
\[
                      \boxed{H^{281/500+172000/\ell}} .                \tag{1}
\]
This is an interval estimate independent of a global height theorem. It includes three independent cosine pairs and both configurations remaining in the [six-rotation analysis](cuboid_opposite.md). In fact the argument bounds the generating slopes themselves. At the [proposed conditional ceiling](../../../../research/cuboid_witt_bound.md) with \(\ell\ge10^{10}\), the exponent is at most **0.5620172**. At a common \(H\) the [previous unrestricted upper bound](../../../../research/cuboid_joint_det.md) divided by (1) is \(H^{0.003}\). This compares estimates, without measuring actual survivors or running time.

A different [conditional cover](../../../../research/cuboid_witt_cover.md) reaches the one-sixteenth objective for sufficiently large height limits using relative small equations. It requires an adaptation of the arithmetic transfer. None of those inputs are used here.

There are two changes. The next coefficient of the fitted rational function remembers the location of the interval. For fixed other coordinates, either very few intervals can work or one of the leading coefficients has to be much smaller. The same argument with just one modulus handles three large square divisors. This second change crosses the \(9/16\) limit of the previous conic estimate. No extra conjecture about gcds or ranks is needed.

## 1. Objects and reduction

Use all primitive pairs
\[
             0<w<r\le2\sqrt H,\qquad
     m=\operatorname{sf}\big(rw(r+w)(r-w)\big)\le H
\]
where \(\operatorname{sf}\) takes the positive squarefree representative. Write
\[
 (r,w,r+w,r-w)=(a_i d_i^2)_{i=1}^4,\quad J=\prod d_i.
\]
The \(a_i\) are squarefree. The \(d_i\) are pairwise coprime since only the last two forms can share a prime, namely 2 with minimum valuation one. Write \(J_j\) for the product of the \(j\) largest roots \(d_i\).

For coverage, let \(x,y,z\) be the primitive edges, \(D_0\) the body and \(f_i\) the opposite faces. Write \(m_x=\operatorname{sf}(f_y f_z+yz)\) and similarly on the other two edges. The product of those three labels and \(N=\operatorname{sf}(2xyzD_0)\) divides \(xyzD_0\). If any \(m_x\le H\), the [shorter of the two rotations](../../../../research/cuboid_seven_cover.md#2-a-short-pair-with-the-right-square-class) supplies a generating slope. Otherwise \(N\le H\) and \(xD_0/(f_y f_z+yz)\) supplies one since its reduced denominator squared is at most \(D_0^2/m_x\). On each distinct label use **both** previous decoders on ordered pairs of normalized abscissas of exponential height at most \(2H^2\). The three projections per decoder include every row of a genuine box before the last rationality and diagonal checks. False positives remain possible.

Set
\[
 \beta=281/500=0.562,\quad B=H^\beta,\quad A=H/B,\quad
 Z=H^{1/\ell},\quad h=1+L.
\]
Use the following cases.

1. The [two elementary slope counts](../../../../research/cuboid_moment_cover.md#2-isolating-the-difficult-interval-of-square-divisors) give at most \(5832Bh^5+2160Bh^3\) pairs when \(J\le4B\), \(J_2\ge A\), or \(A\le J_3\le B\). Indeed \(m\le B^2\), \(J_2\le4\sqrt H\), and prescribing any subset of roots with product \(J'\) forces the determinant between distinct pairs to be a nonzero multiple of \(J'^2\).
2. If \(J_3>B\), first try the [conic count](../../../../research/cuboid_seven_cover.md#the-remaining-triples). Let \(s\) be the smallest of the three selected roots. The prescribed product of the three squarefree parts and \(s\) is at most \(64H^{3/2}s/J_3^2\). This is at most \(64B\) if \(J_3\ge H^{0.5628}\), by \(s\le J_3^{1/3}\), or if \(s\le H^{0.186}\). The conic direction bound then costs at most \(12\cdot96h\cdot64B(5h)^5\) pairs. The remaining triples are counted in §5.
3. The remaining four-root case \(J>4B,\ J_3<A\) is counted in §6.

For either remaining case let \(J_*\) be the relevant product, \(J_3\) or \(J\). Group it into dyadic ranges \(RB\le J_*<2RB\), with \(R\ge1\) a power of two. Each tuple of prescribed roots gives at most one primitive pair, since \(J_*^2>4H\) and the determinant has magnitude at most \(4H\). We need to save a factor of \(R\), up to powers of \(Z\), over simply counting root tuples.

## 2. Two coefficients of the same graph

The input in either case is an ordered column of possible roots \(p\). There are nonzero signed integer pairs \(x_p,y_p\) with
\[
  d\mid x_p p^2+c y_p,\quad e\mid x_p p^2-c y_p,\qquad
              |x_p|\le X,\quad |y_p|\le Y.                           \tag{2}
\]
Here \(d,e\) are coprime positive integers, possibly \(e=1\), \(D=de\le H^2\), and \(c\) is a fixed unit modulo \(D\). Use the lattice
\[
     \Lambda=\{(u,v)\in\mathbb Z^2:\ d\mid u+cv,\ e\mid u-cv\}.
\]
The determinant of two lattice vectors is divisible by \(D\). We will have \(R\le H^{0.022}\) and \(X,Y\le H^{0.253}\).

Consider a short interval of \(R\) integers ending at \(P\), with \(p=P-t,\ 0\le t<R\). Suppose more than \(Z^{169990}\) distinct offsets lie on a single irreducible graph linear in \(x_p/y_p\), with degree at most 121 in \(t\). The conclusion is a pair of lattice vectors
\[
 \boxed{(u,v),\quad (u'-2P u,v')\ \in\Lambda,\qquad (u,v)\ne(0,0),}
\]
\[
    |u|\le U=XR^2 Z^{128},\quad |v|\le V=YZ^{128},\qquad
                   |u'|\le R U,\quad |v'|\le R V .                   \tag{3}
\]
The first vector is the earlier leading coefficient. The second vector is the added constraint.

Here are details of the graph step, also used on the second coordinate. Write the graph \(x G(t)=y F(t)\) with relatively prime integral polynomials over \(\mathbb Q\) and joint content one. Neither polynomial vanishes identically. Their degrees \(f,g\) are at most 121. Replace the gcd of each input pair by its gcd with \(D\), preserving the primitive signed pair. This preserves both congruences and decreases or preserves the bounds. On \(f+g+1\) distinct offsets the equation system for coefficients has nullity one by cross multiplication. The column degrees in any minor sum to at most \(2\sum_{i=0}^{121}i=14762\). Consequently the coefficient height is at most
\[
       243!\,H^{0.253\cdot243} R^{14762}<H^{400}.
\]
The nonzero absolute resultant is below \(242!H^{400\cdot242}<H^{97000}\). For two constants take 1. The signed common factor taking the primitive input pair to the polynomial values divides this resultant by the integral Bézout identity. The other common factor divides \(D\). The [divisor estimate](../../../../research/cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval) gives at most \(Z^{140000}\) combinations, using primes up to \(\sqrt L\) separately. Thus one fixed rational scaling \(F_0,G_0\) gives the normalized inputs at at least \(Z\) distinct offsets.

Let \(k=\max(f+2,g)\le123\). The four polynomials
\[
       F_0,\quad G_0,\quad
       ((P-t)^2F_0+cG_0)/d,\quad ((P-t)^2F_0-cG_0)/e
\]
take integral values there. By the [simultaneous denominator proof](../../../../research/cuboid_grid_cover.md#3-a-common-multiplier-for-four-polynomials) with the [degree-123 parameters](../../../../research/cuboid_power_grid.md#4-a-rational-graph-in-a-shorter-interval), there is a subset of \(16000k\lceil\ell\rceil\) arguments with mutual distances in \([W,WZ)\), \(1\le W\le R\), and a **single** integral coefficient multiplier \(C\le W^k Z^{124}\) for all four. This bound uses the Vandermonde product of the chosen subset, with separate minimizing subgroups allowed for different primes.

Take \(u,u'\) to be the coefficients of \(CF_0\) at degrees \(k-2,k-3\), and \(v,v'\) those of \(CG_0\) at degrees \(k,k-1\), reading negative or missing coefficients as zero. At least one of \(u,v\) is nonzero. The coefficients of the last two quotient polynomials give (3) by expanding \((P-t)^2\). For a polynomial of degree at most \(n\) with values bounded by \(X_0\) on the chosen arguments, interpolation at \(n+1\) points bounds its top two coefficients respectively by
\[
      (n+1)X_0/W^n,\qquad n(n+1)R X_0/W^n.
\]
Indeed the next coefficient of each monic interpolation numerator is the negative sum of its \(n\) roots. With the common multiplier these are within the claimed bounds, including when \(k=2\).

## 3. Counting intervals using their location

Fix \(d,e,c,X,Y,R\) across an entire dyadic column \(P_0\le p<2P_0\). Assume \(R\le P_0\), \(U,V\ge1\), and
\[
                         4R^2 UV<D .                                \tag{4}
\]
Only consider short intervals of length \(R\) meeting this column for which (3) has been obtained. Thus \(P<3P_0\). Both \(u,v\) are nonzero since otherwise the other would be a multiple of \(D\). Across **all** these intervals the leading vectors are collinear, as their determinants are multiples of \(D\) of magnitude at most \(2UV<D\). Fix one generator \((a,b)\) of the intersection of that line with \(\Lambda\). It need not be primitive in \(\mathbb Z^2\). After changing the signs of both vectors when needed, write \((u,v)=n(a,b)\) with \(n\) a positive integer.

The determinant of the second vector with this generator is a multiple of \(D\). Thus for some integer \(j\)
\[
                  nD j+2P uv=u'v-uv',\qquad
                       |u'v-uv'|\le 2RUV.                           \tag{5}
\]
Taking the determinant with the generator itself is important for the factor \(n\) on the left.

**Nonzero quotient.** For fixed \(n\), put \(w_*=|uv|=n^2|ab|\). By (4), the error is less than \(D/2\). For \(j\ne0\) we get
\[
  |j|\le 12P_0 w_* /(nD).
\]
There are at most \(24P_0w_* /(nD)\) nonzero integers in this range, with no additive one. For fixed \(n,j\), (5) puts all possible endpoints in an interval of diameter at most \(2RUV/w_*\). Restoring the entire short intervals gives at most \(6RUV/w_*\) integer positions since \(w_*\le UV\). The product of these bounds is
\[
                         144 P_0 RUV/(nD).
\]
Summing over \(n\le\min(U,V)\le H\) costs at most \(144h P_0 RUV/D\le144h P_0/R\) positions. This counts positions in the union even if several short intervals produce the same pair \((n,j)\).

**Zero quotient.** If \(j=0\), division in (5) gives
\[
                  P|u|\le R U\qquad\text{or}\qquad P|v|\le R V.      \tag{6}
\]
Otherwise the two terms on the right would each have magnitude strictly below \(P|uv|\). Below we take \(P\) at least as large as a contributing \(p\), so \(R/P\) is very small. This alternative removes the cost of applying the more expensive determinant a second time.

## 4. Producing graphs in a long interval

For §6, divide the \(p\) axis into intervals of length \(T=RI\), where \(I=\lceil H^{0.009}\rceil\). The offset \(t\) is measured from the upper endpoint. Write \(x_0,y_0,D',v_0,W_0\) for the base-two logarithms of \(X,Y,D,R,H\), respectively. In §6 we verify
\[
\begin{aligned}
 v_0&\le0.022 W_0,\qquad x_0\le4+0.252 W_0-2v_0,\\
 x_0+y_0-D'&\le 8-0.124 W_0-2v_0.
\end{aligned}                                                        \tag{7}
\]
With \(T_0=1+v_0+0.009 W_0\), these imply
\[
\begin{aligned}
34224+47740x_0+37820y_0+134726T_0&<37820D',\\
45+9x_0+7y_0+57T_0&<7D'+120(0.009 W_0).
\end{aligned}                                                        \tag{8}
\]
These are linear inequalities, checked by “gaps” in Lean. Use the two determinants of [the joint argument](../../../../research/cuboid_joint_det.md#3-first-determinant).

* The 2,852 columns \(x^j y^{30-j} t^i\), \(0\le j\le30,\ 0\le i\le61+2j\), give determinants divisible by \(D^{37820}\) by the two triangular changes. The first inequality gives a nonzero relation of degrees at most \(121,30\) in \(t,x/y\). Fewer than 2,852 rows can be counted immediately.
* For an irreducible factor of degrees \(a\le121,2\le b\le30\), retain the two signed moduli on the 16 columns \(xt^i\) for \(0\le i\le8\) and \(yt^i\) for \(0\le i\le6\). The [local determinant](../../../../research/cuboid_joint_det.md#4-a-local-determinant-that-retains-the-original-moduli) has divisor \(D^7 m^{120}\) for a prime power \(m\ge I\) coprime to \(D\). The second inequality forces vanishing. A relation linear or constant in \(x/y\) is coprime to this factor, so at most \(a+8b\le361\) offsets occur per local group.
* The height check in that local argument still works. After clearing \(y^b\), a row entry is at most \(H^{0.253\cdot30}T^{121}<H^{12}\). Minors of size below 3,782 give height below \(H^{50000}\) for the primitive irreducible factor once it contains more than \(2ab\) distinct offsets. Otherwise count it directly. Excluding at most \(2ab\) zeros of the derivative by the resultant, a prime \(\pi\le L^2\) avoiding \(D y^b F_z(t,x/y)\) exists by the same prime-product estimate, since the nonzero integer has magnitude below \(H^{51002}\). Choose \(m\) as the least positive power of \(\pi\) at least \(I\). Grouping by \(\pi,t\bmod m,(x/y)\bmod\pi\) gives at most \(30L^4 I\) groups. The common derivative inverse lifts the branch to an integer polynomial modulo \(m^{120}\), as in the previous proof. The cost per nonlinear factor is at most \(I Z^{10}\).

Thus, after at most \(I Z^{170000}\) exceptions per long interval, the remaining positions belong to short intervals supporting (3). Indeed remove the factors depending only on \(t\) and the nonlinear factors. Split each graph across the \(I\) short subintervals. If it has at most \(Z^{169990}\) distinct offsets there, charge those points to the exceptions. Otherwise recenter both \(P\) and \(t\) before §2. There are at most 151 nonconstant factors. This uses the same \(P-p\) convention throughout.

For an application **only on short intervals** where \(16! X^9Y^7R^{57}<D^7\), the 16 signed columns alone already give a relation linear or constant in \(x/y\). Factoring it and discarding pure-offset factors gives the same conclusion with at most \(Z^{170000}\) exceptions per short interval, without the local argument.

## 5. Crossing the conic threshold with one modulus

For the triples left by §1 we have
\[
  B<J_3<H^{0.5628},\quad d_i>H^{0.186}\text{ on the triple},\quad R\le H^{0.0008}.
\]
Fix the three forms, a dyadic range for each selected root, and the third root \(s\) and second root \(q\). The three forms satisfy a primitive linear relation with coefficients of absolute value 1 or 2. Thus for the first root \(p\) there is a congruence (2) with \(d=s^2,e=1,c=q^2\), and \(x_p,y_p\) the corresponding signed multiples of two squarefree parts. Take \(X=Y=8H^{0.128}\). We have \(D>H^{0.372}\).

The short-interval version of §4 applies since \(16(0.128)+57(0.0008)<7(0.372)\), absorbing constants. Also \(4R^2UV<D\), since \(UV=XYR^2 Z^{256}\). In the zero quotient case of §3, one of the two nonzero integers would have magnitude bounded by
\[
      H^{-0.186}\, 8H^{0.128} R^3 Z^{128}<1 .
\]
So this case is impossible. For \(P_0\le p<2P_0\) the number of remaining positions, including short-interval exceptions, is at most \(200h Z^{170000}P_0/R\). Since \(J_3<2RB\), summing over \(q,s\) in their dyadic ranges cancels \(R\) and gives at most \(400h Z^{170000}B\) positions per combination of ranges and forms. This explains why the earlier \(9/16\) limit of the conic estimate no longer applies.

## 6. Four roots and a smaller second determinant

Now \(J>4B,\ J_3<A\), so \(R\le H^{0.022}\) by \(J\le J_3^{4/3}\), and **every root exceeds \(RH^{0.124}\)** by \(J/J_3\). Of the two pairs of forms \((r,w)\) and \((r+w,r-w)\), use the pair containing the largest root as the two moduli, placing that root first. Write their squares as \(d\ge e\). Use the other pair for \(p,q\). Then
\[
             d\ge H^{0.281},\qquad e>H^{0.248}.
\]
For (2) take \(c=q^2\), with \(x_p\) and \(y_p\) the corresponding squarefree parts, allowing a sign on \(y_p\). Indeed the sum and difference of the other two forms are the chosen forms or twice them, up to signs. This freedom to put the larger modulus first will matter at the end.

Fix dyadic ranges \(P_0\le p<2P_0,\ Q_0\le q<2Q_0\) and fix \(d,e\). Use \(X=4\sqrt H/P_0^2,\ Y=4\sqrt H/Q_0^2\). The lower bounds on the roots and \(4P_0Q_0\sqrt D\ge RB\) imply
\[
       X,Y\le16 H^{0.252}/R^2,\qquad XY/D\le256 H^{-0.124}/R^2,
\]
which give (7). For the first coefficient pair in (3),
\[
          UV/D\le256H^{-0.124}Z^{256},\qquad 4R^2UV<D.
\]
For any fixed \(q\), the long-interval exceptions cost at most \(3 Z^{170000}P_0/R\), since \(P_0\ge T\). Add the nonzero quotient cost from §3. It remains to count columns \(q\) supporting the zero quotient.

For each such \(q\) choose one pair \((u,v)\) from (3) and (6). Since \(P>RH^{0.124}\), either \(|u|\le U H^{-0.124}\) or \(|v|\le V H^{-0.124}\). Split these columns into the two cases. In each case apply (2) in the \(q\) direction with inputs \(v,u\), respectively, and \(c=1\). The minus congruence changes sign. The two bounds \(X_2,Y_2\) are \(V,U\) with the appropriate one multiplied by \(H^{-0.124}\). They obey
\[
    X_2\le16H^{0.252}Z^{128}/R^2,\quad Y_2\le16H^{0.252}Z^{128},\qquad
            X_2Y_2/D\le256H^{-0.248}Z^{256}.
\]
Thus \(16! X_2^9Y_2^7R^{57}<D^7\), checked by “diminished”. In particular after dividing by \(D^7\) the bound uses \(X_2^2(X_2Y_2/D)^7\). The short-interval version of §4 now suffices.

If (3) occurs in the second direction, its leading pair \((a,b)\ne(0,0)\) satisfies \(d\mid a+b,\ e\mid a-b\). Both absolute values are at most \(16H^{0.252}Z^{256}\), and at least one is at most \(16H^{0.128}Z^{256}\). Hence \(|a|+|b|<d\) forces \(a=-b\), then \(2\min(|a|,|b|)<e\) forces both zero. This contradiction leaves at most \(6Z^{170000}Q_0/R\) columns of the two types combined. Count even all possible \(p\)'s in these columns.

The total for fixed \(d,e\) and ranges is therefore at most \(200 h Z^{170000}P_0Q_0/R\). Use dyadic ranges also on \(\sqrt d,\sqrt e\). Since \(J<2RB\), the four lower endpoints have product below \(2RB\), giving at most \(400 h Z^{170000}B\) positions per combination of ranges and orientation. This argument used no hypothesis on how the roots occur in another rotation.

## 7. Final count and scope of verification

There are at most \(3h\) choices for each root range and for \(R\), with at most five ranges to choose and at most 24 orientations per case. Adding both counts and the elementary estimates in §1 costs at most \(2^{42}h^6 B Z^{170000}\le B Z^{171400}\) pairs. These bound the distinct labels as well. By the [point packing estimate](../../../../research/cuboid_seven_cover.md#4-uniform-point-count-on-every-label), a label supports at most \(Z^{259}\) eligible normalized abscissas. Both rules and three projections each give at most \(6B Z^{171400+518}\) projected records. This proves (1).

[Lean](../../../../CuboidNextCoeff.lean) checks the polynomial coefficient identity including a missing second coefficient, determinant divisibility and collinearity, the generator equation, error bounds, the two quotient cases, the harmonic cancellation, the axis change, terminal contradiction, and the numerical inequalities for both determinants, the triple and the total exponent. The earlier modules supply the signed and local determinant lemmas. The construction of graph polynomials, analytic interpolation bounds, choice of a generator, counting of integers in intervals and full coverage argument remain written proof steps. This is not a Lean verification of (1) end to end.

The [Z840 replay](../../../../research/cuboid_next_coeff_receipt.txt) built the module with Lean 4.29.1. It tested 400 polynomial controls and 24 interpolation examples. The interval checks included 20 zero and 1,696 nonzero quotients and three cases where the generator was nonprimitive in the ambient lattice. It checked 194,068 ordered pair identities and 194,068 triple identities. The arithmetic tests took 0.68 seconds wall time and 12,332 KiB peak resident memory excluding the Lean build. They did not run a new cuboid campaign.

The estimate applies to coupled projections at a given height. It does not establish dependence, count all outputs of the old uncoupled sieve, give a runtime bound near the record count or make the proposed ceiling unconditional. The one-sixteenth goal and the existence question remain open.
