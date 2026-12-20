# EVOLVE-BLOCK-START
# Residue sieve for the HK cuboid body-diagonal square test. Use the two densest
# prime powers 256=2^8 and 243=3^5 (square classes are sparsest there, so each
# rejects a big slab of (h,k)) plus a ladder of large, distinct, pairwise-coprime
# primes. Every modulus is coprime to the rest, so rejections multiply and the
# survivor fraction collapses toward zero. All m<=4096 and 17<=48 moduli.
def moduli():
    # m^2 budget: 256^2 + 243^2 = 65536+59049 = 124585.
    # Then 15 large distinct odd primes, each coprime to 2,3 and to each other.
    #   sum(prime^2) = 397^2+389^2+383^2+379^2+373^2+367^2+359^2+353^2+349^2
    #                 +347^2+337^2+331^2+317^2+313^2+311^2
    #                = 149609+151321+146689+143641+139129+134689+128881+124609+121801
    #                 +120409+113569+109561+100489+97969+96721 = 1849086
    #   total = 124585 + 1849086 = 1973671  << 3e7 cap (room left; primes are the
    #   independent-rejection driver, so keep the strong prime-power core intact).
    return [
        256, 243,
        397, 389, 383, 379, 373, 367, 359, 353,
        349, 347, 337, 331, 317, 313, 311,
    ]
# EVOLVE-BLOCK-END