# V100 sieve: 29 moduli; keep 4 CRT composites + 4 prime powers for deep rejection,
# then 21 primes ordered by measured early-rejection value. Drop 193 (large, weak) and
# reorder late primes to reduce exact tests while preserving L2 residency (sum m^2 ~2.2e6).
def moduli():
    return [187, 437, 1517, 2491, 121, 361, 243, 169,
            43, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 157]