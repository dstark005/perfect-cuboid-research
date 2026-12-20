# Native pair-cap extension

This release changes only Python admission of native work. The frozen
Matson oracle, acquisition plan, exact native binaries, integer arithmetic,
pair schedule, and candidate route retain their existing hashes.

For `n <= 1,000,000` partners there are at most
`P = n*(n-1)/2 = 499,999,500,000` physical pairs. Every pair ID, pair prefix,
stripe offset, and aggregate counter is a `uint64_t` in the existing binary.
There are at most `2*P = 999,999,000,000` target comparisons. Threshold and
zero counts are bounded by the target count. Every counter is far below
`2^64`. Partner indices remain below one million and fit `uint32_t`.

The native schedule uses `B = min(ceil(P/128),4096)` blocks and visits IDs
`p = 128*b + lane + k*(128*B)` for `0 <= b < B`, `0 <= lane < 128`, `p < P`.
For any pair ID, division by `128*B` gives a unique quotient and remainder;
division of the remainder by 128 gives a unique block and lane. Hence there
are no repeated or missing pair IDs, including above the old ten-billion cap.
The largest loop update is below `P + 524288`, also far below `2^64`.
The pair-index prefix calculation `i*(2*n-i-1)/2` remains below `10^12`
even before division and has a 64-bit product in the native source.

Per-input explicit native arrays are bounded by
`36*n + 152 + 136*4096 = 36,557,208` bytes at the partner limit. The existing
one-GiB batch bound, partner limit, launch bound, and native allocation checks
remain active. Host memory, context memory, and elapsed-time safeguards are
unchanged. Inputs exceeding a remaining limit stay HOLD with their original
identity; no replacement input is drawn.

The unchanged pure-Python oracle still receives and reports its original
`pair_cap=10^10`. For a native result at or below that count, the prior result
schema and limits remain identical. A larger native result explicitly reports
`limits.pair_cap=499999500000`. The larger admission bound does not alter any
minimum, tie rule, threshold, zero check, or count once an input is admitted.

The versioned entry point imports this adapter before the unchanged cohort
writer. Python spawn executes that entry point in each fresh child, selecting
the same adapter and byte-identical pinned oracle there as well.

Hard-input GPU controls verify the full native pair count and all returned
exact witnesses. Independent sampled-pair or witness checks do not constitute
a separate full CPU verification of the global minima; receipts distinguish
those scopes explicitly.
