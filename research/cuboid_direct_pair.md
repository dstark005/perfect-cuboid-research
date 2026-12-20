# A direct sieve for every perfect cuboid, including four failed rotations

**Follow-up.** The [exact recovery of the body scale](cuboid_lcm.md) improves the bound below to \(D<(mn)^{3/2}/\gcd(m,n)\) and excludes every pair with lcm through three billion. The [two linked elliptic curves](cuboid_row_ranks.md) also give exclusions at every body size for specified reduced edge ratios.

15 December 2026 · [Lean reductions](../CuboidDirectPair.lean) · [Divisor method](cuboid_divisor_pair.cpp) · [Independent check](cuboid_divisor_pair_check.py) · [Z840 log](cuboid_direct_pair_receipt.txt)

**Computed exclusion.** For each of the four signed sums write the absolute value of \(T_i/D^2\) in lowest terms as \(u_i/m_i^2\). On every primitive perfect cuboid, **at least three of the four \(m_i\) must exceed 60,000**. Equivalently at least three reduced denominators must exceed 3,600,000,000. The search allows all combinations of successful and unsuccessful rotations. It places no initial bound on the body \(D\).

The missing global step is an effective, affordable upper bound on the second-smallest \(m_i\), or another argument eliminating the remaining range. A body bound much larger than the search limit does not supply that. No perfect cuboid was found and this experiment does not rule out existence.

## What was measured on the Z840

All three implementations used 40 CPU threads at a common limit of 20,000. The comparable number is elapsed time for the complete test, including generation. The two 60,000 runs are different implementations of the necessary conditions.

| Method | 20,000 | 60,000 | Peak memory at 60,000 |
|---|---:|---:|---:|
| [Bitsets of local pairs](cuboid_direct_pair.cpp) | 195.87 s | Not run | — |
| [Exact leg products followed by residue lookups](cuboid_exact_join.cpp) | 2.14 s | 46.46 s | 13.55 GiB |
| [Two triangles and a divisor search](cuboid_divisor_pair.cpp) | 0.60 s internally | 5.69 s | 199 MiB |

At 60,000 there are 9,148,226,969,709 positive reduced fractions in the initial range, or 41,845,028,344,650,982,288,287,486 unordered pairs before the tests. This is a count against naive enumeration in this particular parameterization. It is neither a count of cuboids nor a measured speedup over a previous body or edge search.

The fastest method never constructs that list. It enumerates 5,902 possible denominator roots greater than one, then 828,765,240 leg products across ordered pairs of those roots. The two branches found 3,966,427 square cosines in the required interval, of which 457,959 had the stated fractions reduced. **Zero had square complementary sine.** These are counts of arithmetic candidates, which can repeat under the different choices of row.

## Why every box supplies a pair

Take signed edges \(x,y,z\), opposite faces \(f,g,h\), normalized by the positive body so \(x^2+y^2+z^2=x^2+f^2=y^2+g^2=z^2+h^2=1\). A signed sum is \(xf+yg+zh\). The [denominator theorem](cuboid_rotation_walk.md#the-four-coordinates) shows that every reduced denominator is \(m^2\) with \(m\mid D\) and all primes of \(m\) congruent to 1 modulo 4. The four absolute values are positive and distinct by the [signed products and row differences](cuboid_archive_maps.md#the-four-rotation-curves-are-pairwise-nonisogenous).

In primitive integral coordinates there is one odd edge. The other edges are divisible by four since a primitive Pythagorean triangle with one odd leg has even leg divisible by four. Their opposite odd faces are odd. The face opposite the odd edge is divisible by four, and its value modulo eight equals the sum of the two even edges modulo eight. For the last assertion divide the three by four and use the face equation modulo two. Thus every signed sum before normalization is divisible by eight. Modulo three the body is a unit and each edge-face product vanishes because two nonzero squares would sum to two. Hence the reduced numerator of each sum is divisible by 24. Cauchy–Schwarz gives absolute value less than \(\sqrt 2\), with equality impossible over the rationals. This also rules out \(m=1\).

Choose **any** two directions. Orient the larger in absolute value to be positive and choose the other's overall sign to differ in just one row. Permute that row first, so
\[
 t=xf+yg+zh=24i/m^2,\quad s=-xf+yg+zh=24j/n^2,\qquad t>|s|>0.
\]
The integer \(j\) can be negative. The fastest implementation iterates ordered \(m,n\), including equality. Put
\[
 d=\gcd(m,n),\quad M=m/d,\quad N=n/d,\quad R=M^2,\quad S=N^2,\quad
 l=\operatorname{lcm}(m,n)=dMN .
\]
Now \(l^2(t-s)=2l^2xf\) is integral. Both \(l(x+f)\) and \(l(x-f)\) have integer squares, hence are integers. They have equal parity by the sum of the two squares. Taking their half-sum and half-difference gives integers \(X=l|x|\), \(F=l|f|\). Thus
\[
 X^2+F^2=l^2,\qquad A=XF>0,\qquad K=l^2(yg+zh)>0,
\]
\[
 \boxed{K+A=24iS,\qquad K-A=24jR.} \tag{1}
\]
In particular \(K\) is an integer and \(12\mid A\). The search includes both orders of the two legs.

### A second right triangle

Put \(C=l^2(gh+yz)\), with \(g,h>0\). The two unit rows give
\[
 \boxed{C^2=K^2+X^4,\qquad l^4-C^2=(l^2(yh-zg))^2 .} \tag{2}
\]
Indeed \((gh+yz)^2-(yg+zh)^2=(g^2-z^2)(h^2-y^2)=x^4\). The second equality is the dot-product and determinant identity. We have \(0<C<l^2\), because \(gh>|yz|\) and equality in the dot-product bound would force two absolute edges equal. Both rational quantities \(C\) and \(l^2(yh-zg)\) are therefore integers by taking square roots of integers.

As a scale check, \(D^2\mid l^2 C\). The opposite cosine \(gh-yz=X^2/C\), so
\[
 (y\pm z)^2=F^2/l^2\ \pm\ (C/l^2-X^2/C).
\]
Thus \(l^2C\) clears the squared denominators of \(x,y+z,y-z\). At every odd prime dividing \(D\), at least one of those three fractions has the full denominator exponent by primitivity and invertibility of 2. Therefore \(D< l^2\le m^2 n^2\). The test with two roots at most 60,000 can only involve bodies below \(60{,}000^4\), but the converse fails. **It does not exclude all bodies up to that height.**

### How to avoid scanning either numerator

For fixed \(m,n\) generate the integral legs on the circle of radius \(l\). For each maximal prime power of \(l\), allocate it to whichever of \(m,n\) contains that power, breaking ties consistently. This writes \(l=ab\) with \(a\mid m,\ b\mid n,\ \gcd(a,b)=1\). Multiply precomputed Gaussian integers of norms \(a^2,b^2\). This is exhaustive by unique factorization, since the rational prime supports are disjoint. Use one representative modulo units with odd positive real part and both signs of the even imaginary part. The implementation keeps one orientation of each nonzero leg product, then tests both possible assignments of \(X\). Euclid's parametrization generates the two smaller lists, including all their multiples and real-only cases. The expected size for a split radius \(a\) is \(\prod_{p^e\parallel a}(2e+1)\), checked when generated.

* **Small \(d\).** By (1), \(i S\equiv A/12\bmod R\). Since \(R,S\) are coprime this gives one residue. The inequality \(0<24iS-A<l^2\) allows at most \(1+d^2/24\) terms of this progression. For each compute \(K\) and check (2) by integer squares.
* **Large \(d\).** Instead use \((C-K)(C+K)=X^4\). Enumerate the divisors \(a_0<X^2\) of \(X^4\) using the factorization of \(X\), with \(b_0=X^4/a_0\). Keep equal parity and \(a_0+b_0<2l^2\). Set \(K=(b_0-a_0)/2,\ C=(b_0+a_0)/2\). Check both congruences (1). No scan through a long progression is needed.

On either branch reject \(K=A\), which gives a zero sum, and require the two fractions reduced. Finally check the square \(l^4-C^2\). The current range has no survivors, so no sufficiency assumption about these tests is required. The square checker uses a necessary residue table and a floating-point initial estimate corrected in both directions by integer comparisons. At the stated maximum \(l\le60{,}000^2\), a sum of two fourth powers is at most \(2\cdot60{,}000^8<2^{128}\). The divisor branch additionally checks that the factor table limit is at most 250,000,000. The fixed-width programs must be widened before extrapolating.

**Growth rate.** For a variable root bound \(H\) and fixed branch threshold, the divisor algorithm costs \(O_\epsilon(H^{2+\epsilon})\) arithmetic or bit operations for every \(\epsilon>0\), allowing appropriately widened integers. This follows from at most \(H^2\) ordered pairs, the ordinary divisor bound on the representations of \(l^2\) and the divisors of \(X^4\), and \(O(H^2\log\log H)\) factor-table preparation. The products generated in partial divisor lists obey the same bound up to logarithmic factors. The current dense factor table uses \(O(H^2)\) entries at a fixed threshold. A naive Cartesian product of fractions has a sixth-power upper bound. Even the improved algorithm cannot be run at the [conditional tower cutoff](cuboid_explicit_cutoff.md).

## Separate check with local restrictions

The other two programs form residue tables at 86 primes congruent to 3 modulo 4, where \(D\) is a unit. Enumerate the squared normalized edges \(X_i\) summing to 1 with \(X_i,1-X_i\) squares, including zero. Try both signs of \(\sqrt{X_i(1-X_i)}\). Record both individual sums and pairs differing by a single row. The pair test ultimately keeps a consistent choice of sign across all primes. These tables include non-successes. The preliminary wheel uses \(24\mid u\) and the 45 admissible classes of \(u/24\) modulo \(7\cdot11\cdot19\).

A supplementary filter uses the positive integer \(2m^4-u^2\). It is a sum of two rational squares, so every prime \(3\bmod4\) occurs to even exponent. Indeed for \(t=u/m^2\) the [Lean reflection identity](../CuboidDirectPair.lean) reads
\[
 ((1+x)g-y(t+f))^2+((1+x)h-z(t+f))^2=(1+x)^2(2-t^2).
\]
One can choose a row with \(x\ne-1\). The assertion on valuations follows by removing the lower valuation of the two terms before squaring and using that \(-1\) is a nonsquare.

Moreover **no prime \(7\bmod24\) can divide \(2m^4-u^2\)**. Otherwise reduce the reflection identity modulo that prime and choose a row with \(1+x\ne0\), possible since three entries \(-1\) cannot give squared sum 1. Both reflected coordinates vanish, hence \(f=tx\) by the dot-product equation, giving \(3x^2=1\), impossible by quadratic reciprocity. At an odd inert prime dividing the slack, 2 must be square, so only primes \(23\bmod24\) remain. The program enforces these conclusions at the selected primes.

At 60,000 the intermediate method kept 431,829,135 single fractions. It indexed them by \(i\bmod R\) for each relevant divisor \(d\), then looked up matching \(j\)'s using the exact first-leg equation. It found 17,343,641 signed pair hits. Four local pair tests left 52,778, eight left 148 and the full list left zero. It uses no second-triangle test. It shares the Gaussian circle generation idea with the divisor method.

## Verification and limits

The [independent Python reconstruction](cuboid_divisor_pair_check.py) uses Euclid's parametrization directly at each full lcm and solves (1) for the other variable. At 625 it agreed with all-CRT, all-divisor and mixed runs on 58,151 leg products, 1,355 possible cosines, 704 reduced cases and zero survivors. At 3,500 a sanitizer build using only progressions agreed with the mixed run. The [separate local audit](cuboid_direct_pair_audit.py) used rational unit-circle parametrization, an independent raw count and direct square roots for every remaining pair at 625. It recovered all 15 signed leg hits there.

The [Lean file](../CuboidDirectPair.lean) verifies the integer lift to \(X,F\), the common scaling, Gaussian multiplication, both second-triangle identities, the divisor bounds, and pieces of the parity and local arguments. The prior Gaussian denominator theorem, unique factorization argument, elementary number theory and exhaustive execution remain separate mathematical or computational inputs. There is no formal Lean proof of the reported finite counts. The 60,000 limit is a machine range chosen for safe integer arithmetic.

~~~sh
lake build
cd research
for file in cuboid_direct_pair cuboid_exact_join cuboid_divisor_pair
do
    g++ -O3 -march=native -std=c++17 -fopenmp "$file.cpp" -o "$file"
done
export OMP_NUM_THREADS=40
./cuboid_divisor_pair 60000 128
./cuboid_exact_join 60000
./cuboid_direct_pair 20000
python cuboid_divisor_pair_check.py
python cuboid_direct_pair_audit.py
~~~

**Next computational target.** Eliminate large pairs before enumerating \(m,n\). One route is to combine the fourth-power divisor identity with \(C^2+H_0^2=l^4\) and the exact denominators of \(gh\pm yz\). A more ambitious target is a uniform restriction on the second-smallest \(m_i\) by coupling complementary pairs from the same box. Neither is implied by the observed counts.
