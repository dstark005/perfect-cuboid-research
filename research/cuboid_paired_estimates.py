"""Independent arithmetic controls for the two-row estimate.
Only the final face identity needs old samples. No search or rank calculation.
"""
from fractions import Fraction as Q
from math import gcd,isqrt,log
from pathlib import Path


def check_arch(q,s,t):
    a=(s*s-q*t*t)**2
    b=4*s*t*(s+q*t)*(s+t)
    assert b>=0 and max(abs(s),abs(t))==1
    n=max(abs(s),q*abs(t))
    m1=max(a,b)
    n1=max(a,q*b)
    assert n**2 <=16*m1 and m1<=16*n**2
    assert max(n**4,q**2)<=16*n1 and n1<=16*max(n**4,q**2)
    assert a+b==(s*s+2*s*t+q*t*t)**2
    assert a+q*b==(s*s+2*q*s*t+q*t*t)**2


def arch():
    tests=0
    for m in [2,3,5,10,37,101,10**6,10**25,10**120]:
        q=Q(1,m*m)
        for j in range(65):
            r=Q(j,64)
            w=q+(1-q)*r
            for s,t in ((w,1),(-w,1),(q*r,1),(1,r),(q*(1+r),1),(Q(1,m),1)):
                check_arch(q,s,t)
                tests+=1
    print("exact archimedean checks",tests)


def height(q):
    return log(max(abs(q.numerator),q.denominator))


def faces():
    controls=Path("cuboid_joint_controls_500000.txt").read_text().splitlines()[1:]
    tests=0
    for line in controls:
        y,x,z,D=map(int,line.split()[:4])
        z=abs(z)
        assert x*x+y*y+z*z==D*D
        for x,z in ((x,z),(z,x)):
            f=isqrt(y*y+z*z)
            k=isqrt(x*x+y*y)
            A,B,C=gcd(x,y),gcd(y,z),gcd(x,z)
            assert gcd(A,B)==gcd(A,C)==gcd(B,C)==1
            X,V,Z=x//(A*C),y//(A*B),z//(B*C)
            r,s=Q(f,B*B),Q(k,A*A)
            assert r*r*B*B==A*A*V*V+C*C*Z*Z
            assert s*s*A*A==B*B*V*V+C*C*X*X
            assert (r*r*X*X+V*V*Z*Z)/(s*s*Z*Z+V*V*X*X)==Q(A,B)**2
            assert height(Q(A,B)**2)<=2*(height(r)+height(s))+4*log(X*V*Z)+2*log(2)+1e-10
            tests+=1
    print("exact two-face eliminations",tests)


if __name__=="__main__":
    arch()
    faces()
