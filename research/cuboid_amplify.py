"""Rational checks for the power construction in cuboid_amplify.md."""
from fractions import Fraction as F
from math import isqrt, prod
from sage.all import ZZ, GF, PolynomialRing, matrix, identity_matrix
from cuboid_prime import check_sources
from cuboid_energy import mesh

def accounting(n,b,n0,out,maxN):
    assert 10*2*10**9<=140000000*(b+1)
    assert (b+1)*n0 >= 24000000256+4 and n0<=2200000000
    # Integer upper bounds for log2 of every external constant, avoiding k itself.
    logk = (b+1)*(n0+24)
    base = 12+8*logk  # log2(2000*k^8+2)
    L = ZZ(1)<<b
    a = 5*L**2
    count = (2*L+1)*(L+1)
    dim = (L+1)*(L+2)//2
    assert max(3+184+2+2*count+1+8*46,92+count+4*46,46) <= a
    assert a.nbits() < logk <= (1<<55)
    assert maxN.nbits()+20 < logk
    assert n*7*a < (ZZ(1)<<(2*b+19))
    assert base < (1<<60)
    c = 7*a
    z = c*n
    uaux = 2*isqrt(int((6*z).nbits()))+3
    assert uaux < 2**15
    nlog = n.bit_length()
    R = base*(22*z+40)
    E = 20*base
    W = (2+c*(nlog+1)*n*n*uaux**2
         +z*(7+3*nlog+2*uaux.bit_length()+4*z.nbits()+4*E))
    m = R+1+2*W
    Q = (7+3*m)*12+1+R
    J = (200*(7+3*m)+200*n*n)*((84*n+94+max(n,10,2000))*530)
    J0 = max(J,Q,2*(14+8*logk+Q+1))
    for t,power in zip([R,W,m,Q,J0],[65,69,71,78,92]):
        assert t.nbits() <= 2*b+power
    # 2^m_exp lower bound on h. Covers all norm and logarithmic margins.
    # log2 chi^-1 + log2(10 count^2) < m_exp, etc.
    m_exp = ZZ(1)<<(2*b+92)
    assert max(logk+2*count.nbits()+10, (b+1)*10**17+2, J0) < m_exp
    assert 2**(96-92) >= 2   # log2 H = 2^(16 m_exp)
    assert 10000*4 < 2**16 and m_exp >= 16
    assert dim < count <= 4*L**2
    print('n', n, 'b', b, 'n0', n0, 'final bits', out.nbits(),
          'logk', logk, 'log2 log2 upper bits as offsets from 2b',
          [v.nbits()-2*b for v in [R,W,m,Q,J0]], 'seed', 2*b+96)






def gaps_for(n,r,delta,b):
    # Solve all rational inequalities separately for the smallest gap.
    loss=282*delta//1000
    u=7*r-delta
    V=u+28*r
    L=1<<b
    T=PolynomialRing(ZZ,'t')
    t=T.gen()
    K=prod((1+28*i+(n+1-i)*t)**2 for i in range(n))
    assert K(1)<512**24<2**256
    assert all(K[c]==(K(2**256)>>(256*c))%(2**256) for c in range(2*n+1))
    weights=[F(n+1-i,1+28*i) for i in range(n)]
    row=[F(1)]
    for z in weights:
        for _ in range(2):
            row.append(F(0))
            for j in reversed(range(1,len(row))):
                row[j]+=row[j-1]*z
    C=M=0
    gaps=[]
    for c in range(1,2*n+1):
        assert row[c]==F(int(K[c]),int(K[0]))
        curve=prod(weights[:c]) if c<=n else F(0)
        def ok(d):
            return 128*row[c]*V**c<=L*L*d**c and 32*curve*V**c<=L*d**c
        lo,hi=0,loss
        while hi>lo+1:
            mid=(lo+hi)//2
            if ok(mid):
                hi=mid
            else:
                lo=mid
        assert ok(hi) and not ok(lo)
        gaps.append(hi)
        C+=int(curve*F(V,hi)**c)
        M+=int(row[c]*F(V,hi)**c)
    assert sum(gaps)+(3*n+1)*(n+1)<=loss
    assert 198*delta > 100*(7*loss+1)
    assert 32*C<=12*L and 128*M<=24*L*L
    assert 2*M<(L-C)*(L-C+1)
    # Uniform power on the full cone, b independent of elimination multiplicity.
    q=0
    for c in range(1,3*n+1):
        s=3*n+3
        q=s*q+(s*u)**c
    assert q==s**(3*n)*sum(u**c for c in range(1,3*n+1))
    assert q<=L**16
    print('n,r,delta,b,curve bits,point bits,geometric power bits,M bits',
          n,r,delta,b,C.bit_length(),M.bit_length(),q.bit_length(),16*b+1)
    print('gaps',gaps,'sum',sum(gaps),'loss',loss)
    for n0 in [2200000000,140000000]:
        # g=l^(n0+18), k=g*l^6. Do not build either.
        l=2*L
        assert l**18>=16*L*L**16 and 9*L<=l**6
        assert 100*L<=l**24 and 184*r<L and 175*r<L
        # Every strict weight exchange would lose at least one p.
        maxN=ZZ((V*(n+1))**(2*n))
        assert (b+1)*(n0+24)>22000000
        accounting(n,b,n0,ZZ(L-1),maxN)

def amplification(p):
    # Work in the full free ring in five letters. These are powers of
    # rows, not separate powers of their individual entries.
    K=GF(p**2,name='s')
    S=PolynomialRing(K,names='b,y,t,w,z')
    b,y,t,w,z=S.gens()
    x=b*y+t*w+z
    cases=0
    for M in [1,2,3,5]:
        for g in [1,2,4,7]:
            A=M+g-1
            I=S.ideal(b**M,t**g,z)
            assert x**A in I
            for e in range(A+1):
                assert e>=M or A-e>=g
            if p>A:
                assert x**(A-1) not in I
            cases+=1
    m=matrix(K,[[1,2,3],[2,2,1],[3,1,1]])
    if m.det()==0:
        m=identity_matrix(K,3)
    v=m*matrix(K,3,1,[1,K.gen(),-1])
    assert any(v[i,0]**1009 != 0 for i in range(3))
    # Taking componentwise roots of equations is *not* an ideal-membership rule.
    assert b not in S.ideal(b**3)
    print('field p, exact radical-to-power tests',p,cases)

def exchange(p):
    # Two-slot carry. A base direction on a graph can be tangent only to
    # first order on the base, and acquiring an extra normal column is visible.
    K=GF(p)
    S=PolynomialRing(K,names='x,u,y,v')
    x,u,y,v=S.gens()
    def DX(f):
        return f.derivative(x)-x**(p-1)*f.derivative(u)
    def DY(f):
        return f.derivative(y)-y**(p-1)*f.derivative(v)
    for T,d in [(DX,u),(DY,v)]:
        for f in (x,u,y,v,x*u*y*v,x**2*u**3+y*v**2):
            w=f
            for _ in range(p):
                w=T(w)
            assert w==f.derivative(d)
    # Projection x^(p)=u is inseparable in the lower letter. Strict loss p.
    assert (x**p-u).derivative(x)==0 and (x**p-u).derivative(u)==-1
    # Polynomial and differential bases need not agree in a nonstationary test.
    print('invariant pth powers checked',p)

if __name__=='__main__':
    assert __debug__
    check_sources()
    for row in [(12,64*10**15,32*10**12,200),(11,10**9,50000,219),
                (12,4*10**7,18000,204),(11,4*10**7,20000,185)]:
        gaps_for(*row)
    mesh(12,20000000,18000)
    mesh(11,20000000,20000)
    for p in (3,5,7,13):
        amplification(p)
        exchange(p)
    print('all amplify controls passed')
