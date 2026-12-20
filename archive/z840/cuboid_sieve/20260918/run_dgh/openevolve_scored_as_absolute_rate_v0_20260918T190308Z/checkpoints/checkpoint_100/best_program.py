# dGH-2 both-odd sieve: drop the wide composites (63/65) whose per-row bitmask
# cost exceeds their weak small-factor rejection, and stack 64 (2-adic) with a
# run of the largest distinct coprime primes that fit the m^2 budget.
def moduli():
    """Moduli for the residue sieve. Each m rejects (p mod m, q mod m) where
    E(p,q) mod m is a quadratic non-residue; a pair is kept only if it passes
    every modulus. Per-row cost scales with the width m of the bitmask and the
    table costs m^2 to build, so a modulus pays only if its NEW prime factor
    rejects more than its cost. Wide composites (63=3^2*7, 65=5*13) tax every row
    with a full-width mask while their small factors buy little beyond the bare
    primes, so they are dropped. Bare distinct primes are cheap and disjoint; a
    larger prime rejects a bigger fraction per unit row-cost, so we take the
    largest coprime primes that keep sum(m^2) well under the 3e7 cap. 64 is kept
    because E = 0 (mod 16) in the both-odd branch, so it still tightens."""
    return [64, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]