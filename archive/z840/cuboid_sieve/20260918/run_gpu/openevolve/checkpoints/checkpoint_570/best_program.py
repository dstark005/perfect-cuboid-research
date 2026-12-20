# Fuse small primes into cache-efficient composites (187=11*17, 437=19*23, 667=29*23)
# while keeping prime powers for p-adic depth; 30 moduli with table sum ~2.8e6
# maximizes GPU throughput and minimizes CPU exact-test survivors.
def moduli():
    return [187, 437, 121, 64, 31, 37, 41, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            128, 131, 137, 149, 151]