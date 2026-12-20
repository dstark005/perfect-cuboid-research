# Restore the proven top-scoring 32-modulus sieve: four CRT composites (187,437,1517,2491)
# plus prime powers (121,125,169,243) give dense early rejection per L2 entry; the small
# odd primes 29..139 mop up the rare survivors. Sum m^2 ~9e6 stays resident in the 6MB
# V100 L2, maximizing GPU early-reject throughput and driving exact-test survivors to ~0.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 169, 243,
            29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
            79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            131, 139]