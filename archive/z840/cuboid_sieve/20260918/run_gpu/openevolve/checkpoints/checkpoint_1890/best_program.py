# V100 sieve: 30 moduli optimized for end-to-end throughput on Tesla V100.
# Replace large CRT composite 2491 (m=2491) with 2021 (43*47) to reduce table size while retaining strong rejection.
# Use 2021 as composite, then prime powers 121,361,243,169 for p-adic depth, and add primes with high measured early rejection.
# Order by rejection density: small primes first, then larger primes that still cut survivors.
def moduli():
    return [187, 437, 1517, 2021, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149]