# EVOLVE-BLOCK-START
# Densify the sieve with strong prime-power moduli: 2^a and 3^a have very few square classes, so
# each extra bit of power rejects a large extra slab of (h,k) for a flat per-row cost, and a power
# subsumes its smaller factors (128 beats 64, 243 beats 27). Add a handful of large fresh primes
# (127,131,139) for extra independent rejection, keeping all moduli coprime so rejections multiply.
def moduli():
    # sum of m^2 over the set is ~2.86e7, under the 3e7 cap; all moduli are pairwise coprime.
    return [128, 256, 243, 211, 199, 181, 167, 157, 149, 139, 131, 127, 113, 103, 101, 109]
# EVOLVE-BLOCK-END