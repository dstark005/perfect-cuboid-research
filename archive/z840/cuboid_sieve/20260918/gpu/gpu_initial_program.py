# EVOLVE-BLOCK-START
# Residue sieve for the GPU. Return the moduli to sieve with.
def moduli():
    """Moduli for the GPU residue sieve. Each costs a table of m^2 entries that must stay in cache, so many small
    moduli behave very differently here than the large composites that win on a CPU."""
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 63, 64, 65, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107]
# EVOLVE-BLOCK-END
