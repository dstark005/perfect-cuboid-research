# A moving-prime obstruction and its limit

16 December 2026 · [Global count](cuboid_survivor_count.md) · [Lean checks](../CuboidSurvivorCount.lean) · [Tangent script](cuboid_survivor_prime.py) · [Lift script](cuboid_survivor_lift.py) · [Receipt](cuboid_survivor_receipt.txt)

The first family from the global count admits a single exclusion at 3,041. The argument below applies to arbitrary squarefree \(m\), needs no rank computation and yields a check at primes varying with \(B\). A second family proves that this additional check still permits a very large search. Both families consist of inputs to necessary tests. No box is constructed.

## 1. The conic tangent test

Recall the [cosine identities](cuboid_cosine_sieve.md). For any row of a box there are positive rationals \(i=c,v\) with \(cv=(A/B)^2,\ [i]=m,\ [1+i]=[1-i]=d\), where \(d=(1+(A\bmod2))\gcd(m,B)\). For an odd prime \(p\mid B,\ p\nmid m\), take the \(i\) with a pole, choosing either one if both have poles. Then \(m/i\) is a rational square. Clearing denominators together gives primitive integers \(Y,Z,W,V\) satisfying
\[
 dY^2=W^2+mV^2,\qquad dZ^2=W^2-mV^2,\qquad (W/V)^2=m/i.
\]
In particular \(p\mid W\) and \(V,Y,Z\) are units at \(p\), since \(p\nmid dm\). Put \(t=Y/V,\ I=Z/Y\bmod p\), so \(dt^2=m,\ I^2=-1\).

Take **any** primitive integer witness \(d a^2=b^2+m c_0^2\) and form
\[
  F=d aY-bW-m c_0V,\qquad G=F(Y+Z).
\]
A witness must exist for a box by the first conic itself. A program can skip the check if no witness is in hand. At \(p\), independently changing the sign of \(c_0\) permits \(a-c_0t\ne0\), since otherwise \(p\) divides all three witness entries. Then
\[
                    G\equiv m(a-c_0t)(1+I)V^2\bmod p.              \tag{1}
\]

**Support.** Every odd prime \(\ell\nmid dm\) occurs to even order in \(G\). For \(Y+Z\) use \(d(Y+Z)(Y-Z)=2mV^2\). Both factors cannot vanish modulo \(\ell\) by primitivity. For \(F\), the two exact norms are
\[
\begin{aligned}
 F(d aY-bW+m c_0V)&=d(aW-bY)^2,\\
 F(d aY+bW+m c_0V)&=m(bV-c_0W)^2.
\end{aligned}
\]
If \(F\) and both conjugates vanished, then \(aY,bW,c_0V\) would all vanish modulo \(\ell\). Each conic triple has at least two nonzero coordinates there, so their supports cannot be disjoint. Thus when \(\ell\mid F\) at least one conjugate is a unit. This proves the support assertion. Lean checks both norm identities and (1).

**General rejection rule.** Suppose \(p\equiv1\bmod8\) and each prime dividing \(m\) is square modulo \(p\). Every prime of \(d\) divides \(2m\). The sign and all possible factors of the square class of \(G\) are therefore squares modulo \(p\). Reject if the nonzero value of \(m(a-c_0t)(1+I)\) is nonsquare. The choices of roots do not matter because
\[
        (a-c_0t)(a+c_0t)=b^2/d,\qquad (1+I)(1-I)=2.
\]
If a choice gives zero, use the other sign. This rule covers both even and odd numerators.

**Extra rule for \(d=1\) and odd \(m\).** Use \(a=b=1,c_0=0\). In this case \(Y,Z,W\) are odd. Indeed a primitive square progression has all three of the same parity, and if all were even so would be \(V\). Then \(mV^2=Y^2-W^2\) is divisible by 8, so \(4\mid V\). The three odd squares agree modulo 16. Choose signs so \(Y\equiv-W\equiv Z\bmod8\), with \(Y>0\). Now \(G=(Y-W)(Y+Z)>0\) and \(G/4\equiv1\bmod4\). Its squarefree class is an odd divisor of \(m\) congruent to 1 modulo 4. Thus the same rejection rule applies if every prime \(q\mid m\) has \(\chi_p(q)=(-1)^{(q-1)/2}\). The original divisor test already requires \(\chi_p(m)=1\).

At \(p=3041,\ m=21\) the characters of 3 and 7 are both negative. The only possible classes of \(G\) are 1 and 21. But \(774^2=-1\bmod3041\) and \(1+774\) is nonsquare. This single check excludes every member of the first family. The general version alone works at 3,529 with \(I=808\).

The [Z840 script](cuboid_survivor_prime.py) applied these rules to the 16,891 archived binary survivors between 40.5 and 100 million. The general test rejected 16, the extra rule added one, and all 98 two-face controls passed. None of the 17 was among the eight rows left by the old common-content replay. These are earlier rejections of already resolved rows. The computation of \(E_{21}\) in the receipt is an independent diagnostic and is unnecessary for this argument.

## 2. A second family survives both rules

For the sufficient condition (3) of the [global count](cuboid_survivor_count.md), require in addition that \(1+u/v\) be a rational square, allowing either sign of \(u\). At any \(p\mid B\), \(u/v\) is a square root of \(-1\). If \(p\equiv1\bmod8\), both \(1\pm u/v\) are squares there since their product equals 2 modulo \(p\). Thus (1) passes for \(d=1\) with the chosen witness. In fact the general rule cannot gain anything here by changing witnesses. For \(a^2=b^2+21c_0^2\), \(a-c_0t\) at a split prime has, up to a square, the class of \(2(a+b)\) whenever both sides are nonzero, by squaring \(a+b-c_0t\). The square class of \(2(a+b)\) is supported on \(-1,2,3,7\) by primitivity. If a factor vanishes locally, choose the other sign of \(b\) or \(c_0\) to keep it a unit. This also covers \(c_0=0\).

### An explicit curve and progression

Use the curve and rational point
\[
  E:\ y^2=x(x^2+3570x+37485),\qquad P_0=(-1785,-74970).
\]
For every positive odd multiple \(nP_0\), \(x/(-1785)\) is square. To see this, a line \(y=\alpha x+\beta\) meets the cubic at abscissas whose product is \(\beta^2\), including tangent multiplicities. Thus doubling has square abscissa and adding \(P_0\) to an even multiple recovers its square class. No multiple used here is the point at infinity or \((0,0)\), since \(P_0\) has infinite order as verified below.

Put \(r=-x/1785-1\). Substitution gives
\[
 y^2=1785^2(1+r)(1764-1785r^2).
\]
Thus \(1+r\) is a nonzero square and \(1764-1785r^2\) is square. Write \(r=u/v\) in lowest terms with \(v>0\). We have \(|r|<1\) and \(84v^2-85u^2=21t^2\) for rational \(t\). This \(t\) is integral because 21 is squarefree. We next ensure the required divisibilities at the fixed primes and an odd mismatch at 11.

For a point \(Q\) near infinity put \(z(Q)=-x(Q)/y(Q)\). For an integral Weierstrass equation over \(\mathbb Q_p\) and depth \(v_p(z)>1/(p-1)\), the formal logarithm preserves depth and
\[
                 v_p(z(jQ))=v_p(z(Q))+v_p(j).
\]
See [Streng, Chapter IV, §4, pp. 38–39](https://pub.math.leidenuniv.nl/~strengtc/mthesis.pdf#page=43). The strict condition at 2 matters. Direct rational addition, independently implemented in the lift script, gives the following values.

| \(p\) | 2 | 3 | 5 | 7 | 17 | 11 |
|---|---:|---:|---:|---:|---:|---:|
| multiple \(b_p\) | 4 | 12 | 10 | 28 | 34 | 6 |
| depth of \(b_pP_0\) | 5 | 2 | 2 | 1 | 1 | 1 |

In particular \(6P_0\) is nonzero in the torsion-free formal neighborhood at 11. The first five primes form the full bad set \(\mathcal B\) by the discriminant. For the 425 other primes through 3,000 use \(b_p=\#E(\mathbb F_p)\), including 11 in this good-prime product. Good reduction sends \(b_pP_0\) to infinity. The Z840 counted each group both by enumeration of the field and by PARI.

Take \(K=(\prod_{p\le3000}p)^8\prod_{p\le3000}b_p\), multiplying by one additional 11 if needed to make its valuation at 11 even. The verified \(K\) has 38,087 bits and \(v_{11}(K)=44\). Use
\[
                n=1+jK,\qquad j=11a+1,\qquad 0\le a<J_* .
\]
These \(n\) are odd. At every fixed prime \(T=jKP_0\) has depth at least 9, and at 2 at least 13. At 11 the table with \(6\mid K\) gives depth exactly 45. Near infinity,
\[
 x(P_0+T)=x(P_0)+2y(P_0)z(T)+O(z(T)^2)
\]
with integral coefficients. Indeed \(x(T)=z^{-2}-3570+O(z^2)\) by the curve and the chord slope is \(-z^{-1}-x(P_0)z-y(P_0)z^2+O(z^3)\). Dividing the difference of abscissas by 1785 loses at most one valuation, and none at 2 or 11. Since \(2y(P_0)\) is a unit at 11, \(v_{11}(u)=45\). All of (3) follows, including the odd-prime mismatch. In particular these ratios pass every integer test and both new rules.

The abscissas for distinct positive multiples are distinct, so the signed \(r\)'s are distinct. Replacing \(r\) by \(|r|\) can identify at most two values. In fact there is no identification in this progression. At 11, \(z(jKP_0)/z(KP_0)\equiv j\equiv1\bmod11\) by the formal group law, so all \(r\)'s have the same nonzero leading unit modulo 11 after division by \(11^{45}\). A value and its negative cannot both occur. The map \(2|r|/(1+r^2)\) is strictly increasing in \(|r|\in(0,1)\).

### Fitting the progression under the symbolic ceiling

Use \(h(a/b)=\log_2\max(|a|,|b|)\) in lowest terms. Products and quotients have height at most the sum of heights, and a sum costs at most one extra bit. Set \(V(Q)=\max(32,h(x(Q)),h(y(Q)))\). Each doubling or addition of the fixed \(P_0\) costs at most a factor 32 in \(V\). For doubling, the slope \((3x^2+7140x+37485)/(2y)\) costs at most \(4V+34\), the new abscissa at most \(9V+83\), and the ordinate at most \(15V+119\). For addition, the slope costs at most \(2V+30\) after allowing the fixed coordinates, or one may use \(2V+34\), which still gives the factor 32. Binary multiplication takes at most two operations per bit after the leading bit. Thus \(V(nP_0)\le32n^{10}\), and
\[
          \log_2 B\le1+2h(r)\le100n^{10}.
\]

Write \(t_0=T_4(10^{16}9^5)\), \(L=2^{t_0}\) and \(J_*=2^{\lfloor t_0/10\rfloor}\). Since \(K<2^{44000}\), all the above indices satisfy \(n\le2^{44004}J_*\). For \(t_0\ge450000\), Lean checks
\[
              100n^{10}\le32L^2,\qquad
              2^{100n^{10}}\le\operatorname{integerBound}(32L^2,H')
\]
for any second height input \(H'\). Taking the project's exceptional height gives \(B\le U\). This proves the stated lower bound on \(S_+(U)\) independently of whether the height alternative bounds all genuine boxes. It uses a symbolic progression. The Z840 did not attempt to write out those coordinates.

The obstruction is now specific. A count small enough for direct enumeration must impose something beyond these single-row tests. In particular a proof for the coupled edge ratios could discard both families without enumerating them. Nothing here shows that either family survives the full linked equations or any additional rank requirement.
