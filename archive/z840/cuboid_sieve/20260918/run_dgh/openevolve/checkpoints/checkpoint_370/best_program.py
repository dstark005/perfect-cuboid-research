# Residue sieve for dGH-2 both-odd: pack the strongest rejecting prime factors
# into as few pairwise-coprime composites as possible. 128 is the 2-adic layer
# (E is 0 mod 16 here). 315=3^2*5*7, 2431=11*13*17, 437=19*23, 899=29*31,
# 1517=37*41, 2021=43*47: 7 passes cover 15 distinct primes including 41,
# while keeping total m^2 build ~1.34e7.
def moduli():
    return [128, 315, 2431, 437, 899, 1517, 2021]