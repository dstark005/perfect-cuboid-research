# A compulsory square-class mismatch and an integer sieve for all scales

16 December 2026 · [Lean identities](../../../../CuboidCosineSieve.lean) · [Z840 record](../../../../research/cuboid_cosine_receipt.txt) · [Direct integer code](../../../../research/cuboid_cosine_direct.cpp) · [Final checks](../../../../research/cuboid_cosine_audit.py) · [Auxiliary rank argument](../../../../research/cuboid_cosine_ranks.md)

**Result for review.** For every primitive perfect cuboid there must be an edge whose reduced ratio \(A/B=x/D\) has a square class different from the one supplied by the degenerate configuration. At least one such difference has an odd prime in it. The direct computation below eliminates **every different class for every \(B\le 40,000,000\)**, with no bound on the common scale \(\gcd(x,D)\). This applies even if all three of the earlier first-curve triples are independent. It uses no height conjecture and no rank calculation.

This does **not** eliminate every edge ratio in the interval. A row can still have the same square class as a flat configuration without being flat. At least one other row must then carry the mismatch. The previous [denominator comparison](../../../../research/cuboid_joint_ranks.md#4-joining-all-three-denominators) gave \(B_{\max}>38,167,789\). The lower limit now rises to \(B_{\max}>40,000,000\). The result also specifies which classes a small row can realize even when the other denominators are arbitrarily large. It gives no upper limit on the mismatched denominator.

An additional rank calculation reduces the previously remaining **3,568** ratios through \(B=100,000\) to **2,374** at every scale. Among 400 rows with a certified lower bound of three on the first ambient rank, 261 remain. These figures include separate elliptic-curve and computational inputs detailed in the companion note.

## 1. A class on each edge which the three edges cannot all share with the flat case

Use positive primitive edges \(x,y,z\), body \(D\), and opposite faces \(f,g,k\), so \(g^2=x^2+z^2=D^2-y^2\) and \(k^2=x^2+y^2=D^2-z^2\). Put
\[
 w=\gcd(x,D),\quad x=wA,\quad D=wB,\quad R=A/B,\quad
 c=(gk+yz)/D^2,\qquad v=(gk-yz)/D^2 .
\]
Then \(0<v<R<c<1\). The product is \(cv=R^2\). The identities
\[
 1-c^2=((yk-zg)/D^2)^2,\quad 1-v^2=((yk+zg)/D^2)^2,\qquad
 (1\pm c)(1\pm v)=((g\pm k)/D)^2
\]
give a common square class \(m=[c]=[v]\) and a common class \(d=[1+c]=[1-c]=[1+v]=[1-v]\). Here brackets denote square classes, represented by positive squarefree integers for positive arguments. Equality of two edges is impossible by the face equation. The triangle with legs \(2c,1-c^2\) and hypotenuse \(1+c^2\) has area class \(m\). Consequently \(m\ne1,2\), since neither 1 nor 2 is a congruent number. One can also check those two ranks using the empty Monsky matrices and the rational torsion theorem in the companion note.

The [prior class identity](../../../../research/cuboid_twin_ranks.md#2-three-square-classes-on-the-first-curve) gives
\[
 m=[\gcd(xD,y)\gcd(xD,z)\epsilon_x],
\]
where \(\epsilon_x=2\) for the edge of greatest 2-adic valuation and 1 for the other two. This follows by factoring the two pairs of hypotenuse sums in §2. No prime divides three of \(x,y,z,D\). In particular \(m\mid AB\), since a prime dividing both \(x,D\) divides neither other edge. The odd primes in \(d\) are exactly those in \(\gcd(m,B)\). At a prime outside \(B\) at least one of \(c,v\) is integral and one of its two shifts is a unit at an odd prime. At a prime of \(B\) one of \(c,v\) has a pole, so its shift has the same valuation. At 2 the two cosines are units if \(x\) is odd and are even otherwise. In the first case one shift has valuation one. Thus
\[
 d=(1+(A\bmod 2))\gcd(m,B).
\]
Write \(m_0=[AB]\), the class at \(c=v=R\). Multiplying the three gcd identities gives \([m_xm_ym_z]=[2]\), since all six pairwise gcds occur twice. The three flat classes multiply to \([xyzD]\). The integer right triangle with legs \(xD,yz\) and hypotenuse \(gk\) has area \(xyzD/2\), excluding both \([xyzD]=[2]\) and \([xyzD]=[1]\). Hence **at least one \(m/m_0\) is neither a square nor twice a square**.

There is also a useful simultaneous consequence. Set \(u_i=\gcd(i,D)\) on each row and \(W=D/(u_xu_yu_z)\). Then \([\gcd(m,B)]=[u_yu_z]\), and consequently
\[
                     [B/\gcd(m,B)]=[W]
\]
on every row. The pairwise coprimality of the three scales justifies the restriction to primes of \(B\). If \(W\) is nonsquare, **all three** denominators must exceed forty million. If any denominator is at most forty million, the computation forces \(W\) to be square.

## 2. An explicit pair on a fourth elliptic curve

The two new rational numbers
\[
             u=\frac{D+k}{x+g}>1,\qquad b=\frac{k-D}{x+g}\in(-1,0)
\]
satisfy \(ub+1=R(u-b)\), hence \(b=(Au-B)/(Bu+A)\). For the bounds use \(D>g,\ k>x,\ D-k<z<g\). Both \(u(u^2-1)\) and \(b(b^2-1)\) have class \(m\). In particular they give points with abscissas \(mu,mb\) on \(Y^2=X^3-m^2X\). Here is a direct proof avoiding any assumption about generators, division of rational points or the reduction of a group law.

Write \(C=gk+yz,\ H=(D+g)(x+k)\). The identities
\[
\begin{aligned}
 ((D+g)(D+k)+yz)^2&=2(D+g)(D+k)(D^2+C),\\
 ((x+g)(x+k)+yz)^2&=2(x+g)(x+k)(x^2+C),\\
 (D^2+C)(x^2+C)&=C(g+k)^2
\end{aligned}
\]
give \([H(D+k)(x+g)]=m\). Furthermore
\[
\begin{aligned}
 H\big((D+k)^2-(x+g)^2\big)&=y^2(D+g+x+k)^2,\\
 H\big((k-D)^2-(x+g)^2\big)&=-(H-y^2)^2.
\end{aligned}
\]
All factors used for the class comparison are nonzero. Now use \((D-k)(D+k)=z^2\). This proves the assertion and identifies the first abscissa class \([mu]=[H]\) with the older half-point class. These formulas connect the cosines, elliptic halves and Gaussian rotation directly.

## 3. Eight integer linear forms and the exact common scale

Write \(u=s/t\) in lowest positive terms. Let
\[
 S=As-Bt,\quad T=Bs+At,\quad e=\gcd(S,T),\quad M=A^2+B^2,\quad N=s^2+t^2.
\]
The primitive pairs \((s,t),(S/e,T/e)\) have ordered ratios \(u,b\). Their four forms are \(L(P,Q)=(P,Q,P+Q,P-Q)\). The products in each block have class \(m\), since clearing the quotient multiplies by a fourth power. Their sign patterns are \(++++\) and \(-++-\). The inverse rotation gives \(AS+BT=Ms,\ AT-BS=Mt\), hence **\(e\mid M\)**. Before dividing out \(e\), the four forms in the second block all acquire the *same* additional square class \([e]\). Enforcing one value of this class across all residue fields is important.

There is an exact link back to the original Gaussian cofactor work. The identities checked in Lean are
\[
 N(x+g)=2wtT,\quad N(D+k)=2wsT,\quad
 N(D-k)=-2wtS,\quad N(g-x)=-2wsS.
\]
The gcd of the four products after removing \(2w\) is \(e\), by coprimality. The gcd of the four original length combinations divides 2, since any common prime of \(x,D\) divides neither \(g\) nor \(k\). Therefore
\[
     s^2+t^2=\lambda we,\qquad (S/e)^2+(T/e)^2=\lambda w M/e,\qquad
     \lambda\in\{1,2\}.
\]
Here \(\lambda=2/\gcd(x+g,D+k,D-k,g-x)\). The proof uses the gcd of the *four* lengths \(x,D,g,k\), not pairwise coprimality. This norm constraint is stronger than the tests used in the direct run. It keeps the three unknown row scales tied to one body.

## 4. How the direct program covers all possibilities

The [integer program](../../../../research/cuboid_cosine_direct.cpp) enumerates coprime opposite-parity Euclid parameters and both orders of the legs, since \(B^2-A^2=(f/w)^2\) is a square. It tries every squarefree \(m\mid AB\) except \(1,2,m_0\). No cutoff is imposed on \(w\), \(s,t\), \(S,T\), or any unknown edge.

* At an odd prime of \(A\) at least one cosine vanishes, forcing \(d\) locally square. At a prime of \(B\) a pole forces \(m/d\) locally square. The latter test uses \((1+(A\bmod2))\gcd(m,A)\) as a unit representative.
* Away from \(2AB\), reduce \(c,v\) and check the two common characters on those numbers and on their four shifts, allowing zeros of shifts. If one has a pole, the other vanishes. The shifts then force \(d,m,-1\) all to be squares locally. The program includes this case. It uses odd primes through 101 here.
* At each odd prime dividing \(m\), just one of the first four forms has odd valuation, since in a primitive pair no two have an odd common prime. Try all four positions. At a prime of \(B\) the rotation is scalar modulo that prime, so the position is unchanged in the second block. At a prime of \(A\) it swaps positions \(1,2\) and \(3,4\). These primes do not divide \(e\). No other odd prime occurs to odd valuation in either primitive block.
* At 2, if \(m\) is odd the odd-valuation positions are either empty or both final forms. If \(m\) is even exactly one position has odd valuation. This follows by considering opposite parity or two odd coordinates, in which case one sum or difference has valuation one. For odd \(A\), \(M\) has valuation one. In that case \(e\) is even precisely when \(s,t\) are both odd, and the reduced second pair has the other parity pattern. For even \(A\) the program allows all pairs of the listed patterns.
* For every squarefree representative of \(e\mid M\), check the resulting eight signs at every odd prime through 997 away from \(BmM\). Enumerate all \(p+1\) projective pairs including infinity. A zero form allows either character. A change of projective representative changes all eight characters together. The normalized rotation uses \(A/B\), so the second block also receives the character of \(B\). The two negative signs contribute only when \(-1\) is a nonsquare. Every row actually realized by a box passes these necessary tests.

This proof of coverage does not need the previous elliptic-curve rank calculations. The [separate Python route](../../../../research/cuboid_cosine_halves.py) followed by [the common scale test](../../../../research/cuboid_cosine_eight.py) uses the two elliptic points and their descent classes. It gave the same zero for the first million. All 98 archived two-face controls, where the opposite face is deliberately missing, passed both methods. [Direct substitution](../../../../research/cuboid_cosine_audit.py) verified the norm equations on all 196 orderings, including 32 with \(w>1\). These controls exercise the steps that do not need the missing face.

## 5. Z840 results

| Denominator interval | Reduced ratios | Alternative classes | After initial local tests | After eight forms | After last prime |
|---|---:|---:|---:|---:|---:|
| \(1\) through \(10^6\) | 318,278 | 21,104,245 | 76,050 | 0 | 0 |
| \(10^6<B\le10^7\) | 2,864,880 | 281,519,360 | 951,217 | 2 | 0 |
| \(10^7<B\le4\cdot10^7\) | 9,549,212 | 1,170,391,314 | 3,740,493 | 3 | 0 |
| **Total** | **12,732,370** | **1,473,014,919** | **4,767,760** | **5** | **0** |

The two [earlier exceptions](../../../../research/cuboid_cosine_direct_10000000.txt) and one of the [three larger exceptions](../../../../research/cuboid_cosine_direct_40000000.txt) have short independent certificates. At an odd prime \(p\mid A^2+B^2\), one has \(cv=-1\bmod p\) when both are units. Then \((1+c)(1-v)=(1+c)^2/c\). Its class is trivial. If \(c=-1\), it too is square as \(p\equiv1\bmod4\). The pole case already forces \(m\) square. Thus \(m\) must be a square modulo \(p\).

| \(A\) | \(B\) | \(m\) | Prime divisor \(p\) of \(M\) | \(m^{(p-1)/2}\bmod p\) |
|---:|---:|---:|---:|---:|
| 1,018,680 | 1,034,809 | 3,104,427 | 6,337 | 6,336 |
| 6,074,068 | 9,253,157 | 2,655,656,059 | 5,801 | 5,800 |
| 18,370,200 | 32,082,409 | 962,472,270 | 7,121 | 7,120 |

The [audit](../../../../research/cuboid_cosine_audit.py) checks the first two certificates including a loop over every nonsquare unit. The [exception verifier](../../../../research/cuboid_cosine_exception.py) checks the final interval independently with raw integer forms. For \((15,452,472,15,494,497,650,768,874)\) the last possible allocations disappear at 1,049. For \((1,615,068,27,880,693,2,425,620,291)\) they disappear by 13 using the following prime-power refinement. These are cumulative tests with fixed global allocations, not separate assertions of insolubility at that last prime alone.

**Simple prime factors.** If an odd \(p\) divides \(AB\) exactly once and does not divide \(m\), no one of the eight forms can vanish modulo \(p\). The rotation is invertible and permutes the four lines modulo \(p\). If a form vanishes, its paired form therefore vanishes too. Both valuations are even since \(p\nmid me\), so both vanish modulo \(p^2\). In the rotation of the coordinate pair, or of the sum and difference pair, this forces the coefficient divisible by \(p\) to be divisible by \(p^2\). The complementary form is a unit because the pair is primitive and \(p\) is odd. See the Lean lemmas pair_rotation and simple_coefficient.

The three runs took 11.39, 115.27 and 837.60 seconds with 24, 32 and 32 CPU workers. An [independent Möbius count](../../../../research/cuboid_cosine_counts.py) confirmed all three ratio totals. Overall, the reduction before the final tests was about \(2.95\cdot10^8\) in **class assignments**, or \(2.55\cdot10^6\) in **distinct rows capable of carrying a mismatch**. These are measurements in this interval only.

The largest interval ran at about 11,400 reduced rows per second, down from about 24,850 in the preceding interval. A 30-day budget at the last rate corresponds to about \(3.0\cdot10^{10}\) comparable rows. Arithmetic size, numbers of prime factors and the implementation's explicit limits prevent interpreting this as a demonstrated upper range. The prior [global ceiling](../../../../research/cuboid_explicit_cutoff.md) remains conditional and has six nested powers of two. A [Chinese remainder construction](../../../../research/cuboid_cosine_crt.md) explains why checking a fixed list of primes alone cannot finish. The [individual characters and common scales](../../../../research/cuboid_cosine_characters.md) give restrictions at primes that vary with the input.

## 6. Reproduction and scope

Run the Lean build at the repository root. Run the remaining commands where the scripts and archived tables are together, normally in research. The first direct run preceded the addition of the optional lower endpoint, whose default is zero. The programs use assertions, so leave them enabled.

~~~sh
lake build
cd research
g++ -O3 -std=c++20 -fopenmp -Wall -Wextra cuboid_cosine_direct.cpp -o cosine_direct
./cosine_direct 1000000 24 > cuboid_cosine_direct_1000000.txt
./cosine_direct 10000000 32 1000000 > cuboid_cosine_direct_10000000.txt
./cosine_direct 40000000 32 10000000 > cuboid_cosine_direct_40000000.txt
python cuboid_cosine_exception.py cuboid_cosine_direct_40000000.txt 3000
python cuboid_cosine_counts.py
python cuboid_cosine_audit.py
python cuboid_cosine_characters.py
python cuboid_cosine_crt.py
python cuboid_cosine_full.py 1000000
python cuboid_cosine_eight.py 1000000
~~~

The 29 Lean declarations cover the cosine identities, explicit rational construction, rotation, determinant and scale identities, the simple-coefficient implication, the square-class product implication in an abstract group, and selected auxiliary rank steps. The integer enumeration, classical impossibility of areas 1 and 2, valuation arguments, group-law inputs and rank bounds are outside that formal check. A successful build is not a formal proof of the search or nonexistence.
