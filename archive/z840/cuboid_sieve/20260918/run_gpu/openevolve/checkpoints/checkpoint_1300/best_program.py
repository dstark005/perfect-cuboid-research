# Replace redundant standalone primes 37,41,47,53 with new primes 149..163 after strong early composites and prime powers, keeping 32 moduli and cache-friendly order.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 169, 243,
            29, 31, 43, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 139, 149, 151, 157, 163]