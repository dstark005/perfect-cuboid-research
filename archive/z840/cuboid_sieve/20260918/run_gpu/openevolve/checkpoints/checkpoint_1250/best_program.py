# Four high-rejection CRT composites and four prime powers give strong early rejection;
# then small odd primes handle the rare survivors. 32 moduli, sum m^2 ~8.9e6 bits fits L2.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 169, 243,
            29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
            79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            131, 139]