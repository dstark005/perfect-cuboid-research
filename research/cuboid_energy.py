"""Certified integer / rational controls for cuboid_energy.md. Run in Sage's Python."""
from fractions import Fraction as Q
from math import comb, isqrt
from itertools import product, combinations
from sage.all import ZZ
from cuboid_prime import check_sources

pos = lambda x:max(Q(0),x)

def simplex(nodes,k):
    """Dirichlet mean of the kth power of the positive part, knots may repeat."""
    z = sorted(nodes)
    b = len(z)
    power = b+k-1
    row = [pos(x)**power for x in z]
    for j in range(1,b):
        row = [(row[i+1]-row[i])/(z[i+j]-z[i]) if z[i+j]!=z[i]
               else comb(power,j)*pos(z[i])**(power-j) for i in range(b-j)]
    return row[0]/comb(power,k)


def integral(n,A,t,drop1=False,drop2=False):
    """One uniform simplex mean. On a face omit the nonnegative crossing."""
    m=n-1
    la = Q(153 if n==11 else 140,1000)
    mu = Q(98,1000)
    delta = Q(t,A)
    eta = Q(t+10,A)
    assert (la*A).denominator==1 and (mu*A).denominator==1
    xs = [Q(1,j) for j in range(1,m+1-int(drop1))]
    ys = [Q(1,j) for j in range(1,m+1-int(drop2))]
    d = 1+len(xs)+len(ys)
    U = xs+[Q(0)]*(len(ys)+1)
    V = [Q(0)]*len(xs)+ys+[Q(0)]
    Eu,Ev=sum(U)/d,sum(V)/d
    Euu=(sum(U)**2 + sum(z*z for z in U))/(d*(d+1))
    Euv=sum(U)*sum(V)/(d*(d+1))
    assert simplex(U,1)==Eu and simplex(U,2)==Euu

    def lower(a):
        W=[a-x for x in U]
        return simplex(W,1),simplex(W,2),Ev*simplex(W+[a],1)

    first,second,mixed=lower(la)
    rr=8*(-9*Euu+10*Euv-2*delta*Eu+delta**2)
    node=48*(second+2*mixed-2*la*first)
    if n==12:
        return rr+node
    fm,sm,mm=lower(mu)
    conic=32*(2*sm+2*mm+(2*delta-4*mu)*fm)
    pole=32*simplex([2*mu+eta-(5*u+v)/2 for u,v in zip(U,V)],1)
    pole+=8*simplex([4*mu+eta-5*(u+v)/2 for u,v in zip(U,V)],2)
    overlap=Q(0)
    if not (drop1 or drop2):
        # Mixed upper excess in the uncut simplex. Two formulas for its coefficients.
        weights=[(-1)**(i-1)*Q(comb(m,i),i) for i in range(1,m+1)]
        for i,r in enumerate(xs):
            cf=r**m
            for j,s in enumerate(xs):
                if i!=j:
                    cf /= r-s
            assert cf==weights[i]
        both=sum(w*z*pos(1-i*la-j*mu)**(d+1)
                 for i,w in enumerate(weights,1) for j,z in enumerate(weights,1))/(d*(d+1))
        up=[x-la for x in U]
        vp=[y-mu for y in V]
        overlap=la*mu-la*Ev-mu*Eu+Euv+mu*simplex(up,1)+la*simplex(vp,1)
        overlap-=Ev*simplex(up+[-la],1)+Eu*simplex(vp+[-mu],1)
        overlap+=both
        assert overlap>0
    return rr+node+conic+192*overlap-pole


def mesh(n,A,t):
    m=n-1
    d=2*m
    r=d-2
    e=Q(m,A)
    vol=integral(n,A,t)
    axes=[integral(n,A,t,i,j) for (i,j) in [(True,False),(False,True)]]
    assert min(axes)>-Q(1,10)
    assert vol>Q(38,100000)
    err=d*(d-1)*e**2*10000/8*(Q(2,r)+3*e/2)
    edge=d*e/10
    vertex=150*d*(d-1)*e**2/4
    # Lower mesh: r coordinates, p >= 10^20. Excess box and discretization.
    thin=Q(2*m*m,10**20*A)
    lower=(1+e)**2*d*(d-1)*(1000*thin+150*((1+thin)**r-1))
    assert lower<Q(1,10**12)
    assert (1+2*e+thin)**d<2
    dual=500*(Q(1,3)+2*e+thin)**d if n==12 else Q(0)
    if n==12:
        assert Q(t+1,A)<Q(5,12*3*m) and dual<Q(1,10**7)
    else:
        assert Q(6,A)+Q(9,4*10**20)<Q(10,A)
    assert err<Q(45,10**6) and edge<Q(58,10**6) and vertex<Q(12,10**6)
    gap=vol-err-edge-vertex-lower-dual-Q(16,10**20*A)
    assert gap>Q(26,100000)
    print('section n A t',n,A,t,'floor(1e12*[volume,face1,face2,error,edge,vertex,dual,net])',
          [x*10**12//1 for x in (vol,*axes,err,edge,vertex,dual,gap)])


def contacts(n,t):
    m=n-1
    c=m*(m+5)//2+1
    assert 2*t*Q(99,100)-8*c-7*(n+1)>1
    # Support of common factor includes both directions if necessary.
    forms=[v for v in product([0,1],repeat=3) if any(v)]
    supp=lambda x: x[0]+x[1]
    assert sum(map(supp,forms))==8
    triples=[(a,b,tuple(i+j for i,j in zip(a,b))) for a,b in combinations(forms,2)
             if all(i+j<=1 for i,j in zip(a,b))]
    assert len(triples)==6
    for T in triples:
        for z in T:
            for v,w in [(1,0),(1,1),(1,7),(3,2)]:
                paid=v*(n+1+2*c)+w*(n+1+c*supp(z))
                shares=v*sum(n+1+c*supp(y) for y in T)+w*(n+1+c*supp(z))
                assert paid<=shares
    for p in [7,17,1009]:
        for j in range(1,n):
            val=sum((p-1)*(n+1-i)*p**i for i in range(j))
            assert val==sum(p**i for i in range(1,j+1))+(n+1-j)*p**j-(n+1)
            assert Q(val,p**j) <= n+2-j+Q(1,p-1)
    print('contacts n,per-vector,all seven,gain floor',n,c,8*c+7*(n+1),
          (2*t*Q(99,100)-8*c-7*(n+1))//1)


def accounting(n,b,n0,out,maxN):
    assert 10*2*10**9<=24000*(b+1)
    assert (b+1)*n0 >= 24000000256+4 and n0<=2000030000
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
    print('n', n, 'b', b, 'n0', n0, 'restored bits', out.nbits(),
          'logk', logk, 'log2 log2 upper bits as offsets from 2b',
          [v.nbits()-2*b for v in [R,W,m,Q,J0]], 'seed', 2*b+128)


def degrees(n,A,t,b,nrel):
    m=n-1
    u=ZZ(14*A-t)
    e=ZZ(2*A)
    assert t%2==0 and (350*A).bit_length()<b
    maxN=ZZ(1)
    bits=[]
    for j in range(m,0,-1):
        q=e//j
        N=(q+1)*(q+2)//2
        maxN=max(maxN,N)
        bits.append((j,u.nbits(),e.nbits(),q.nbits()))
        u*=N
        e=j*(q+1)*(q+2)*(q+3)//6
    out=n**2*(u+2)+max(14*A-t,3*n)
    assert out.nbits()<=b
    assert maxN.nbits()+20 < b
    print('top to base (j,weight bits,energy bits,top bits)',bits)
    for n0 in [2000030000,nrel]:
        accounting(n,b,n0,out,maxN)


if __name__=='__main__':
    assert __debug__
    check_sources()
    for n,A,t,b,nrel in [(11,350000,352,880000,28000),(12,450000,410,2680000,9000)]:
        mesh(n,A,t)
        contacts(n,t)
        degrees(n,A,t,b,nrel)
    print('all energy checks passed')
