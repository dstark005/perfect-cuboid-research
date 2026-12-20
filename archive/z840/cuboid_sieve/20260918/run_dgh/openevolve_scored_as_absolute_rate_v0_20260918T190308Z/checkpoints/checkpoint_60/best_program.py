# Residue sieve: shift to larger distinct coprime primes (bigger per-row rejection) + 64 for 2-adic tightening.
def moduli():
    # In the both-odd branch E already carries a large 2-adic factor, so 64 only
    # tightens (kept). For odd moduli, keep fraction ~ product of individual keeps,
    # and a larger prime rejects a bigger fraction per unit row-cost, so distinct
    # larger primes beat small/overlapping ones. Sum of m^2 stays well under 3e7.
    return [64, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]