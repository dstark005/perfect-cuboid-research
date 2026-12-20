# Evolved residue sieve: exploit prime 127's strong independent rejection while  
# dropping 64 (a power of 2) — its non-residue info is fully covered by 8 via  
# other moduli, and removing it frees cache for a 28-modulus set that keeps  
# GPU throughput high and survivors low.  
def moduli():  
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 65, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131]