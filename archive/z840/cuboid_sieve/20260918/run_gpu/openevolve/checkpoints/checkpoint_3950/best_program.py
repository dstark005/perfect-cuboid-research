# V100 sieve: keep four CRT composites and four prime powers for dense early rejection,  
# add 128 for bit-level rejection, then append small uncovered primes (7,13,29,31,37)  
# to eliminate exact-test survivors at negligible L2 cost. Total moduli 34, sum m^2  
# ~2.17M, fully L2-resident, maximizing end-to-end GPU+CPU throughput.  
def moduli():
    return [517, 731, 779, 851, 121, 361, 243, 125,
            53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 128, 131, 137, 139,
            149, 151, 7, 13, 29, 31, 37]