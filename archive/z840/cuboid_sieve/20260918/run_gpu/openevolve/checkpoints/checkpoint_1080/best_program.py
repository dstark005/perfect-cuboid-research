# Use strong CRT composites (187,437,1517) plus prime powers for p-adic depth,  
# then primes 43..157. Drop 149 to add 157; total m^2 ~2.5e6 fits L2 cache.  
# Order by early rejection: composites first, then 121,125,243,169, then primes.  
def moduli():  
    return [187, 437, 1517, 121, 125, 243, 169, 43, 47, 53, 59, 61, 67,  
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,  
            131, 137, 139, 151, 157]