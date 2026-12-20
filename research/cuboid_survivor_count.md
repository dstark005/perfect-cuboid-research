# How many candidates survive the mismatch sieve?

**New joint test.** Projecting two rational point abscissas back to the same \((A,B,m)\) triples gives [at most \(U^{4/7+10^{-6}}\) surviving triples](cuboid_seven_cover.md) when the body is bounded by the conditional ceiling \(U\). The extra condition couples the edges. The lower bounds below concern the earlier predicates alone.

**Follow-up.** The [joint search](cuboid_power_cover.md) has at most \(2H^{4/5}\) curve labels through body height \(H\). The [class 21 calculation](cuboid_power_21.md) excludes the exhibited first \(2^{599}\) or more survivors as actual rows using the missing face. The lower bounds below still hold for the stated single-row predicates.

16 December 2026 · [Lean](../CuboidSurvivorCount.lean) · [Z840 receipt](cuboid_survivor_receipt.txt) · [Reproduce](cuboid_survivor_run.sh) · [New tangent test and a second family](cuboid_survivor_tangent.md)

**The sieve is provably too weak for exhaustive listing, even after a new whole-family exclusion.** The bounds below are mathematical arguments for review. Lean verifies selected parts. The denominator ceiling \(U\) is the [project's conditional integer cutoff](cuboid_explicit_cutoff.md). All statements counting rows up to an arbitrary \(H\) stand independently of that height argument.

## What is counted

A **ratio** is a reduced \(A/B\), \(0<A<B\), with \(B^2-A^2\) square. One **candidate** is a triple \((A,B,m)\), with \(m>2\) a squarefree divisor of \(AB\) different from \(\operatorname{sf}(AB)\). Write \(\operatorname{sf}(a)\) for the product of primes occurring in \(a\) to odd order. Count a candidate once regardless of the number of allocations, contents, scales or local witnesses.

Let \(S(H)\) count candidates with \(B\le H\) passing the [integer mismatch sieve](cuboid_cutoff_100m.md). Extend its mathematical tests to arbitrary precision. Include both divisor-character tests, the cosine product table, the binary prime allocations, common content and the [terminal checks](cuboid_cutoff_audit.py) on the split factors of \(B^2-A^2\), the odd factors of \(A^2+B^2\), and the eight forms through prime 3,000 including the individual first-block check at primes of \(m\). Use the tests as predicates, without the machine-word and interval limits of the compiled programs. Passing does not require finding a global rational pair realizing the eight classes. Separate rank tests, simultaneous three-row tests and the exact three-square equations are outside \(S\).

Let \(S_+(H)\) also impose the two versions of the new [tangent test](cuboid_survivor_tangent.md) at every applicable prime. It satisfies \(S_+(H)\le S(H)\). The following lower bounds even count **distinct ratios**, with one choice \(m=21\) throughout. Thus merging allocations or merging candidates for each ratio cannot avoid them.

| Quantity | Bound |
|---|---|
| Distinct ratios through \(H\), before or after any filter | At most \(Y(Y+1)/2\), where \(Y=\lfloor\sqrt H\rfloor\) |
| \(S(H)\) for every integer \(H\ge1\) | At most \(48H h(Y)^2 h(\sqrt Y)\) and at most \(2^{25}H h(Y)^2 h(J+1)\), where \(h(z)=1+\ln z,\ J=\lfloor\log_2\sqrt Y\rfloor\) |
| \(S(H)\) for \(H\ge 2^{84734}\) | At least \(\sqrt{H}/2^{42366}\) |
| \(S(2^{86000})\) | At least \(2^{599}\), from the first family alone |
| \(S_+(U)\) | At least \(2^{\lfloor T_4(n)/10\rfloor}\), where \(n=10^{16}9^5,\ T_0(n)=n,\ T_{j+1}(n)=2^{T_j(n)}\) |

**Global consequence.** Substitute \(H=U\) in the first three bounds. The upper bound for triples is linear in \(U\) times two logarithms and a log-log factor, with explicit constants. The lower bound for the original sieve still has the six levels of the ceiling. The lower bound for the stronger test has five. Even \(2^{599}\) is over \(2\cdot10^{180}\) distinct ratios. At a hypothetical trillion visits per second it would take over \(6\cdot10^{160}\) years just to visit those rows. No timing extrapolation or storage-per-candidate assumption enters these proofs. These counts say nothing about how many **cuboids** exist. They rule out a strategy that must visit every surviving ratio individually.

## 1. Compressing the divisors and counting slopes

Use primitive Euclid parameters \(u>v>0\) of opposite parity, \(B=u^2+v^2,\ A=2uv\) or \(u^2-v^2\). For each \(u\le Y\) there are at most \(\lfloor u/2\rfloor\) choices of \(v\), each with two labels. Summing \(u\) proves the first line. Lean's **row_count** proves this directly for arbitrary subsets of the Euclid rows.

Put \(\delta=1+(A\bmod2)\), \(m_A=\gcd(m,A), m_B=\gcd(m,B)\). With \(a\) the odd part of \(A\) and \(b\) the odd part of \(m_A\), encode the two divisors by
\[
 D=\min(b,\operatorname{sf}(a/b)),\qquad
 E=\min(m_B,\operatorname{sf}(B/m_B)).
\]
Use the first entry in ties. These are odd, squarefree, coprime, each at most \(Y\), dividing \(A,B\) respectively. Keep both choice bits, the leg choice, and the bit indicating whether \(2\mid m\) when \(A\) is even. This gives at most \(8+4=12\) orientations. Given the ratio, the bits and \(D,E\), recover \(b\) as \(D\) or \(\operatorname{sf}(a/D)\), and similarly recover \(m_B\). This works even for repeated prime factors of \(A,B\).

Every odd \(p\mid A\) must see \(\delta m_B\) square by the first sieve test. Also \(\chi_p(B)=\chi_p(\delta)\), since one Euclid parameter vanishes for the even leg and \(u=\pm v\bmod p\) for the odd leg. Consequently for each orientation there is a fixed \(\eta\in\{1,2\}\) such that
\[
                    \chi_p(\eta E)=1 \qquad (p\mid D).             \tag{1}
\]
Use \(\eta=\delta\) for the direct choice of \(E\), and 1 for the complementary choice.

At each \(p\mid D\) there are only two directions for \((u:v)\), the two axes or \(u=\pm v\). At \(p\mid E\), \(v/u\) is a square root of \(-1\). Write \(\rho(E)\) for the number of such roots modulo \(E\), with \(\rho(1)=1\), and \(\omega(D)\) for the number of distinct prime factors. Hence at most \(2^{\omega(D)}\rho(E)\) buckets suffice per orientation and pair \(D,E\).

For two records in a bucket the determinant \(uv'-u'v\) is divisible by \(DE\). Zero determinant implies identical primitive parameters and then identical records. Distinct slopes \(v/u\in(0,1)\) therefore differ by at least \(DE/H\), since \(uu'\le H\). There are at most \(\lfloor H/(DE)\rfloor+1\le 2H/(DE)\) per bucket. Lean's **cover_bound** proves the integer packing and union bound for any cover with this separation. Thus for each orientation the count is at most
\[
  2H\sum_{E\le Y}\frac{\rho(E)}{E}
     \sum_{\substack{D\le Y\\(1)}}\frac{2^{\omega(D)}}{D},          \tag{2}
\]
where both indices are odd and squarefree. This is an upper bound even if all later filters are discarded.

### A first explicit bound

Each root \(r^2=-1\bmod E\) can be encoded by \(x>0,y\ge0\) with \(x^2+y^2=E,\ x=ry\bmod E\). For \(E>1\), put the \((\lfloor\sqrt E\rfloor+1)^2>E\) pairs of integers in the square from 0 to \(\lfloor\sqrt E\rfloor\) in bins by their difference \(x-ry\bmod E\). The difference between two pairs in the same bin has positive norm divisible by \(E\) and strictly below \(2E\), since \(E\) is squarefree and greater than 1. Rotate by 90 degrees as needed, which preserves the congruence. Any common prime of \(y,E\) would divide \(x\) and its square would divide \(E\). Thus the chosen pair recovers the root. Use \((1,0)\) for \(E=1\).

At \(\max(x,y)=k\) there are at most \(2k\) pairs, giving \(\sum\rho(E)/E\le2h(\sqrt Y)\). Ignoring (1), the inner sum is at most \(h(Y)^2\) by counting ordered factor pairs of squarefree \(D\). Multiplying (2) by 12 proves the first bound on \(S\).

### Saving one logarithm using the actual prime restriction

Group the representing pairs into shells \(Z=2^j\le\max(x,y)<2Z,\ 0\le j\le J\). Write \(z=Z^{1/8}\). For a fixed \(E\), call an odd prime allowed if \(\chi_p(\eta E)=1\). The inner sum in (2) is bounded by the product of \(1+2/p\) over allowed primes through \(Y\).

For \(t\ge1\),
\[
 \sum_{p\le t}\frac{\ln p}{p}\le2\ln t,
\]
because \(\lfloor t/p\rfloor\ge t/(2p)\) and \(\sum\lfloor t/p\rfloor\ln p\le\ln(\lfloor t\rfloor!)\le t\ln t\). In the expanded small-prime product through \(z\), weight a term \(D\) by \(2^{\omega(D)}/D\). Its weighted mean \(\ln D\) is at most \(2\sum_{p\le z}\ln p/p\le\frac12\ln Z\). At least half its mass therefore has \(D\le Z\). For \(Z=1\) this is immediate. Hence the small product is at most twice the inner sum truncated to \(D\le Z\).

Write \(F(t)=\prod_{p\le t}(1-1/p)^{-1}\). The remaining product is at most \((F(Y)/F(z))^2\). The harmonic expansion gives \(F(z)\ge\max(1,\ln z)\). In that same expansion for \(F(Y)\) the weighted mean log of the smooth integer is \(\sum_{p\le Y}\ln p/(p-1)\le4\ln Y\). At least half the mass is at integers at most \(Y^8\), so \(F(Y)\le2(1+8\ln Y)\), also true for \(Y=1\).

Now average the truncated \(D\)-sum over the shell. At an odd prime \(p\mid D\) the number of pairs modulo \(p\) with \(\chi_p(\eta(x^2+y^2))=1\) is
\[
            (p-1)(p-\chi_p(-1))/2\le p^2/2.
\]
Indeed each nonzero value has \(p-\chi_p(-1)\) representations. The identity \(\sum_x\chi_p(x^2-c)=-1\) for \(c\ne0\) follows by counting \((x-y)(x+y)=c\). Chinese remaindering gives at most \(D^2/2^{\omega(D)}\) allowed pairs modulo \(D\). Each pair has at most \((2Z/D+1)^2\) lifts in the square of side \(2Z\). Since \(D\le Z\), this gives at most \(9Z^2/2^{\omega(D)}\) pairs. The factor \(1/E\le1/Z^2\) cancels the size of the shell, and \(2^{\omega(D)}\) cancels too. The truncated weighted sum is at most \(9h(Z)\).

Thus the contribution per shell before the \(2H\) factor is at most
\[
 18 h(Z)\left(\frac{2(1+8\ln Y)}{\max(1,\ln Z/8)}\right)^2
 \le 18\cdot272^2 h(Y)^2/(j+1).
\]
Here \(h(Z)\le j+1\) and \(\max(1,j\ln2/8)\ge(j+1)/17\). Sum the harmonic series and use \(24\cdot18\cdot272^2=31,961,088<2^{25}\). This proves the second explicit bound. It does not show that the number of survivors is sublinear in \(H\).

## 2. A large set that survives all the integer tests

The construction explains why a clean run through 100 million cannot justify extrapolating a similarly low survivor rate. It also gives test cases for stronger obstructions.

### A sufficient condition for survival

Let \(P=\prod_{p\le3000}p\). Take coprime integers \(u,v\) with \(0<|u|<v\), \(P^4\mid u\) and \(2^9\mid u\). Suppose
\[
   84v^2-85u^2=21t^2,\qquad
   A=2|u|v,\quad B=u^2+v^2,\quad m=21,                              \tag{3}
\]
and some odd prime outside 21 divides \(A\) to odd order. Then \(A/B\) is reduced, \(B^2-A^2=(v^2-u^2)^2\), \(m\mid A\), and \(m\ne\operatorname{sf}(AB)\) even away from 2. The shift class \(d=\delta\gcd(m,B)\) is 1. Every odd prime of \(A\) passes the first character test. For the other moving primes use
\[
\begin{aligned}
 21t^2+85B&=(13v)^2,\\
 21t^2+v^2&=85(v^2-u^2),\\
 (19v^2-5u^2)^2-4\cdot21t^2v^2&=25(A^2+B^2).
\end{aligned}
\]
Thus 21 is a square at every odd prime of \(B\), every split prime of \(B^2-A^2\), and every odd prime of \(A^2+B^2\), respectively. Here \(v\) is a unit at each indicated prime. The first identity uses \(13\nmid B\), the second uses \(-1\) square. In the third, a vanishing \(t\) would force \(5u^2=19v^2\) and \(85u^2=84v^2\) modulo the prime, hence \(239v^2=0\). But \(239\mid u\) and \(239\nmid v\). These are proofs for all moving prime factors, without factoring the large integers.

At every fixed prime through 3,000, \(A\equiv0\bmod p^4\) and \(B\) is a square unit. The small cosine product test skips zero numerator. Choose common content 1 and the eight signed classes
\[
                (1,1,2,42,\ -1,1,42,-2).
\]
The factors 3 and 7 go to the fourth line of the first block and the third of the second. The two dyadic masks are both 12. This is an allowed allocation. For direct local witnesses take \(t'=1,\ s=1+42p^2\) at odd \(p\), and \(s=1+42\cdot16\) at 2. Form \(S=As-Bt'\), \(T=Bs+At'\). The first four forms \(s,t',s+t',s-t'\) have the displayed classes locally. The last four \(S,T,S+T,S-T\) agree in square class with \(-B,Bs,B(s-1),-B(s+1)\). Indeed the relative error is divisible by \(p\) at odd primes, even at 3 and 7, and by 8 at 2. No simple prime of \(AB\) occurs among the tested primes. This verifies the tests including the last first-block check, without assuming that a single rational \(s/t'\) works everywhere.

### A grid of distinct ratios

Put \(q=3001,\ N=632\cdot64q(P/85)^4,\ K=85^4,\ L_0=3041qP\). For \(1\le i,j\le X\) keep the pairs with \(\gcd(1+L_0i,1+L_0j)=1\) and set
\[
 n=N(1+L_0i),\quad k=K(1+L_0j),\quad
 u=84nk,\quad v=21n^2+85k^2,\quad t=2(21n^2-85k^2).
\]
The supports of \(N,K\) are disjoint and contained in \(L_0\). Thus \(n,k\) are coprime, \(n\) contains 2, 3 and 7 but neither 5 nor 17, and \(k\) contains 5 and 17. A prime of \(u\) divides \(n\) or \(k\) and cannot divide \(v\). We have \(P^4\mid u,\ 2^9\mid u,\ v_q(A)=1\). Expansion gives (3) and the second identity there implies \(u<v\).

Equal ratios give the same primitive parameters, since \(0<u/v<1\) and \(2r/(1+r^2)\) is injective there. Equal \(u/v\) implies \(n/k=n'/k'\) or \(21nn'=85kk'\) by cross multiplication. The second is impossible modulo \(q\). Coprimality proves injectivity of the grid. The multiplier 632 also arranges \(n/k=2066\bmod3041\), so \(3041\mid B\). This is deliberate. The [new test](cuboid_survivor_tangent.md) rules out this entire first family.

The diagonal costs at most \(X\) pairs. For an off-diagonal rejected pair, a common prime must exceed 3,000, be coprime to \(L_0\), and divide \(i-j\). Each such prime costs at most \((X/p+1)^2\le4X^2/p^2\). The total cost is at most \(X+4X^2/3000\) by summing over all integers greater than 3,000. At least \(X^2/2\) pairs remain for \(X\ge4\).

Since \(n,k\le2NL_0X\),
\[
 B\le CX^4,\qquad C=(84^2+106^2)(2NL_0)^4<2^{84726}.
\]
The exact bit length and hash of \(C\) are in the receipt. Use \(X=2^{300}\) for the concrete bound, or \(X=\lfloor(H/2^{84726})^{1/4}\rfloor\) for the uniform one. The latter is at least half the unfloored quantity when \(H\ge2^{84734}\). This yields the stated \(\sqrt H/2^{42366}\) lower bound.

## 3. Reproduction and scope of verification

Run **bash cuboid_survivor_run.sh** from the Z840 project with the recorded dependencies. The [receipt](cuboid_survivor_receipt.txt) gives hashes, exact certificates, wall time, CPU usage and peak resident memory. No completed interval, GPU campaign or rank replay was restarted.

* [Encoding check](cuboid_survivor_encoding.py) decoded all 16,891 saved intermediate triples, representing 16,304 ratios. There were 5,706 occupied buckets and 11,185 additional slopes. All determinant and spacing checks passed. Empty buckets and untested intervals are handled by the proof.
* [Family check](cuboid_survivor_family.py) used arbitrary-precision integers, four distinct large ratios, 430 local places on the first, and independent polynomial checks. [C++ harness](cuboid_survivor_signature.cpp) exercised both archived matchers on the normalized residue signature. It did not feed 84,000-bit inputs to a fixed-width enumerator.
* The two C++ checks and four Python stages together took 22.32 seconds wall time and about 22.3 CPU seconds. Peak individual process RSS was 67,092 KiB. The text receipt uses 7,402 bytes in this run. The separate direct Lean check used 5.21 seconds wall time and 2,843,932 KiB peak RSS. Compilation, the cached build and the optional GP check are outside the six arithmetic timings.
* [Lean](../CuboidSurvivorCount.lean) checks the Euclid-row count, determinant packing and cover sum, the conic and the three character identities, the determinant factorization, the last grid inequality given the union bound, the concrete exponent comparisons, both tangent norms, the residue identity, the second family's curve substitution and symbolic index/height comparisons. The two exponent warnings indicate that large powers stayed symbolic. The printed axiom reports have no proof placeholders.
* The encoding's completeness, the harmonic and character averages, the elementary prime and gcd arguments, the global elliptic construction in the companion note, and the bridge from the source code to these mathematical predicates are written proofs for review. The project height alternative is still an input. No part of this calculation proves that a perfect cuboid exists or that none exists.
