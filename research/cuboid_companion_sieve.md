# Can a larger perfect cuboid be forced?

**Latest forcing result.** The [shared square classes and rational-half criterion](cuboid_rotation_forcing.md) give one precise target for an increasing direction. They also show why iterating additions of the known curve points and checking the same square classes locally at all primes leave a gap.

15 December 2026 · [Lean](../CuboidCompanionSieve.lean) · [Z840 checks](cuboid_companion_receipt.txt)

**Follow-up.** The [four-coordinate rotation law](cuboid_rotation_walk.md) proves that a failed first move cannot be repaired by any sequence avoiding that same direction. The two-step detour is therefore closed. It also gives an exact reformulation using the square denominators of the signed sums.

**Open.** Under a common upper bound, it suffices to prove that every primitive perfect cuboid has two successful rotations. The original implication stands. Even a proof that every such box has **one successful increasing direction** would suffice. Neither existence statement follows from the computations here. The [cutoff](cuboid_explicit_cutoff.md) still depends on the stated height and geometric inputs. The arguments about primes and the two finite computations below do not use that cutoff.

## A restriction on all four transformations

Take signed edges \(x,y,z\), opposite faces \(f,g,h\) and body \(D\). Set
\[
 T=\pm xf\pm yg\pm zh,\qquad R_T=D^4+4T^2.
\]
There are four signs up to simultaneous reversal. Success means that \(R_T\) is an integer square. By the [rotation argument](cuboid_rotations.md), the four contents \(g_T>0\) have product \(D^4\), the signed sums are nonzero, and a success gives a nondegenerate primitive box of body \(D\sqrt{R_T}/g_T\). At most one content exceeds \(D^2\). Choose **any three** having \(g_T\le D^2\). A success among these three strictly increases the body.

**Theorem. Every three of the four \(R_T\) have gcd one.** This is a joint gcd. Two terms can have a common factor. The Lean theorem `no_prime_three` proves the integer statement from the signed sphere and three row equations, primitive edges and odd body. Independent sign changes put the omitted class at \(+++\). Oddness follows by considering the face and body equations modulo four.

* At 2 each \(R_T\) is odd. At an odd prime of \(D\), three vanishing radicands would make the three linear forms \(-xf+yg+zh,xf-yg+zh,xf+yg-zh\) zero. Adding them in pairs gives \(xf=yg=zh=0\) in the residue field. Each row has norm zero, so every edge vanishes, contradicting primitivity.
* Away from \(2D\), divide the lengths by \(D\). Let \(X,Y,Z\) be the resulting squared edges and \(a,b,c\) the products of each normalized edge and face. We have \(X+Y+Z=1,\ a^2=X(1-X)\), and its cyclic versions. Three vanishing tests give \(c(b-a)=b(c-a)=a(c-b)=0\) by subtraction.
* If any product vanishes, two vanish. The two corresponding squared edges belong to \(\{0,1\}\). The third product has square 0 or \(-2\), so a vanishing test requires characteristic 7. There \(1+4t^2\) never vanishes.
* Otherwise \(a=b=c\), so \(X=Y=Z\) since \((X-Y)Z=0\) and its permutations. Now \(3X=1\) and \(1+4X(1-X)=0\) force characteristic 17. But \(3x^2=1\) is impossible there.

### What would force a success

For each positive \(R_i\) write \(R_i=d_i s_i^2\) with \(d_i\) squarefree. At a hypothetical largest primitive perfect cuboid, all three increasing directions have \(d_i>1\). The theorem shows that no prime can divide all three \(d_i\). In particular they cannot all be equal.

Consequently it is sufficient to show that **the three square roots in some increasing triple lie in a single quadratic field**. Indeed, a positive rational integer with square root in \(\mathbb Q(\sqrt d)\) is a square or \(d\) times a rational square. Expand \((u+v\sqrt d)^2\) to see \(uv=0\). With \(d>1\) squarefree, three nonsquares in this field would all have a common prime divisor. More generally, one common prime for the nonsquares in that triple suffices. Lean checks the common-divisor implication and a conditional maximum argument in `one_of_three` and `forcing_route`. The shared-field assertion is **an open sufficient condition**. A single quadratic field for all four would force two successes.

There is an exact split of the remaining obstruction for a chosen increasing triple. Put a mark in column \(i\) at each prime occurring to odd exponent in \(R_i\). Each row has at most two marks. If all three columns are nonempty, either a prime marks exactly one column, or every mark occurs in a pair. In the second case the product of the three radicands is square and their squarefree parts are
\[
             d_1=u v,\qquad d_2=u w,\qquad d_3=v w
\]
for pairwise coprime squarefree \(u,v,w\) with at least two of them greater than one. These are the products of the primes in the three possible pairs of columns. For primes outside \(2D\), a shared mark must divide
\[
 xyzfgh\,(x^2-y^2)(y^2-z^2)(z^2-x^2).
\]
Indeed equal signed-sum squares imply either a zero row product or equality up to sign of two row products. The identity \((yg)^2-(zh)^2=x^2(y^2-z^2)\) proves the claim. A global proof has to handle the primes marking a single column too. A restriction on shared primes alone leaves the first case untouched.

### Four independent local obstructions

Order the signs \(+++,\ ++-,\ +-+,\ -++\). The following data satisfy the four cuboid equations modulo \(p^2\), with all seven lengths units. Each row has a different single radicand divisible by \(p\), to exponent exactly one.

| \(p\) | Signed edges | Opposite faces | Body | Four radicands modulo \(p^2\) |
|---:|---|---|---:|---|
| 53 | 48, 41, −37 | 616, 2699, 2001 | 1273 | 515, **477**, 1097, 631 |
| 89 | 72, 55, 46 | 588, 3802, 6820 | 5163 | 2538, 7867, 3668, **4717** |
| 109 | 103, 79, 68 | 3557, 382, 428 | 4797 | 5707, 1235, **109**, 1588 |
| 181 | 137, 119, 111 | 4313, 20599, 32748 | 22626 | **23168**, 4889, 32224, 31363 |

Keep the edges fixed and lift the faces and body by Hensel's lemma. These give genuine local points. The four residue prescriptions can be combined at every finite precision by the Chinese remainder theorem. Any rational box realizing them simultaneously would have **four independent square classes** since the parity matrix contains a permutation matrix. This argument neither constructs such a box nor implies that these four neighborhoods contain a global point. Already at 89 and 181 each unmarked entry is a nonsquare unit, so any triple would need two independent local classes at one of these places. A proof of a common quadratic field needs genuine global input.

## What a successful rotation costs

Suppose \(n^2=D^4+4T^2\), \(n>0\), and use \(T>0\) by reversal. Set \(U=n+2T,\ V=n-2T\). Then \(UV=D^4,\ U-V=4T\).

For a body prime \(p^e\parallel D\), use the minimum \(t\) from the [content calculation](cuboid_rotations.md#exact-product-of-the-four-scale-factors) with \(0\le t\le2e\). In \(D^2+2iT\) one split valuation is \(2t\) when \(t<2e\), and at least \(4e\) when \(t=2e\). Thus \(v_p(T)=2t\) for \(t<e\), and \(v_p(T)\ge2e\) otherwise. Since the valuations of \(U,V\) sum to \(4e\), their minimum is \(2\min(t,e)\). No other prime divides their gcd. Write
\[
 h=\prod p^{\min(t,e)},\quad C=\prod p^{\max(t-e,0)}.
\]
The gcd is \(h^2\) and \(C\mid h\). Removing the gcd leaves coprime factors with fourth-power product. Consequently
\[
 U=h^2a^4,\quad V=h^2b^4,\quad D=hab,\quad
 \frac{T}{D^2}=\frac{a^4-b^4}{4a^2b^2},\quad (a,b)=1.
\]
All primes of \(a,b\) are \(1\bmod4\). Cauchy–Schwarz gives \(T\le\sqrt2D^2\), hence \(1<a/b<1+\sqrt2\). Conversely a match to this ratio certifies the square. For \(k=(a^4+b^4)/2\), the transformed primitive body is \(D'=Dk/C^2\), since \(g_T=h^2 C^2\). If \(D'\le D\), then
\[
                  (ab)^2<k\le C^2,\qquad (ab)^2<D.
\]
In particular the one possible success at a largest point would require \(ab<\sqrt D\). Every prime of \(C\) divides \(k\). In fact \(p\mid C\) means \(t>e\) and hence \(v_p(n)=t+e\) by the two split valuations of \(D^2+2iT\) (at \(t=2e\) the valuation at the highly divisible prime is **at least** \(4e\), so the conclusion there is \(v_p(n)\ge3e\)). Thus \(p\mid k\) and \(a/b\) has order 8 modulo \(p\). All primes of \(C\) are \(1\bmod8\). A success with no such supporting prime must increase height.

## Pair sieve and its logical direction

For a prime \(p\equiv3\bmod4\), the body is invertible. Generate the local squared edges \(X,Y,Z\) as above, keeping each \(X\) and \(1-X\) square, and \(X+Y+Z=1\). For each row try the two signs of \(\sqrt{X(1-X)}\). Store pairs of signed sums differing in a single row, with independent whole-sum reversals. Any two distinct sign classes have such representatives. Filter by the possible ratio values \((r^2-r^{-2})/4\). At 7 and 19 success forces the signed sum zero, as verified in Lean. Therefore \(a\equiv\pm b\) at both primes. Since both are \(1\bmod4\), just four progressions modulo 532 are needed for the smaller number.

Distinct sign classes give distinct absolute sums. Equality would force either a zero edge-face product or \(y^2=z^2\) up to permutation by the difference identity above. Equal positive edges give a face equal to an integer times \(\sqrt2\). The ratio formula is strictly increasing in \(r>1\). Thus the two reduced ratios must be distinct.

The [C++ sieve](cuboid_companion_sieve.cpp) counts the raw ratios by Möbius inversion, projects each ratio against all 40 local tables, then intersects bitsets of compatible partners. The local tests include residues with vanishing coordinates. The two whole-sum signs are allowed to vary at different primes, which can only enlarge the set retained.

| Stage, both numerators at most 5,000,000 | Count |
|---|---:|
| Input ratios | 46,590,044,000 |
| Unordered pairs of distinct ratios | 1,085,316,099,937,672,978,000 |
| Ratios passing the individual restrictions at 7 and 19 | 1,725,505,140 |
| Ratios in every pair projection | 3,205,592 |
| Unordered pairs of projected ratios | 5,137,908,432,436 |
| Four joint tests | 1,148,974,738 |
| Eight joint tests | 283,545 |
| Twelve joint tests | 52 |
| All 40 joint tests | 0 |

This excludes two simultaneous successes with both reduced numerators in range, irrespective of \(D\). **It cannot exclude a box with no successes.** The count of pairs is a comparison to a naive cross product and does not measure speedup against the best body search.

### Why a fixed set of primes cannot complete this pair sieve

For \(K=(\prod_{p\le419}p)^3\), take \(a_j=1+j^2K^2,\ b_j=1+(j-1)^2K^2\) for \(j=5,7\). All primes in these numbers are split since they divide a primitive sum of squares. Any common prime of \(a_j,b_j\) divides \(2j-1\), which divides a power of \(K\), impossible. Both ratios are in the required real window. The numerators have 1,015 decimal digits, far below the tower cutoff. Their values \(t_j=(a_j^4-b_j^4)/(4a_j^2 b_j^2)\) reduce to zero at every selected prime. The [audit](cuboid_companion_audit.py) checks \(t_5,t_7\equiv264,228\bmod487\). All four \(1\pm t_5\pm t_7\) are nonsquares there. But every pair from a rational box requires both \(1\pm(t_5-t_7)\) or both \(1\pm(t_5+t_7)\) to be squares by the shared row. This is a false positive for all 40 primes.

In fact there are nondegenerate local lifts for the prescribed pair at **every power** of each prime up to 419. Put \(A=t_5-t_7,\ B=t_5+t_7\). At these primes \(v_p(A)=6+v_p(4),\ v_p(B)=6+v_p(22)\), either by expansion in \(K^2\) or the exact audit. Choose roots near 1 and set
\[
 x=(\sqrt{1+A}-\sqrt{1-A})/2,\quad
 f=(\sqrt{1+A}+\sqrt{1-A})/2,\quad
 c=(B/2)\sqrt{1+(2x^2/B)^2},\quad d=x^2/c.
\]
Here \(2xf=A,\ x^2+f^2=1,\ cd=x^2\). Since \(f\) is a unit, \(v_p(x)=v_p(A)-v_p(2)\). The valuations give \(v_p(c),v_p(d)\ge5\), so every square root used near 1 exists, also at 2. Define
\[
 L=\sqrt{1+c},\ H=\sqrt{1-c},\ J=\sqrt{1+d},\ P=\sqrt{1-d},
 \quad y=(LP-HJ)/2,\quad z=(LP+HJ)/2,
 \quad g=(LJ+HP)/2,\quad h=(LJ-HP)/2 .
\]
Expansion gives \(y^2+g^2=z^2+h^2=1,\ y^2+z^2=1-x^2\) and \(yg+zh=cPJ=B/2\), choosing \(PJ=B/(2c)\) near 1. To check nondegeneracy, if \(y=0\) or \(z=0\), then \(c=d\); if \(g=0\) or \(h=0\), then \(c=-d\). Either gives \(x^2=\pm c\). The valuations above give \(v_p(x^2)>v_p(c)\), ruling out both. The signed sums are \(t_5,t_7\) and both success tests have rational square roots by construction. The formulas also work over the reals with positive square roots since \(0<A<1/4,\ 0<B<1\). The same construction works for any finite prime set upon including 2, 3, 5, 7, 11, 13 in the product. The specific obstruction at 487 is for the displayed \(K\).

### How many false positives can pass the 40 prime tests?

In the preceding construction replace \(K\) by \(K(1+487j)\) for \(0\le j<10^{100}\). Every prime used in the tables still sees two zeros, and the obstruction at 487 stays unchanged. Both ratios remain reduced by the same gcd argument. The function \((1+25s)/(1+16s)\) is strictly increasing in \(s>0\), and it exceeds \((1+49s)/(1+36s)\) for \(s>1\), so these are distinct unordered pairs. Both numerators have fewer than 1,225 digits from the bound on \(K\). Thus at least \(10^{100}\) false pairs pass **all 40** tables far below the conditional cutoff. Adding 487 removes this particular example. This count concerns the tables, not all conceivable sieves or actual perfect boxes.

## A separate direct sieve that requires no successful rotations

Take an odd edge \(x\), one even edge \(y\), the third edge \(z\) and opposite faces \(f,g,h\). Reduce
\[
 \frac{fg+xy}{D^2}=\frac{P}{q},\qquad
 \frac{fg-xy}{D^2}=\frac{R}{s}.
\]
The numerators are positive because \((fg+xy)(fg-xy)=D^2 z^2\). Both fractions are strictly below 1 by the two norm identities in Lean and unequal edge lengths. Both reduced numerators are even. Their complementary sines are rational and have the same denominators by the norm identities.

**Exact cancellation.** If \(p^e\parallel D\), let \(u,v\) be the valuations of \(fg\pm xy\), \(w=v_p(z)\). Then \(u+v=2e+2w\). If \(w>0\), both \(x,y\) are units by primitivity and the body equation, so the difference \(2xy\) is a unit. It follows that \(\min(u,2e)+\min(v,2e)=2e\) in both cases. Hence
\[
                  qs=D^2,\quad PR=z^2,\quad qs-PR=h^2.
\]
This is an elementary version of the Gaussian cancellation in [the earlier work](gaussian_block_coupling.md).

For the converse write \(P=2mn,\ q=m^2+n^2,\ R=2rs,\ s_{\rm den}=r^2+s^2\), using \(s_{\rm den}\) here for the second denominator. Use coprime opposite-parity Euclidean parameters, ordered \(m>n>0,\ r>s>0\). Given two distinct labels with all three products above square, recover
\[
 x=mr-ns,\quad y=|ms-nr|,\quad z=\sqrt{4mnrs}.
\]
The faces through \(z\) are \(mr+ns,ms+nr\). Distinct labels exclude \(y=0\). Lean checks the recovery equations. Thus eliminating every such pair would genuinely prove nonexistence.

The [divisor search](cuboid_divisor_join.cpp) takes a factored multiple \(M\) of candidate primitive bodies. For each \(q\mid M^2\), generate all primitive Gaussian integers of norm \(q\) by assigning each prime power entirely to one of two conjugates. Overall conjugation and units are redundant. Write \(q=\lambda u^2\) with \(\lambda\) squarefree and join only to labels with \(s_{\rm den}=\lambda v^2\). The candidate body is \(\lambda uv\). Matching \(mn\) and \(rs\) modulo rational squares is necessary. The code uses small-prime valuation parities and quadratic characters of the prime-free units to reject impossible matches. It uses the odd residue modulo 8 at 2. Every surviving match is checked by integer arithmetic. The character signature may admit extra pairs but cannot lose a square product.

For \(M=5\cdot13\cdot17\cdot29\cdot37\cdot41\cdot53\cdot61\cdot73\cdot89\cdot97\cdot101=10003628061488344205\), the search covers exactly the 4,096 divisors as possible primitive bodies. It groups 122,070,312 labels. The 7,450,580,474,853,516 unordered pairs reduce to 2,912,199,472,294 within buckets. The first signature leaves 12,211,565 pairs after the divisibility check. Only 119 have a square numerator product. None passes the remaining face equation. A second set of primes changes the intermediate counts and gives the same 119 and zero. These comparisons use deliberately unfiltered pairs as the baseline. They do not establish a speedup of that size over previous algorithms.

The general method permits every \(D\le B\) by taking a multiple of all eligible bodies. For \(M=\prod p^{e_p}\) the vertex count alone is \((\prod(4e_p+1)-1)/2\). Even one exponent of order \(\log B\) is beyond practical enumeration at the tower bound. No computed cap on all the necessary prime supports or exponents follows here.

### Size of the direct search

The twelve-prime run cut the naive pair count by a factor of about \(6.26\times10^{13}\) before the last face check. That counts pairs filtered, not seconds saved. The program still generated 122,070,312 labels. For a squarefree input with \(r\) distinct split primes it generates \((5^r-1)/2\) labels before matching. Each prime contributes one absent choice, two choices at exponent one and two at exponent two. Discard the all-absent entry and identify global conjugates.

The product of the first 40 split primes, through 421, is only 87 digits. Generalizing the same enumeration to that integer would require \(4,547,473,508,864,641,189,575,195,312\) labels. Even a hypothetical \(10^{12}\) labels per second would take about 144 million years before counting matching costs. The current executable has a smaller integer range. This is an operation count for its method, not a lower bound for a different algorithm. The structure of the enumeration itself must change for global computation.

## Reproduction and scope

~~~sh
lake build
cd research
g++ -std=c++17 -O3 -march=native -fopenmp cuboid_companion_sieve.cpp -o companions
g++ -std=c++17 -O3 -march=native -fopenmp cuboid_divisor_join.cpp -o djoin
export OMP_NUM_THREADS=24
./companions 5000000
./djoin 5 13 17 29 37 41 53 61 73 89 97 101
python cuboid_companion_audit.py
~~~

The full Z840 Lean build passed. Printed dependencies of the new theorems contain only the usual Lean axioms. The field calculation, integer prime obstruction, explicit conditional deductions, ratio factorization given the square gcd, small residue lemmas, and direct product and recovery identities are formalized. The Gaussian valuation argument providing the gcd, geometric inputs, passage from the field condition to the common-divisor hypothesis, local lift argument and search completeness are written mathematical arguments. The C++ searches are computational evidence with independent small checks and sanitizer runs, outside the Lean kernel. The next forcing target is to rule out an increasing triple with two or more independent nonsquare classes **for a global rational box**. More tests that exclude simultaneous successes alone cannot do that.
