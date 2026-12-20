# Which edges must carry the mismatch?

16 December 2026 · [100-million calculation](cuboid_cutoff_100m.md) · [Lean residue tables](../CuboidCutoffPairs.lean) · [Lean identities](../CuboidCutoffAudit.lean) · [Z840 checks](cuboid_cutoff_receipt.txt)

The following tests are independent of an upper height bound and of any upper rank assumption. A **flat row** means \(t_i\) is a rational square. An actual edge can have a flat row without being zero. The [integer computation](cuboid_cutoff_100m.md) forces every row of denominator at most 100 million to be flat. It is used only to translate the tests into numerical lower bounds.

**Two small denominators have a joint cost.** If \(B_j,B_k\le10^8\), then with \(i\) the other edge,
\[
 \boxed{18\,672\,759\,105^2 \mid (iD)^2 j k.}                         \tag{1}
\]
In particular, if even one of 29, 37, 61 does not divide \(ijkD\), at least two denominators exceed 100 million. If the prime tests force mismatches on all three distinct rows, every denominator exceeds 100 million. The tests permit branches with all three large. They do not prove the requested upper bound.

## 1. A finite calculation on the three linked half-angles

Use the [Paulsen–West parameters and gcd notation](cuboid_shared_rank.md#1-how-the-points-arise-from-the-joined-norms). Set \(a=t_j,b=t_k,c=t_i\) and \(d_t=(1-t^2)/(2t)\). Then
\[
 a b+b c+c a=1,\qquad d_a=\frac{ik}{jD},\quad d_b=\frac{ij}{kD},\quad d_c=\frac{jk}{iD}.
\]
In particular \(d_a d_b=i^2/D^2\), with the other two identities cyclically. Also \([abc]=[ijkD/2]=[N]\) by the earlier product formula, and \([1-t^2]=[Nt]\) for each of the three parameters.

Suppose \(a,b\) are rational squares. Put \(u=a+b,\ v=1-ab=uc\). The following five numbers must all be nonzero rational squares,
\[
        a,\quad b,\quad(1-a^2)(1-b^2),\quad u^2-v^2,\quad (1-a^2)uv.       \tag{2}
\]
Indeed the third equals \(4ab i^2/D^2\). The fourth is \(u^2(1-c^2)\) and the fifth is \(u^2(1-a^2)c\). Both are squares since \([N]=[c]\).

Take an odd prime \(p\nmid ijkD\). All three parameters are units at \(p\) because the two integer factors \(f_jf_k\pm jk\) multiply to \((iD)^2\) and likewise on the other rows. Each \(1-t^2\) is a unit by the formulas for \(d_t\). Moreover \(u\) is a unit unless \(a=-b,\ ab=1\) modulo \(p\), forcing \(a^2=-1\). In each of the nine primes below this is impossible for square \(a\). Indeed a fourth root of \(-1\) would have order 8, and none of the nine primes is 1 modulo 8. Thus all five entries of (2) reduce to **nonzero** squares.

The Lean kernel evaluated the list of nonzero squares and tried every ordered pair \(a,b\) on it. No pair satisfies (2) for any prime in
\[
                     3,5,7,11,13,19,29,37,61 .
\]
The declarations listed, obstruction, small, p29, p37, p61 and numerators in [CuboidCutoffPairs.lean](../CuboidCutoffPairs.lean) check the finite obstruction and the algebra from the stated hypotheses. No native decision or external arithmetic oracle is used there. The translation from a primitive cuboid, unit arguments and valuation step below remain written proofs.

Each of the nine primes must consequently divide \(ijkD\). If one divides neither \(i\) nor \(D\), it divides \(jk\). When it divides just \(j\), the valuation of \(1/a-a=2ik/(jD)\) is negative, equal to \(-\nu_p(j)\). Thus \(|\nu_p(a)|=\nu_p(j)\), even because \(a\) is square. The same holds with \(j,k\) interchanged, and a prime dividing both already divides \(jk\) twice. This proves (1).

There is extra information when no core length is divisible by a particular prime. At 29, 37 and 61 the [second program](cuboid_cutoff_pairs.py) enumerates the possible triples of nonzero squares \(i^2/D^2,j^2/D^2,k^2/D^2\) adding to one, with square complements. Exactly one parameter is square locally in each triple. At 29 and 37 it is always the edge with normalized square 1. At 61 the receipt gives the eight sorted triples and the selected entry. The signs of the roots do not affect these character tests since changing a relative sign replaces \(t\) by its reciprocal up to sign, and \(-1\) is square. If two primes select different edges as the only possible flat row, none is flat.

## 2. Tests at primes that vary with the box

Write \(u_i=\gcd(i,D),\ g_{jk}=\gcd(j,k),\ F_i=f_i/(g_{jk}u_i)\) and \(\delta_i=1+(i\bmod 2)\). The factors removed from \(f_i\) are coprime because no prime divides three core lengths. Write \([\,]_p\) for square class in \(\mathbb Q_p\), including the parity of the valuation.

**Face factors.** Write \(t_j=M_j/L_j\) in lowest terms. The [two norm identities](cuboid_shared_rank.md) give
\[
               \epsilon_j (L_j^2+M_j^2)=2F_iF_k
\]
with \(\epsilon_j=2\) for the most even edge and 1 otherwise. Any odd \(p\mid F_i\) therefore has \(t_j^2=t_k^2=-1\) modulo \(p\). Both are units and their characters equal that of 2, by \((1+\zeta)^2=2\zeta\) for a root of \(-1\). **Every \(5\bmod8\) prime of \(F_i\) forces the other two rows to be mismatches**, even if it also divides a core length. In the two-flat case all three normalized faces have only \(1\bmod8\) odd prime factors. The Lean obstruction in CuboidCutoffAudit handles the fourth-root step under the Fermat power hypothesis. The audit checked the norm equality on 98 two-face controls and 284 face-prime characters.

**Body scales.** For every \(p\mid u_i\) one has
\[
                        [t_j]_p=[t_k]_p=[\delta_i B_i]_p .               \tag{3}
\]
This includes unequal valuations and cases where \(p\mid B_i\). It does not assume a dependence of the three points. To prove it, let \(A=i/u_i,\ B=B_i,\ b=f_i/u_i\), so \(A^2+b^2=B^2\) is primitive. The other two edges are units and \(\zeta=k/j\bmod p\) is a square root of \(-1\), so \(p\equiv1\bmod4\). Put
\[
                   G_\pm=b f_k/j\ \pm A k/j.
\]
Their product is \(B^2\), and \(t_j=B/G_+\). Choose the unit of the two if one vanishes modulo \(p\). They cannot both vanish since \(A,b\) are coprime and \(f_k/j=\pm1\bmod p\). Their square classes agree. Up to an overall sign the chosen residue is \(b'+zA\) where \(b'=\pm b,\ z^2=-1\). Take the overall sign so \(B+b'\) is a unit. This is possible by primitivity and does not alter the character. Now
\[
                   (B+b'+zA)^2=2(B+b')(b'+zA).
\]
The primitive triangle has \(B\pm b\) both squares for odd \(A\), both twice squares for even \(A\), by their gcd and square product. Thus the chosen unit has character \(\delta_i\). This proves (3) including the valuation of \(B\). Interchange \(j,k\) for the other row. A nonsquare right side forces both rows above the mismatch threshold.

**Two edges.** For \(p\equiv1\bmod4\) dividing \(g=g_{jk}\), let \(J=j/g,\ K=k/g,\ C=f_i/g\). Then
\[
               [t_j]_p=[J(2-(J\bmod2))]_p .                             \tag{4}
\]
Indeed \(i,D\) are units, \(D/i=\pm1\bmod p,\ f_k/i=\pm1\bmod p\). The two factors \(C f_k/i\pm K\) have product \((JD/i)^2\) and at least one is a unit. Use that one in the denominator of \(t_j\) up to squares. It reduces up to sign to \(C\pm K\), a square for odd \(J\) and twice a square for even \(J\). This proves (4) including excess powers of \(p\) in \(J\). The other row follows by exchanging the two edges.

The [direct checks](cuboid_cutoff_transfers.py) tested (3) and (4) in 127 and 65 comparisons on the 98 archived controls, including both directions of excess. A second test used 12,712 local samples with the primitive shift itself in place of its parity class. These samples are separate local tests. They do not represent global boxes.

## 3. Why arbitrarily many fixed local tests can still miss the obstruction

The finite tables above force divisibility. They cannot by themselves prove that two flat rows are impossible. In fact one can keep the exact three-parameter relation, two genuine rational squares, a third genuine nonsquare, and all six local length roots at **any prescribed finite set of primes**. This strengthens the [single-row caution](cuboid_cosine_crt.md) in a different set of variables. It does not supply global integer edges or pass every other filter in that note.

Choose \(K\) divisible by 8 and all the prescribed primes. For any \(m>2K^4\) coprime to \(K\), put
\[
   x=K/m,\qquad a=(1-x^4)^2,\quad b=x^2,\quad u=a+b,\quad v=1-ab,\quad c=v/u.
\]
All three are strictly between 0 and 1, with \(ab+bc+ca=1\). At each chosen prime \(a,b,c\) and \(1-a^2,1-b^2,1-c^2\) are local squares. Indeed \(c\) and \(1-b^2\) are close to 1. The other two differences after division by \(4x^4\) and \(4x^2\), respectively, are units congruent to 1 modulo the odd prime or 8 at 2. For the last one use
\[
             u^2-v^2=x^2(1-x^4)(x^6+2x^4-2)(x^8-2x^6+2x^2-2).
\]
The three formal squared edges \(d_b d_c,d_c d_a,d_a d_b\) add to 1 and are positive. They are local squares by multiplication. Their complements are local squares too, by
\[
                1-d_a d_b=(a+b)^2(1-c^2)/(4ab)
\]
and its cyclic variants. Thus even the local rational length equations hold jointly.

To see that \(c\) is a global nonsquare, put \(w=1-3x^4/2+2x^6+3x^8/8\). The checked polynomial identity is
\[
             uv-w^2=x^{12}(-31/8+5x^2/2-9x^4/64-x^6).
\]
Both \(R=m^9w\) and \(m^{18}uv\) are integers. Since \(x<1/2\), \(w> 4/5\) and \(0<R^2-m^{18}uv<5K^{12}m^6<5m^9/8<2R-1\). Thus \(m^{18}uv\) lies strictly between consecutive squares. This proves \(c\) nonsquare, and it cannot be twice a square because it is square at 2.

There is a definite global failure. In \(d_a d_b\) the term \(1-b^2=(m^4-K^4)/m^4\) has a nonsquare numerator strictly between \((m^2-1)^2\) and \(m^4\). That numerator is coprime to \(m\), \(K\), and the remaining numerator factors \(2m^4-K^4\) and \(m^8+(m^4-K^4)^2\) from \(1-a^2\). The denominator \(4ab\) is a square. Hence this formal squared edge has no rational square root. The exact example through 997 checked all 168 places and had no rational square root on any of the six lengths.

The obstruction here concerns a proof using only the linked half-angle equation, the two square labels and a fixed finite list of local square conditions. A promising remaining target is to force a prime of odd valuation in at least one of the five required squares (2) **as a function of the candidate**. That would address the two-flat case. A global cutoff still has to cover the cases with one flat row or none.
