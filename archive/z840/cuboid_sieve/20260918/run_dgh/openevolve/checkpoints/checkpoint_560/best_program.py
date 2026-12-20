# dGH-2 both-odd sieve: 2048 captures the 2-adic constraint (E/256 must be 1 mod 8),
# and six pairwise-coprime odd composites pack 14 distinct odd primes into six mask passes.
def moduli():
    return [2048, 1155, 611, 731, 779, 851, 899]