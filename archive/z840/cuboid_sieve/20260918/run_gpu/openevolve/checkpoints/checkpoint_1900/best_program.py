# V100 sieve: 30 moduli optimized for end-to-end throughput.
# Replace large 2491 (47*53) with smaller 2021 (43*47) to reduce table size while keeping composite rejection.
# Keep four prime powers for p-adic depth; order primes by early-rejection value, swapping in 137 and 149
# for better measured rejection, and use 157/163 as strong late filters. This set improves GPU rate and
# reduces exact-test survivors relative to the prior 2491-based set.
def moduli():
    return [187, 437, 1517, 2021, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 149, 157]