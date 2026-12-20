# When two elliptic pairs are dependent, the triangle has small hypotenuse

16 December 2026 · [Lean](../CuboidTwoDependent.lean) · [Exact tests](cuboid_two_dependent.py) · [Runner](cuboid_two_dependent_run.sh) · [Z840 record](cuboid_two_dependent_receipt.txt)

**Result for review.** Suppose a primitive perfect cuboid of body \(D\le H\) has at least **two** dependent cosine pairs. Set \(N=\lceil\log_2 H\rceil+1\). Its common gcd triangle has hypotenuse \(U<4N^2\). A list of at most
\[
                       \boxed{12 N^3}
\]
records covers every box in this case. A divisor version has \(N^{2+o(1)}\) records. Both counts include the index pair needed to reconstruct a box from the triangle, across all twists. The first bound is polynomial in the number of bits of the body. This uses no global height ceiling.

For **one** dependent pair there are also new local conditions in §4. In particular the odd edge cannot use index norm \(k=29\), even if the other pairs are independent. The [earlier bound of \(48H^{1/29}\)](cuboid_norm_descent.md) still applies to the union of cases with at least one dependent pair. Existence of such a pair in every box remains unresolved.

## 1. Two predictions for the same face

Use the [common triangle theorem](cuboid_dependence.md) and [exact row heights](cuboid_norm_descent.md#1-the-exact-height-on-all-three-rows). The edges \(o,l,h\) are ordered by increasing valuation at 2. Take
\[
       B=\gcd(o,h),\quad C=\gcd(l,h),\quad U=\gcd(D,h),\quad B^2+C^2=U^2 .
\]
Here \(B,U\) are odd, \(4\mid C\), and \(B,C,U\) are pairwise coprime. For a dependent row the reciprocal normalized abscissas are \(F_a(s),F_b(s)\), where \(F_n(s)=1/X([n]P)\) on \(Y^2=X^3-X\) with \(X(P)=1/s\), after extending the field and undoing the twist. The indices are positive, unequal and coprime. The sign of the point does not affect the answer.

| Row | Generator input \(s\) | Indices | \(k\) |
|---|---|---|---|
| \(o\) | \(B/U\) | both odd | \((a^2+b^2)/2\) |
| \(l\) | \(C/U\) | both odd | \((a^2+b^2)/2\) |
| \(h\) | \(2BC/U^2\) | opposite parity | \(a^2+b^2\) |

Choose a dependent lower row \(y\in\{o,l\}\) and a different dependent row \(x\). Such an ordering always exists for two dependent rows. Assign
\[
    (d,f)=(C,B)\ \text{if }y=o,\qquad (d,f)=(B,C)\ \text{if }y=l.
\]
Then the following divisibility couples the two norms.
\[
                   \boxed{d^2\mid 4(k_x^2-k_y).}                         \tag{1}
\]
For the two lower rows we may do this in both orders. The face opposite \(y\) is the missing face in the construction from \(y\), and an adjacent face in the construction from \(x\). Equality of its two predicted sizes is essential.

## 2. Local calculation, including 2 and primes dividing an index

Use \(v_p(p)=1\). For every prime and \(v_p(s)>0\),
\[
                         F_n(s)/s=n^2+O(s^2) .                           \tag{2}
\]
Here \(O(s^j)\) means valuation at least \(jv_p(s)\), with no loss for \(p\mid n\). Indeed for the [formal group at infinity](https://www.math.ens.psl.eu/~obenoist/refs/Silverman.pdf#page=204) use \(T=-X/Y\). We have \(T^2=s/(1-s^2)\), so \(s=T^2+O(T^6)\) by integral inversion. The formal multiplication series has integral coefficients and linear term \(nT\). It commutes with \(T\mapsto iT\) induced by \((X,Y)\mapsto(-X,iY)\). Thus its next possible term has degree five. Substituting proves (2) without dividing by \(n\). The formal group of the integral equation at infinity suffices even at 2. The same automorphism gives \(F_n(-s)=-F_n(s)\).

At \(p^e\Vert d\) use \(w=d/U\), \(u=f/U\), with the sign of \(u\) chosen so that \(u\equiv1\bmod p\) for odd \(p\), and \(u\equiv1\bmod4\) at 2. Then \(u^2+w^2=1\). Write \(Y=(y/D)^2\) and
\[
                         g=4(1-Y)/w^2 .
\]
The product of the two row cosines is \(Y=F_a(u)F_b(u)\), unaffected by the choice of sign. Translation by the point \((1,0)\) sends \(u\) to
\[
                 r=(1-u)/(1+u)=w^2/(1+u)^2 .
\]
Since \(a,b\) are odd it commutes with multiplication by either index. With \(A=F_a(r)/r,\ B'=F_b(r)/r\), expansion gives
\[
             g(1+rA)(1+rB')=2(A+B')(1+r)^2 .                         \tag{3}
\]
Indeed \(w^2=4r/(1+r)^2\). At odd primes \(v_p(r)=2e\). At 2 we have \(e\ge2\) and \(v_2(r)=2e-2\). Hence both \(4r\) and \(r^2\) vanish modulo \(p^{2e}\). The denominator on the left is a unit. By (2), \(A+B'\equiv2k_y\). Reducing (3) gives
\[
                              g\equiv4k_y\pmod{p^{2e}}.                 \tag{4}
\]
The factor four handles the division at 2. In particular \(g\) is integral here.

Now put \(X=(x/D)^2,\ Z=(z/D)^2\) for the two remaining edges. Because \(d\mid x,z\) and \(\gcd(d,D)=1\), \(Z\equiv0\bmod p^{2e}\). In row \(x\) call the two cosines \(c,v\). We have \(cv=X,\ (c-v)^2=4YZ,\ X+Y+Z=1\). Thus exactly
\[
                       g(1-Z)=((c+v)/w)^2 .                            \tag{5}
\]
If \(x\) is the other lower row, its generator is \(w\), and by (2) the expression inside the square is \(2k_x\bmod p^{2e}\). If \(x=h\), the generator is \(\pm2uw\), so that expression is \(\pm2u k_x\bmod p^{2e}\). Since \(u^2\equiv1\), in either case \(g\equiv4k_x^2\). Combining with (4) at every prime proves (1).

## 3. The difference cannot vanish

Let \(L=\log_2 D,\ t=\log_2 U\). By the exact denominator product and the uniform canonical height comparison, each dependent row satisfies
\[
             k_i(t-2/3)\le L+2/3,\qquad L-2/3\le k_i(t+2/3).
\]
For the high row the error in the generator height is even smaller. Since \(t\ge2\), it follows that \(k_i\le N\) and \(k_y\le2k_x+1\). Already the elementary index restrictions give \(k_x\ge5\). Thus \(0<k_x^2-k_y<k_x^2\). From (1),
\[
            U\le (U-f)(U+f)=d^2\le4(k_x^2-k_y)<4k_x^2 .
\]
This step does not use the quartic-field exclusions of the earlier descent.

For a simple enumeration, take Euclid parameters for \(B,C,U\) through \(2N\), giving at most \(4N^2\) possibilities. Choose one of the three roles for \(x\). Write \(k_x=m^2+n^2\) with \(m>n>0\) of opposite parity. Use the indices themselves for the high row, and their half-sum and positive half-difference otherwise. There are at most \(N\) possibilities by the containing square. Each triangle, role and pair specifies two abscissas and at most one box up to permutation and scaling by the [recovery formulas](cuboid_norm_descent.md#5-the-prime-2-and-recovery-of-a-smaller-box). Apply the full square and primitivity tests. This gives the stated \(12N^3\) count without a search for points on all twists.

Alternatively loop over the roles, the index parameters of \(x\), and \(k_y\le N\). Enumerate divisors \(d\) with \(d^2\mid4(k_x^2-k_y)\), then recover \(U,f\) from factor pairs of \(d^2=(U-f)(U+f)\). Both integers to be factored are at most \(4N^2\). The usual divisor bound gives \(N^{2+o(1)}\) records. Neither estimate counts bit operations, and they only apply if at least two rows are dependent.

## 4. One dependent row already gives a square residue

The following statements only need dependence on the indicated row.

* For either lower row \(y\), \((1-Y)/w^2\) is a rational square by the opposite face. At every odd prime power \(p^e\Vert d\), (4) requires \(k_y\) to be square modulo \(p^{2e}\), allowing zero.
* For \(y=o\), we also have **\(k_o\equiv1\bmod8\)**. In (3), \(v_2(r)\ge2\), so \(A\equiv a^2,\ B'\equiv b^2\bmod16\). The quotient \((1+r)^2/((1+rA)(1+rB'))\) is 1 modulo 8 since \(A,B'\) are odd. Hence \(g/4\equiv k_o\bmod8\), and \(k_o\) is odd. The odd square must be 1 modulo 8. In particular \(7:3\), the odd-row candidate with \(k=29\), fails.
* For \(x=h\), **\(k_h\) is square modulo \(U^4\)**. Put \(s=2BC/U^2,\ t=1/s\), and let \(a,b\) denote the even and odd indices, respectively. Translation by \((0,0)\) acts on reciprocal abscissas by \(s\mapsto-1/s\), giving \(F_a(s)=-F_a(t)\), \(F_b(s)=1/F_b(t)\). Consequently
\[
       (1-(h/D)^2)\frac{F_b(t)}{t}=\frac{F_a(t)+F_b(t)}{t}.
\]
The left side is a square because the first factor is a face square and \(F_b(t)/t=s/F_b(s)\) is a ratio of the same square class. At \(p^e\Vert U\), \(v_p(t)=2e\). By (2) the right side is integral and congruent to \(k_h\bmod p^{4e}\). This formulation still works when \(p\mid b\).

## 5. Verification boundary

Lean verifies the ring computations in (3)–(5) and their combination given the input congruences, the height comparison, the nonzero difference, the hypotenuse inequality and the elementary counting arithmetic. The formal multiplication series, assignment of the local inputs, passage to all prime powers, elliptic height inputs and interpretation of the enumeration are written arguments.

The Z840 used exact PARI multiples on 37 triangles, producing 2,035 separate controls with two rational faces each. It checked 1,628 formal expansions, 999 high-row fourth-power congruences including 52 with a nonunit odd index, and 42,476 comparisons of the two local predictions. Of those comparisons, 1,313 agreed locally. None of these statistics estimates the number of genuine boxes. The controls come from different boxes. The script checks the divisibility criterion by comparing the two independently computed face coefficients, even when they disagree.

**Remaining obstacle.** With just one dependent pair the other coefficient in (5) can still be measured, but it need not come from a small integer index. With three independent pairs even the common triangle is unproved. The count above cannot be applied to those cases.
