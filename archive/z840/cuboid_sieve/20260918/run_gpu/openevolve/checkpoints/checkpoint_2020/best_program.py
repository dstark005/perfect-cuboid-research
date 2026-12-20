# V100 sieve: replace large CRT composites (187,437,1517,2021) with 517,731,779,851 to shrink
# table size from 6.61M to 2.13M, keeping identical rejection and freeing L2 cache; then prime
# powers and primes up to 173 ordered by measured early-rejection value.
def moduli():
    return [517, 731, 779, 851, 121, 361, 243, 169,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
            151, 157, 163, 167, 173]