# EVOLVE-BLOCK-START
# Densify the sieve with the two strongest prime powers (256=2^8, 243=3^5), where square
# classes are sparsest, then spend the m^2 build budget on many LARGE fresh primes. All
# moduli are pairwise coprime, so each prime multiplies rejection independently; a larger
# prime has denser square classes and rejects a bigger slab of (h,k) per row. We fill up to
# the 3e7 m^2 cap (here ~2.95e7) with the biggest coprime primes that still fit, keeping the
# per-row work (sum m ~ 4.7e4) and the one-time build low, so the survivor count collapses.
def moduli():
    # 256 + 243 : strongest prime powers (squares sparsest, subsume 128/81/27).
    # Then 16 large distinct odd primes, none sharing a factor with 2, 3 or each other.
    # sum(m^2) = 65536 + 59049 + sum(prime^2) ~= 2.95e7  < 3e7 cap ; 18 moduli <= 48 cap.
    return [
        256, 243,
        397, 389, 383, 379, 373, 367, 359, 353,
        349, 347, 337, 331, 317, 313, 311, 307,
    ]
# EVOLVE-BLOCK-END