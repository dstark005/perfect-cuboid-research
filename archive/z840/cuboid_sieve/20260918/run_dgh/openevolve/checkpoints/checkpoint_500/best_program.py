# dGH-2 both-odd sieve: 2048=2^11 captures the 2-adic constraint (E/256 must be 1 mod 8),
# six pairwise-coprime odd composites pack 16 distinct primes into 6 mask passes.
def moduli():
    return [2048, 1155, 611, 731, 779, 851, 899]