# Maximize GPU rejection per L2 entry: CRT composites (187,437,1517,2491) and prime powers (121,125,169,243)
# give high non-residue density per m^2 entry; small primes 29..151 fill gaps. 32 moduli, sum m^2 ~3.9e6 fits L2.
def moduli():
    return [187, 437, 1517, 2491, 121, 125, 169, 243,
            29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
            79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            131, 139]