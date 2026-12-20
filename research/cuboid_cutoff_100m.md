# How small must the first mismatch be?

**Follow-up on the cost of a global search.** The [full-range survivor bounds](cuboid_survivor_count.md) show why the empty initial interval cannot be extrapolated. A [new tangent test](cuboid_survivor_tangent.md) rejects a whole infinite family, but a second family still exceeds the budget for exhaustive listing.

16 December 2026 · [Z840 and Lean record](cuboid_cutoff_receipt.txt) · [Sieve code](cuboid_cutoff_linear.cpp) · [Last eight cases](cuboid_cutoff_replay_100m.txt) · [Coupled tests](cuboid_cutoff_links.md) · [Reversible three-square test](cuboid_cutoff_recovery.md)

**Open.** I found no proof that one reduced edge denominator must be at most 100,000, or that one mismatch must have denominator at most 40 million. Either would rule out perfect cuboids given the earlier computer-assisted results. The new calculation increases the second target to **100,000,000**. It does not bound how far above this a first mismatch can occur.

Write \(i/D=A_i/B_i\) in lowest terms. Write \(f_i\) for the face opposite \(i\), and use \(j,k\) for the other edges. A mismatch on row \(i\) means
\[
 [f_j f_k+jk]\ne [iD],\qquad\text{equivalently}\qquad
 t_i=\frac{iD}{f_jf_k+jk}\notin\mathbb Q^{\times 2}.
\]
Brackets denote rational square classes. The [earlier product proof](cuboid_cosine_sieve.md#1-a-class-on-each-edge-which-the-three-edges-cannot-all-share-with-the-flat-case) forces at least one mismatch even after ignoring the prime 2. The new range excludes **all** mismatches on a row with \(B_i\le10^8\), whatever the scale \(\gcd(i,D)\). It says nothing on its own against that row having the flat class, meaning that \(t_i\) is square. In increasing order the three strict lower bounds from the project are now [100,000](cuboid_mixed_quartics.md), [2,080,083](cuboid_joint_ranks.md#4-joining-all-three-denominators), and 100,000,000. They use different arguments.

## What was searched

The [archived integer computation](cuboid_cosine_sieve.md) ended at 40 million. The next half million used that original program. The larger extension used a new binary linear system and a common-content replay. One row means one reduced ratio \(A/B\). One alternative is a squarefree \(m\mid AB\) other than \(1,2,\operatorname{sf}(AB)\). All three excluded choices are distinct when applicable. The count omits 2 only when it divides \(AB\).

| Range of B | Rows | Alternatives | Pass initial tests | Pass common-content test after preceding filters | Open after audit |
|---|---:|---:|---:|---:|---:|
| Through 40,000,000, archived | 12,732,370 | 1,473,014,919 | 4,767,760 | 5 | 0 |
| 40,000,001 to 40,500,000 | 159,084 | 20,952,422 | 65,282 | 0 | 0 |
| 40,500,001 to 100,000,000 | 18,939,530 | 2,669,225,695 | 8,198,866 | 8 | 0 |
| Total | 31,830,984 | 4,163,193,036 | 13,031,908 | 13 | 0 |

The prior 31,838 all-class rows through 100,000 are already included in the row count. The rank work there was separate. No earlier completed interval or rank replay was restarted. The [independent count by Möbius inversion](cuboid_cosine_counts.py) checks the three cumulative row counts. The programs stream the candidates. The alternatives count includes those discarded together by the divisor filters.

## Why the faster pass is necessary for any witness

Use the [eight forms](cuboid_cosine_sieve.md#3-eight-integer-linear-forms-and-the-exact-common-scale) in the order
\[
  (s,t,s+t,s-t),\quad(S,T,S+T,S-T),\qquad S=As-Bt,\quad T=Bs+At.
\]
Each block is primitive after dividing the second by \(e=\gcd(S,T)\mid A^2+B^2\). Their sign patterns are \(++++,-++-\), and both products have class \(m\). The earlier cosine tests require the factors \(m_A=\gcd(m,A)\) and \(m_B=\gcd(m,B)\) to satisfy separate character tests at odd primes of the opposite side. The new pass applies those before taking the Cartesian product. The subsequent small-prime product tests are unchanged.

At an odd \(p\mid m\), just one first-block entry vanishes modulo \(p\). Its index \(j=0,1,2,3\) can be encoded with two bits. Modulo \(p\) the primitive pair is proportional to exactly one of
\[
 (0,1),\quad(1,0),\quad(-1,1),\quad(1,1).
\]
In the second block the index is \(j\) if \(p\mid B\) and \(j\) with the low bit flipped if \(p\mid A\). These primes cannot divide \(e\). No bound is imposed on the valuations of the vanishing entries.

Represent the four quadratic characters by four bits \(b_0,\ldots,b_3\) with 1 for nonsquare. At the vanishing position use the character after removing the entire power of \(p\). The parity of the four bits is the character of \(m/p\). This determines the missing bit given the other three. The projective scalar can complement all bits at once. At fixed parity two bits
\[
                 (b_0+b_1,\ b_0+b_2)\quad\text{over }\mathbb F_2
\]
therefore exactly characterize a sign vector up to complement.

In the four cases, before inserting the missing bit, the masks in little-endian order are \(8n,0,n+8(n\mathbin{\mathrm{xor}}d),4d\), with \(n,d\) the bits for \(-1,2\). After filling in the parity and projecting, their XOR is zero. Thus this map from the two index bits is affine. A different odd prime contributes its character at \(p\) times the projection of a single-position vector. Those four projections also XOR to zero. The sign pattern of the second block and the selected positions at 2 give only constant terms. The [audit](cuboid_cutoff_audit.py) checks all 256 cases of the missing-bit rule against the raw projective lines, including all sign pairs for \(-1,2\).

This gives an affine binary system on the two position bits per odd prime of \(m\). Column elimination returns a particular solution and a basis of the kernel. Gray code traverses all their sums. At the remaining primes through 997 away from \(Bm(A^2+B^2)\), the first pass permits either character for \(e\) **independently**. This weakens a necessary test. Every real assignment still passes. The program retains a row and class if any allocation survives.

The [16,891 records](cuboid_cutoff_linear_100m.txt) then enter the [replay](cuboid_cutoff_replay.cpp). This uses the original code to try **all** allocations again with one common \(e\) across primes. The two passes can succeed on different allocations. Their intersection at the row level is safe, and explains why a final check at \(p\mid m\) can still reject a row. Comparing the two passes on the first half million, the [version without binary elimination](cuboid_cutoff_stream.cpp) kept 806 records, the linear version kept 122, and the original common-content program eliminated every record outright. All programs passed 98 two-face controls.

## Last eight cases

The [separate verifier](cuboid_cutoff_audit.py) works with the raw integer coefficients. It removes three cases by projective residues, three by a split prime of \(B^2-A^2\), and one by a prime of \(B^2+A^2\). The [individual factors argument](cuboid_cosine_characters.md) implies the two product-character tests. The last case is
\[
          (A,B,m)=(55905520,88887569,763099779865).
\]
Only two choices for the first four classes survive the other tests. The first is \((1,1,1,m)\). Modulo 5, \(s=t\ne0\), so \(s+t=2s\) cannot be square. The second is \((88887569,8585,2,2)\). Modulo 5, \(t=0,\ s\ne0\) and \(s\) is square, while \(s+t\) must be twice a square. The [Lean theorem last_pair](../CuboidCutoffAudit.lean) verifies these contradictions. Neither the enumeration nor the completeness of the two remaining choices is formalized in Lean.

## Z840 resources and scale

The [receipt](cuboid_cutoff_receipt.txt) records the dual E5-2699 v4 system with 44 physical cores, 88 threads, 283 GiB installed usable RAM, about 244 GiB available, and 2.09 TB of free disk. No GPU memory was used. The following are separate timed processes for the 59.5-million-wide interval, 32 CPU workers for the C++ stages.

| Stage | Wall seconds | User CPU seconds | Peak RSS |
|---|---:|---:|---:|
| Binary elimination and residue search | 24.69 | 592.01 | 7,136 KiB |
| Original common-content replay | 16.42 | 279.24 | 96,436 KiB |
| Python audit including counts and controls | 2.57 | 2.50 | 58,772 KiB |

Total timed wall time was **43.68 s** and user plus system CPU time about **874 core-seconds**. Peak search-process memory was **94.2 MiB**. The two sorted result files use **497,043 bytes**. These figures exclude building Lean, compilation, file sorting, research controls run separately and prior campaigns. The first half million took an additional 28.25 s with the original program. The stand-alone streaming diagnostic and linear comparison on that slice are separate benchmarks.

The measured rate is about \(4.34\cdot10^5\) reduced rows or \(6.11\cdot10^7\) alternative classes accounted for per wall second. A 30-day CPU budget at that rate would correspond to roughly \(1.1\cdot10^{12}\) rows of **similar cost**. The [earlier rank receipt](cuboid_mixed_receipt.txt) measured 32,790 known rank certificates in 77.138 s, roughly \(1.1\cdot10^9\) such rechecks per month, excluding discovery. These are throughput scales. Larger integers, more prime factors, changing survivor rates, and the replay's explicit \(10^8\) implementation limit preclude treating them as a demonstrated search range. A dense 24-byte record for each of the 4.16 billion alternatives would use about 100 GB. Streaming avoids this expense.

The [conditional body ceiling](cuboid_explicit_cutoff.md) still has six successive exponentiations by 2 starting from \(590490000000000000001\). Writing out even the first power in dense binary would take about 73.8 decimal exabytes, around 35 million times the free disk. The tower is easy to specify symbolically. That size is neither a required allocation for a clever proof nor an estimate of a survivor count. None of these searches changes that ceiling. The [three-level result](cuboid_linked_extension.md) has extra rank hypotheses.

## Reproduction

In the Z840 project with the recorded source files, C++ toolchain and Python environment, the following commands reproduce only the two new slices. The last command also checks the three Lean modules. No optimization that disables assertions is used.

~~~sh
g++ -O3 -march=native -std=c++20 -fopenmp cuboid_cosine_direct.cpp -o cosine_direct
g++ -O3 -march=native -std=c++20 -fopenmp cuboid_cutoff_linear.cpp -o cutoff_linear
g++ -O3 -march=native -std=c++20 -fopenmp cuboid_cutoff_replay.cpp -o cutoff_replay
./cosine_direct 40500000 32 40000000 > cutoff_reference.txt
test ! -s cutoff_reference.txt
./cutoff_linear 100000000 32 40500000 > cutoff_100m.raw
LC_ALL=C sort -n -k2,2 -k1,1 -k3,3 cutoff_100m.raw > cuboid_cutoff_linear_100m.txt
./cutoff_replay 100000000 32 < cuboid_cutoff_linear_100m.txt > cutoff_replay.raw
LC_ALL=C sort -n -k2,2 -k1,1 -k3,3 cutoff_replay.raw > cuboid_cutoff_replay_100m.txt
python cuboid_cutoff_audit.py
python cuboid_cutoff_transfers.py
python cuboid_cutoff_pairs.py
lake build CuboidCutoffRecovery
~~~
