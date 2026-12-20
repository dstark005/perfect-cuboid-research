# Replace the 2-adic modulus 128 (which rejects nothing: odd p,q give E with v2=8, so E≡0 mod 128) with 2048=2^11, which rejects 75% of 2-adic residue classes at the same per-row cost.
def moduli():
    return [2048, 1155, 611, 731, 779, 851, 899]