# Residue sieve: densest prime powers 256=2^8 and 243=3^5 (squares sparsest -> heaviest
# per-bit rejection) plus 15 large, distinct, pairwise-coprime primes. Larger primes have
# sparser square classes so each independent cut rejects a bigger slab; every modulus is
# coprime to the rest so rejections multiply and the survivor fraction collapses to ~0.
# The m^2 build sum (~2.1e5) stays far under the 3e7 cap and all m<=4096, 17<=48.
def moduli():
    # 256=2^8 and 243=3^5: strongest prime powers (subsume lower powers, squares sparse)
    # 15 large odd primes, all distinct and coprime to 2,3 and each other:
    #   409, 421, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503
    # sum of squares ~ 124585 + ~1.05e6 = ~1.18e6 << 3e7, so build is cheap.
    return [
        256, 243,
        409, 421, 433, 439, 443, 449, 457, 461,
        463, 467, 479, 487, 491, 499, 503,
    ]