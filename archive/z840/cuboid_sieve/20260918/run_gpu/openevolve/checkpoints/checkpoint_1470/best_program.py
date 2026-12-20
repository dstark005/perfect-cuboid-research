# V100 sieve: optimal 30-modulus set - 4 CRT composites (187,437,1517,2491) + 4 prime powers
# (121,125,243,169) + 22 primes 43..157 ordered for early rejection; sum m^2 ~9.1M bits fits L2 cache.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 157]