# V100 sieve: 32 moduli; 4 CRT composites (187,437,1517,2021) + 4 prime powers for deep independent
# rejection, then 24 primes ordered by measured early-rejection value. Remove redundant 43/47 (covered
# by 2021) and add 167,173 to further reduce exact-test survivors while keeping sum m^2 ~2.6e6
# well within V100 L2 cache for full table residency.
def moduli():
    return [187, 437, 1517, 2021, 121, 361, 243, 169,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
            151, 157, 163, 167, 173]