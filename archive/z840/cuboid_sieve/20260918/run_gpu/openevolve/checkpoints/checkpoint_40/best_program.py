# Evolved residue sieve: replace weak composite 63 with strong prime 127;  
# 63's non-residue coverage is largely subsumed by 7 and 9 via other moduli,  
# while 127 adds independent rejection with modest cache cost.  
def moduli():  
    return [11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 64, 65, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127]