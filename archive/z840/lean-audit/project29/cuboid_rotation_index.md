# Exact division tests for a large cosine label

17 December 2026 · [Lean](../../../../CuboidRotationIndex.lean) · [Sage](../../../../research/cuboid_rotation_index.py) · [Z840 runner](../../../../research/cuboid_rotation_index_run.sh) · [receipt](../../../../research/cuboid_rotation_index_receipt.txt)

**Result for review.** A single inequality in the body \(D\) and the squarefree label \(m\) of a cosine pair gives a finite test of its entire rational saturation. Saturation means all rational points in the rational span of the pair, working modulo the four torsion points. The index counts how many cosets of the generated group are in that lattice.

If \(m^{15}>2^{46}D^6\), the pair is independent and **three yes/no square tests determine the exact index**, which is 2, 4 or 8. No computation of the ambient rank or generator search is needed. This is a row theorem independent of the global height ceiling, number field abc and plane geometry. It also applies when the face opposite the chosen edge is missing, provided the two rotations, trace and class hypotheses in §1 hold.

With the [Gaussian abc estimate](cuboid_gaussian_abc.md), at least two rows pass that inequality for every possible primitive box above \(T_3(1376258)\). A second result explains an impediment to forcing dependence by reductions. A point can have a half up to rational two-torsion **at every place** even when no such rational half exists. The missing requirement in that test is a single torsion shift that works everywhere. Section 4 gives a bounded set of primes for testing this simultaneously.

Neither result proves a global \(H^{1/16}\) count without the separate assumptions in the [Witt argument](../../../../research/cuboid_witt_cover.md). Neither implies existence of any perfect box.

## 1. Row test and inputs

Write \(x\) for the chosen edge, \(y,z\) for the other two and \(g^2=x^2+z^2,\ k^2=x^2+y^2\). Define
\[
 c=(gk+yz)/D^2,\quad v=(gk-yz)/D^2,\quad m=\operatorname{sf}(c),\quad
 u=\frac{D+k}{x+g},\qquad w=\frac{x+g}{D-k}.
\]
On \(E_m:Y^2=X^3-m^2X\) use the points \(A,B\) with normalized abscissas \(X/m=u,w\) respectively. Both exceed 1. The [rotation identities](cuboid_dependence.md#3-the-two-rotations-resolve-the-allocation-for-a-lower-edge) identify \(P=A+B,\ Q=A-B\) with the two cosine points of normalized abscissas \(1/c,1/v\), up to signs and order. Interchanging the other edges is permissible. We use \(m>2\), the usual rational torsion group \(E_m[2]\) and \(X(P),X(Q)\) both rational squares. All four points are nontorsion and \(A\ne\pm B\) modulo torsion, since both \(P,Q\) are nontorsion.

For \(r>1\) used as a normalized abscissa put \(\mathcal H(r)=1\) if either row in this table consists entirely of rational squares, and 0 otherwise.

| Shift | First test | Second test |
|---|---:|---:|
| Identity | \(mr\) | \(m(r+1)\) |
| \((m,0)\) | \(r\) | \((r+1)/2\) |

By [split descent](https://arxiv.org/abs/1702.02255), this tests divisibility by two modulo torsion. Indeed the two descent coordinates are \(X,X+m\) modulo squares, with the third determined by their product. The nonzero shift in the table has coordinates \(m,2m\). The two other shifts have negative first class. For the cosine points only the identity shift can work, since \(m\) is nonsquare. Their test is the same by \((1+c)(1+v)=(g+k)^2/D^2\). In terms of the [shift class](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case),
\[
 d=(1+(a\bmod2))\gcd(m,b),\qquad a/b=x/D\ \text{reduced},\qquad
 \mathcal H(1/c)=\mathbf1_{d=1}.
\]
In particular \(d=1\) requires an even edge. The formula for the cosine index is
\[
 \boxed{\quad I=2\big(1+\mathcal H(u)+\mathcal H(w)+\mathbf1_{d=1}\big)
       \qquad (m^{15}>2^{46}D^6).\quad}                         \tag{1}
\]
Two successes imply all three by addition. The index for \(A,B\) is \(J=I/2\). For one success, a saturated basis can be obtained by halving that combination in a basis containing it. For three, halve both \(A,B\). Each halving allows the indicated torsion shift. For zero successes \(A,B\) are already a basis. These are bases of the rational saturation of the given plane, which may be smaller than the whole free Mordell–Weil group.

## 2. Why the test is complete

Use canonical heights in bits, modulo torsion. Set
\[
 L=\log_2 D,\qquad T=L+1,\qquad M=\log_2 m,\qquad
 \alpha=(M-8/3)/8 .
\]
By the [uniform comparison](../../../../research/cuboid_seven_cover.md#4-uniform-point-count-on-every-label), every nonzero lattice point costs at least \(\alpha\) in height. In the subgroup \(K\) of classes having a representative with square \(X\), it costs at least \(2\alpha\). In fact \(m\) is at most the fourth power of the height of a reduced normalized abscissa, or the second power for square \(X\), and the bit height differs from twice the canonical height by at most \(2/3\). The subgroup \(K\) contains all doubles and \(P,Q\), by the first descent class. The [exact cosine trace](../../../../research/cuboid_norm_descent.md#1-the-exact-height-on-all-three-rows) and parallelogram identity give
\[
 \widehat h(A)+\widehat h(B)
 =(\widehat h(P)+\widehat h(Q))/2\le T/2 <10\alpha .                \tag{2}
\]
The strict step is exactly the integer trigger in (1).

If \(A,B\) lie on one line, take absolute indices \(0<i<j\) in their generated subgroup. Both odd give \(i^2+j^2\ge10\). Mixed parity gives \(i^2+j^2\ge5\) and the generator belongs to \(K\) because an odd multiple does. Both contradict (2).

Now take a reduced basis of the saturated plane, with squared lengths \(t,u_0\) and twice the pairing \(w_0\), all divided by \(\alpha\). Thus \(1\le t\le u_0,\ |w_0|\le t\). A shortest primitive vector followed by reduction of a complementary basis vector suffices. Write the two columns of \(A,B\) in this basis as \((a,b),(c,d)\), using local letters in this paragraph and the calculation below. By sign changes of the two basis vectors and the columns we may take \(a,b,c\ge0\). This preserves the parity of the sum and the absolute determinant, also for zero entries. Each coefficient has absolute value at most 3 since
\[
  a^2t+b^2u_0+ab w_0\ge a^2+b^2-|ab|\ge\tfrac34\max(a^2,b^2).
\]

Put \(p=a^2+c^2,\ q=b^2+d^2,\ e=|ab+cd|\). Write \(x_0,y_0\) for the two bits of \((a+c,b+d)\) modulo 2. This residue belongs to \(K/2\Lambda\), where \(\Lambda\) denotes the saturated plane and \(K\) here is restricted to it. Thus \(10\) as a bit pair forces \(t\ge2\), \(01\) forces \(u_0\ge2\), and \(11\) forces \(t+u_0-|w_0|\ge2\) by applying the floor to both signed diagonals. At least one cost in the corresponding row must be strictly below 10.

| Bits | Possible lower costs, with \(v_0=p+q-e\) |
|---|---|
| 00 | \(v_0\) |
| 10 | \(2v_0\) |
| 01 | \(p+2q-e,\ 2v_0\) |
| 11 | \(p+q,\ p+2q-e,\ 2v_0\) |

Indeed the trace is at least \(pt+qu_0-e|w_0|\). For \(t\ge2\) use \(2v_0\). For \(t\le2\le u_0\) take the minimum at the endpoints of \(1\le t\le2\) with \(u_0=2,\ |w_0|=t\). In case 11 with \(u_0\le2\), replace \(|w_0|\) by \(t+u_0-2\) and minimize the linear expression at the three vertices of \(1\le t\le u_0\le2\). The unrestricted minimum is \(v_0\).

The [Lean calculation](../../../../CuboidRotationIndex.lean) checks the strict test over \(4^3\cdot7\) possible signed matrices, including singular matrices in the enumeration. For nonzero determinant it gives
\[
 |ad-bc|=1+\#\{\text{even columns among } A,B,A+B\}\ \in\{1,2,4\}.
\]
Even means both coordinates are even. In particular a cyclic quotient of order four cannot occur. This proves (1), since \(P,Q\) have index two in the rotations. The bound 10 matters. The minima in the independent matrix calculation for index three, cyclic index four and index five are all exactly 10 at the level of these constraints.

## 3. What follows across the rows

If one rotation halves modulo torsion it costs at least \(4\alpha\). Both rotations then belong to \(K\) because their sum does, so the other costs at least \(2\alpha\). If both halve they cost \(8\alpha\) together. Halving \(P\) implies halving \(Q\), so that case costs at least \(4\alpha\) in the rotation trace. In particular

* \(M>T/2+8/3\) excludes \(I=8\) when (1) applies.
* \(M>2T/3+8/3\) leaves \(I=2\) if \(d\ne1\), and \(I=4\) if \(d=1\).
* \(M>T+8/3\) forces \(I=2\).

There is an arithmetic restriction even below those thresholds. The [two separate characters](../../../../research/cuboid_cosine_characters.md) are
\[
 a_y=\operatorname{sf}((D+g)(x+k)),\qquad
 a_z=\operatorname{sf}((D+k)(x+g)),\qquad a_ya_z=m .
\]
Both rotation first classes equal \(a_y\), since their product has square class 1 and \(u\) has class \(a_z\). For either rotation to halve up to torsion requires \(a_y=1\) or \(a_z=1\). If \(I=8\) we also need \(d=1\). Writing \(u_i=\gcd(i,D)\), this means \(x\) is even and \(u_y,u_z\) are squares. Indeed their odd squarefree parts are disjoint and together give the odd part of \(d\). After swapping \(y,z\) so \(a_y=1\), the odd part of \(\gcd(x,y)\) is a square too. Every odd prime of \(m\) must come from \(\gcd(x,z)\) to odd order.

To combine rows, write
\[
 \mu_x=\operatorname{sf}_{\rm odd}(\gcd(x,D)\gcd(y,z)),\quad
 W=\log_2(\mu_x\mu_y\mu_z),\quad M_x=\log_2 m_x
\]
and cyclically. The odd part of \(m_x\) is \(\mu_y\mu_z\). For the ordered label logarithms \(M_1\le M_2\le M_3\), any two sum to at least \(W\), giving \(2M_2\ge W,\ 3M_3\ge2W\).

Use the [Gaussian estimate (3)](cuboid_gaussian_abc.md#2-the-explicit-input-and-its-cost) with \(q=j+2\), conditional on its number field inputs and the written bridge. Define \(T_0(n)=n,\ T_{i+1}(n)=2^{T_i(n)}\). None of these deductions uses a global ceiling.

| From body \(D\) | Estimate | Consequence |
|---|---|---|
| \(T_3(1376258)\), \(q=21\) | \(W>0.809 L\) | At least the two largest labels pass (1). The largest has \(I=2\) or 4. |
| \(T_3(2686978)\), \(q=41\) | \(W>0.902 L\) | Either all three indices are computable by (1), or the larger two are computable and at most 4. |
| \(T_3(9437186)\), \(q=144\) | \(W>0.972 L\) | If one label has \(M_x\le0.124L\), both other indices are determined by \(d\) alone. |

For the second line, failure of (1)'s size test on the smallest gives \(M_1\le(6L+46)/15\) and \(M_2\ge W-M_1>T/2+8/3\). In the first line, if the middle index is eight, \(\mu_z=1\) in the preceding description of that row. Thus \(M_z\ge W\) and \(M_1>0.308L\) using \(M_2\le T/2+8/3\). In the last line \(M_y,M_z>0.848L\). By the [shared label calculation](../../../../research/cuboid_shared_abc.md#5-what-remains-of-the-short-point-route), a point passing either fixed short test at the body's own scale would require this last small-label case. If **both** of the large indices are four there, the small row must be the odd edge and all three \(u_i\) must be squares. Then
\[
 \operatorname{sf}_{\rm odd}\gcd(y,z)=\mu_x>D^{0.848}.
\]
Indeed \(W\le M_x+\log_2\mu_x\). The odd row then has \(d=2\), so its two cosine points necessarily exhibit the local ambiguity proved below. This deduction uses both large indices.

## 4. When a different shift at each prime gives the wrong test

The following calculation is independent of the height estimates. Use the Kummer map \(\kappa=( [X],[X+m])\) into two square-class groups. At a zero use the product of the other two root differences for the corresponding class. The four allowed shifts and one extra coset are
\[
\begin{array}{c|cccc}
 &O&S=(0,0)&T=(m,0)&U=(-m,0)\\ \hline
 \kappa& (1,1)&(-1,m)&(m,2m)&(-m,2)\\
 (1,2)\kappa&(1,2)&(-1,2m)&(m,m)&(-m,1)
\end{array}
\]
The top line means a rational half after a fixed shift. **Both lines together** are exactly the pairs that match some shift at each odd good prime, permitting the shift to vary. This refers to rational Kummer classes, without asserting that all displayed classes are represented by rational points.

Here is a proof. At a good odd prime the normalized square-class bits are those of units. For a nontorsion point, negative valuation of its ordinary \(X\) makes all three shifted coordinates have the same even valuation. In the integral case at most one shift has positive valuation, again even. The definition at a root gives units. Thus globally the classes use only \(-1,2\) and the odd prime factors of \(m\). These generators are independent over \(\mathbf F_2\). All choices of their quadratic characters occur at infinitely many good primes, by quadratic reciprocity, the Chinese remainder theorem modulo \(8\operatorname{odd}(m)\), and [Dirichlet's theorem](https://math.mit.edu/classes/18.785/2015fa/LectureNotes17.pdf).

If either coordinate lies outside the span of \(-1,2,m\), choose a character zero on that span and nonzero on the coordinate. No torsion shift matches. Within the span those three generators are independent since \(m>2\) is squarefree. There are just 64 pairs and eight characters to check. The Lean theorem **all_local_classes** checks exactly the two lines above. For the extra line, primes with bit triples \((0,1,0)\) and \((0,1,1)\) for \((-1,2,m)\) have disjoint sets of matching shifts, checked in **two_places**. For instance, for \((1,2)\) the first allows \(T,U\) and the second only \(S\). Thus two suitably chosen good primes always suffice to refute a false claim of divisibility modulo rational torsion, provided the same shift must work at both.

There is also a **bounded simultaneous test**. A common set of at most \(2+\omega(\operatorname{odd}(m))\) good primes, each below \(8\operatorname{odd}(m)\), works for all points on this label if one tracks each shift separately. Here \(\omega\) counts distinct prime factors. To construct it, choose independent rows of the character matrix. All units modulo that modulus yield every possible bit pattern by reciprocity and CRT using Jacobi symbols. Factor positive representatives below the modulus. Their character rows are sums of the good prime rows below the same bound. Those prime rows therefore span. Testing equality of two classes against a basis proves equality globally. This does not bound the sizes of the two specially chosen primes in the preceding paragraph, or the time to find points on the curve.

### An everywhere locally soluble example from the archive

For an odd edge \(x\), \(d=2\) as soon as \(\gcd(m,b)=1\). Then \(\kappa(P)=\kappa(Q)=(1,2)\) and \(m\) is odd. At every odd prime dividing \(m\), \(c\) has positive valuation. Indeed the odd gcd formula puts that prime in \(\gcd(x,yz)\) because \(\gcd(m,b)=1\). Then \(p\nmid D\) by primitivity, and \(c\) is integral of odd valuation. Thus \(1+c\) is locally square there, so 2 is square there too. All prime factors of \(m\) are \(1,7\bmod8\). At 2 either \(m\) or \(-m\) is square, and the shift \(T\) or \(U\), respectively, works. At the real place 2 is square. The extra line therefore really does give local halves at every place in this case, with no rational half modulo the four fixed shifts.

The archived two-face box \((24521,379680,197160,428521)\) gives
\[
 m=24521=7\cdot31\cdot113,\qquad R=(29929,2968680)\in E_m(\mathbb Q).
\]
This particular point has \(\kappa(R)=(1,2)\), independently verified directly. Reduction at 3 allows only \(U\), and reduction at 17 allows only \(O\). Both are good primes. Sage found some shift at every one of the 91 good odd primes below 500 by enumerating the actual doubling images. It found zero rational halves under all four shifts. The box is missing one face and is **not** an example of a perfect cuboid. This diagnostic concerns divisibility in the free quotient. It does not disprove local to global divisibility by two for a fixed rational point with a fixed shift.

## 5. Verification and scope

I rechecked the earlier numerical inputs against the cached degree-normalized statement. The choice \(j=q-2\) gives the two exponents \(8192q,65536q\) and the slope \(q/(q-1)\). The Gaussian height of the fourth power in that argument is twice the log norm of the reduced denominator. At the shared fractions, the sign with unit denominator gains at least \(4b\) in the difference from 1 after squaring, while the other sign loses \(2b\) in both coordinates before reduction. Multiplying both signs at each place avoids fixing a sign at conjugate primes. The odd-odd row in the earlier parity table uses the class \(S\) at \(\gcd(x,D)\) and infinity at \(\gcd(y,z)\), with the latter two points of the original pair reducing to the same signed root. I found no correction to the quoted implications. The lattice test itself uses none of these local depths.

The [Z840 receipt](../../../../research/cuboid_rotation_index_receipt.txt) records 20 Lean results, including **matrix_index**, which connects the real Gram inequalities for the signed columns to the exact integer test. **finite_cases**, **all_local_classes** and **two_places** are kernel computations. The module takes the elliptic height bounds, the geometric interpretation of the lattice and parity conditions, and the earlier Gaussian inequality as inputs. It does not prove elliptic descent, the complete implication from the seven lengths, the analytic number field estimate or Dirichlet's theorem.

The [independent Sage calculation](../../../../research/cuboid_rotation_index.py) used all 98 archived controls in both orientations. It reconstructed the points and checked the halving tests by rational division. Of the 73 above the integer trigger, 62 had predicted cosine index 2 and 11 had index 4. For the corresponding proposed saturated bases the script found finite-field obstructions to division on all 949 projective directions modulo 2, 3 and 5. At odd \(\ell\) the multiplier \(\#E(\mathbf F_p)/(2\ell)\) used when \(4\ell\) divides the order kills both \(\ell E\) and the torsion shifts, since the two-torsion is full. At 2 it tracked all four shifts separately. The largest prime used for these obstructions was 83. The bounded character bases for the 98 examples required no prime above 71. These measured prime sizes are sample figures only. An independent signed-matrix enumeration checked 320 nonsingular cases of cost below ten, including 40 cases of rotation index four.

The new Sage controls alone took 3.54 seconds elapsed, 13.97 user CPU seconds and 224,664 KiB peak resident memory. The earlier Gaussian and shared scripts also passed again. These are costs of verifying identities and controls. There was no new cuboid interval, ambient rank replay or GPU search. To reproduce, use **bash cuboid_rotation_index_run.sh** in the staged Lean 4.29.1 project with the Sage 10.6 Python environment and the cached external replay. The runner checks previous source digests except the Lake configuration, whose hash changed when adding this module.
