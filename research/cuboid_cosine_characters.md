# Two separate residue tests on the Gaussian factors

16 December 2026 · [Integer sieve and notation](cuboid_cosine_sieve.md) · [Z840 test](cuboid_cosine_characters.py)

The split primes on the two sides of \(x^2\pm D^2\) give more information than just the product class \(m\). Write
\[
 a_y=[(D+g)(x+k)]=[\gcd(xD,y)\epsilon_{xy}],\qquad
 a_z=[(D+k)(x+g)]=[\gcd(xD,z)\epsilon_{xz}].
\]
Here \(\epsilon_{ij}=2\) if both edges are even and the first has larger 2-adic valuation, and is 1 otherwise. These are the [older two half classes](cuboid_twin_ranks.md#2-three-square-classes-on-the-first-curve). They have disjoint prime supports, including at 2, and their product is \(m\). Use the shift class \(d=[(D+g)(D+k)/2]\). For either factor \(a\in\{a_y,a_z\}\) one has
\[
 \left(\frac{2a}{p}\right)=1 \quad(p\text{ odd},\ p\mid x^2+D^2),\qquad
 \left(\frac{2da}{p}\right)=1 \quad(p\equiv1\bmod4,\ p\mid D^2-x^2).
\]
The classes in these tests are units at the indicated primes. There is no assumption on rational ranks.

## Proof

For the first test consider \(a_y\). If \(p\) divides both \(x,D\), then \(g,k\) are units and \(g^2+k^2\equiv0\). Thus \(k/g\) is a square root of \(-1\), and \(a_y\) has its character. Every such root \(i\) has the character of 2 because \((1+i)^2=2i\). The same calculation gives \(d\) square locally, proving both assertions in this case.

Otherwise put \(i=x/D\bmod p\) at a prime of the sum. The relations \(g^2+k^2\equiv0,\ i^2=-1\) allow signs with \(k=ig\bmod p\). Choose the sign of \(g\) so \(D+g\) is a unit. These sign changes preserve the local class since \((D-g)(D+g)=y^2\) and \((x-k)(x+k)=-y^2\), with \(-1\) square locally. Then \((D+g)(x+k)\equiv i(D+g)^2\), as required. This includes \(g=k=0\bmod p\).

At an unshared split prime of the difference take \(x\equiv\pm D\). Choose signs for \(g,k\) so \(D+g,D+k\) are units and the second factor of \(a_y\) agrees with \(D+k\) up to sign. The same product identities and \((D-k)(D+k)=z^2\) permit this. Thus \(a_y\) agrees locally with \(2d\). Interchanging the two other edges proves the result for \(a_z\).

## Consequences

The characters also give tests on the actual divisor \(e\mid A^2+B^2\) in the rotation, before a search over the scale. Put \(R'=S/e,\ U=T/e,\ u_z=\gcd(z,D)\) and \(b_{xz}=\gcd(x,z)\epsilon_{xz}\). The norm equations give
\[
 [sU]=[-tR']=[u_z],\qquad [tU]=[-sR']=[b_{xz}].
\]
Indeed \(sU=\lambda(D+k)/2,\ -tR'=\lambda(D-k)/2,\ tU=\lambda(x+g)/2,\ -sR'=\lambda(g-x)/2\). The two products of opposite signs are squares. At odd primes apply the usual hypotenuse-factor rule. At 2, \(\lambda=1\) precisely when \(z\) is even. This cancels the correction in \(D+k\), and leaves the extra factor 2 in \(x+g\) precisely when both \(x,z\) are even with \(x\) more divisible by 2.

At an odd prime of \(A\), either \(s\) or \(t\) is a unit. Use \(T\equiv Bs\) or \(-S\equiv Bt\) accordingly. At a prime of \(B\), use \(T\equiv At\) or \(-S\equiv-As\), with \(-1\) square. This proves
\[
   \left(\frac{e B u_z}{p}\right)=1\quad(p\mid A,\ p>2),
   \qquad
   \left(\frac{e A b_{xz}}p\right)=1\quad(p\mid B).
\]
Every character involves a unit. The first relation can also be written using \(e u_y W\) in place of \(e B u_z\), as \(B=u_yu_zW\). The second uses the shared part of a pair of edges. These identities link a divisor of the reduced Gaussian norm to two *other* rows even when all earlier rank tests are inconclusive.

Swapping \(y,z\) sends the first ratio to \((U-R')/(U+R')\) and the second to \((t-s)/(t+s)\), by direct cross multiplication. Therefore the odd parts of the two choices of \(e\) multiply to the odd part of \(M\). Indeed the new first primitive pair has norm \(2(U^2+(R')^2)/h^2\) where \(h=\gcd(U-R',U+R')\mid 2\). Compare this with the two exact norm formulas in the main note. The control script checked the swapped ratios and 624 numerator and 546 denominator character comparisons.

For an odd prime of the reduced sum \(M=A^2+B^2\), the Pythagorean identity makes \(2\) square because \(B^2-A^2\equiv2B^2\). Thus such primes are \(1\bmod8\) and each individual factor must be square locally. At a split prime of \(B^2-A^2\), if \(m=m_0\), one also has \(2d\) square locally by using the nonvanishing shift of \(R=A/B\equiv\pm1\). Consequently both factors are square locally at every one of these primes. This is a system of linear equations over \(\mathbb F_2\) on the prime divisors of \(m\).

On the 2,374 remaining flat-class rows through denominator 100,000, the counts for \(2,4,8,16,32,64,128\) possible ordered choices of \(a_y\) are \(458,816,585,342,145,22,6\), respectively. On those **458** rows exactly one of the two factors must be a global square. By the shared-prime test, **every prime of the common scale must then be \(1\bmod8\)**. This is a restriction, not an elimination of all 458 rows. On the controls without the opposite face, the script verified 588 sum-side comparisons, including 32 shared primes, and 558 split difference-side comparisons.
