# V100 sieve: combine strong CRT composites (187,437,1517) with prime powers for  
# p-adic depth (121,125,243,169), and small primes; drop weak 157 to fit 30 moduli.  
# Order for early GPU rejection; total m^2 ~2.3e6 keeps cache residency.  
def moduli():  
    return [187, 437, 1517, 121, 125, 243, 169, 43, 47, 53, 59, 61, 67,  
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,  
            131, 137, 139, 149, 151]