# EVOLVE-BLOCK-START
# dGH-2 both-odd branch residue sieve. Revert to the 7-modulus shape that scored 5.5x:
# per-row cost (one bitmask pass per modulus) matters more than raw modulus count, so
# dropping the 4 weak standalone primes (43,47,53,59) that slowed the current set is
# worth more than the rejection they added. Keep 128 for the strong, cheap 2-adic filter
# (odd p,q gives E=0 mod 16, so higher 2-powers still discriminate), pack the strongest
# odd primes into pairwise-coprime composites 315=9*5*7, 143=11*13, 629=17*37,
# 589=19*31, 667=23*29, and cover 43&47 together in 2021=43*47 (one pass, not two).
# All 7 moduli are pairwise coprime so no rejection is wasted on overlap, sum of m^2 is
# far under the 3e7 cap, and each extra modulus rejects independently of the others.
def moduli():
    return [128, 315, 143, 629, 589, 667, 2021]
# EVOLVE-BLOCK-END