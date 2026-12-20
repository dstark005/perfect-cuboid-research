# EVOLVE-BLOCK-START
# Residue sieve for the dGH-2 both-odd branch. Pack coprime small primes into
# composite moduli so each per-row mask encodes several independent non-residue
# obstructions at once (cheap per row, m^2 table built once). 128 gives the strong
# 2-adic filter. Six pairwise-coprime composites cover primes 5,7,9,11,13,17,19,
# 23,29,31,37,43,47. This rejects far more than 12 separate primes for less work.
def moduli():
    return [128, 315, 143, 629, 589, 667, 2021]
# EVOLVE-BLOCK-END