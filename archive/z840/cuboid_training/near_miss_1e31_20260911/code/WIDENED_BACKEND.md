# Exact backend for 1–7 × 10³¹

This isolated backend accepts odd inputs `3 <= x < 2^106`, including the
new 1–7 × 10³¹ bands. Earlier sources and binaries remain unchanged.
The exact label definition, nearest target on each side, three metric minima,
strict 60% leading-bit threshold, top-three tie ordering, and candidate route
are preserved.

Every even partner is `y = (x^2/d - d)/2` for a positive divisor `d < x` of
`x^2`. Thus `0 < y < x^2/2 < 2^211`. Since each partner is divisible by four,
its scaled square is `(y/4)^2 < 2^418`. Pair sums and residuals are below
`2^419`; the exact residual/target cross-products are below `2^837`.
Fourteen 32-bit limbs (448 bits) hold scalar values, and twenty-eight limbs
(896 bits) hold products. The unused high bits preserve carry safety.
Prefix comparisons use at most `419*419`, and threshold products at most
`100*419`, so their unchanged 32-bit arithmetic remains safe.

The unique interface is `NM448V1\0`, followed by little-endian counts and
56-byte positive, strictly ascending scaled squares. Squares at or above
`2^418` and all old native interface versions are rejected explicitly.

The existing extended native pair cap remains `499999500000`, derived from
the unchanged one-million-partner limit. Pair IDs, prefix calculations, stripe
offsets and counters remain 64-bit; at most `999999000000` target comparisons
can occur for one input. The 4096-block schedule assigns every physical pair
ID exactly once via division into a stripe, block, and lane. No input is
redrawn when a remaining capacity or factorization limit is reached.

Per-input explicit native storage is
`56*n + 152 + 136*min(ceil(n*(n-1)/256),4096)` bytes. At one million partners
the bound is 56,557,208 bytes. The one-GiB batch cap and order-preserving batch
splitting remain active; CUDA context, stack and host preparation memory are
additional. Python oracle operation limits remain distinct from the extended
native cap and are reported truthfully for each result.

The factorization oracle is separately pinned and audited. Its exact
106-bit factor/proof mechanism and runtime dependencies must be validated
before any new-domain input is admitted. An old finite Miller–Rabin base
bound is insufficient to certify primality throughout this larger domain.

`test_native_integer.py` compares against independent Python arbitrary
integers and exact fractions on 522 arrays, including 418-bit inputs,
419-bit sums, and 837-bit comparison products. It includes an example whose
ordering reverses under the previous 576-bit product truncation. Invalid
headers, count bounds, memory preflight, input-domain rejection and durable
early zero warnings remain covered.

`test_strided_work.py` compares three old-domain cases to the preserved
288-bit native binary and three corresponding widened cases to the new CPU
reference. Each array requires repeated stripes beyond 524,288 pairs.
GPU runs require an explicit reservation from the root agent. Test zero arrays
are synthetic transport controls, never cuboid claims.

These are exact-label and backend checks. They confer no exhaustive interval
coverage and do not imply that moving to larger coordinates improves the
frequency of unusually close cases.
