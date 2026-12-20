# Evolved GPU residue sieve: use small prime core plus two prime powers for deeper rejection;  
# keep 36 moduli but replace weak primes 163,167,173,179 with 243 (3^5) and 256 (2^8),  
# table sum ~2.6e6, improves cache fit and non-residue filtering on V100.  
def moduli():  
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64,  
            67, 71, 73, 79, 81, 83, 89, 97, 101, 103, 107, 109,  
            127, 131, 137, 149, 151, 157, 243, 256, 263, 269]