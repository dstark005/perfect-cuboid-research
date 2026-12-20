"""Independent replay for the three simultaneous profiles.
Only Python integers and rational arithmetic are used. Read the printed
primitive rows and recover both elliptic points without any rank routine.
"""
from fractions import Fraction as Q
from math import gcd,isqrt
from pathlib import Path
import sys

def add(m,P,T):
    if not P:return T
    if not T:return P
    x,y=P
    u,v=T
    if x==u and y==-v:return None
    s=(3*x*x-m*m)/(2*y) if x==u else (v-y)/(u-x)
    w=s*s-x-u
    return w,s*(x-w)-y

def times(m,P,k):
    R=None
    if k<0:P=(P[0],-P[1])
    for _ in range(abs(k)):R=add(m,R,P)
    return R

def on(m,P):
    x,y=P
    return y*y==x*(x*x-m*m)

def square(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator

def v2(n):return (n&-n).bit_length()-1

def verify(lines):
    boxes=[list(map(int,s.split()[4:])) for s in lines if s.startswith('x y z D ')]
    assert len(boxes)==3
    for i,(m,A,G,j,n) in enumerate([
      (609,(841,16820),(-567,5292),-3,4),
      (145,(Q(841,4),Q(17661,8)),(-144,204),-3,4),
      (210,(490,9800),(-150,1800),0,20)]):
        A,G=tuple(map(Q,A)),tuple(map(Q,G))
        assert on(m,A) and on(m,G)
        # The descent images of all three nonempty subset sums avoid
        # the four torsion classes. Test by direct rational square tests.
        for S in (A,G,add(m,A,G)):
            assert on(m,S)
            x=S[0]
            for a,b in ((1,1),(-1,m),(m,2*m),(-m,2)):
                assert not (square(x/a) and square((x+m)/b))
        W=A if i<2 else times(m,A,-2)
        V=add(m,times(m,W,j),times(m,G,n))
        assert on(m,V)
        x,y,z,D=boxes[i]
        assert gcd(x,y,z)==1 and x*x+y*y+z*z==D*D
        g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
        assert g*g==x*x+z*z and k*k==x*x+y*y and not square(y*y+z*z)
        assert {m/W[0],m/V[0]}=={Q(g*k+y*z,D*D),Q(g*k-y*z,D*D)}
        o,l,h=sorted((x,y,z),key=v2)
        assert (o,l,h)[i]==x
        assert (v2(o),v2(l),v2(h))==(0,2,4)
        assert [gcd(o,l),gcd(o,h),gcd(l,h),gcd(o,D),gcd(l,D),gcd(h,D)]==[1,21,20,1,1,29]
        # For the two low rows, v(R)=m/X(W+2R) has nonzero derivative.
        # At the high row sqrt(c*v(R)) has nonzero leading coefficient.
        c=m/W[0]
        if i<2:
            assert 4*m*W[1]/W[0]**2!=0 and square(1-c*c)
        else:
            assert square(m*c) and square(1+c) and square(1-c)
    print('Independent replay passed for all 3 rows, 9 subset images and 36 torsion comparisons')
if __name__=='__main__':
    assert __debug__
    verify(Path(sys.argv[1]).read_text().splitlines())
