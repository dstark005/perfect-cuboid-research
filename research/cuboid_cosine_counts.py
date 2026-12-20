"""Independent count using Möbius inversion on odd common divisors."""
from math import isqrt
from sympy import mobius


def lattice(H):
    total=0
    for i in range(2,isqrt(H)+1):
        j=min(i-1,isqrt(H-i*i))
        total+=(j+(i%2==0))//2
    return total


def labels(H):
    return 2*sum(int(mobius(d))*lattice(H//(d*d)) for d in range(1,isqrt(H)+1,2))


if __name__=='__main__':
    old=0
    for h in (100000,1000000,10000000,40000000):
        n=labels(h)
        print("B through",h,"cumulative",n,"increment",n-old)
        old=n
