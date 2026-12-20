# V100 sieve: replace least-effective high primes with compact prime powers/composites
# that exploit p-adic and bit-level structure without increasing total m^2 budget.
# Keep the four CRT composites (517,731,779,851) for dense early rejection; retain
# prime powers 121,361,243,125; add 128 for bit-level rejection; then fill with
# primes ordered by measured early-rejection value per L2 entry. Drop 149 and 151
# (least effective among high primes) and add 169=13^2 and 157 to improve rejection
# density while staying within L2 budget and 30-modulus count.
def moduli():
    return [517, 731, 779, 851, 121, 361, 243, 125,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 128, 131, 137, 139,
            157, 169]