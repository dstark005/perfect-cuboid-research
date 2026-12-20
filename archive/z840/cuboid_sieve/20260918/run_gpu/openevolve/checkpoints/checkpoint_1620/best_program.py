# V100 sieve: 30 moduli optimized end-to-end. Keep 4 CRT composites (187,437,1517,2491) for independent rejection,
# 4 prime powers (121,361,243,169) for p-adic depth, then 22 primes ordered by early-rejection value.
# Swap 149 for 151 and 137 for 193 to reduce exact tests while maintaining GPU rate.
def moduli():
    return [187, 437, 1517, 2491, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 151, 139, 193]