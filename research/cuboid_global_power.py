"""Exact checks for the Frobenius and embedded length calculation.
Run with Python in the Sage environment. No large cuboid search."""
from math import comb, factorial, isqrt
from sage.all import ZZ, GF, PolynomialRing, binomial, matrix
from cuboid_prime import check_sources
from cuboid_energy import mesh

def accounting(n,b,n0,out,maxN):
    assert 10*2*10**9<=15000000*(b+1)
    assert (b+1)*n0 >= 24000000256+4 and n0<=2100000000
    # Integer upper bounds for log2 of every external constant, avoiding k itself.
    logk = (b+1)*(n0+10)
    base = 12+8*logk  # log2(2000*k^8+2)
    L = ZZ(1)<<b
    a = (1<<12)*L**2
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
    for t,power in zip([R,W,m,Q,J0],[85,88,90,98,124]):
        assert t.nbits() <= 2*b+power
    # 2^m_exp lower bound on h. Covers all norm and logarithmic margins.
    # log2 chi^-1 + log2(10 count^2) < m_exp, etc.
    m_exp = ZZ(1)<<(2*b+124)
    assert max(logk+2*count.nbits()+10, (b+1)*10**17+2, J0) < m_exp
    assert 2**(128-124) >= 2   # log2 H = 2^(16 m_exp)
    assert 10000*4 < 2**16 and m_exp >= 16
    assert dim < count <= 4*L**2
    print('n', n, 'b', b, 'n0', n0, 'final bits', out.nbits(),
          'logk', logk, 'log2 log2 upper bits as offsets from 2b',
          [v.nbits()-2*b for v in [R,W,m,Q,J0]], 'seed', 2*b+128)



def bound(n,u,loss,bonus,b):
    assert 1600<=b<=4000 and loss>(n+2)*(8*n+1)
    assert 99*bonus>100*(7*loss+1)
    N=3*n
    s=N+3
    def cover(k):
        a=0
        for c in range(1,k+1):
            a=c*u*(1+a)
        assert a==sum(comb(k,c)*factorial(c)*u**c for c in range(1,k+1))
        return a
    g=1+cover(2*n)+cover(2*n-1)
    a=0
    for c in range(1,N+1):
        a=s*a+(s*u)**c
    assert a==s**N*sum(u**c for c in range(1,N+1))
    out=ZZ(g*a)
    assert out.nbits()==b
    # p must still allow the larger, ordinary identity to bound the first projection.
    v=ZZ(u)
    for j in range(n-1):
        v=v*((v+1)*(v+2)//2)
    assert v.nbits()<=10500000
    print('n,u,plane bits,global power bits,old affine bits',n,u,g.bit_length(),a.bit_length(),v.nbits())
    maxN=(v+1)*(v+2)//2
    for n0 in [2100000000,20000000]:
        assert (b+1)*(n0+10)>22000000
        accounting(n,b,n0,out,maxN)


def embedded(p,t):
    # Three base coordinates, ordinary Hasse translations.
    # Work on z != 0 with x,y the transverse coordinates. P=p.
    assert p>t+2 and t>2*6
    K=GF(p)
    ring=PolynomialRing(K,names='x,y')
    x,y=ring.gens()
    def deriv(i,j,k):
        r=ring.zero()
        for a,b,c in [(2*p,t*p-1,1),((t+2)*p,0,0)]:
            if a>=i and b>=j and c>=k:
                r += K(binomial(a,i)*binomial(b,j)*binomial(c,k))*x**(a-i)*y**(b-j)
        return r
    def ideal_generators(order):
        return [deriv(i,j,k) for i in range(order+1) for j in range(order-i+1)
                for k in range(min(1,order-i-j)+1)]
    low=ring.ideal(ideal_generators(1))
    assert low==ring.ideal([x**(2*p)*y**(t*p-2),x**((t+2)*p)])
    high=ring.ideal(ideal_generators(p))
    # Not assuming that all high generators are monomials.
    assert x**((t+2)*p) in high and x**((t+2)*p-1) not in high
    assert x**((t+1)*p) not in high
    assert x**((t+1)*p) in ring.ideal(ideal_generators(p+1))
    assert x**p not in high
    assert x**p*y**(2*t*p) in high
    for h in (p,p*p):
        s=6
        k=s*h
        # Base ideal after dividing x^(2P k). Exact count below the monomial staircase.
        a=t*p
        b=t*p-2
        length=a*b*k*(k+1)//2
        assert length==sum(a*b*(k-j) for j in range(k))
        dim=h*p*(h*p+1)//2
        kept=t+2-2*s
        assert kept>0 and length>=kept*dim
        assert 2*length <= ((t+2)*p*k+2)**2
        # Directly check truncated increment ranks after exponent shift by P h.
        assert K(binomial(p*h,1))==0
        assert all(K(binomial(p*h,i))==0 for i in range(1,p*h))
        print('embedded p t h',p,t,h,'surviving layers',kept,'jet length',dim,
              'product',kept*dim,'residual length',length)


def frob_reduction():
    # J=(x,y)^r. Large number of generators. Check all degree-2hr monomials
    # against the bracket-power staircase, including a failure at degree hr.
    tests=0
    for p in [3,5,7]:
        for h in [p,p**2]:
            for r in [10,37]:
                for a in range(2*h*r+1):
                    assert a//h+(2*h*r-a)//h>=r
                    tests+=1
                assert 1//h+(h*r-1)//h<r
    print('bracket containment monomial checks',tests)


def transverse(p):
    # Increment image for a length-two Witt vector centered at (1,0).
    # Residual monomials have weights 1 and p. Translation has triangular
    # carry, which is not an ordinary additive shift in the second slot.
    K=GF(p)
    R=PolynomialRing(K,names='u,v')
    u,v=R.gens()
    t=v-sum(K(comb(p,i)//p)*u**i for i in range(1,p))
    h=p
    pairs=[(i,j) for j in range(h) for i in range((h-j)*p)]
    M=matrix(K,len(pairs),len(pairs),sparse=True)
    idx={a:i for i,a in enumerate(pairs)}
    for i,j in pairs:
        for a,c in (u**i*t**j).dict().items():
            a=tuple(a)
            if a in idx:
                M[idx[i,j],idx[a]]=c
    assert M.rank()==len(pairs)
    assert len(pairs)*2*p>=(p*h)**2
    print('Witt transverse p,rank',p,len(pairs))


if __name__=='__main__':
    assert __debug__
    check_sources()
    for a in [(12,447968000000000000,10**12,64*10**12,3788),
              (11,6999950000,1562,100000,2040),
              (12,83995000,1360,10000,1849),
              (11,62995700,1160,8600,1666)]:
        bound(*a)
    mesh(12,6000000,5000)
    mesh(11,4500000,4300)
    embedded(19,15)
    embedded(23,19)
    frob_reduction()
    for p in (3,5,7):
        transverse(p)
    print('all global power controls passed')
