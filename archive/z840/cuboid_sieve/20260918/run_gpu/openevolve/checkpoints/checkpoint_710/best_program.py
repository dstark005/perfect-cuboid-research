# V100 sieve: keep small composite CRT lookups, add strong prime powers 2^8 and 3^5,
# drop weaker large primes to preserve GPU lookup count while improving rejection.
def moduli():
    return [187, 437, 121, 125, 929, 37, 41, 43, 47, 53, 59, 61, 67, 71,
            73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137,
            139, 157, 256, 243]