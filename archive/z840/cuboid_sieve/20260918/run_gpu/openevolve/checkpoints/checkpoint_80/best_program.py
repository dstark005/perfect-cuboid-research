# GPU residue sieve: compact small-prime set plus fresh composites (65,125) and prime powers (64)
# that add rejection per cache byte better than extra mid-range primes (which cost table size).
def moduli():
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64, 65, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 125, 127, 131,
            137, 139, 149, 151, 157, 163]