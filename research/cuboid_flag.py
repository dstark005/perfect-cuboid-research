"""Exact small-field controls for cuboid_flag.md. Run in the Z840 Sage environment."""
from math import comb, factorial
from sage.all import GF, PolynomialRing, matrix, vector, PowerSeriesRing


def carry(a, b, p):
    return -sum((comb(p, j)//p)*a**(p-j)*b**j for j in range(1, p))


def two_steps(p):
    # W=Y-X^2 in W_3. Compute W_1 and W_2 after reducing the square
    # formula and addition carries from the integral ghost coordinates.
    R=PolynomialRing(GF(p),names=('x','y','X','Y','U','V','z'))
    x,y,X,Y,U,V,z=R.gens()
    g=y-x*x
    # S_1=2*x^p*X+p*X^2 before mod p. Only its first term survives
    # in S_1^p mod p^2. This gives the displayed S_2.
    S1=2*x**p*X
    S2=2*x**(p*p)*U+X**(2*p)+((2-2**p)//p)*x**(p*p)*X**p
    c=carry(y,-x*x,p)
    w=Y-S1+c
    # At level 2 the carry for the base slots can be omitted in this
    # determinant since it is a constant for d/dY,d/dV. Recover the
    # rest via V-S2+(Y^p-S1^p+c^p-w^p)/p.
    w2=V-S2+carry(Y,-S1,p)+carry(Y-S1,c,p)
    top=lambda a:a.derivative(Y)-Y**(p-1)*a.derivative(V)
    low=lambda a:a.derivative(y)-y**(p-1)*a.derivative(Y)
    assert top(w2)==-w**(p-1) and low(w)==-g**(p-1)
    assert w2(V=V+z**(p*p)*U).coefficient({U:1})==(z-2*x)**(p*p)
    assert w(Y=Y+z**p*X).coefficient({X:1})==(z-2*x)**p

    def wronskian(D,a,N):
        rows=[a*a]
        for _ in range(2):
            rows.append(D(rows[-1]))
        M=matrix(R,[[b.coefficient({N:i}) for i in range(3)] for b in rows])
        # triangular column shift from powers of a to powers of N
        assert M.det()==-4*D(a)**3
        return M.det()

    a=w2(V=V+(2*x)**(p*p)*U)
    assert a.degree(U)==0
    det=wronskian(top,a,V)
    assert det==4*w**(3*(p-1))
    # Collecting the Y^(p-3) residue after w^(2p) leaves 4*w^2.
    assert det==4*(w*w)**p*w**(p-3)
    assert (w**(p-3)).coefficient({Y:p-3})==1
    b=w(Y=Y+(2*x)**p*X)
    assert b.degree(X)==0
    det2=wronskian(low,b,Y)
    assert det2==4*g**(3*(p-1))
    assert det2==4*(g*g)**p*g**(p-3)
    # Modulo the rectangular truncation A^P stays zero when the base
    # moves. Without the truncation the linear coefficient survives at P.
    for P in (p,p*p):
        assert ((z-2*(x+Y))**P)(z=2*x)==-2*Y**P
    print('p',p,'two consecutive normal Wronskians, two residue extractions, truncation control')


def curved(p):
    # L=K(x,y) with y^2=x^3+x+1. Coefficient of y in d/dx y
    # is f'/2f. For odd p, y^(p-1)=f^((p-1)/2) is rational.
    A=PolynomialRing(GF(p),'x')
    x=A.gen()
    L=A.fraction_field()
    f=x**3+x+1
    assert f.gcd(f.derivative())==1
    slope=L(f.derivative())/(2*f)
    d=lambda b:b.derivative()+b*slope
    # Test D^p on y, then on the higher Y slot.
    a=L.one()
    for _ in range(p):
        a=d(a)
    assert a==0
    a=-slope*f**((p-1)//2)
    for _ in range(p-1):
        a=d(a)
    assert a==slope**p*f**((p-1)//2)
    # Check the common-denominator root projection w^q=x, v^q=y.
    for q in (p,p**2):
        # In L(w,v), the columns for 1 and v^q are diagonal.
        inv=f**((q-1)//2)
        assert inv and inv*inv*f==f**q
        # Powers of w in [0,q) and v^q produce the whole 2q-basis
        # over K(w^q) with multiplication by this determinant cleared.
        for l in (0,1,2,q+1,2*q+1):
            assert (f**(l//2)*inv)**2*f**(l%2)==inv**2*f**l
    print('p',p,'separable nonlinear y, pth tangent derivative, two prefix denominators')


def jet_projection(p):
    K=GF(p)
    A=PolynomialRing(K,'t')
    t=A.gen()
    h=t**3+t+1
    slope=h.derivative()
    for Q in [1,p,p**2]:
        # Compare the first nonconstant jet on the two Q-power letters.
        R=PowerSeriesRing(A,'a',default_prec=Q+1)
        a=R.gen().add_bigoh(Q+1)
        inc=(t+a)**3+(t+a)+1-h
        dx=carry(R(t),a,p)**Q
        dy=carry(R(h),inc,p)**Q
        assert dx==-t**((p-1)*Q)*a**Q
        assert dy==(-h**(p-1)*slope)**Q*a**Q
        # Triangular jet inversion over L^Q. Includes high residues.
        H=(t**Q+1)**3*(1+t**(Q-1))+t**(2*Q+1)
        coeffs=[A.zero() for _ in range(Q)]
        for j,b in enumerate(H.list()):
            coeffs[j%Q]+=b*t**(j-j%Q)
        series=H(t+a)
        recovered=[sum(comb(j,k)*(-t)**(j-k)*series[j] for j in range(k,Q))
                   for k in range(Q)]
        assert recovered==coeffs
    # Check the stabilized coefficient span over K(t^Q), naming t^Q=t.
    L=A.fraction_field()
    R=PolynomialRing(L,names=('U','Z'))
    U,Z=R.gens()
    dU=-t**(p-1)
    dZ=-h**(p-1)*slope-slope**p*dU
    def D(F):
        deriv=R({m:a.derivative() for m,a in F.dict().items()})
        return deriv+R(dU)*F.derivative(U)+R(dZ)*F.derivative(Z)
    def row(F):
        return vector(L,[F.monomial_coefficient(U**i*Z**j)
                         for i in range(3) for j in range(3-i)])
    H=(t+1)*U**2+(Z+t**2)*U+t*Z**2+1
    seq=[H]
    for _ in range(max(6,p)):
        seq.append(D(seq[-1]))
    assert seq[p]==H.derivative(U)
    M=matrix(L,[row(a) for a in seq[:6]])
    assert row(seq[6]) in M.row_space()
    degs=[]
    for j in range(3):
        B=H
        for _ in range(j):
            B=B.derivative(U)
        target=B(U=0)
        T=R.zero()
        for i in range(3-j):
            sol=M.solve_left(row(B))
            assert sum(R(w)*a for w,a in zip(sol,seq[:6]))==B
            T+=(-U)**i*B/K(factorial(i))
            B=B.derivative(U)
        assert T==target
        degs.append(T.degree(Z))
    print('p',p,'jets at Q=1,p,p^2, stable rank',M.rank(),'recovered Z degrees',degs)


def hasse(a,j):
    return a.parent()([comb(k,j)*v for k,v in enumerate(a.list()) if k>=j])


def lifts(p):
    # A scalar C, and error a(N)*V+b(N) in the next Witt slot.
    A=PolynomialRing(GF(p),'N')
    N=A.gen()
    beta=(N-1)**2*(N-3)
    f=(N-1)*(N-3)
    for Q in (p,p*p):
        # Separate lifts at both roots. The quotient is an actual
        # polynomial in N, not just a congruence in the residue field.
        results=[]
        for v,other in [(1,3),(3,1)]:
            a=(N-v)*(N+2)**(Q+1)
            b=(N-v)*(N+1)**Q
            C=N+1
            L=1
            order=0
            while L<Q:
                for j in range(1,p):
                    da=hasse(a,L)
                    db=hasse(b,L)-sum((comb(p,k)//p)*(N+2)**(p-k)*hasse(a,L-k)
                                       for k in range(1,min(L,p-1)+1))
                    s=j*f.derivative()**L
                    a,b,C=(s*a-f**L*da,s*b-f**L*db,s*C-f**L*hasse(C,L))
                    order+=L
                    power=(N-v)**((j+1)*L)
                    assert a%power==b%power==0 and C(v)!=0
                L*=p
            assert order==Q-1
            lam=(N-other)**(2*Q)
            for j in range(4):
                assert (lam*a**j*b**(3-j))%(beta**Q)==0
            results.append(lam*C**3)
        # The two lifts individually have nonconstant common factors.
        assert all(beta.gcd(h).degree()>0 for h in results)
        assert (beta**Q).gcd(sum(results))==1
        # Common extraction can preserve both roots via a linear combination.
        channels=[A(sum(results).list()[i::Q]) for i in range(Q)]
        good=next((sum(t**j*w for j,w in enumerate(channels))
                   for t in GF(p) if beta.gcd(sum(t**j*w for j,w in enumerate(channels)))==1),None)
        # For these controls the small prime field already suffices.
        if good is None:
            good=next(a+c*b for a in channels for b in channels for c in GF(p)
                      if (a+c*b).gcd(beta)==1)
        assert good.gcd(beta)==1
    print('p',p,'four Hasse lifts, repeated roots, higher carry, simultaneous avoidance')


def full_numbers():
    for m,d,b,n,w,c1,c2,B,n2,j in [
        (10,33,24*10**9,2750,286,84*10**18,132*10**13,1950000,37000000,17500),
        (11,59,270*10**9,885,364,47*10**19,58*10**14,10500000,30000000,75000)
    ]:
        u=2**d
        # Exact recurrences for the two determinant bounds. No D_r
        # or tower is allocated. Use exact log2 for powers of two.
        k=(d-1)*2**m+d+m+6
        def degree(first):
            M,Z=u,(u if first else 0)
            for i in range(m-int(first)):
                M,Z=M*(M+1)//2,(M+1)*(M+Z)
                assert M<2**((d-1)*2**(i+1)+2)
            return M+Z
        A=degree(True)
        C=degree(False)
        upper=max(2*A**2,4*u*C)
        assert upper<=2**k
        assert 4*A**2+4*u*C<=2**k
        print('  both orders combined bits',(4*A**2+4*u*C).bit_length())
        dp=3*d+40
        for r in range(2,m+1):
            dp=8*dp+200+(160*d*3**m if r==m else 0)
        bound=dp+200*d*3**m+30
        assert bound==(3*d+40)*8**(m-1)+200*(8**(m-1)-1)//7+360*d*3**m+30<b
        assert (k+10)*2*10**9+16*k+10<b*n
        assert (k+10)*4*10**16+10<b*10**17
        assert 13*m<=6*24 and 54+7*m<=12*(m+1)
        assert d*3**m+10<B and j*4*10**9+4<B*n2
        print('full length',m+1,'direction upper bits',upper.bit_length(),'k',k,
              'restored log allowance',bound,'< b',b)
        for b0,n0,extra in [(b,n,0),(B,n2,j)]:
            rb=b0*(n0+300)
            lo=4*rb*w*1001+10
            hi=18*rb+9
            assert lo+extra<c1 and hi+extra<c2
            print('  indices including +9',lo,hi,'extra margin needed',extra)


def separate_denominators(p):
    # Lift a fractional-power coefficient in a squarefree quotient.
    # For q>1 this quotient has a genuine nonconstant leading coefficient.
    T=PolynomialRing(GF(p),'t')
    t=T.gen()
    R=PolynomialRing(T,'w')
    w=R.gen()
    f=t*w**3+(t+1)*w+1
    F=PolynomialRing(T.fraction_field(),'w')
    assert F(f).gcd(F(f).derivative())==1
    def reduce(a,n):
        for _ in range(n):
            d=a.degree()
            a=t*a if d<3 else t*a-a[d]*w**(d-3)*f
        assert a.degree()<3
        return vector(T,[a[i] for i in range(3)])
    for q in [p,p*p]:
        L=2*q
        J=5*q+3
        A=matrix(T,[reduce(w**(i*q),L) for i in range(3)]).transpose()
        v=w**J+w+1
        sol=t**L*A.adjugate()*reduce(v,J)
        scalar=t**J*A.det()
        assert scalar
        diff=scalar*v-sum(sol[i]*w**(i*q) for i in range(3))
        assert F(diff)%F(f)==0
    print('p',p,'two different basis/input powers, quotient lifts at q=p,p^2')


def numbers():
    for s,d,a,b,w,n1,n2,b2,j in [
        (11,300,33,135000000000,286,24*10**19,37*10**14,1950000,45000),
        (12,1600,59,720000000000,364,16*10**20,2*10**16,10500000,250000)
    ]:
        k=(d+4)*257+3
        assert a*3**(s-9)<=d and 59+3*(s-9)<=6*s
        assert max(1+256*(d+3),2+d+256*(d+2))<=k
        for i in range(1,9):
            logh=16+(16*d*3**8 if i==1 else 0)
            logD=(d+2)*12**(8-i)
            assert 16*logh<=logD
        logweight=(d+2)*12**8+200*d*3**8+30
        assert logweight<b
        assert (k+10)*2*10**9+16*k+10<b*1200
        assert (k+10)*4*10**16+10<b*10**17
        assert a*3**(s-1)+10<=b2 and j*4*10**9+4<b2*10**8
        print('length',s,'k',k,'log2 restored degree allowance',logweight,'< b',b)
        for B,n,extra in [(b,1200,0),(b2,10**8,j)]:
            rb=B*(n+300)
            m=4*rb*w*1001+10
            t=18*rb+9
            assert m+extra<n1 and t+extra<n2
            print('  b',B,'n0',n,'indices including +9',m,t,'extra interval margin needed',extra)
        assert 29*16<512 and 3*16<2**(j-5)
        print('  auxiliary log degree',j,'candidate exponent 3/2^%d'%(j-5))


if __name__=='__main__':
    numbers()
    full_numbers()
    for p in (5,7,11):
        separate_denominators(p)
        curved(p)
        jet_projection(p)
        lifts(p)
        if p<=7:
            two_steps(p)
    print('all flag controls passed')
