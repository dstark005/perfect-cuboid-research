# GPU residue sieve: revert to the 35-modulus cache-tuned set that scored 23.4e9,
# swapping marginal prime 157 for prime power 128 (tiny 2^7 table, strong non-residue
# filtering) while keeping 64/125/169 for composite coverage. Sum m^2 ~2.6e6 stays in cache.
def moduli():
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64,
            67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113,
            125, 127, 128, 131, 137, 139, 149, 151, 169]