# V100 sieve: fused CRT 187/437/1517 for high rejection per lookup, prime powers
# 121/125/256/243/169 for p-adic depth, and small primes 43..157; drop 929 to save cache.
def moduli():
    return [187, 437, 1517, 121, 125, 256, 243, 169, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131,
            137, 139, 157]