# EVOLVE-BLOCK-START
# dGH-2 both-odd branch: pack each strong small prime factor into its own coprime composite
# so the rejection of 3,5,7,11,13,17,19,23,29,31,37 arrives at fixed per-row cost (one pass
# per modulus, not per prime), add a cheap 2-adic 256 (E is 0 mod 16 so higher 2-powers are
# still discriminating and the 256 table is cheaper than 128), and add two large coprime
# primes for extra independent rejection. All moduli are pairwise coprime (no overlap waste),
# sum of m^2 is well under 3e7, and the per-row cost is dominated by the two biggest composites.
def moduli():
    """Moduli for the residue sieve. Pairwise coprime: a 2-adic 256, composites 315=3^2*5*7,
    143=11*13, 629=17*37, 589=19*31, 667=23*29, and independent primes 41 and 53. Coprime
    composites let us keep every strong small factor without the per-prime row passes that
    separate small primes would cost."""
    return [256, 315, 143, 629, 589, 667, 41, 53]
# EVOLVE-BLOCK-END