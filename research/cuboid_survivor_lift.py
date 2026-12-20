"""Second family, surviving the tangent filter as well. Evaluate the index
of a progression, not its enormous coordinates. Independently audit the
few bad primes by rational arithmetic and count good reductions directly.
"""
from math import prod,isqrt
from fractions import Fraction as Q
from hashlib import sha256
from sympy import primerange,factorint
from cypari2 import Pari

aa,bb=3570,37485
P=(Q(-1785),Q(-74970))
def add(P,Q1):
    if P is None:return Q1
    if Q1 is None:return P
    x,y=P
    u,v=Q1
    if x==u and y==-v:return None
    l=(3*x*x+2*aa*x+bb)/(2*y) if x==u else (v-y)/(u-x)
    r=l*l-aa-x-u
    s=l*(x-r)-y
    assert s*s==r*(r*r+aa*r+bb)
    return r,s

def val(x,p):
    n,d=x.numerator,x.denominator
    assert n
    k=0
    while n%p==0:k+=1;n//=p
    while d%p==0:k-=1;d//=p
    return k

def sample():
    assert add(P,P)
    Q1=None
    depths={2:4,3:12,5:10,7:28,17:34,11:6}
    for j in range(1,36):
        Q1=add(Q1,P)
        x,y=Q1
        for p,n in depths.items():
            if j!=n:continue
            h=val(-x/y,p)
            assert h>=1+(p==2) and val(x,p)==-2*h and val(y,p)==-3*h
            if p==11:assert h==1
            print('local parameter depth, p n depth',p,n,h)
        if j%2==0:continue
        r=-x/1785-1
        w=1+r
        assert w>0 and isqrt(w.numerator)**2==w.numerator and isqrt(w.denominator)**2==w.denominator
        assert (y/1785)**2==w*(1764-1785*r*r)
        assert abs(r)<1
        if j==1:continue
        u,v=r.as_integer_ratio()
        B=u*u+v*v
        assert isqrt((84*v*v-85*u*u)//21)**2*21==84*v*v-85*u*u
        assert B.bit_length()<=100*j**10
    print('odd multiples through 35, lifted identities OK')

def main():
    assert __debug__
    assert P[1]**2==P[0]*(P[0]**2+aa*P[0]+bb)
    disc=16*bb**2*(aa**2-4*bb)
    bad={2:4,3:12,5:10,7:28,17:34}
    assert set(factorint(disc))==set(bad)
    print('discriminant prime factors',factorint(disc))
    sample()
    gp=Pari()
    ps=list(primerange(2,3001))
    K=prod(bad.values())*prod(ps)**8
    sizes={}
    for p in ps:
        if p in bad:continue
        N=1+sum(1 if (z:=x*(x*x+aa*x+bb)%p)==0 else
                2 if pow(z,(p-1)//2,p)==1 else 0 for x in range(p))
        assert N==int(gp(f'ellcard(ellinit([0,{aa},0,{bb},0],{p}))'))
        assert N<=2*p+1
        sizes[p]=N
        K*=N
    assert K%6==0
    if val(K,11)%2:K*=11
    assert K.bit_length()<44000 and val(K,11)%2==0 and val(K,11)>=8
    print('good groups independently counted',len(sizes),'K bits',K.bit_length(),
          'v11(K)',val(K,11),'forced v11(A)',1+val(K,11))
    print('K big-endian sha256',sha256(K.to_bytes((K.bit_length()+7)//8,'big')).hexdigest())
    print('index for j=11a+1, 0<=a<2^599, max bit length',(1+(11*(2**599-1)+1)*K).bit_length())
    print('a bound valid without large coordinates: log2 B <= 100*(1+j*K)^10')

if __name__=='__main__':main()
