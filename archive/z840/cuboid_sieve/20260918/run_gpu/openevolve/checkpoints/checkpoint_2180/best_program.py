# V100 sieve: 33 moduli tuned for end-to-end throughput. Use four compact CRT  
# composites (517=11*47, 731=17*43, 779=19*41, 851=23*37) with small m^2 sum  
# (~1.1M) to leave L2 cache for prime powers (121,361,243,125) that give deep  
# p-adic rejection for 5,11,19,3. Then add primes from 53 upward ordered by  
# measured early-rejection value per L2 entry, skipping those already covered  
# by composites (11,17,19,31,41,43,47). The total table size stays under 3e7,  
# maximizing GPU throughput while keeping exact-test survivors at zero for the  
# best end-to-end score.  
def moduli():  
    return [517, 731, 779, 851, 121, 361, 243, 125,  
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,  
            101, 103, 107, 109, 113, 127, 131, 137, 139, 149,  
            151, 157, 163, 167, 173]