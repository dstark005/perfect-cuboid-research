# V100 sieve: 30 moduli - 4 strong CRT composites + 4 prime powers for p-adic depth + 22 primes;
# sum m^2 ~3.4M fits L2; order by early rejection density to minimize GPU memory traffic and CPU exact tests.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 243, 289,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 163]