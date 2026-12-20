# Dense seven-length vectors and a modular test before resultants

18 December 2026 · [Lean](CuboidDense.lean) · [degree 5 vector](cuboid_dense_h5.txt) · [degree 6 vector](cuboid_dense_h6.txt) · [runner](cuboid_dense_run.sh) · [receipt](cuboid_dense_receipt.txt)

**Both dense examples passed.** These use the varying graph from [the earlier lattice tests](cuboid_length_lattice.md#8-what-was-checked), with all 168 or 248 coefficients active. They check interpolation, size, congruences and a way of rejecting an entire disk before expensive polynomial elimination. They do not run the proposed global search or prove the relative equation hypothesis.

## 1. Vectors

Use \(Q=23^2=529\), the disk \(U=1\bmod Q\) and the graph
\[
                   V=U^{257}+3(U-1).
\]
Use residues \(1,1,5,5,5,7\bmod23\) for roots of \(U,V,U+V,U+1,V+1,U+V+1\), respectively. They designate local roots only.

Use the [degree-\(h\) columns](cuboid_length_lattice.md#3-the-columns-and-their-norm) in the order of [the original script](cuboid_length_lattice.py). Let \(m\) denote dimension and \(B\) the maximum absolute coefficient of the resulting vector. The [generator](cuboid_dense.py) permutes the basis into triangular order, reduces against the diagonal from right to left, and uses [flatter](https://github.com/keeganryan/flatter/tree/d2b8026f29b4a69e987b15d4b240f8a5053275d3) to propose a vector. Restore the original order and check directly
\[
 0<B^4\le2^m Q^{2(m+1)},\qquad
 Q^{m-j}\mid \text{coefficient of }(U-1)^j\quad (0\le j<m).
\]
The second test is on the linear combination in the local series ring. Changing the first coefficient by one makes it fail. Six evaluations also pass. Only one certified vector is needed. We make no claim about the reduction of the entire basis.

The [independent check](cuboid_dense_check.py) does not import the generator, original basis construction or lattice reduction code. It substitutes \(U=1+Qs\) at the outset, computes the roots by Newton iteration for inverse square roots in \((\mathbb Z/Q^m)[s]/(s^m)\), verifies their squares and residues, then sums the combination. Every coefficient vanishes. Terms of order \(\ge m\) in the full series already carry \(Q^m\) because the roots are units at 23. It also tests the product over all 64 sign choices on the graph at \(U=2\) modulo 10079. The products are 1675 and 1131.

## 2. A sufficient modular test for any candidate equation

For a homogeneous integral equation of the squared plane and a certified section on a disk, consider a second prime \(q\). Enumerate the **projective length tuples** over its residue field satisfying the four quadrics and the reduced equation. If none has zero section value, reject the entire disk in the height range forcing integer vanishing. Indeed the primitive edges cannot all reduce to zero. The integer equations reduce, and scaling by a unit preserves vanishing of every homogeneous form. If any tuple survives, the original resultants remain available. Even singular points, zeros in the tuple and points at infinity must be considered. Reduce the actual homogeneous equation to allow for a degree drop.

For the example, put \(X=x^2,\ Y=y^2,\ Z=z^2\). Its equation is
\[
                 (Y-3(X-Z))Z^{256}=X^{257}.
\]
At \(z\ne0\) normalize \(z=1\), enumerate \(U\), compute \(V\), and enumerate all six roots including zeros. At \(z=0\) the equation forces \(x=0\), hence \(y\ne0\). Normalize \(y=1\). Then \(f_{xy}=\pm1,\ f_{xz}=0,\ f_{yz}=\pm1,\ D=\pm1\). The [finite sieve](cuboid_dense_sieve.py) found **47** as a rejection prime for both sections. It checked all 64 nonzero affine rows and eight at infinity in each case. The graph alone has points modulo 47. Neither section vanishes at any of them.

For a box in the disk with \(z\) a unit at 23 and the prescribed signs, multiplication of the chart section by \(z^h\) gives an integer divisible by \(Q^m\). If the body is at most \(H\) and \(mBH^h<Q^m\), the integer vanishes. The largest integer \(H\) for that strict inequality on each saved vector is

| \(h\) | \(m\) | \(H\) for this disk |
|---:|---:|---:|
| 5 | 168 | 314541806663190351519951151208535291211835305 |
| 6 | 248 | 8186513658486386409543501304077708417868298069029078872 |

**These heights apply only to the synthetic control.** An independent elementary exclusion provides a useful check. With \(U=a^2/c^2\) reduced, \(V\) has denominator \(c^{514}\). Thus \(c^{257}\mid z\). Both caps are below \(2^{257}\), forcing \(c=1\). Then \(U=1\) fails a face and \(U\ge4\) makes \(V\ge4^{257}\), too large. The modular test is applicable to equations without this shortcut. No global success rate follows.

The five [Lean statements](CuboidDense.lean) prove the size-and-divisibility implication, scaling of this graph, the constraint at infinity, normalization and the contradiction given the modular tests and reduction. Sage checked the concrete residue lists and series.

## 3. Cost and replay

| Timed process | Wall seconds | User + system CPU seconds | Peak RSS, KiB | Vector storage |
|---|---:|---:|---:|---:|
| Generate and check 168 entries | 63.08 | 149.97 + 0.77 | 275072 | 39334 bytes |
| Generate and check 248 entries | 199.01 | 578.93 + 2.58 | 430048 | 85531 bytes |
| Replay 168 entries | 1.63 | 1.46 + 0.16 | 221268 | reused |
| Replay 248 entries | 2.41 | 2.23 + 0.18 | 249456 | reused |
| Both independent series checks | 2.58 | 2.42 + 0.15 | 206312 | reused |
| Both modular sieves | 1.15 | 0.98 + 0.17 | 196388 | reused |
| Lean on the five implications | 4.02 | 3.79 + 0.98 | 2861112 | — |

The two generation jobs overlapped. Peak RSS is the per-command statistic reported by GNU time. The largest coefficients had 774 and 1142 bits. The fourth-power inequalities had at least 132 and 188 bits of slack. The serialized triangular inputs to the reducer occupied 4389571 and 14031486 bytes in memory. No full coefficient-array search ran.

With Sage Python on PATH, run from the project root

~~~sh
lake build CuboidLengthLattice
bash research/cuboid_dense_run.sh
~~~

Replay needs only the saved vectors and the project. On the Z840 the scripts and data are directly in the Lean project, so omit the research/ prefix. The sibling directory **../length-tools** there contains the pinned source, an extracted Ubuntu Eigen 3.4.0 header package and the build. No system install was performed. The [receipt](cuboid_dense_receipt.txt) records hashes of the binary and shared library with the generation logs. For generation in a separate working copy set OPENBLAS_NUM_THREADS to 1 and OMP_NUM_THREADS to 8, then pass the path to the executable with **--binary** to the generator for \(h=5\) or \(6\). That option writes the vector after checking it. Another valid vector may need a different rejection prime.
