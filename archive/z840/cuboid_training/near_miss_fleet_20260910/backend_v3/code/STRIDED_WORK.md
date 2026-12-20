V3 changes work scheduling and storage; the exact arithmetic and Python oracle
remain unchanged. Old V2 artifacts and sources remain immutable.

For an input with P unordered physical pairs, let
`B = min(ceil(P/128), 4096)`. Block b and lane t visit precisely
`p = 128*b + t + k*(128*B)` while `p < P`. Every integer pair ID from0 toP-1
has exactly one residue modulo128B, hence exactly one owner. There are no
overlaps or gaps. The CPU branch visits the same IDs grouped into128-pair
stripes. Empty inputs launch no pair work.

Each per-metric minimum uses the existing full total order, including index
tie breaks. Keeping the best three threshold-qualified records under that
same order is an associative reduction. Pair, target, threshold and zero
counts add exactly in uint64. The minimum zero index also uses its existing
total order. Changing the reduction tree therefore changes neither a minimum,
top-three result, tie choice nor counter. Candidate persistence order remains
unchanged, and the adapter still scans an exact-zero channel before launching
the next memory subbatch.

The native arrays now require
`28*n + 152 + 136*min(ceil(n*(n-1)/256),4096)` bytes per input. CUDA context,
stack and Python memory are additional. The held input19187081949931665 has
49,207partners and1,210,639,821pairs. Its explicit work arrays shrink from
1,287,682,812bytes to1,935,004bytes. The pair count is unchanged.

The Python adapter uses the same capped block formula before allocation and
for order-preserving subbatch packing. Scientific/operational pair and partner
limits stay unchanged; an input exceeding those limits remains HOLD. V3 does
not skip or replace a hard input. The binary header isNM224V3, so mixingV2 andV3
components fails explicitly rather than quietly using different resource rules.

Tests include the original470 arbitrary-integer cases onCPU/GPU, plus inputs
with524,800,604,450 and2,643,850pairs that require repeated stripes. TheirV3
CPU/GPU counts, minima, top-three/ties and zero channels match preservedV2CPU
results exactly. A separate real held-input control compares itsV3GPU result
againstV2CPU8 given an explicit2GiB work cap. That control preserves any real
candidate independently before ordinary output and confers no automatic
cohort-completion credit.
