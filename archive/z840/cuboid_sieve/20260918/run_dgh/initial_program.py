# EVOLVE-BLOCK-START
# Residue sieve for the dGH-2 both-odd branch. Return the moduli to sieve with.
def moduli():
    """Moduli for the residue sieve. The harness builds, for each m, the table of (p mod m, q mod m) for which
    E(p,q) mod m is a square mod m, and rejects everything else. Any modulus is sound; the question is which ones
    buy the most rejection for the least time."""
    return [64, 63, 65, 11, 17, 19, 23, 29, 31, 37]
# EVOLVE-BLOCK-END
