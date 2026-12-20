"""Checks for joint homogeneous elimination on the two-vector chart."""
from math import comb, isqrt
from sage.all import ZZ, GF, PolynomialRing, binomial
from cuboid_prime import check_sources
from cuboid_energy import mesh

def accounting(n,b,n0,out,maxN):
    assert 10*2*10**9<=30000000*(b+1)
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
    assert 700<=b<=1600 and loss>(n+2)*(8*n+1)
    assert 99*bonus>100*(7*loss+1)
    N=2*n+1
    s=N+3
    a=d=0
    for c in range(1,N+1):
        groups=2**(2*n) if c<=2*n else 0
        exact=comb(2*n,c)+comb(2*n-1,c)
        assert exact<=2*groups
        a=s*a+(1+2*groups)*(s*u)**c+1
        d=s*d+(1+exact)*(s*u)**c+1
    assert a>=d and d==s**N*(sum(u**c for c in range(1,N+1))+
        (1+u)**(2*n)+(1+u)**(2*n-1)-2)+(s**N-1)//(s-1)
    out=ZZ(n*a+u)
    assert out.nbits()==b
    v=ZZ(u)
    for j in range(n-1):
        v=v*((v+1)*(v+2)//2)
    assert v.nbits()<=10500000
    print('n,u,chart bits,restored bits,exact-binomial bits,old affine bits',
          n,u,a.bit_length(),out.nbits(),(n*d+u).bit_length(),v.nbits())
    maxN=(v+1)*(v+2)//2
    for n0 in [2100000000,40000000]:
        assert (b+1)*(n0+10)>22000000
        accounting(n,b,n0,out,maxN)

def sliced(p):
    # Projected curves y=x^d+b, x=a^p. A common line y=1.
    # After base change a^p=x is nonreduced at every point.
    K=GF(p)
    R=PolynomialRing(K,names='x,a')
    x,a=R.gens()
    families=[(2,0,3),(3,3,2),(4,3,1)]
    allcurves=R.one()
    for d,b,m in families:
        g=x**d+b-1
        assert R.ideal(g,g.derivative(x)).is_one()
        assert R.ideal(g,allcurves).is_one()
        I=R.ideal(g**m,a**p-x)
        assert I.vector_space_dimension()==d*m*p
        assert g**m in I and g**(m-1) not in I
        allcurves*=g**m
    I=R.ideal(allcurves,a**p-x)
    assert I.vector_space_dimension()==p*sum(d*m for d,b,m in families)
    print('inseparable slice p, projected multiplicity, total length',
          p,sum(d*m for d,b,m in families),I.vector_space_dimension())

def boundary(p,t):
    assert p>t+2 and t>=11
    R=PolynomialRing(GF(p),names='x,z')
    x,z=R.gens()
    # Two variables, z is not translated. b=1, P=p.
    def D(i):
        return (binomial(2*p,i)*x**(2*p-i)*z**(t*p+1)
              +binomial((t+2)*p+1,i)*x**((t+2)*p+1-i))
    I=R.ideal(D(0),D(1))
    assert I==R.ideal(x**(2*p)*z**(t*p+1),x**((t+2)*p))
    J=R.ideal([D(i) for i in range(p+1)])
    s=5
    H=x**2
    assert H**(s*p)*z**(t*p) not in J
    assert H**(s*p)*z**(t*p+1) in J
    for h in (p,p*p):
        q=s*h
        # Frobenius membership at the last failed layer
        Jh=R.ideal([f**h for f in J.gens()])
        start=H**(q*p)
        assert start*z**((t*p+1)*h-1) not in Jh
        assert start*z**((t*p+1)*h) in Jh
        Dlen=(t*p+1)*t*p*q*(q+1)//2
        assert Dlen==sum((t*p+1)*t*p*i for i in range(1,q+1))
        T=p*h
        count=(t*p+1)*h
        assert count*T<=Dlen and 2*Dlen<=((t+3)*p*q+2)**2
        print('boundary p,t,h,layers,jet length,residual length',p,t,h,count,T,Dlen)

def restoration(p):
    # Length two, [z] is replaced by the actual third vector (z,t).
    R=PolynomialRing(GF(p),names='x,y,z,t')
    x,y,z,t=R.gens()
    K=R.fraction_field()
    q0=K(x)/z
    q1=(K(y)-t*q0**p)/z**p
    assert z*q0==x and z**p*q1+t*q0**p==y
    assert q1.denominator()==z**(2*p)
    for r in range(15):
        for j in range(r+1):
            f=q0**(p*(r-j))*q1**j
            assert (z**(2*r*p)*f).denominator()==1
    print('restoration p, exact slot-one pole',p,2*p)

if __name__=='__main__':
    assert __debug__
    check_sources()
    for a in [(12,447968000000000000,10**12,64*10**12,1590),
              (11,6999950000,1562,100000,864),
              (12,83995000,1360,10000,783),
              (11,62995700,1160,8600,708)]:
        bound(*a)
    mesh(12,6000000,5000)
    mesh(11,4500000,4300)
    for p in (11,13,17,19,23):
        sliced(p)
    for p in (17,19,23):
        boundary(p,12)
    for p in (3,5,7):
        restoration(p)
    print('all joint power controls passed')
