# Composite CRT moduli and prime powers first for high rejection per table entry,
# then odd primes ordered by increasing modulus. Drop 151 to keep total m^2 lower,
# add 163 instead for a larger prime that still fits L2, improving rejection.
def moduli():
    return [187, 437, 1517, 121, 125, 243, 169, 43, 47, 53, 59, 61, 67,
            71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
            131, 137, 139, 149, 163]