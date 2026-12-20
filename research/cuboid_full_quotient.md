# Removing all polynomial multiples in the four-root count

**Separate count.** The [natural lift argument](cuboid_natural_lifts.md) and [split cubic estimate](cuboid_split_count.md) study actual boxed points using all seven lengths under additional hypotheses. Their remaining low-degree curves concern a different population from the projected records counted here.

18 December 2026 · [Lean](../CuboidFullQuotient.lean) · [Sage](cuboid_full_quotient.py) · [Z840 runner](cuboid_full_quotient_run.sh) · [receipt](cuboid_full_quotient_receipt.txt)

**Proposed global interval bound.** For an integer cap \(H\) on the primitive body put \(L=\ln H,\ \ell=\ln L\ge10^6,\ Z=H^{1/\ell}\). Use the [two decoders](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules), with repeated labels removed. I obtain
\[
 \boxed{\quad \#\text{projected records}\le
      H^{\beta_0+14/\ell},\qquad
      \beta_0=\frac{40-3\sqrt7}{58}=0.552805966669\ldots\ .\quad}        \tag{1}
\]
This includes three independent pairs and both prime configurations of the [complementary rotations](cuboid_complement.md). At \(\ell=10^6\) the exponent is below 0.552820. The [previous estimate](cuboid_quotient_grid.md) gave 0.558180 there. Neither requires the proposed global height ceiling.

The main change is that a polynomial of **any** ratio degree, including a linear graph, can now be handled on the same interval. We choose the monomials by minimizing a cost with a penalty on the degree. After removing all multiples of any one factor, its entire multiplier space is another allowed choice with smaller degree. This gives the needed strict inequality. At the final scale, separation by powers of a root turns any persistent factor into a bounded list of *constant* original directions.

This still counts the large list before the full linked tests. The [lower bounds on that list](cuboid_projection_floor.md) explain why the argument by itself cannot reach one sixteenth. The saving is in an upper bound on records. It gives no estimate of actual elapsed search time, no witness and no proof that any cosine pair must be dependent.

## 1. The four roots and one moving coordinate

Let \(N=\lceil\ell\rceil\) throughout this note, \(U=\log_2 H,\ \beta=\beta_0+1/N,\ B=H^\beta,\ A=H/B,\ \theta=2\beta-1\). In particular \(U>N^{100}\), \(L>N^{100}\). We count primitive slopes
\[
     0<w<r\le2\sqrt H,\qquad \operatorname{sf}(rw(r+w)(r-w))\le H.
\]
The [coverage proof](cuboid_moment_cover.md#1-one-list-suffices-for-both-decoding-rules) uses the shorter rotation of a low edge label, or a shared parameter when all edge labels exceed \(H\). Each genuine primitive box is covered.

Write the four positive forms \(r,w,r+w,r-w\) as squarefree parts times squares of roots \(d_i\). The roots are pairwise coprime, including at 2. Write \(J=\prod d_i\) and \(J_j\) for the product of the largest \(j\). The elementary counts and the conic estimate in [§§1–2 of the conic calculation](cuboid_conic_count.md#1-what-is-covered) cover \(J\le4B,\ J_2\ge A,\ A\le J_3\le\sqrt H\) or \(J_3\ge\sqrt H\) at combined cost at most \(2^{30}B(1+L)^5\). These estimates only require \(\beta\ge1/2\).

In the remaining range \(J>4B,\ J_3<A\), take dyadic \(RB\le J<2RB\). Then
\[
     4\le R\le H^{(4-7\beta)/3},\qquad d_i>RH^\theta.
\]
Use \(J^3\le J_3^4\) and \(d_i\ge J/J_3\). A root tuple supports at most one slope since the determinant of two distinct slopes would be a nonzero multiple of \(J^2>4H\).

Take either pair of forms \(r,w\) or \(r+w,r-w\) as moduli. Write \(d,e\) for the squares of their roots and \(D=de\) for their product. Here \(D\) is a modulus. The two other forms are \(p^2x,q^2y\), up to signs. Adding and subtracting them gives the modulus forms up to signs and factors of two. For fixed \(d,e,q\), take \(\gamma\equiv-q^2\bmod d,\ \gamma\equiv q^2\bmod e\) with the corresponding ordering. Then
\[
        p^2x\equiv\gamma y\bmod D,\qquad \gcd(p\gamma,D)=1 .           \tag{2}
\]
The root \(p\) varies in \([P_0,2P_0)\) and \(q\) in \([Q_0,2Q_0)\), with dyadic endpoints. Select the actual witnesses \(x,y\) for occupied positions. They are nonzero. Set
\[
 X=4\sqrt H/P_0^2,\quad Y=4\sqrt H/Q_0^2,\qquad
 \xi=\log_2 X,\quad\eta=\log_2 Y,\quad\Delta=\log_2 D,\quad v=\log_2 R.
\]
Thus \(|x|\le X,\ |y|\le Y\), and on a nonempty column
\[
 0\le \xi,\eta\le4+(1/2-2\theta)U-2v,\qquad
 \xi+\eta-\Delta\le8-\theta U-2v .                                    \tag{3}
\]
The last inequality uses \(4P_0Q_0\sqrt D\ge RB\). It matters that **distinct positions have distinct \(p^2x/y\)**. Given this number and \(q\), the ratio of the two original forms is fixed, hence the primitive slope and the exact root \(p\) are fixed. An arbitrary nonprimitive grid may lack this property.

## 2. One choice of monomials for all factors

On an interval of length \(T\) ending at \(P\) write \(t=P-p\). Let
\[
 \mathcal B(n,c)=\{(j,i):0\le j\le n,\quad 0\le i\le c+2j\}.
\]
These are the monomials \(t^ix^jy^{n-j}\), or \(t^iz^j\) in \(z=x/y\) after clearing \(y^n\). The following sums are over this set.
\[
 s(n,c)=\sum\min(j,\lfloor i/2\rfloor),\quad V(n,c)=\sum i,\qquad
 E_R(n,c)=\sum(j\xi+(n-j)\eta+i v)-s(n,c)\Delta .
\]
Write \(E_T\) for the same expression with \(\log_2 T\) replacing \(v\). Allow negative \(c\), omitting empty blocks. Assign the empty set cost zero. **Choose one shape for the entire column** minimizing
\[
             E_R(n,c)+nU,\qquad 0\le n\le N,\quad -2N\le c\le2N.       \tag{4}
\]
Section 3 shows that the minimum is at most \(-U\). The minimizing shape has \(n\ge1,c\ge0\). Indeed if the first \(j_0>0\) blocks are empty, shift \(j\) down by \(j_0\), \(n\) down by \(j_0\), and \(c\) up by \(2j_0\). The powers \(\min(j,\lfloor i/2\rfloor)\) are unchanged because \(c<0\) gave \(i<2j\), and after shifting the new intercept is 0 or 1. This decreases the penalty and cannot raise the other cost. Shapes with \(n=0\) have nonnegative cost.

The critical consequence of (4) is
\[
     E_R(n,c)-E_R(n-b,c-m)\le-bU\qquad(1\le b\le n,\ m\ge0),          \tag{5}
\]
where a shape with intercept below \(-2N\) is empty. This holds for every factor at once. It also applies with a zero subtracted cost if the multiplier space is empty.

## 3. The trial shape and the exponent

For \(c\ge0\) write
\[
 s=\frac{n(n+1)(3c+2n+1)}6,\quad e_0=\frac{n(n+1)(n+2)}3,\quad
 V=(n+1)\left(\frac{c(c+1)}2+nc+\frac{n(2n+1)}3+\frac n2\right).
\]
The first formula follows by summing \(j(c+j)\) over blocks. The total exponent of \(Y\) is also \(s\), and that of \(X\) is \(s+e_0\). Thus (3) gives
\[
 E_R\le 4e_0+8s+e_0((1/2-2\theta)U-2v)+s(-\theta U-2v)+Vv.
\]
Take \(n=N,\ c=\lfloor r_0 n\rfloor,\ r_0=(1+\sqrt7)/3\), and put \(r_1=c/n,\ v_1=v/U,\ v_0=(4-7\beta_0)/3\). The last three terms multiplied by \(6/(n^2(n+1)U)\) equal
\[
  1-(6+3r_1)\theta+(3r_1^2-4)v_1
       +\big(2-9\theta+(3r_1-5)v_1\big)/n .                            \tag{6}
\]
The first three terms vanish at \(r_0,\,2\beta_0-1,\,v_0\). Also \(2r_0v_0=2\beta_0-1\). Since \(1.2\le r_1\le r_0<1.22,\ 0\le v_1\le v_0\), the term containing \(3r_1^2-4\) cannot increase. The increase of \(2/n\) in \(\theta\) and rounding down \(r_0n\) decrease the sum of the first three terms by at least \(11/n\). The last term contributes at most \(2/n\). Thus (6) is at most \(-9/n\). This gives \(E_R\le4e_0+8s-n(n+1)U\) and proves the assertion about (4). The exact profile, identity and strict margins are checked in Lean.

## 4. Intervals and local groups

Put \(h=|\mathcal B(n,c)|\le6N^2\). Start with the dyadic subintervals of \([P_0,2P_0)\) of length \(T=R\). We use left-closed, right-open intervals. In the variable \(p=P-t\) the change of basis from powers of \(t\) is integral unimodular on each block. Put \(a_{ji}=\min(j,\lfloor i/2\rfloor)\). For either an outer or inner shape use the basis
\[
  p^{i-2a_{ji}}x^{j-a_{ji}} y^{n-j}
                    (p^2x-\gamma y)^{a_{ji}}.                          \tag{7}
\]
This change is unit triangular since dropping \(k\) powers of \(x\) drops \(2k\) powers of \(p\). It works even with negative intercept. By (2), an \(h\)-row determinant on the full shape is divisible by \(D^s\). At \(T=R\) its absolute value is at most \(h!\,D^s2^{E_R}<D^s\), so there is a nonzero relation. If the interval has fewer than \(h\) points we can charge it directly.

Factor the relation over the rationals in \(t,z\). Take primitive integral factors. Pure \(t\) factors cost at most \(4N\) positions altogether. Discard any \(z\) factor since \(x\ne0\). For an irreducible factor \(F\) of degrees \(a,b\) in \(t,z\), \(b\ge1\), use its degree-\(b\) homogenization in \(x,y\), still written \(F\). We have \(a\le4N,\ b\le N\) and its coefficient of \(y^b\) is nonzero as a polynomial. There are at most \(5N\) factors. Only one propagated factor will be necessary on each larger interval.

Throughout the doubling argument let
\[
    u=\log_2(T/R),\qquad W_{ji}=X^j Y^{n-j} T^i,\qquad
    \mathcal H=\max_{j,i}|[t^ix^jy^{b-j}]F|\,X^j Y^{b-j}T^i .
\]
The weights \(W_{ji}\) use the outer degree. Use the corresponding degree on each other shape. We explain the local groups on the current interval, allowing \(T=R\).

* If there are at most \(2ab\) offsets on \(F\), charge them. Otherwise \(F\) is unique up to scalar among relations on its full \(a,b\) rectangle. Two coprime relations there would give a nonzero resultant in \(t\) of degree at most \(2ab\). Thus minors bound the primitive coefficients of \(F\) by \(H^{N^5}\). Indeed there are fewer than \(10N^2\) columns, each entry below \(H^{10N}\) in magnitude. This argument may be repeated after changing the origin.
* Omit at most \(2ab\) offsets with \(F_z=0\), by the same resultant argument since the characteristic is zero. For each other point choose a prime \(\pi\le L^2\) avoiding \(D y^b F_z(t,x/y)\), a nonzero integer of size below \(H^{N^6}\). The factor \(y^b\) clears denominators and leaves a factor \(y\). The [prime product estimate](cuboid_joint_det.md#4-a-local-determinant-that-retains-the-original-moduli) suffices since \(L>N^{100}\).
* Take \(M\) the least **positive** power of \(\pi\) at least \(T/R\). Group by \(\pi\), the residue of \(t\bmod M\), and the root \(z\bmod\pi\). The derivative is nonzero there. There are at most \(N L^4 T/R\) groups, allowing different primes. For any \(r\) rows of one group, all \(r\)-column minors are divisible by \(M^{\binom r2}\). Indeed starting from the common \(z\bmod\pi\), repeatedly subtract \(F\) times a fixed inverse of \(F_z\bmod\pi\). The approximants are polynomials in \(t\) and gain a power of \(\pi\) at every step on the group. Work modulo \(M^{\binom r2}\), multiplying each row by its common clearing factor \(y^n\). In expansion at the common \(t\) residue, distinct powers are necessary in a nonzero term and their exponents sum to at least \(\binom r2\). This is the [previous arbitrary-size lift](../CuboidQuotientGrid.lean).

## 5. Removing the entire space of multiples

For the current factor put \(m=\max(i-2j)\) over its nonzero terms \(t^i x^j y^{b-j}\). We have \(m\ge0\). The multiplier space is exactly
\[
                \mathcal B'=\mathcal B(n-b,c-m).
\]
Indeed the maximum weight \(i-2j\) adds under multiplication, since the product of the top parts is nonzero. The \(z\)-degrees add as well. A multiplier of smaller \(z\)-degree is homogenized to degree \(n-b\). Write \(k=|\mathcal B'|\), \(r=h-k\), \(s'=s(n-b,c-m)\), and \(V'\) for the sum of offset exponents in this shape. Use zero sums for an empty multiplier space.

The crucial inequality on the offset exponents is
\[
                        V-V'\le \binom r2.                              \tag{8}
\]
The inner positions are a subset of the outer ones. The missing positions contain the complete top block \(j=n\), of size \(l=c+2n+1\), which contributes \(\binom l2\). Each of the remaining \(r-l\) positions costs at most \(l-1\). This proves (8), even for a linear graph with \(m=0\). Combining (5) and (8) gives
\[
               E_T(n,c)-E_T(n-b,c-m)\le-U+\binom r2 u .                \tag{9}
\]

In any one local group the rank is at most \(r\). If it is smaller, some polynomial on the outer shape vanishes there and is not a multiple of \(F\). Its resultant bounds the number of offsets by \(an+4Nb\le8N^2\). This includes the possibility of a nonzero constant resultant. Suppose the rank is \(r\) and let \(A_0\) be an evaluation matrix of \(r\) independent rows. Let \(K\) be the \(k\)-row matrix of the coefficients of \(F\) times the multiplier monomials. As in the [quadratic case](cuboid_quotient_grid.md#3-removing-the-multiples-of-a-quadratic), for \(k\)-subsets \(I\) of columns
\[
                    |\det (A_0)_{I^c}|=g\,|\det K_I|                 \tag{10}
\]
with \(g\) a positive integer. The complementary minors are proportional by row reduction on an invertible submatrix, and the maximal minors of \(K\) have gcd one by injectivity of multiplication by a primitive polynomial modulo every prime. Thus \(g\) is the gcd of the maximal minors of \(A_0\), divisible by \(M^{\binom r2}\). Use the empty minor 1 when \(k=0\).

### 5.1 The exact integer divisor

With \(p=P-t\), define \(Q\) as the positive content of
\[
                         F(t;\gamma+D Z',p^2),                          \tag{11}
\]
taken in \(p,Z'\). Translation of the offset preserves the content. The substitution is injective on homogeneous forms of any fixed degree modulo every prime away from \(D\), by working over the field of rational functions in \(p\). Thus \(Q\) is supported on primes of \(D\). At every witness (2), substitution of \(p^2 x=\gamma y+D z'\) and homogenization give \(Q\mid p^{2b}F(t;x,y)\), so \(Q\mid F(t;x,y)\).

Express \(K\) in the outer basis (7), and weight its columns by \(D^{a_{ji}}\), obtaining \(K_1\). The gcd of its maximal minors is exactly
\[
                              Q^k D^{s'}.                              \tag{12}
\]
To see this, first apply a unimodular change of **rows** so that the multipliers themselves are in their adapted basis (7). The substitution in (11) sends an outer basis monomial divided by its power of \(D\) to
\[
             p^{2n+i-2j}(\gamma+D Z')^{j-a_{ji}}(Z')^{a_{ji}}.
\]
At each prime dividing \(D\) the reductions are distinct monomials with nonzero coefficients, since \((i-2j,a_{ji})\) determines \((i,j)\). At every other prime the map remains injective by the rational-function argument. Hence this map on weighted coefficient vectors is injective modulo every prime and preserves divisibility by each prime power. The image of a row of \(K_1\) is the product of (11) with the image of its adapted multiplier. It is divisible by \(Q D^{a_{ji}}\) using the **multiplier's** index. After division the images are independent modulo every prime, by primitivity of (11) divided by \(Q\) and the same basis argument on the inner shape. Thus the normalized rows are integral and primitive together. This proves (12).

In the adapted outer basis (10) has the same \(g\), since the changes are unimodular. Each complementary evaluation minor supplies the powers of \(D\) on its columns. Multiplying by those on \(I\) gives \(D^s\mid g\det(K_1)_I\). Taking the gcd and using coprimality of \(M,D\) gives
\[
                       D^s M^{\binom r2}\mid g Q^k D^{s'}.             \tag{13}
\]
The multiplier powers in (12) are necessary. They remove the inner modulus cost in (9).

### 5.2 A real minor with all the multiplier weights

Write \(\mathcal W,\mathcal W'\) for the products of all outer and inner weights using \(T\). For some \(I\) of size \(k\),
\[
          |\det K_I|\prod_I W_{ji}
              \ \ge\ 2^{-N^{20}}\mathcal H^k\,\mathcal W'.             \tag{14}
\]
For \(k=0\) this is immediate. Otherwise weight the columns of \(K\) and divide each row by its multiplier weight. Every row is now a shifted copy of the weighted coefficients of \(F\).

Choose one dominant term as follows. Set \(e(i,j)=i+(4N+1)j\), distinct on the factor support. Multiply the weighted coefficients by \(2^{-d e(i,j)}\). Write \(w_0=\lceil\log_2(4k)\rceil\). Among the integers \(d=0,3w_0,6w_0,\ldots,3w_0N^6\), each pair of nonzero coefficients precludes at most one choice by having their new log magnitudes within \(w_0\). There are fewer than \(10N^2\) terms. Thus a choice exists with the largest magnitude \(A\) greater than \(4k\) times each other magnitude.

Choose as columns all multiplier positions shifted by the maximizing term. In the tilted matrix these columns give a diagonal of constant magnitude \(A\). The sum of the other absolute determinant terms is bounded by \(A^k\sum_{j=2}^k k^j/(4k)^j<A^k/2\), by counting permutations with \(j\) moved entries. Removing the tilt multiplies the determinant by \(2^{dk e_*}\), where \(e_*\) is the selected exponent. This follows by adding the column exponents and subtracting the row exponents. The selected original weighted coefficient has magnitude at least \(2^{-d\max e}\mathcal H\). Since \(d<N^8,\ \max e<10N^2,\ k\le6N^2\), (14) follows.

By (10) and the upper bound \(r!\prod_{I^c}W_{ji}\) on a complementary determinant,
\[
                 g\,\mathcal H^k\,\mathcal W'\le 2^{N^{21}}\mathcal W .
\]
Combining with (13) gives
\[
 \binom r2\log_2 M\le N^{21}+ E_T(n,c)-E_T(n-b,c-m)
                          + k\log_2(Q/\mathcal H).
\]
Now (9) and \(M\ge T/R\) imply
\[
                 k\log_2(Q/\mathcal H)\ge U-N^{21}.                    \tag{15}
\]
Thus full rank is impossible when \(k=0\), and otherwise forces \(Q>2^{N^3}\mathcal H\).

## 6. Doubling and the last interval

Either all local groups on a factor have rank below \(r\), or (15) holds. In the first case the total number of positions on that factor is at most \(N^5 L^4 T/R\), including exceptions. In the second case **all occupied positions of the dyadic parent** lie on that factor. Indeed the old offset there has absolute value at most \(2T\), so \(|F(t;x,y)|\le10N^2 2^{4N}\mathcal H<Q\), and \(Q\mid F(t;x,y)\) by §5.1. No assumption is made on which sign or branch supplied the parent positions.

Use the selected witnesses throughout. When one or more children request the same parent, choose just one propagated factor. Rewrite it at the new origin and use §§4–5 on that factor at the doubled length. Its degrees and \(m\) are unchanged. Charge small factors directly, with possible overcounting, and process each requested interval only once. This works for any degree \(b\), even one.

The last interval is \([P_0,2P_0)\), so \(P=2P_0,\ T=P_0\). If (15) still holds, expand in powers of \(p=P-t\), separating the terms of \(F\) by \(l=i-2j\) in these **new coordinates**. Each part \(F_l\) has absolute evaluation at most \(10N^2 4^{4N}\mathcal H<Q\) over the whole interval, by the binomial theorem and \(|P|+|p|\le4T\). Substitution (11) sends each part to a separate power \(p^{2b+l}\) times a polynomial in \(Z'\). Thus its coefficients are separately divisible by \(Q\). As in §5.1, this implies \(Q\mid F_l(p;x,y)\) at every occupied position. Each part must vanish separately.

Choose a nonzero part. After multiplying by \(p^{2b}\) it has the form
\[
                   p^{2b+l}y^b\,A_l(p^2x/y)
\]
for a nonzero polynomial of degree at most \(b\). Therefore the entire last interval contains at most \(b\) occupied positions, using the distinct ratios in §1. No extra estimate on rational functions or a second moving direction is required.

## 7. Total and verification

At length \(T\) there are at most \(P_0/T\) intervals. There are fewer than \(3L\) levels and at most \(5N\) factors per interval, with initial short intervals also allowed. The column contributes at most \(N^9 L^5 P_0/R\) positions. Sum over the dyadic blocks for the two modulus roots and \(q\). The product of their three lower endpoints and \(P_0\) is at most \(2RB\). There are at most \(24(3(1+L))^5\) choices of ranges and order, counting the dyadic \(R\). Adding the elementary counts, the full number of slopes is at most \(N^{12}L^{12}B\). For the stated \(\ell\), \(N^{12}L^{12}\le Z^{1/2}\) and \(B\le H^{\beta_0} Z\).

By [packing on labels up to \(H\)](cuboid_conic_count.md#7-packing-and-verification) each label gives at most \(Z^6\) normalized abscissas in the height range. There are two ordered inputs and at most six projections including the two rules. This gives \(6H^{\beta_0}Z^{13.5}\le H^{\beta_0}Z^{14}\), as claimed.

The [Lean module](../CuboidFullQuotient.lean) checks 25 declarations including the general block sum and profile, distinct pivots, penalty minimization, the exact quadratic constant and margins, the offset and cost inequalities, combination of divisors, separation of the real weights and the terminal monomial identity. It imports the previous determinant arguments. In particular it does **not** yet formalize the full passage through polynomial factorization, the complementary minors and normalized kernel, the weighted determinant estimate, the interval induction or the cuboid counting theorem.

The [Z840 replay](cuboid_full_quotient_receipt.txt) verified the listed source hashes and reran the earlier shared index, rotation index and quadratic quotient controls. Independently, [Sage](cuboid_full_quotient.py) calculated the exact trial profiles and margins, checked 29,354 inclusions of multiplier spaces, and tested nine constructed sections with ratio degrees 1 through 4. The checks include negative inner intercepts, powers in the inner basis, nonsquarefree moduli, both complementary scalars, local powers and the real minor. It checked separation at the last scale through degree five. These are algebraic tests. The trial profile with \(N=10^6\) has 2,215,253,215,251 columns. It was evaluated by sums without allocating that matrix. The new Sage run used 5.78 seconds wall, 14.45 user, 0.24 system and 217,796 KiB peak resident memory, excluding Lean and the older controls. There was no new cuboid interval or rank search.
