"""Rational checks for the two increment ranges in cuboid_slot_power.md."""
from fractions import Fraction as F
from math import comb, isqrt, prod, factorial
from itertools import product
from sage.all import ZZ, GF, PolynomialRing, matrix, binomial
from cuboid_prime import check_sources
from cuboid_energy import mesh

def accounting(n,b,n0,out,maxN):
    assert 10*2*10**9<=60000000*(b+1)
    assert (b+1)*n0 >= 24000000256+4 and n0<=2100000000
    # Integer upper bounds for log2 of every external constant, avoiding k itself.
    logk = (b+1)*(n0+10)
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





def bound(n,r,delta,b):
    u=7*r-delta
    v=u+28*r
    N=2*n+1
    q=96
    R=q-N-3
    loss=282*delta//1000
    G=loss-((3*n+N+1)*(n+1)+N)
    assert G>0 and 198*delta > 100*(7*loss+1)
    assert loss<2*r
    gaps=[1+G*3**j//4**(j+1) for j in reversed(range(N))]
    assert (3*n+N+1)*(n+1)+sum(gaps)<=loss
    # Direct convolution over Q, checked also against base 2^256 and a polynomial ring.
    S=[F(1)]
    for i in range(1,n):
        for _ in range(2):
            S.append(F(0))
            for j in reversed(range(1,len(S))):
                S[j]+=S[j-1]*F(n+1-i,1+28*i)
    T=PolynomialRing(ZZ,'t')
    t=T.gen()
    K=prod((1+28*i+(n+1-i)*t)**2 for i in range(1,n))
    assert K(1) < 2**256
    for a,s in enumerate(S):
        assert s==F(int(K[a]),int(K[0]))
        assert (K(2**256)>>(256*a))%(2**256)==K[a]
    E=0
    tight=0
    for c,g in enumerate(gaps,1):
        inc=1
        grouped=F(0)
        for j in range(1+min(3,c)):
            a=c-j
            if a>=len(S):
                continue
            val=F((q*v)**c*(comb(3,j)+comb(1,j)),comb(c,j)*(R*g)**a)*S[a]
            grouped+=val
            inc+=int(val)+1
        detailed=F(0)
        for nb,bdy in [(2,0),(1,0),(2,1)]:
            for j in range(nb+1):
                a=c-j-bdy
                if a<0 or a>=len(S):
                    continue
                detailed+=F((q*v)**c*comb(nb,j)*factorial(j)*factorial(a),
                            factorial(c)*(R*g)**a)*S[a]
        assert detailed<=grouped and grouped<inc
        E=q*E+inc
        tight=q*tight+int(detailed)+1
    out=ZZ(n*E+u)
    assert out.nbits()==b
    # Initial simultaneous elimination still fits in the chosen characteristic.
    top=ZZ(u)
    for _ in range(n-1):
        top=top*((top+1)*(top+2)//2)
    assert top.nbits()<=10500000
    maxN=(top+1)*(top+2)//2
    print('n, r, delta, u, v, loss, G, sum gaps, degree bits, sharper bits',
          n,r,delta,u,v,loss,G,sum(gaps),out.nbits(),(n*tight+u).bit_length())
    print('gaps',gaps)
    assert 384<=b<=600
    for n0 in (2100000000,70000000):
        assert (b+1)*(n0+10)>22000000
        accounting(n,b,n0,out,maxN)

def grid():
    # Every truncated product of monomials obeys the bad-factor bound.
    trials=0
    for h in (1,3,5,7):
        for P in (1,3,9):
            for r in (1,2,4):
                for d in (1,5):
                    for bx in range(h*P):
                        for by in range(r*h*d*P):
                            assert bx//P+by//(d*P)<=(r+1)*h-2
                            trials+=1
    print('product truncation integer checks',trials)

def slice(p):
    # Mixed weights with carry, and an affine fiber with many points after
    # substituting y -> y^(29p). Use two slots on one Witt vector.
    k=GF(p)
    R=PolynomialRing(k,names='x,y')
    x,y=R.gens()
    h=p
    base=h*p
    positive=4*h*p
    col=3*p
    carry=y-sum(k(comb(p,i)//p)*x**i for i in range(1,p))
    idx={(i,j):i+base*j for j in range((positive+col-1)//col) for i in range(base)}
    L=len(idx)
    mat=matrix(k,L,L,sparse=True)
    for (i,j),r in idx.items():
        for key,a in (x**i*carry**j).dict().items():
            if tuple(key) in idx:
                mat[r,idx[tuple(key)]]=a
    assert mat.rank()==L and col*L>=base*positive
    # With P=p, the base and nonbase shifts have different limits.
    assert all(k(binomial(h*p,i))==0 for i in range(1,h*p))
    w=29*p
    T=PolynomialRing(k,'t')
    t=T.gen()
    factors=list((t**w-1).factor())
    assert sum(g.degree() for g,e in factors)==29
    assert all(e==p for g,e in factors)
    old=R.ideal(x**2,(y-1)**3)
    new=R.ideal(x**2,(y**w-1)**3)
    assert new.vector_space_dimension()==w*old.vector_space_dimension()
    assert R.ideal(x**2,y**(3*w)).vector_space_dimension()==w*old.vector_space_dimension()
    print('p, mixed rank, nonzero fiber geometric points, total lengths before/after',
          p,L,29,old.vector_space_dimension(),new.vector_space_dimension())

if __name__=='__main__':
    assert __debug__
    check_sources()
    for row in [(12,64*10**15,32*10**12,557),(11,10**9,50000,506),
                (12,4*10**7,18000,473),(11,4*10**7,20000,433)]:
        bound(*row)
    mesh(12,20000000,18000)
    mesh(11,20000000,20000)
    grid()
    for p in (3,5,7):
        slice(p)
    print('all slot power controls passed')
