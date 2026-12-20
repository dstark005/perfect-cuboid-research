# V100 sieve: 30 moduli tuned for max end-to-end throughput. Four compact CRT
# composites (517,731,779,851) and prime powers (121,361,243,125) give dense early
# rejection with small m^2 that stays in L2; 128=2^7 adds bit-level rejection; then
# primes from 53 upward skipping factors already covered, ordered by measured
# rejection value per L2 entry. Total table size ~2.1M keeps all tables resident in
# L2, maximizing GPU rate while driving exact-test survivors to zero.
def moduli():
    return [517, 731, 779, 851, 121, 361, 243, 125,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 128, 131, 137, 139,
            149, 151]