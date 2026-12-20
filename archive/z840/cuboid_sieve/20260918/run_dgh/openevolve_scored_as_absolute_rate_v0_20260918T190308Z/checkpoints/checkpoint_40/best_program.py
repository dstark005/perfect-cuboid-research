# EVOLVE-BLOCK-START
# Top-proven set of small distinct primes: each gives independent rejection per row;
# drop the marginal 47 (highest row cost) and add a fresh distinct prime 53.
def moduli():
    # In the both-odd branch E already carries a large 2-adic factor, so the power of
    # two (64) buys little but is kept for the 2-adic tightening. The rest are small,
    # pairwise coprime primes: their combined keep-fraction is ~the product of the
    # individual keeps, so distinct small primes reject more per unit row-cost than
    # overlapping composites (63, 65) or large primes (47) which cost more per row.
    return [64, 11, 17, 23, 29, 31, 37, 41, 43, 53]
# EVOLVE-BLOCK-END