# dGH-2 both-odd sieve: 2048=2^11 gives the strong 2-adic filter (rejects ~75% of odd residues),
# and six pairwise-coprime odd composites pack 19 distinct odd primes into six per-row mask passes.
def moduli():
    return [2048, 1155, 611, 731, 779, 851, 899]