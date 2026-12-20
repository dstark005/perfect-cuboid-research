"""Independent signed-sum search with Euclid's parametrization at the full lcm.

Uses neither Gaussian multiplication nor divisors of X^4. All square tests are
integer square roots. The second CRT variable is eliminated in the opposite order.
"""
from collections import defaultdict
from math import gcd, isqrt, lcm

import sympy as sp


def main(bound=625):
    roots=[i for i in range(5,bound+1) if all(p%4==1 for p in sp.factorint(i))]
    lengths={lcm(m,n) for m in roots for n in roots}
    largest=max(lengths)
    legs=defaultdict(list)
    for u in range(2,isqrt(largest)+1):
        for v in range(1,u):
            h=u*u+v*v
            if h>largest:
                break
            if (u-v)%2==0 or gcd(u,v)!=1:
                continue
            for L in range(h,largest+1,h):
                if L in lengths:
                    legs[L].append(((u*u-v*v)*(L//h),2*u*v*(L//h)))
    products=cosines=reduced=complements=0
    for m in roots:
        for n in roots:
            L=lcm(m,n)
            R,S=(L//n)**2,(L//m)**2
            for x,f in legs[L]:
                products+=1
                A=x*f
                assert A%12==0 and x*x+f*f==L*L
                # K-A = 24*R*j. Imposing K+A = 0 mod 24*S gives j mod S.
                j=(-A//12 * pow(R,-1,S))%S
                step=24*R*S
                base=(A+24*R*j)%step
                for K in range(base or step,L*L,step):
                    if K==A:
                        continue
                    assert (K+A)%(24*S)==(K-A)%(24*R)==0
                    for X in (x,f):
                        z=K*K+X**4
                        C=isqrt(z)
                        if C*C!=z or C>=L*L:
                            continue
                        cosines+=1
                        if gcd((K+A)//S,m)!=1 or gcd((K-A)//R,n)!=1:
                            continue
                        reduced+=1
                        r=L**4-C*C
                        complements+=int(isqrt(r)**2==r)
    result=products,cosines,reduced,complements
    print("Independent full-lcm counts at",bound,result)
    assert result==(58151,1355,704,0)


if __name__=="__main__":
    main()
