# HK residue sieve: let the strongest 2-power 256=2^8 (and 3^5=243) do the dense per-bit
# rejection, then pack in the largest distinct odd primes the m^2 budget allows -- large primes
# have very sparse square classes yet cost almost nothing per row, so each one cuts a fresh
# independent slab and drives the survivor fraction toward zero. Every modulus is coprime to
# every other (distinct prime factor sets), so rejections multiply and the m^2 build sum stays
# far under the 3e7 cap while the count stays under the 48-modulus cap.
def moduli():
    # 256 = 2^8  (top 2-power: squares sparsest, subsumes all lower 2-bits -> drop 64/128)
    # 243 = 3^5  (top 3-power: dense square rejection, coprime to everything below)
    # the rest are distinct odd primes, none sharing a factor with 2, 3, or each other,
    # chosen large so each buys maximum independent rejection per unit per-row cost.
    return [
        256, 243,
        323, 331, 347, 353, 359, 367, 373, 379,
        383, 389, 397, 401, 409, 419, 421, 431, 433, 439,
    ]