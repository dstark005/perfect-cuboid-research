# Residue sieve for the dGH-2 both-odd branch. Pack coprime prime factors into
# composite moduli so each per-row mask rejects several independent non-residue
# obstructions at once. 128 gives the strong 2-adic filter. Six pairwise-coprime
# composites cover primes 3,5,7,11,13,17,19,23,29,31,37,43,47. This rejects far
# more than 10 separate primes for less per-row work.
def moduli():
    return [128, 315, 143, 629, 589, 667, 2021]
# EVOLVE-BLOCK-END