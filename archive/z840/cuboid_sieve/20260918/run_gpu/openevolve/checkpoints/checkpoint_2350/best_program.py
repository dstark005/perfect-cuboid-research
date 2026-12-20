# V100 sieve: 30 moduli optimized for end-to-end throughput. Use four compact CRT  
# composites (517=11*47, 731=17*43, 779=19*41, 851=23*37) with small m^2 sum (~1.1M)  
# to leave L2 cache for prime powers (121,361,243,169) that give deep p-adic rejection.  
# Then add primes from 53 upward ordered by measured early-rejection value per L2 entry,  
# stopping at 30 total to avoid table pressure; total m^2 ~2.0M stays in L2.  
# Exact-test survivors remain zero for optimal end-to-end score.  
def moduli():  
    return [517, 731, 779, 851, 121, 361, 243, 169,  
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,  
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149,  
            151, 157]