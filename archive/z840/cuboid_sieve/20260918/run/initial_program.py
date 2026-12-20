# EVOLVE-BLOCK-START
# Residue sieve for the HK family's open condition. Return the moduli to sieve with.
def moduli():
    """Moduli for the residue sieve. The harness builds, for each m, the table of (h mod m, k mod m) for which
    D(h,k) mod m is a square mod m, and rejects everything else. Any modulus is mathematically sound; the only
    question is which ones buy the most rejection for the least time."""
    return [64, 63, 65, 11, 17, 19, 23, 29]
# EVOLVE-BLOCK-END
