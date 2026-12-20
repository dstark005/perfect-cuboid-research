"""Common gcd triangle for cyclic cosine pairs, and matched independent controls.
Run with Python, SymPy and cypari2. No floating rank tests or precomputed
ranks are used. The reconstructed controls each have only two required faces.
"""
from collections import Counter
from fractions import Fraction as Q
from math import gcd,isqrt,lcm,prod
from pathlib import Path
from cypari2 import Pari
from sympy import factorint

gp=Pari()
def val2(x):
    assert x>0
    return (x&-x).bit_length()-1
def sq(x):
    return x>=0 and isqrt(x.numerator)**2==x.numerator and isqrt(x.denominator)**2==x.denominator
def root(x):
    assert sq(x)
    return Q(isqrt(x.numerator),isqrt(x.denominator))
def cl(x):
    assert x
    return (1 if x>0 else -1)*prod(p for p,e in factorint(abs(x.numerator*x.denominator)).items() if e%2)
def curve(m):
    return gp.ellinit([0,0,0,-m*m,0])
def point(m,t):
    x=m/t
    return gp('[%s,%s]'%(x,root(x**3-m*m*x)))
def cosine(m,P):
    return Q(m)/Q(str(P[0]))
def decode(c,v):
    c,v=sorted([c,v],reverse=True)
    x,s,d=root(c*v),root((1+c)*(1-v)),root((1-c)*(1+v))
    legs=x,(s+d)/2,(s-d)/2
    D=lcm(*(r.denominator for r in legs))
    return tuple(int(i*D) for i in legs)+(D,)
def profile(R):
    x,y,z,D=R
    assert min(R)>0 and gcd(x,y,z)==1 and D**2==x**2+y**2+z**2
    assert all(sq(x*x+i*i) for i in (y,z))
    if sq(y*y+z*z):raise RuntimeError(('check full box',R))
    o,l,h=sorted((x,y,z),key=val2)
    assert o%2==D%2==1 and val2(l)>=2
    return (o,l,h).index(x),(val2(l),val2(h),gcd(o,l),gcd(o,h),gcd(l,h),gcd(o,D),gcd(l,D),gcd(h,D))
def seed(i,k):
    j,J,a,b,c,d,e,u=k
    if a!=1 or d!=1 or e!=1 or b*b+c*c!=u*u:return None
    return (Q(b,u),Q(c,u),Q(2*b*c,u*u))[i]
def recover(R):
    x,y,z,D=R
    g,k=isqrt(x*x+z*z),isqrt(x*x+y*y)
    return Q(g*k+y*z,D*D),Q(g*k-y*z,D*D)
def independent_basis(m,E,A,G):
    # Nonzero independent images modulo 2 and torsion imply free independence.
    def delta(P):
        assert E.ellisoncurve(P)
        x=Q(str(P[0]))
        return cl(x),cl(x+m)
    a,g=delta(A),delta(G)
    total=tuple(cl(x*y) for x,y in zip(a,g))
    torsion={(1,1),(-1,m),(m,cl(2*m)),(-m,2)}
    assert not {a,g,total}&torsion
    return a,g,total
def matched():
    # The high role uses W = -2A. The others use W = A.
    for i,(m,c,G,n,j) in enumerate([(609,Q(21,29),[-567,5292],2,-3),
                                    (145,Q(20,29),[-144,204],2,-3),
                                    (210,Q(840,841),[-150,1800],10,0)]):
        E=curve(m)
        W=point(m,c)
        A=W if i!=2 else gp('[490,9800]')
        G=gp(str(G))
        delta=independent_basis(m,E,A,G)
        assert E.ellisoncurve(W) and cosine(m,W)==c
        if i==2:assert E.ellmul(A,-2)==W
        V=E.elladd(E.ellmul(W,j),E.ellmul(G,2*n))
        v=cosine(m,V)
        R=decode(c,v)
        e,k=profile(R)
        assert (e,k)==(i,(2,4,1,21,20,1,1,29))
        assert seed(e,k)==c and sorted(recover(R))==sorted([c,v])
        print('matched role','olh'[i],'m',m,'descent classes',delta,'multipliers of W,G',j,2*n)
        print('x y z D',*R)
def archived():
    hist=Counter()
    for s in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:]:
        R=tuple(map(abs,map(int,s.split()[:4])))
        i,k=profile(R)
        j,J=k[:2]
        if J<j+2:
            hist['outside parity hypothesis']+=1
            continue
        w=seed(i,k)
        if not w:
            hist['fails triangle']+=1
            continue
        m=cl(w)
        E=curve(m)
        W=point(m,w)
        # n^2 <= 6*(log2 D+1), using the joint height bound.
        limit=isqrt(6*(R[-1].bit_length()+1))
        vals={cosine(m,E.ellmul(W,r)):r for r in range(1,limit+1)}
        ij=tuple(vals.get(t) for t in recover(R))
        print('archived seed test D',R[-1],'role','olh'[i],'indices',ij,'through',limit)
        hist['both multiples' if all(ij) else 'fails multiples']+=1
    print('archived two-face controls',dict(hist))
def generated(limit=400):
    # Generate actual rational dependent pairs from all primitive right-triangle
    # legs with denominator <= limit, then forget the seed and reconstruct it.
    hist=Counter()
    for q in range(5,limit+1,2):
        for p in range(1,q):
            if gcd(p,q)>1 or not sq(q*q-p*p):continue
            m=cl(p*q)
            E=curve(m)
            W=point(m,Q(p,q))
            vals=[None]+[cosine(m,E.ellmul(W,j)) for j in range(1,11)]
            for a in range(2,len(vals)):
                for b in range(1,a):
                    if gcd(a,b)!=1:continue
                    c,v=vals[a],vals[b]
                    if not sq((1+c)*(1-v)):continue
                    R=decode(c,v)
                    i,k=profile(R)
                    if k[1]<k[0]+2:continue
                    assert seed(i,k)==Q(p,q),(p,q,a,b,i,k)
                    assert (a*b%2==0)==(i==2)
                    assert sorted(recover(R))==sorted((c,v))
                    hist['olh'[i]]+=1
    assert len(hist)==3
    print('generated dependent pairs, seed recovered',dict(hist),'total',sum(hist.values()))
if __name__=='__main__':
    assert __debug__
    matched()
    archived()
    generated()
