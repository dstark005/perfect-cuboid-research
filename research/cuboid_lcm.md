# Recovering the body scale from one pair of signed sums

**Follow-up.** The [joint denominator argument](cuboid_joint_ranks.md#4-joining-all-three-denominators) converts this scan to lower limits on the median and largest reduced edge denominators without assuming the signed-sum denominator theorem.

15 December 2026 · [Lean](../CuboidLcm.lean) · [C++ search](cuboid_lcm.cpp) · [Independent Python audit](cuboid_lcm_audit.py) · [Z840 log](cuboid_lcm_receipt.txt) · [Whole-ratio exclusions](cuboid_row_ranks.md)

**Computed result.** For every two of the four signed sums of a primitive perfect cuboid, the least common multiple of the two reduced denominator roots must exceed **3,000,000,000**. All six pairs are covered, even if no rotation succeeds. The limit is on a divisor of the body diagonal. This does not exhaust the [global height bound](cuboid_explicit_cutoff.md).

**All sizes.** If the two roots are \(m,n\), write \(d=\gcd(m,n)\), \(l=\operatorname{lcm}(m,n)\). The primitive body diagonal \(D\) satisfies

\[
   \boxed{(D/l)^2<mn,\qquad dD<(mn)^{3/2}.}
\]

In particular if \(m,n\le H\), then \(D<H^3/d\). The [previous bound](cuboid_direct_pair.md) was \(D<l^2\le H^4\). At \(H=60,000\) the new upper bound is at most 216 trillion. This is a necessary bound given two small roots. The previous exclusion of all such pairs does **not** exclude every body below 216 trillion. The two machine ranges overlap but neither contains the other. For example, two relatively prime roots near 60,000 can have lcm above three billion. The new scan includes highly unequal roots and pairs sharing large factors.

## The scale is forced

Use primitive integral lengths \(x,y,z\) with signed edges, opposite faces \(f,g,h\), and positive odd body \(D\). Choose a pair of sums, changing overall signs and permuting rows as in the [two-triangle argument](cuboid_direct_pair.md#why-every-box-supplies-a-pair). Write
\[
 t=(xf+yg+zh)/D^2,\quad s=(-xf+yg+zh)/D^2,\quad t>|s|>0.
\]
The [denominator result](cuboid_rotation_walk.md#the-four-coordinates) gives square denominators \(m^2,n^2\) with \(m,n\mid D\). Set \(G=D/l,\ X=x/G>0,\ F=f/G,\ K=(yg+zh)/G^2,\ C=(gh+yz)/G^2\). These numbers are integers by the earlier sum and difference argument and rational square roots of integers. They satisfy
\[
 X^2+F^2=l^2,\quad C^2=K^2+X^4,\quad C^2+J^2=l^4,\quad
 X^2<C<l^2,\quad C\ne lX.
\]
Here \(J=(yh-zg)/G^2\) is integral and \(C=lX\) would give \(K=XF\), hence a zero signed sum. All primes of \(l\) are \(1\bmod4\).

There is an exact test with two gcds. Put \(a=\gcd(C,l^2)\), \(b=\gcd(C,X^2)\). Then
\[
       \boxed{C=G^2 a b.} \tag{1}
\]
Indeed \((gh+yz)(gh-yz)=D^2 x^2\) gives
\[
       C(G^2 C-2yz)=G^2 l^2 X^2.
\]
So \(C\mid G^2ab\) by expanding the two Bézout expressions for \(a,b\). Conversely \(G^2ab\) divides all of \(CD^2,Cx^2,2Cyz\). The last divisibility follows from \(2Cyz=G^2(C^2-l^2 X^2)\). The gcd of \(D^2,x^2,2yz\) is one since any common prime is odd and forces all three edges divisible. This proves (1). The Lean proof builds the Bézout identity directly from primitivity and oddness.

Alternatively reduce the two positive cosines to lowest terms,
\[
 c=C/l^2=P/q,\qquad v=X^2/C=R/s_0.
\]
Then \(q=l^2/a,\ s_0=C/b\), so (1) is the [complementary product](cuboid_companion_sieve.md#a-separate-direct-sieve-that-requires-no-successful-rotations) \(q s_0=D^2\). Also \(PR=x^2\). Thus **each** of \(\gcd(P,s_0),\gcd(R,q)\) must separately be square. For instance at a prime dividing \(P,s_0\), both \(R,q\) are units, so both nonzero valuations are even. The Lean result cross_square proves this implication directly. The signed-sum scan needs only (1).

## Why the cubic bound applies to every pair

Write \(M=m/d,\ N=n/d\). For integers \(i,j\) with \(j\) possibly negative, the earlier divisibility by 24 gives
\[
 K+XF=24iN^2,\qquad K-XF=24jM^2 .
\]
Multiplying gives
\[
 C^2-X^2 l^2=(MN)^2\,576ij,\qquad l=dMN .
\]
It follows that \(MN\mid C\), hence \(MN\mid a\). This divisibility needs only integer numerators, since 24 plays no essential role. From (1),
\[
     G^2 MN\le C< l^2=mn\,MN.
\]
This proves the stated bound. In the four-factor notation one can sharpen \(G^2<mn\) to \(G^2\le P<q=B_k B_h\) with \(k,h\) the complementary directions, since \(P=C/a\). The [exact cosine denominators](cuboid_rotation_ranks.md#exact-denominator-restrictions) identify this \(q\), and the arithmetic proof above already gives \(q\mid mn\).

The same valuation table gives \(G=\gcd(B_i,B_j)\) for the chosen pair \(i,j\). At \(p^e\parallel D\) the four exponents of the \(B\)'s are \(0,0,w,2e-w\) in some order with \(0\le w\le e\). The denominator roots have corresponding exponents \(e,e,e-w,0\). Only the pair taking the last two entries has a positive common exponent, and then it is \(w\). Thus each of the six factors must satisfy \(D/\gcd(B_i,B_j)>3\cdot10^9\). In particular a small value of one denominator root alone does not imply that this scan reached its partners.

## Exhaustive calculation

For each split \(5\le l\le3\cdot10^9\), generate all positive ordered legs of the circles of radii \(l\) and \(l^2\). At a split prime power \(p^e\parallel l\) with \(p=\pi\bar\pi\), the choices at radius \(l^j\) are \(p^{je-k}\pi^{2k}\) and their conjugates for \(0\le k\le je\). This is precisely the list of Gaussian norm allocations. The program retains one representative up to units and conjugation for each product and uses both leg orders. The axis is retained during multiplication and discarded at the end. This includes nonprimitive points. The two counts of positive ordered legs are \(\prod(2e+1)-1\) and \(\prod(4e+1)-1\). The time through a variable lcm bound \(L\) is \(O_\epsilon(L^{1+\epsilon})\) for every \(\epsilon>0\) by the divisor bound, allowing for bit costs. Taking \(L=H^2\) gives no improvement in the exponent for the earlier two-root region.

For each \(X,C\) pass the interval and nondegeneracy tests, test \(C^2-X^4=K^2\) using two tables of quadratic residues and an exact integer square root, then test whether \(C/(ab)\) is an integer square. These are necessary tests. No appeal to their sufficiency was needed. The search uses 64-bit signed Gaussian coordinates with 128-bit intermediates and unsigned 128-bit squares. At the limit \(l^2\le9\cdot10^{18}<2^{63}\), and \(l^4<2^{126}\). Integer comparisons correct the floating root estimates in both directions. The executable rejects larger limits.

| Cumulative lcm limit | Eligible radii | Ordered leg combinations | Inner squares after exclusions | Integer ratios | Square ratios |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 1,073 | 248,704 | 84 | 2 | 0 |
| 100,000,000 | 7,618,315 | 23,682,504,360 | 505,253 | 3 | 0 |
| 1,000,000,000 | 71,838,468 | 367,032,514,440 | 4,696,173 | 3 | 0 |
| 3,000,000,000 | 210,032,062 | 1,341,049,667,624 | 13,652,288 | 3 | 0 |

The three disjoint production ranges took about 386 seconds in total on 40 CPU threads of the Z840, with peak memory about 2.84 GiB. This counts pairs of legs, not distinct boxes. In particular the three integer ratios are not three nearly perfect cuboids.

| \(l\) | \(X\) | \(C\) | \(K\) | \(C/(ab)\) | \(\gcd(P,s_0),\gcd(R,q)\) |
|---:|---:|---:|---:|---:|---:|
| 481 | 360 | 223236 | 181764 | 53 | 53, 1 |
| 3145 | 336 | 169065 | 125847 | 13 | 13, 1 |
| 157441 | 73920 | 6185163600 | 2898126000 | 22313 | 22313, 1 |

The audit independently counts all radii and Cartesian pairs using a prime-count sieve in the two odd residue classes modulo four and a recursion over increasing prime factors. It does not construct the Gaussian circles for that count. It also recomputes each recorded ratio using the denominators of exact fractions. Through 10,000 an independent enumeration by integer square roots and pairwise circle multiplication agrees on all seven counts and both integer hits. The small C++ run used the undefined-behavior sanitizer. The aggregate count check cannot detect every possible implementation error. The large execution is outside Lean.

~~~sh
lake build
cd research
g++ -O3 -march=native -std=c++17 -fopenmp cuboid_lcm.cpp -o cuboid_lcm
export OMP_NUM_THREADS=40
./cuboid_lcm 5 100000000 > lcm100m.txt
./cuboid_lcm 100000001 1000000000 > lcm1b.txt
./cuboid_lcm 1000000001 3000000000 > lcm3b.txt
python cuboid_lcm_audit.py lcm100m.txt lcm1b.txt lcm3b.txt
g++ -std=c++17 -O1 -fopenmp -fsanitize=undefined -fno-sanitize-recover=all cuboid_lcm.cpp -o check_lcm
OMP_NUM_THREADS=4 ./check_lcm 5 10000 > lcm_small.txt
python cuboid_lcm_audit.py lcm_small.txt
~~~

The [Lean file](../CuboidLcm.lean) checks the exact scale, the shared factor, the cubic inequality and the separate square cancellations. It builds on the [pair identities](../CuboidDirectPair.lean). The earlier signed-sum denominator theorem, the Gaussian enumeration argument and the link to the four factors use written mathematical inputs. None of these results gives a small upper bound on the minimum lcm. The next [linked elliptic-curve test](cuboid_row_ranks.md) works at arbitrary body size for a fixed ratio.
