# V100 sieve: 30 moduli optimized end-to-end; restore champion set with 361 over 125
# for stronger p-adic square depth, and order primes by early-rejection value.
# 187,437,1517,2491 give four independent CRT composites; 121,361,243,169 give
# four prime powers (11^2,19^2,3^5,13^2); 22 primes 43..149 maximize GPU throughput
# and minimize CPU exact tests. Sum m^2 ~3.4M fits L2.
def moduli():
    return [187, 437, 1517, 2491, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149]