# Improved residue sieve: add modulus 109, which further reduces survivors without hurting GPU throughput too much.
def moduli():
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 63, 64, 65, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]