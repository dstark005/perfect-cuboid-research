# The class 21 obstruction at every scale through a 250-billion-bit exponent

**Later improvement.** The [sharper cancellation bound](cuboid_cyclic_pairs.md) extends this exclusion through \(B=2^{1\,000\,000\,000\,000}\) using the same 500,000 indices.

16 December 2026 · [Global cover](cuboid_power_cover.md) · [Lean](../CuboidPowerCover.lean) · [Z840 record](cuboid_power_receipt.txt) · [C++](cuboid_power_21.cpp) · [Independent replay](cuboid_power_21_replay.py)

**Computer-assisted result for review.** No edge of a perfect cuboid can have cosine square class \(m=21\) and reduced denominator
\[
                  B\le2^{250\,000\,000\,000}.
\]
There is no restriction on the common scale \(\gcd(x,D)\), the numerator parity, or whether this is a mismatch. For this class alone the bound on the number of index pairs up to any \(B\le H\) is at most \((\log_2 H+1)/2\), including pairs rejected by the final square condition. This replaces a count in the denominator by a count in its bit length.

Both large-survivor constructions in the [earlier bound](cuboid_survivor_count.md) use 21. In particular all \(2^{599}\) or more distinct examples guaranteed below \(2^{86000}\) are simultaneously excluded as actual rows. The proof does not eliminate every member at arbitrary height, the entire second progression below \(U\), or any other square class.

## 1. A complete generator and a pair of indices

Use the [cosine identities](cuboid_cosine_sieve.md) on any designated edge \(x\). They give two distinct \(i=c,v\) in \((0,1)\), with \(cv=(A/B)^2\), \(21i\) square and \(1-i^2\) square. Each determines a point \(Q_i\) on
\[
              E:\ Y^2=X^3-441X,\qquad X(Q_i)=21/i.
\]
Indeed \((21/i)^3-441(21/i)=(21/i)^3(1-i^2)\) is square. In particular the abscissa is square. We prove that the points with square abscissa are doubles and that \(G=(-3,36)\) generates the free part of the group.

**Descent.** The three nonzero points of order two and infinity account for all torsion. At 5 and 11 the good reduction groups have orders 8 and 12, so [prime-to-characteristic torsion injection](https://math.mit.edu/classes/18.782/2023sp/LectureNotes24.pdf#page=7) gives this assertion prime by prime. The first [split descent coordinate](https://math.mit.edu/~poonen/f01/weakmw.pdf#page=9) is \([X]\), with values 1 at infinity and \([-1]\) at \((0,0)\). Away from 3 and 7, any positive or negative nonzero valuation of \(X\) is even by the curve equation, including at 2. Thus there are at most eight first classes, supported on \(-1,3,7\).

For an ordinary point with \(X=a^2/b^2\) in lowest terms, the product \((a^2+21b^2)(a^2-21b^2)\) is a square. Both factors are positive. If \(p=3\) or 7 divides \(a\), divide the product by \(p^2\). It reduces to the negative of a nonzero square at \(p\), impossible. Their common squarefree part divides \(42\), since the factors differ by \(42b^2\) and are coprime to \(b\). It can therefore only be 1 or 2. The latter contradicts \(a^2+21b^2=2w^2\bmod3\). Thus \(X,X+21,X-21\) are all squares and the point is a double by split descent. The three small residue contradictions are checked in Lean. No nonidentity torsion point has first class 1.

The first class alone now injects \(E(\mathbb Q)/2E(\mathbb Q)\) into a group of size eight. Full rational 2-torsion leaves rank at most one. \(G\) is nontorsion, giving equality. The separate Monsky calculation also gives pure 2-Selmer dimension one.

**Heights in bits.** Write \(h(r/s)=\log_2\max(|r|,|s|)\) in lowest terms. Use the [canonical height](https://math.mit.edu/classes/18.782/2023sp/LectureNotes25.pdf#page=11) in bits, normalized to one half the limiting logarithmic abscissa height. Replacing \(X\) by \(X/21\) does not affect that limit. For \(X/21=r/s\), the doubling rule on the normalized abscissa is
\[
             (r,s)\longmapsto ((r^2+s^2)^2,\ 4rs(r^2-s^2)).
\]
There is no odd common prime of the entries. The common power of 2 is at most 4 since two odd inputs make the first entry exactly divisible by 4, and opposite parities make it odd. The larger absolute entry before reduction lies between \(\max(|r|,|s|)^4\) and four times this. Iterating for a nontorsion point gives
\[
                  |2\widehat h(P)-h(X(P)/21)|\le 2/3.              \tag{1}
\]
Every nontorsion point has normalized height at least one bit, since \(0,\pm1,\infty\) give torsion. Hence \(\widehat h(P)\ge1/6\), while \(1\le\widehat h(G)\le11/6\) from \(X(G)/21=-1/7\) and \(7^3>2^8\).

If \(G\) has index \(k\) in the free part, \(k^2\le11\). Index 2 is impossible because the first class \([-3]\) differs from all four torsion classes. Index 3 would give \(G=3P+T\) with \(2T=0\), forcing \(4G=0\) modulo 11, where \(G\) actually has order 6. Thus the index is one. All doubles are multiples of \(2G\). Our pair of cosines consequently has the form
\[
 i_n=\frac{21}{X(2nG)},\qquad i_j=\frac{21}{X(2jG)},\qquad 1\le j<n.
\]
The two signs of a point give the same abscissa. The pair is unordered, and equality is excluded by \(c-v=2yz/D^2>0\).

## 2. How much cancellation can the common scale hide?

Write \(i_n=a/b,\ i_j=e/f\) reduced. Both are positive and less than one. The cancellation in the product is
\[
             C=\gcd(a,f)\gcd(e,b),\qquad 2\log_2 B=h(i_n)+h(i_j)-\log_2 C.
\]
Let \(d=\gcd(n,j)\). The key bound is
\[
                C\mid\operatorname{den}\bigl(X(4dG)/21\bigr).        \tag{2}
\]
To prove it, no prime dividing 42 can occur in \(C\). At 2 the cosines already have odd denominator \(D^2\) before reduction. At 3 or 7 they have odd valuation by their class and cannot have a pole because \(1+i\) is a square. Here \(1+i=(X(Q_i)+21)/X(Q_i)\) is square by the descent above.

For any prime \(p\mid C\), the valuations of the two cosines have opposite signs and the minimum of their absolute values is \(v_p(C)\). The normalized duplication formula sends either nonzero valuation \(s\) to \(-|s|\) at these good odd primes. Thus \(4nG,4jG\) both lie in the formal group at \(p\), with local parameter depths \(|v_p(i_n)|/2,|v_p(i_j)|/2\). The [formal filtration](https://pub.math.leidenuniv.nl/~strengtc/mthesis.pdf#page=43) is by subgroups. A Bézout combination giving \(4dG\) has depth at least the smaller one. Its normalized abscissa therefore has denominator divisible by \(p^{v_p(C)}\). This proves (2) even if both cross-gcds are nontrivial.

By (1) and (2),
\[
 2\log_2 B\ge 8(n^2+j^2-4d^2)\widehat h(G)-2\ge2n^2-2.
\]
Indeed \(j\ge d\) and \(n\ge2d\), giving \(n^2+j^2-4d^2\ge n^2/4\). Thus
\[
                 \boxed{n^2\le\log_2 B+1}.
\]
The larger index is at most 500,000 throughout the claimed interval. For any \(H\), there are at most \(\binom{\lfloor\sqrt{\log_2 H+1}\rfloor}{2}\) pairs through \(H\). Lean checks the gcd and gap inequalities, the height combination given (1) and the cancellation estimate, and the final numerical conversion. The [rational control script](cuboid_power_controls.py) tested (2) and the height bound on all 3,160 pairs through index 80. Of these, 2,132 had nontrivial cross-cancellation. The largest cancelled factor used 15,341 bits.

## 3. The missing face as a test of two indices

For the face opposite \(x\), the square condition is \(1-i_ni_j=1-(A/B)^2\in\mathbb Q^{\times2}\). At a good prime, reduce each point \(2nG\). Reduction to infinity gives cosine residue zero. If the abscissa is zero, leave that prime untested for this pair. Otherwise use the residue \(21/X(2nG)\). When both residues are finite, a nonzero nonsquare \(1-i_ni_j\bmod p\) excludes the pair. No independence of primes is assumed.

The [C++ program](cuboid_power_21.cpp) formed periodic bit masks using affine group addition. It covered all **124,999,750,000** unordered pairs. The first 16 tables left 4,199,154 pairs and the remaining tables left zero. It used 128 primes between 173 and 1,279. A separate [PARI and GMP implementation](cuboid_power_21_replay.py) computed each period by scalar multiplication, used a single large integer per mask and a disjoint set of primes above 1,300. Its first 36 tables left exactly two pairs. Direct scalar multiplication then gave these final rejections.

| Smaller index | Larger index | Prime | Two reduced abscissas | Nonsquare residue |
|---:|---:|---:|---|---:|
| 168,286 | 407,250 | 5,003 | 1,740 and 1,267 | 2,774 |
| 250,120 | 431,420 | 5,011 | 1,234 and 3,826 | 3,343 |

The main run used 32 workers, 0.38 seconds of wall time, 11.97 CPU seconds and 4,288 KiB peak RSS. The independent replay used 34.14 seconds of wall time, 34.11 CPU seconds and 231,400 KiB peak RSS. The arithmetic controls, compilation and Lean check are separate. These are compressed tests of indices for a fixed curve. No search over denominators of that bit length was run.

The exact rank and generator argument, formal-group denominator control and enumeration are outside Lean. The [receipt](cuboid_power_receipt.txt) lists source hashes and results. The [run script](cuboid_power_run.sh) reproduces the checks. This calculation uses no conditional global ceiling.
