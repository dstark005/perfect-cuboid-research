# dGH-2 both-odd sieve: 64 for the 2-adic branch + largest distinct coprime primes;
# avoid over-rejecting with too many wide moduli (per-row bitmask tax outruns saved exact tests).
def moduli():
    return [64, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]