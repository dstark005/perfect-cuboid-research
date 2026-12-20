# EVOLVE-BLOCK-START
# Pack coprime prime factors into few composite moduli so each one applies several
# independent prime constraints at small-modulus row cost, multiplying down the keep rate.
def moduli():
    # 64 is cheap and captures the 2-adic residue structure for odd p,q.
    # 315=3*5*7, 693=3^2*7*11, 253=11*23, 323=17*19, 391=17*23, 418=2*11*19,
    # 551=19*29, 609=3*7*29, 671=11*61: together they cover primes
    # 3,5,7,11,17,19,23,29,61 - far more independent factors than the same count of
    # single primes, so the joint keep fraction collapses while per-row cost stays low.
    return [64, 315, 693, 253, 323, 391, 418, 551, 609, 671]
# EVOLVE-BLOCK-END