# EVOLVE-BLOCK-START
# Fewer, stronger masks: the per-row AND cost of many moduli dominates once the kept fraction is
# already tiny, so cut to ~14 coprime masks. One strong 2-power (256) plus a very sparse 3-power
# (243 = 3^5) and a handful of LARGE fresh primes give near-multiplicative rejection for a low
# per-row cost and a cheap one-time table build (sum m^2 well under the 3e7 cap).
def moduli():
    # Pairwise coprime: 256 (2^8), 243 (3^5), and distinct primes. Each m rejects every
    # (h mod m, k mod m) where D mod m is a non-residue; coprime moduli multiply the rejection,
    # and the 2/3 prime powers keep the square residue class extremely sparse per row.
    return [
        256, 243,
        127, 131, 139, 149, 157, 167, 179, 181, 191, 199,
    ]
# EVOLVE-BLOCK-END