# V100 sieve: fused composites 187,437,1517 give high rejection per lookup;
# prime powers 121,125,256,243,169 add p-adic depth; small primes up to 157
# maximize GPU throughput; ordering puts most cost-effective moduli first.
def moduli():
    return [187, 437, 1517, 121, 125, 256, 243, 169, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131,
            137, 139, 157]