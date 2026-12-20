"""Exact checks of the multiplicity estimate and the cuboid parameters.
Use Z840 Sage Python. No box enumeration or analytic obstruction is simulated.
"""
from math import factorial, comb, isqrt
from itertools import combinations_with_replacement
from random import Random
from sage.all import GF, PolynomialRing, matrix, identity_matrix, ZZ


def B(n,u):
    t=0
    for j in range(1,n+1):
        t=j*u*(1+t)
    assert t==sum(comb(n,c)*factorial(c)*u**c for c in range(1,n+1))
    return t


def thresholds(s,b,n):
    r=b*(n+300)
    return 4*r*comb(s+2,3)*1001+10,18*r+9


def budgets():
    for s,d,b,n,C,M,bs,ns,j in [
        (11,33,7*10**9,300,49*10**17,76*10**12,1950000,2000000,900),
        (12,59,32*10**9,340,3*10**19,37*10**13,10500000,1800000,4500)
    ]:
        u=2**d
        a,b1,b2=[B(l,u) for l in [s,2*s-1,2*s]]
        q=isqrt(2*b2)+1
        assert (q+1)*(q+2)//2>b2
        k0=759 if s==11 else 1432
        assert a+q < 2**(400 if s==11 else 750)
        print('improved simultaneous equation bits',(a+q).bit_length())
        assert b1+q<2**k0 and a<2**(389 if s==11 else 737)
        assert 3*(s-1)+2*s<=6*s and 4*s*s<1024
        print('s',s,'length bits for flag, curves, points and combined equation',
              [v.bit_length() for v in (a,b1,b2,b1+q)])
        print('direct thresholds',thresholds(s,1024,10))
        t=d*3**(s-10)
        m=9
        k=B(m+1,2**t).bit_length()
        assert 54+7*m+6*(s-10)<=12*s and 2*(m+1)<=24
        de=3*t+40
        for r in range(2,m+1):
            de=8*de+200+(160*t*3**m if r==m else 0)
        restored=de+200*t*3**m+30
        assert restored<b and 16*(16+16*t*3**9)<(3*t+40)*8**7
        assert (k+10)*2*10**9+16*k+10<b*n and (k+10)*4*10**16+10<b*10**17
        print('preliminary shortenings',s-10,'log input',t,'k',k,'restoration',restored)
        assert d*3**(s-1)+10<bs and 4*10**9*j+4<bs*ns
        for b0,n0,j0 in [(b,n,0),(bs,ns,j)]:
            c1,c2=thresholds(s,b0,n0)
            assert c1+j0<C and c2+j0<M
            print('indices',c1,c2,'required margin',j0)


def chains():
    count=0
    for n in range(1,10):
        for dims in combinations_with_replacement(range(1,n+1),n+1):
            c=next(i for i,v in enumerate(dims) if v<=i)
            assert 1<=c<=n and dims[c-1]==dims[c]==c
            count+=1
    print(count,'monotone codimension chains checked')


def volumes():
    count=0
    for p in (2,3,5,7):
        P=p**3
        for c in range(1,7):
            for weights in combinations_with_replacement((1,p,p*p,P),c):
                coeff=[1]+[0]*P
                degree=1
                for w in weights:
                    degree*=w
                    for j in range(w,P+1):
                        coeff[j]+=coeff[j-w]
                assert sum(coeff)*factorial(c)*degree>=P**c
                count+=1
    print(count,'simplex lengths and inseparable factors checked')


def transversality():
    random=Random(151290)
    tests=0
    for p in (2,3,5,11):
        K=GF(p)
        for n in range(2,10):
            for k in range(1,n):
                for _ in range(5):
                    A=matrix(K,n,k,[random.randrange(p) for _ in range(n*k)])
                    if A.rank()<k:
                        continue
                    L=identity_matrix(K,n)
                    for i in range(n):
                        for j in range(i):
                            L[i,j]=random.randrange(p)
                    I=A.transpose().pivots()
                    J=[j for j in range(n) if j not in I]
                    assert A.augment(L.matrix_from_columns(J)).is_invertible()
                    assert (L.inverse()*A).matrix_from_rows(I).det()==A.matrix_from_rows(I).det()
                    tests+=1
    print(tests,'full rank slices via greedy projection')


def carry(a,b,p):
    return -sum((comb(p,j)//p)*a**(p-j)*b**j for j in range(1,p))


def graph(p):
    # Take the Witt graph Y = X^2. At X=(r,t), Y=(r^2,2r^p*t).
    # Compute Y'-X'^2 for independent Witt increments (a,A),(b,B).
    k=GF(p)
    R=PolynomialRing(k,names=('r','t','a','A','b','B'))
    r,t,a,A,b,B1=R.gens()
    X0=r+a
    X1=t+A+carry(r,a,p)
    Y0=r*r+b
    Y1=2*r**p*t+B1+carry(r*r,b,p)
    W0=Y0-X0**2
    W1=Y1-2*X0**p*X1+carry(Y0,-X0**2,p)
    wt=lambda H:min(i[2]+p*i[3]+i[4]+p*i[5] for i in H.dict())
    assert wt(W0)==1 and wt(W1)==p
    assert wt(W0**(p+1))>p and wt(W1**2)>p
    # Generic point r=1. Greedy I = X0,X1. The NORMAL increments have
    # weights 1,p. Non-greedy I = X0,Y1 is also transverse, but assigns
    # the same weight multiset. A different choice I=X1,Y1 has zero
    # tangent determinant in characteristic p.
    D=matrix(k,[[1,0],[2,0],[0,1],[0,2]])
    L=identity_matrix(k,4)
    L[2,0]=L[3,1]=-1
    assert list(D.transpose().pivots())==[0,2]
    assert D.augment(L.matrix_from_columns([1,3])).is_invertible()
    assert not D.matrix_from_rows([2,3]).is_invertible()
    # On the greedy slice the equations reduce to b^(p+1),B^2 in
    # tangent-centered coordinates. Substitute B=v^p and count length.
    assert W1(a=0,A=0,r=1)==B1+carry(1+b,-R.one(),p)+carry(R.one(),b,p)
    assert W1(a=0,A=0,r=1)==B1
    S=PolynomialRing(k,names=('u','v'))
    u,v=S.gens()
    ell=S.ideal(u**(p+1),v**2).vector_space_dimension()
    lifted=S.ideal(u**(p+1),v**(2*p)).vector_space_dimension()
    assert ell==2*(p+1) and ell*p==lifted and 2*lifted>=p*p
    # Use the graph slot_1 = -slot_0 for one Witt vector at x=1.
    # Taking the non-greedy second slot as free means
    # varying X. Translation by (eps,0) is tangent there since dY=-dX.
    tangent=matrix(k,[[1],[-1]])
    law=matrix(k,[[1,0],[-1,1]])
    assert tangent.augment(law.matrix_from_columns([1])).is_invertible()
    assert not tangent.augment(law.matrix_from_columns([0])).is_invertible()
    # A raw higher slot changes at first order in a base increment.
    assert wt(X1-t)==1
    print('p',p,'Witt graph lengths',ell,lifted,'and non-greedy negative control')

def moving_center(p):
    # Simpler example with a changing free higher slot. In one Witt vector
    # take W={x0=1}, normal increment v of weight 1. To keep x1=h, the
    # center at x0=1 must have x1=h-carry(1,v). The second factor varies.
    R=PolynomialRing(GF(p),names=('v','h','z'))
    v,h,z=R.gens()
    c=carry(R.one(),v,p)
    center=h-c
    assert center+c==h and center!=h
    H=v**(p+1)*(center+c+2)
    assert H==v**(p+1)*(h+2)
    # Generic plane line meets y=x^2 in two points. Above them use the
    # inseparable component x=z^p. The cut is nonreduced before reduction.
    S=PolynomialRing(GF(p),'Z')
    Z=S.gen()
    assert Z**p-1==(Z-1)**p
    assert (Z**p-1).derivative()==0
    assert (Z-1).derivative()==1


def rigidity(p):
    # A graph over the first vector at length 3. Subtract the identity
    # from Y and write its residual as Z=(0,x^p,z2). Addition in 1,2
    # uses just the ordinary two-slot Witt carry.
    R=PolynomialRing(GF(p),names=('x','X','t','U','v'))
    x,X,t,U,v=R.gens()
    z=x+t
    Z=X+U+carry(x,t,p)
    wt=lambda h:min(e[2]+p*e[3] for e in h.dict())
    delta1=z**p-x**p
    extra=carry(z**p,-x**p,p)
    assert delta1==t**p and extra==-carry(x,t,p)**p
    def shift(f):
        return f(x=z,X=Z)-f+extra
    # A true lift p X + p^2 g(X), g(x)=x^2+x, as the residual.
    g=x*x+x
    good=X**p+g**(p*p)
    assert shift(good)==U**p+((z*z+z)-g)**(p*p)
    assert wt(shift(good))==p*p
    # Omitting the carry-compatible correction gives first failure at p.
    # The infinitesimal base derivative alone would miss this failure.
    bad=shift(R.zero())
    assert wt(bad)==p and bad.derivative(t)==0
    assert bad.coefficient({t:p})==x**(p*(p-1))
    lead=bad.coefficient({t:p})*t**p
    assert lead(t=t+v)==lead+lead(t=v)
    # Fiber length of the substituted path, for x=1.
    D=PolynomialRing(GF(p),'T')
    T=D.gen()
    fiber=carry((1+T)**p,-D.one(),p)
    assert fiber.valuation()==p
    # Weighted continuity alone would allow b2 depending on X1. The
    # inseparable replacement is what rules this example out at low cost.
    dependent=X**p+X**(p*p)
    assert wt(shift(dependent))>=p*p
    assert p*dependent.degree(X)==p**3
    assert ((T+1)**(p*p)-1).valuation()==p*p
    # Energy, as opposed to weight, controls a product of positive slots.
    for a in range(6):
        for b in range(6):
            assert a*p**a*p**b+b*p**b*p**a==(a+b)*p**(a+b)
    print('p',p,'true order',wt(shift(good)),'defect order and path length',fiber.valuation(),
          'inseparable slice length',p*p)


def nontransverse():
    # Weighted normal variables of weights 1,p. Cut a graph by an
    # inseparable transverse parameter of order h and verify the factor h.
    for p in (2,3,5):
        R=PolynomialRing(GF(p),names=('a','b','c'))
        a,b,c=R.gens()
        for h in (1,p,p*p):
            I=R.ideal([a**(p+1),a*b,b*b,c**h-a])
            assert I.vector_space_dimension()==h*(p+2)
    print('nine arbitrary-slice length checks')


def reductions():
    points=[(1,j,j*j) for j in range(1,13)]
    V=matrix(ZZ,[[x*x,x*y,x*z,y*y,y*z,z*z] for x,y,z in points])
    assert V.rank()==5 and V.right_kernel_matrix().nrows()==1
    U=V.stack(matrix(ZZ,[[1,2,5,4,10,25]]))
    assert U.rank()==6
    for p in (13,17,19,23):
        K=GF(p**2,'w')
        assert V.change_ring(K).rank()==5 and U.change_ring(K).rank()==6
        assert any(U.matrix_from_rows([i for i in range(U.nrows()) if i!=j]).change_ring(K).rank()<6
                   for j in range(U.nrows()))
    print('four extension-field rank tests, conic and exceptional point')


if __name__=='__main__':
    budgets()
    chains()
    volumes()
    transversality()
    for p in (3,5,7):
        graph(p)
        moving_center(p)
        rigidity(p)
    nontransverse()
    reductions()
    print('all jet count controls passed')
