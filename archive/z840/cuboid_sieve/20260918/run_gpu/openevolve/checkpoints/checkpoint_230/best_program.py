# GPU residue sieve: restore top 36-modulus set with prime powers 64,125,128,243,256 for
# independent non-residue rejection; tiny tables keep cache hot, table sum ~2.6e6.
def moduli():
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64,
            67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 125, 127,
            128, 131, 137, 139, 149, 151, 243, 256]