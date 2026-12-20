# Exact ladder backend through 7 × 10⁴⁰

The isolated backend accepts odd `3 <= x < 2^136`. This includes the planned
height ladder through 7 × 10⁴⁰. It preserves the previous nearest-target label
definition, all three exact metric minima, strict 60% leading-bit threshold,
top-three tie order, strided pair ownership, capacity HOLDs, and candidate route.
No previous sources, binaries, acquisition plans or services are changed.

For every positive divisor `d < x` of `x^2`, its even partner is
`y = (x^2/d - d)/2`. Hence `0 < y < x^2/2 < 2^271`. Each partner is divisible
by four, so `(y/4)^2 < 2^538`. Pair sums and residuals are below `2^539`;
exact residual-to-target cross-products are below `2^1077`. Seventeen 32-bit
limbs (544 bits) hold scalar values and thirty-four limbs (1088 bits) hold
products. The input's top limb is explicitly bounded to 26 bits; the sum
needs at most 27 bits in that limb. Carry and borrow operations remain exact.

Prefix comparisons multiply values no larger than 539, so `539*539` fits
their unchanged 32-bit type. Threshold products are at most `100*539`.
Every product accumulation uses
`(2^32-1)^2 + (2^32-1) + (2^32-1) <= 2^64-1`; the unchanged schoolbook
multiply therefore retains every carry without overflowing its 64-bit step.

The unique native interface is `NM544V1\0`, followed by little-endian input
and partner counts and 68 bytes per positive, strictly ascending scaled
square. All earlier native formats and values at or above `2^538` are rejected.

The native partner cap remains one million, allowing at most
`499999500000` unordered physical pairs and `999999000000` target comparisons.
Pair IDs, prefixes, stripes and counters remain 64-bit. The unchanged capped
schedule uses `B=min(ceil(P/128),4096)` blocks; division of each pair ID by
`128*B`, then division of the remainder by 128, assigns a unique stripe,
block, and lane. No gaps or duplicate ownership are introduced by widening.

Explicit native arrays require
`68*n + 152 + 136*min(ceil(n*(n-1)/256),4096)` bytes per input, bounded by
68,557,208 bytes at one million partners. The one-GiB batch cap and
order-preserving subbatch packing remain active. Host preparation, CUDA
context and stack allocations are additional. A remaining resource or
factorization limit preserves the original input as unresolved rather than
substituting an easier input.

The exact 136-bit oracle transitively pins its PARI helper. PARI factors
larger inputs, proves each terminal factor with `isprime`, and Python
reconstructs the input exactly. The old domain below `2^73` retains its
previous deterministic path. The cohort writer must use the separately
reviewed 512-decimal-digit candidate envelope for family reconstructions;
the native scalar width applies to the sampled input's partner squares,
not to reconstructed candidates handled with Python arbitrary integers.

Controls include 550 independent arbitrary-integer arrays with exact Python
fraction ordering, including 538-bit inputs, 539-bit sums and 1077-bit products.
A counterexample explicitly reverses fraction order under the old 896-bit
truncation. Tests also cover strict ties, zero warnings preceding ordinary
output failure, obsolete headers, capacity rejection and domain limits.
Twenty real inputs are compared to the exact oracle, including 1e40+1,
7e40-1, large prime powers and an independently certified prime near `2^136`.
Twelve old-domain results retain identical semantics. Six strided arrays
cover 7,546,200 physical pairs, with old-width and CPU/GPU comparisons.

These checks validate exact sampled labels and the widened backend. They
do not give exhaustive interval credit, assert a perfect cuboid exists,
or forecast the statistical benefit of searching higher coordinates.
