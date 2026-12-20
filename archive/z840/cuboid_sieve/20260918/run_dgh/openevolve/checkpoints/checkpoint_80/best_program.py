# EVOLVE-BLOCK-START
# Residue sieve for the dGH-2 both-odd branch. Pack many distinct primes into a few
# mid-size composite moduli so each per-row bitmask check covers several prime factors
# (cheaper than many single primes), keeping the keep fraction tiny at low row cost.
def moduli():
    # 64: 2-part (E is highly 2-divisible here, so higher 2-powers still reject).
    # 315 = 3*5*7, 143 = 11*13, 629 = 17*19, 589 = 19*31, 667 = 23*29:
    #   five composites carrying nine distinct odd primes in just five row checks.
    # 37, 41, 43: extra independent primes for coverage beyond the packed set.
    return [64, 315, 143, 629, 589, 667, 37, 41, 43]
# EVOLVE-BLOCK-END