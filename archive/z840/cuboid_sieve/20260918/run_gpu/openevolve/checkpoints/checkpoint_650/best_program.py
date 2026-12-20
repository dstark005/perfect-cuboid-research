# V100 sieve: fuse small primes into CRT composites to reduce lookups; use prime powers for depth;
# drop weak moduli and add strong primes to push survivors near zero while keeping tables in L2.
def moduli():
    return [187, 437, 121, 125, 929, 37, 41, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            131, 137, 139, 149, 151, 157]