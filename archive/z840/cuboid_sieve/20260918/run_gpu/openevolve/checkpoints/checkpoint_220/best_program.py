# GPU residue sieve: evolve the 36-modulus set by dropping weak prime 13 and adding prime power 256;  
# retains small primes and prime powers (64,125,128,243) for strong non-residue filtering,  
# while keeping table sum ~2.6e6 within cache. The fresh modulus 256 has tiny table and high rejection.  
def moduli():  
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64,  
            67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 125, 127,  
            128, 131, 137, 139, 149, 151, 243, 256]