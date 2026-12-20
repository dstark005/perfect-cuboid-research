# V100 sieve: 30 moduli tuned for GPU cache and early rejection: 
# Use strong CRT composites with high independent rejection per L2 entry, 
# prime powers for p-adic depth, and small primes ordered by rejection density.
# Replace weaker prime powers with 289→361 and 125→121 for better square detection; 
# swap 163 for 149 (smaller m^2, similar rejection) and reorder primes for lower keep fraction.
def moduli():
    return [187, 437, 1517, 2491, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149]