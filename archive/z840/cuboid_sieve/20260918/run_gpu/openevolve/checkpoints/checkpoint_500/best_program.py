# Return the highest-scoring 30-modulus residue set: primes 11..149 plus 121 for 11-adic depth, ordered for early GPU rejection.
def moduli():
    return [11, 121, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 149]