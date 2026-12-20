# Why adding a fixed list of primes cannot finish the eight-form test

16 December 2026 · [Integer sieve](cuboid_cosine_sieve.md) · [Exact control generator](cuboid_cosine_crt.py)

The following obstruction concerns **fixed** local square-class tests and the norm identity. It leaves open the tests using all prime factors of an input, descent on other curves, and other global restrictions.

For any finite set of primes, there are infinitely many reduced Pythagorean labels and mismatched assignments \(m\ne[AB]\) passing the eight square-class tests at all of them, including arbitrary local precision. The auxiliary twist can even be kept fixed at \(m=161\), of rank two in the [saved table](cuboid_cosine_ranks.txt). This helps separate what the measured reduction can do from what would be needed to settle the full question.

## Construction

Use the flat label \(A_0=161,\ B_0=289\), coming from Euclid parameters 15 and 8. Take an odd integer \(n\) sufficiently close to 15 at all the prescribed primes, including 2, 7 and 23. Put
\[
 A=n^2-64,\quad B=n^2+64,\quad M=A^2+B^2.
\]
These are coprime positive \(A,B\) for \(n>15\), and \(B^2-A^2=(16n)^2\). In addition choose a new prime \(q>23\) outside the prescribed list and impose \(n\equiv8+q\bmod q^2\). The Chinese remainder theorem leaves arbitrarily large choices of \(n\), and \(q\) occurs to exponent one in \(A\) and does not divide \(B\). Thus \(m=161\mid A\) is genuinely different from \([AB]\), even after discarding a possible factor of 2. Its shift class \(d=2\) also agrees with the local flat assignment at the prescribed primes. The preliminary cosine tests have the local solution \(c=v=A/B\). If desired the cosine values can be separated locally by multiplying and dividing by the same square sufficiently close to one. Nonzero local square classes are open.

Now take \(r\) divisible by \(M\) and by sufficiently high powers of the prescribed primes. Set
\[
 K=Br+1,\quad s=K^2+322r^2,\quad t=K^2,\qquad S=As-Bt,\quad T=Bs+At.
\]
Choose \(r\) divisible by 322 as well. Then \(\gcd(s,t)=1\), and \(1<s/t<B/A\) since \(322/B^2<128/A\) for these labels. Therefore \(-T<S<0\). The gcd of \(S,T\) divides \(M\). At every odd prime of \(M\), \(S\equiv A-B=-128\) is a unit. Both \(S,T\) are even, and \(v_2(M)=1\). Consequently \(e=2\) exactly.

The target classes at the prescribed places are
\[
 (s,t,s+t,s-t)\sim(1,1,2,322),\qquad
 (S,T,S+T,S-T)/2\sim(-1,1,161,-1).
\]
The only vanishing form at the limiting flat pair is \(s-t\), which is explicitly \(322r^2\). All others follow by continuity from the flat primitive pairs \((1,1),(-64,225)\). The two products have class 161. The allocation rule agrees globally at 7 and 23, both of which divide \(A\) and swap the final two positions. The scale \(w=(s^2+t^2)/2\) is integral, and the two Gaussian norms are **exactly** \(2w\) and \(wM/2\), corresponding to \(\lambda=1\).

For a check with every prime through 997, the script exhibits \(q=1009\), a 33,166-bit denominator, and a 464,239-bit scale. It verifies all eight classes in the corresponding local fields, the genuine mismatch and the integer norm equations. It does not construct a perfect cuboid. In particular the classes are allowed to fail at moving primes outside the list, and this example supplies no guarantee on the older three ambient ranks.

The direction suggested by this calculation is to use the moving primes, including the full prime factors of \(M\), the other row norms, and the three body scales. Increasing a single fixed prime threshold cannot by itself resolve the mismatch.
