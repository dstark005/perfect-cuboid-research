"""Three linked half-angles with two exact squares, a nonsquare third
parameter and all six square roots locally at every prescribed prime.
The three squared lengths below are not claimed to be rational squares.
"""
from math import gcd,isqrt,prod
from fractions import Fraction as Q
from itertools import product
from sympy import primerange

P=(3,5,7,11,13,19,29,37,61)


def square(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator


def local(x,p):
    assert x
    def remove(n):
        v=0
        while n%p==0:n//=p;v+=1
        return v,n
    r,u=remove(x.numerator)
    s,v=remove(x.denominator)
    return (r-s)%2==0 and ((u*v)%8==1 if p==2 else pow(u*v,(p-1)//2,p)==1)


def tables():
    failures=[]
    for p in primerange(3,151):
        sq={i*i%p for i in range(1,p)}
        hits=0
        for a,b in product(sq,repeat=2):
            u,v=a+b,1-a*b
            if all(y%p in sq for y in ((1-a*a)*(1-b*b),u*u-v*v,(1-a*a)*u*v)):
                hits+=1
                break
        if not hits:failures.append(p)
    assert tuple(failures)==P
    print('empty nonzero-square pair tables through 150',failures,'product',prod(P))
    for p in (29,37,61):
        roots={j*j%p:j for j in range(p)}
        vals=sorted(r for r in roots if r and (1-r)%p in roots)
        rows=[]
        for a,b,c in product(vals,repeat=3):
            if not a<=b<=c or (a+b+c-1)%p:continue
            i,j,k=[roots[r] for r in (a,b,c)]
            f,g,h=[roots[(1-r)%p] for r in (a,b,c)]
            signs=[v%p in roots for v in (i*(g*h+j*k),j*(f*h+i*k),k*(f*g+i*j))]
            assert sum(signs)==1
            rows.append(((a,b,c),(a,b,c)[signs.index(True)]))
        print('prime',p,'ordered squares and only possible flat entry',rows)


def sample(H):
    ps=list(primerange(2,H+1))
    K=4*prod(ps)
    m=3*K**4+1
    assert gcd(K,m)==1 and m>2*K**4
    x=Q(K,m)
    a,b=(1-x**4)**2,x*x
    u,v=a+b,1-a*b
    c=v/u
    w=1-3*x**4/2+2*x**6+3*x**8/8
    W=w*m**9
    assert W.denominator==1 and (u*v*m**18).denominator==1
    assert (W-1)**2<u*v*m**18<W**2
    assert a*b+b*c+a*c==1 and 0<a<1 and 0<b<1 and 0<c<1
    assert square(a) and square(b) and not square(c)
    A,B,C=((1-t*t)/(2*t) for t in (a,b,c))
    edges=(B*C,C*A,A*B)
    lengths=edges+tuple(1-y for y in edges)
    assert sum(edges)==1 and all(0<y<1 for y in lengths)
    assert not square(edges[2])
    assert all(local(y,p) for y in lengths+(a,b,c) for p in ps)
    print('through',H,'places',len(ps),'height bits of squared edges',
          [y.denominator.bit_length() for y in edges],
          'global square flags',[square(y) for y in lengths],
          'all six lengths and all three parameters local squares')


def recovery():
    # Check rational identities, including the nonsquare cases. The products
    # stand for squared lengths. Positivity is tested before any division.
    samples=0
    for L in range(2,20):
        for Q0 in range(2,20):
            for M in range(1,L):
                if gcd(M,L)!=1:continue
                for T in range(1,Q0):
                    if gcd(T,Q0)!=1:continue
                    U,V=M*Q0+T*L,L*Q0-M*T
                    if U<=V:continue
                    a,b,c=Q(M,L),Q(T,Q0),Q(V,U)
                    x,y,z=(1-a*a)*b*c,(1-b*b)*c*a,(1-c*c)*a*b
                    R=(L*Q0*U)**2
                    assert (R*x,R*y,R*z)==((L*L-M*M)*T*Q0*U*V,
                        (Q0*Q0-T*T)*M*L*U*V,(U*U-V*V)*M*T*L*Q0)
                    D=2*a*b*c
                    assert R*D==2*M*T*V*L*Q0*U and x*y+y*z+z*x==D*D
                    assert y*z+(a*(b+c))**2*x==D*D
                    assert x*y/(D*D)==Q((L*L-M*M)*(Q0*Q0-T*T),4*M*L*T*Q0)
                    samples+=1
    print('positive rational parameter pairs, exact squared recovery',samples)



if __name__=='__main__':
    assert __debug__
    tables()
    recovery()
    for h in (61,997):sample(h)
