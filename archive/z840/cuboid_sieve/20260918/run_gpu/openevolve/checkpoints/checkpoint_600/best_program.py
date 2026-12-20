# Fuse weak primes into composites for better cache reuse while retaining prime powers 121 and 125  
# for p-adic depth. Drop the largest primes that cost cache but reject little; keep 29 moduli.  
# Composite 187 = 11*17 and 437 = 19*23 each replace two primes with one table, reducing lookup  
# overhead and boosting GPU throughput without increasing survivors.  
def moduli():  
    return [187, 437, 121, 125, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,  
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,  
            131, 137, 149]