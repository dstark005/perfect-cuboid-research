# EVOLVE-BLOCK-START
# Prune the 2-power ladder to two dense rungs (256, 1024) and add several
# mid-range primes (31,37,41,43,53,59,73) whose non-residue classes are
# sparse, to reject more of the HK parameter space per unit of sweep cost.
def moduli():
    return [256, 1024, 11, 19, 31, 37, 41, 43, 53, 59, 73]
# EVOLVE-BLOCK-END