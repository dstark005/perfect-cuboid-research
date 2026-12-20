# GPU residue sieve: evolve by adding small prime 157 and prime power 121, removing weak 128 and 137;
# 30 moduli, table sum ~2.5e6, improves independent non-residue rejection while preserving cache.
def moduli():
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113,
            121, 127, 131, 149, 157]