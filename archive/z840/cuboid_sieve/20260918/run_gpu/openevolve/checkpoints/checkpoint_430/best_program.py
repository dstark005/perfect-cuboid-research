# Evolved residue sieve: use 30 moduli, drop weak prime 139 (overlap with 19), add prime powers 121 and 149  
# for independent p-adic rejection; table sum ~2.5e6, preserves V100 cache, reduces survivors and CPU tail.  
def moduli():  
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,  
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113,  
            121, 127, 131, 137, 149]