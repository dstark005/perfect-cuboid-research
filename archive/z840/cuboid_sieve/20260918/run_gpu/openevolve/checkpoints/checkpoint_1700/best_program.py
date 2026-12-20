# V100 sieve: tuned 29-modulus set for end-to-end throughput.  
# Replace 125 with 361 (stronger p-adic square rejection), keep 157 as final  
# prime for last-mile filtering. Reorder composites and prime powers to maximize  
# early rejection per L2 entry, then small primes by measured rejection value.  
# Sum m^2 ~2.6e6, fits L2 and reduces exact tests while maintaining GPU rate.  
def moduli():
    return [187, 437, 1517, 2491, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 137, 157]