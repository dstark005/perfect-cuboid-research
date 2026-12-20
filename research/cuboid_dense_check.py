"""Independent exact check of the optional coordinates.
No lattice generator, lattice package or saved basis is used.
"""
from pathlib import Path

from math import prod
import sys
from sage.all import ZZ, PolynomialRing, Zmod, GF, prime_range


def positions(h):
    # Explicit weight order with the mask major, then X, then Y.
    return [(bits,i,j) for bits in range(64) for i in range(h+1)
            for j in range(h+1) if 2*(i+j)+bin(bits).count('1')<=h]


def rad(x,y):
    return (x,y,x+y,x+1,y+1,x+y+1)


def norm_witness(data):
    for prime in prime_range(10000,30000):
        F=GF(prime)
        x=F(2)
        y=x**257+3
        fs=rad(x,y)
        if not all(v and v.is_square() for v in fs):
            continue
        roots=[w.sqrt() for w in fs]
        vals=[F(0)]*64
        for ((bits,i,j),v) in data:
            vals[bits]+=v*x**i*y**j
        for mask in range(64):
            vals[mask]*=prod(roots[k] for k in range(6) if (mask>>k)&1)
        norm=F(1)
        for s in range(64):
            norm*=sum((-1)**bin(s & mask).count('1')*v for mask,v in enumerate(vals))
        if norm:
            print('nonzero sign product on graph at X=2 modulo',prime,'value',norm)
            return
    raise AssertionError('missing sign-product witness')


def replay(h):
    path=Path(__file__).with_name('cuboid_dense_h%d.txt'%h)
    A=[ZZ(v) for v in path.read_text().split()]
    cols=positions(h)
    n=len(cols)
    assert n==len(A)
    Q=ZZ(529)
    assert 0<max(abs(a) for a in A)**4<=2**n*Q**(2*(n+1))
    data=list(zip(cols,A))
    # Constant residue solutions at (1,1), in the prescribed order.
    P=Zmod(Q**n)
    R=PolynomialRing(P,'s')
    x=R.one()+Q*R.gen()
    y=(x**257+3*(x-1)).truncate(n)
    roots=[]
    half=P(2)**-1
    for f,r in zip(rad(x,y),(1,1,5,5,5,7)):
        assert (ZZ(f[0])-r*r)%23==0
        v=R(P(r)**-1)
        precision=1
        while precision<2*n:
            v=(half*v*(3-(f*v*v).truncate(n))).truncate(n)
            precision*=2
        root=(f*v).truncate(n)
        assert (root**2-f).truncate(n)==0 and ZZ(root[0])%23==r
        roots.append(root)
    by_mask=[R.zero()]*64
    for ((bits,i,j),v) in data:
        by_mask[bits]+=(v*x**i*y**j).truncate(n)
    for k in range(5,-1,-1):
        for bits in range(1<<k):
            by_mask[bits]+=(roots[k]*by_mask[bits+(1<<k)]).truncate(n)
    assert by_mask[0]==0
    print('independent scaled series passed, h',h,'terms',n,'modulus bits',(Q**n).nbits())
    norm_witness(data)


if __name__=='__main__':
    for h in sys.argv[1:]:
        replay(int(h))
