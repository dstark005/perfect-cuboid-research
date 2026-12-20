# A reversible version of the cutoff question

16 December 2026 · [Lean recovery algebra](../CuboidCutoffRecovery.lean) · [Coupled local tests](cuboid_cutoff_links.md) · [Z840 record](cuboid_cutoff_receipt.txt)

The following formulation works for **every** pattern of mismatches. It exhibits the exact factor cancellation needed in the upper-bound question. There is no estimate here that forces enough cancellation. It draws on the [Paulsen–West parameter equations](cuboid_shared_rank.md), and no priority claim is intended.

## A test with two rational inputs

Take \(a=M/L,\ b=P/Q\) reduced, positive, less than 1. Define
\[
 U=MQ+PL,\quad V=LQ-MP,\quad c=V/U,\qquad U>V>0.
\]
There is a positive rational perfect cuboid with parameters \(a,b,c\) **if and only if** these three positive integers are squares simultaneously,
\[
\begin{aligned}
 I_X&=(L^2-M^2)P Q U V,\\
 I_Y&=(Q^2-P^2)M L U V,\\
 I_Z&=(U^2-V^2)M P L Q .
\end{aligned}
\]
In order the parameters correspond to edges \(j,k,i\). No separate choice of scale, third parameter, rank assumption or bound on the number of primes is needed. Rational lengths can be cleared to primitive integers.

**From the box.** Set \(a=t_j,b=t_k,c=t_i\). Then \(ab+bc+ca=1\) gives \(c=V/U\). Normalize the body to 1 and temporarily write \(x,y,z\) for the normalized \(j,k,i\). If \(f\) is the normalized face opposite \(x\), the half-angle equations give \(4bc x^2=(1-b^2)(1-c^2)\), so
\[
 \left(\frac{2bc f}{b+c}\right)^2=(1-a^2)bc.
\]
Cyclically one has positive rational roots \(X,Y,Z\) of \((1-a^2)bc,(1-b^2)ca,(1-c^2)ab\). Multiplying all roots by \(K=LQU\) gives the three integer radicands above. An integer with a rational square root has an integer square root.

**From the three roots.** Divide the positive integer square roots by \(K\) to obtain \(X,Y,Z\). The following are rational edges, opposite faces and body,
\[
  (YZ,ZX,XY),\qquad (a(b+c)X,b(c+a)Y,c(a+b)Z),\qquad 2abc.
\]
The sum of the three squared edges and each sum of an edge square and opposite face square equal the body square. Thus all three face equations hold. Substituting back gives the same \(t\)'s. For example
\[
 a\left(b(c+a)Y\,c(a+b)Z+(ZX)(XY)\right)=YZ\,(2abc).
\]
Multiplication by \(K^2\) already suffices to give integral lengths, with body \(2MPVLQU\), before removing any common divisor. This proves sufficiency. The Lean module checks one cyclic face in both directions, the body, parameter recovery, clearing denominators and the squared edge formula. It uses the half-angle and normalized edge equations as inputs. The [Python script](cuboid_cutoff_pairs.py) also checked the algebra on 8,818 pairs, including nonsquare inputs. Those are identity checks, not 8,818 candidate cuboids.

## What an upper-bound proof now has to control

The edge corresponding to \(c\) is a mismatch exactly when \(UV\) is nonsquare. Directly from \(z=XY/(2abc)\) in the normalized model,
\[
 z^2=\frac{(L^2-M^2)(Q^2-P^2)}{4MLPQ},\qquad
 \boxed{B_i^2=\frac{4MLPQ}{\gcd(4MLPQ,(L^2-M^2)(Q^2-P^2))}} .
\]
For an actual solution one can remove the powers of 2 on the right because the reduced body denominator is odd. Write \(R=ML,\ S=PQ,\ A=L^2-M^2,\ C=Q^2-P^2\). Since \(\gcd(R,A)=\gcd(S,C)=1\), at every odd prime the cancellations split exactly,
\[
               B_i^2=\operatorname{oddpart}
                  \left(\frac{R}{\gcd(R,C)}\cdot\frac{S}{\gcd(S,A)}\right). 
\]
In particular the whole common part \(G=\gcd(R,S)\) survives on both sides. More precisely, by the [shared norm factorization](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms),
\[
 \operatorname{oddpart}(G)=W,\quad
 \operatorname{oddpart}(R/\gcd(R,C))=W u_j^2,\quad
 \operatorname{oddpart}(S/\gcd(S,A))=W u_k^2.
\]
Indeed \(R=W r_j u_j^2/\epsilon_j\) and \(C=2r_i r_j g_{ij}^2/\epsilon_k\). The odd part of their gcd is precisely that of \(r_j\), since a prime of \(W u_j\) cannot divide \(r_i g_{ij}\). The other equality is symmetric. The identity for \(G\) follows from the disjoint prime supports of \(r_j u_j\) and \(r_k u_k\).

This separates the two obstacles. A small denominator requires simultaneous large cross-gcds and a small common residual \(W\). The [100-million result](cuboid_cutoff_100m.md) makes it sufficient to prove that in at least one cyclic presentation with \(UV\) nonsquare, the boxed quotient is at most \(10^{16}\). For the originally requested 40 million the corresponding number is \(1.6\cdot10^{15}\). Without requiring a mismatch, the earlier 100,000 threshold would require a quotient at most \(10^{10}\). These are sufficient targets, not proven inequalities.

A useful next question is whether all three integer squares can persist when a prime of \(R\) that also appears in \(C\) is cancelled only in part, and simultaneously an unrelated prime of \(S\) has the same property against \(A\). The valuations must be compared at the same primes of \(U,V\) and in the cyclic presentations. Simply cancelling the visible square parts recovers \(W u_j u_k\) and yields no upper bound.
