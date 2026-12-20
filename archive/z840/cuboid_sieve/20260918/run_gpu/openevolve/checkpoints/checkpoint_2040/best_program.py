# V100 sieve: 33 moduli; 4 compact CRT composites (517,731,779,851) give dense early
# rejection with small m^2 (~1.1M) that stays in L2 cache; 4 prime powers (121,361,243,169)
# add p-adic depth; 25 primes up to 173 ordered by early-rejection value. Total m^2 ~2.1e6.
def moduli():
    return [517, 731, 779, 851, 121, 361, 243, 169,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
            151, 157, 163, 167, 173]