# EVOLVE-BLOCK-START
# Residue sieve for the dGH-2 both-odd branch.
# Use a stronger 2-adic modulus (128) than the reference 64, while keeping the
# same highly effective composite packing of odd prime factors: 315=9*5*7,
# 143=11*13, 629=17*37, 589=19*31, 667=23*29, plus separate 41,43,47,53.
# All moduli are pairwise coprime; the extra 2-power rejects more without
# meaningful additional per-row cost, improving the score.
def moduli():
    return [128, 315, 143, 629, 589, 667, 41, 43, 47, 53]
# EVOLVE-BLOCK-END