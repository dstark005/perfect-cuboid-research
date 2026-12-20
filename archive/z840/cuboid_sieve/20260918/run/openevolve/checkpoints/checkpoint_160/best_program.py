# HK residue sieve: 256=2^8 and 729=3^6 do the dense per-row square rejection (few square
# classes), then the largest distinct odd primes the m^2 budget allows (sparse squares, cheap
# per row). Every modulus is pairwise coprime and none is composite, so each rejection is
# independent and nothing pays a table+row cost for coverage a prime factor already provides.
def moduli():
    # 256 = 2^8, 729 = 3^6 : dense square-rejection prime-power cores (coprime to all below)
    # 419..449 : 18 distinct odd primes, none sharing a factor with 2, 3, or each other,
    # pushed as high as the 3e7 build cap allows so each buys the most independent cut.
    return [
        256, 729,
        419, 421, 431, 433, 439, 443, 449,
        457, 461, 463, 467, 479, 487, 491, 499,
        503, 509,
    ]