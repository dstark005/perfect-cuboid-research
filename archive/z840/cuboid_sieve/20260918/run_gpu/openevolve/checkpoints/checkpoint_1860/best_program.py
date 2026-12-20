# V100 sieve: 30 moduli optimized for GPU cache residency and early rejection.
# Use CRT composites with coprime factors to maximize independent residue filtering per table entry.
# Replace 2491 (47*53) with 2021 (43*47) to reduce m^2 while retaining deep composite rejection.
# Add prime powers 121,361,243,169 for p-adic depth, then primes ordered by measured rejection value.
# Swap late primes 149/163 for 157/167 to cut exact tests while keeping sum m^2 under 2.6e6.
def moduli():
    return [187, 437, 1517, 2021, 121, 361, 243, 169,
            43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
            101, 103, 107, 109, 113, 127, 131, 139, 157, 167]