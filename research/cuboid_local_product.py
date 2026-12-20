"""Exact small cases for cuboid_local_product.md and cuboid_jet_branches.md."""
from math import comb, factorial, gcd
from sage.all import GF, PolynomialRing, matrix, vector, prod, ZZ


def two_reductions(p):
    # F(X) has both an irreducible quadratic and repeated roots.
    K=GF(p)
    d=K.multiplicative_generator()
    A=PolynomialRing(K,'w')
    w=A.gen()
    f=(w*w-d)*(w-1)*(w-2)
    B=f*(w*w-d)**2*(w-1)
    for q in (p,p*p):
        cols=[]
        for j in range(f.degree()):
            v=(w**(j*q)%B)%f
            cols.append([v[i] for i in range(f.degree())])
        M=matrix(K,cols)
        assert M.is_invertible()
        # If we use B for the basis, Frobenius has a kernel.
        assert matrix(K,[[(w**(j*q)%B)[i] for i in range(B.degree())]
                          for j in range(B.degree())]).rank()<B.degree()
        for a in (0,1,2,13):
            H=w**(17*p*q+a)+w**(q+1)+d*w
            v=(H%B)%f
            sol=M.solve_left(vector(K,[v[i] for i in range(f.degree())]))
            assert (sum(c*w**(i*q) for i,c in enumerate(sol))-H)%f==0
    print('p',p,'two-stage reduction, squarefree inverse and failed nonreduced inverse')


def connection(p):
    # Work in L^Q coordinates, t here denotes the Q-th power of the parameter.
    # The preceding branch y=t+1 is deliberately not the zero section.
    K=GF(p)
    d=K.multiplicative_generator()
    L=PolynomialRing(K,'t').fraction_field()
    t=L.gen()
    a=-sum((comb(p,j)//p)*t**(p-j) for j in range(1,p))
    du=-t**(p-1)
    dz=t**(p-1)-(t+1)**(p-1)
    assert a.derivative()==dz
    R=PolynomialRing(L,names=('U','Z','V'))
    U,Z,V=R.gens()
    def D(h):
        return (R({i:c.derivative() for i,c in h.dict().items()})
                +du*h.derivative(U)+dz*h.derivative(Z)+U*h.derivative(V))
    A=PolynomialRing(L,'B')
    B=A.gen()
    factors=[B-a,(B-a)**2-d,B-a-t]
    fs=[f(Z) for f in factors]
    f=prod(factors)
    m=[2,2,3]
    beta=prod(z**i for z,i in zip(fs,m))
    assert D(fs[0])==D(fs[1])==0 and D(fs[2])==-1
    # Repeated moving root. The prefix multiplier is not D-constant.
    H=R(t*t+2)*beta
    for j in range(3):
        assert H(Z=a+t)==0
        H=D(H)
    assert H(Z=a+t)==-6*(t*t+2)*t**2*(t*t-d)**2
    assert H(Z=a)==0
    def univariate(w):
        assert w.degree(U)<=0 and w.degree(V)<=0
        return A([w.monomial_coefficient(Z**j) for j in range(w.degree(Z)+1)])
    def normalize(raw,i):
        # Only invert on the allowed union, without choosing a root.
        good=f//f.gcd(raw)
        assert good%factors[i]==0
        inv=raw.inverse_mod(good)
        assert (raw*(inv*raw-1))%f==0
        return inv(Z)
    def divide(H,g):
        # Split the higher variable and U off before univariate division.
        channels={}
        for (i,l,j),v in H.dict().items():
            channels[i,j]=channels.get((i,j),A.zero())+v*B**l
        M=univariate(g)
        q=r=R.zero()
        for (i,j),a0 in channels.items():
            h1,h2=a0.quo_rem(M)
            q+=U**i*V**j*h1(Z)
            r+=U**i*V**j*h2(Z)
        assert H==q*g+r
        return q,r
    outputs=[normalize(univariate(H),2)*H]
    ranks=[]
    for j in (0,1):
        # The errors at the different roots are deliberately incompatible.
        C=(U**2+(t+Z)*U+t**2+1)*fs[1-j]
        E=fs[j]*(V+t*U+1)
        def row(H):
            return vector(L,[H.monomial_coefficient(U**i*Z**l)
                for i in range(5) for l in range(5-i)])
        S,errs=[C],[E]
        while True:
            mat=matrix(L,[row(h) for h in S])
            nxt=D(S[-1])
            if row(nxt) in mat.row_space(): break
            S.append(nxt)
            errs.append(D(errs[-1]))
        ranks.append(mat.rank())
        # Use exactly the same operations on the errors and on C.
        target=C.derivative(U).derivative(U)/2
        sol=mat.solve_left(row(target))
        C1=sum(R(c)*h for c,h in zip(sol,S))
        E1=sum(R(c)*h for c,h in zip(sol,errs))
        assert C1==fs[1-j] and E1 and divide(E1,fs[j])[1]==0
        out=normalize(univariate(C1),j)*(C1+E1)
        assert divide(1-out,fs[j])[1]==0 and divide(1-out,fs[1-j])[1]!=0
        outputs.insert(j,out)
    # Multiplicities must be kept. The two conjugates can use the same test.
    naive=prod(1-h for h in outputs)
    assert divide(naive,beta)[1]!=0
    whole=prod((1-h)**j for h,j in zip(outputs,m))
    assert divide(whole,beta)[1]==0
    trace=R.one()
    acc=R.zero()
    for h,j in zip(outputs,m):
        for _ in range(j):
            acc+=trace*h
            trace*=1-h
    assert acc+beta*divide(whole,beta)[0]==1
    print('p',p,'mixed roots, two stable ranks',ranks,'moving multiplicity 3, product passed')


def thickening():
    # Compare an exact complete intersection with the thickening estimate.
    n=0
    for p in (3,5,7):
        K=GF(p)
        A=PolynomialRing(K,names=('x','y','v'))
        x,y,v=A.gens()
        for h in (1,p):
            for g in (1,2):
                u=x**(g*p+1)+x*y**g
                w=y**(g+1)
                deg=h*(g*p+1)*(g+1)
                for m in (1,2,3):
                    ideal=A.ideal([v**h-x]+[u**j*w**(m-j) for j in range(m+1)])
                    length=ideal.vector_space_dimension()
                    assert length==comb(m+1,2)*deg
                    assert length>=h*sum(m*g*p-j*p+1 for j in range(m*g+1))
                    assert p*deg>=h*(g*p)**2
                    n+=1
    print(n,'complete intersections including inseparable cuts and powers')



def separable_error(p):
    # t=z^2, q=p, w^q=z. The horizontal root contains z^p, so its
    # field over K(t) is quadratic and separable even though dz^p=0.
    K=GF(p)
    R=PolynomialRing(K,names=('w','N','V','b'))
    w,N,V,b=R.gens()
    q=p
    z=w**q
    t=z*z
    def carry(x,y):
        return -sum((comb(p,j)//p)*x**(p-j)*y**j for j in range(1,p))
    a=carry(t,1)
    nu=a+z**p
    nu_bad=a+z
    # The preceding shift transforms N by carry(t+1,b)-carry(t,b).
    # In the lifted quadratic extension the linear term of z(t+b) is b/(2z).
    # Multiply by 2z to clear the denominator.
    change=carry(t+1,b)-carry(t,b)
    da=carry(t+b,1)-a
    assert (change-da).coefficient({b:1})==0
    # The residue projection in t^(1/q) on the extended coefficient field.
    def project(F):
        rows=[R.zero() for _ in range(q)]
        for (i,l,j,m),c in F.dict().items():
            r=(i*pow(2,-1,q))%q
            assert (i-2*r)%q==0
            assert i>=2*r
            rows[r]+=c*w**(i-2*r)*N**l*V**j*b**m
        assert F==sum(w**(2*r)*H for r,H in enumerate(rows))
        return rows
    for Q in [p,p*p]:
        A=N**Q-nu**Q
        f=(N-a)**2-t**p
        # Divisibility uses the chosen factor, with a polynomial over the
        # original field. Projection is tested after splitting higher slots.
        E=f**Q*sum(w**(2*j)*(1+t**j+V*N**j) for j in range(q))
        assert E(N=nu)==0 and E(N=nu_bad)!=0
        projected=project(E)
        for j,T in enumerate(projected):
            assert T==f**Q*(1+t**j+V*N**j)
            assert all(i%q==0 for i,l,r,m in T.dict())
        # A true carry into the higher variable in the residue shift.
        S=E(N=N+b,V=V+carry(N,b))
        check=S-A*(N+b-a+z**p)**Q*sum(
            w**(2*j)*(1+t**j+(V+carry(N,b))*(N+b)**j) for j in range(q))
        assert check and min(k[3] for k in check.dict())==Q
        # The correct horizontal factor survives through Q, while the moving
        # control first fails exactly at Q. Higher terms of z(t+b) do not enter.
        good=(2*z)**Q*(change-da)**Q
        bad=good-b**Q
        assert all(k[3]>Q for k in good.dict())
        assert bad.coefficient({b:Q})==-1
    print('p',p,'quadratic extension, fractional projection, higher carry and two order-Q tests')


def covers():
    # Rational tame covers x=z^e. Positive-slot corrections first separate
    # pairs at two different levels. Poles can occur over regular x.
    tests=0
    for p,e in ((5,4),(7,6),(13,6)):
        K=GF(p)
        w=K.multiplicative_generator()**((p-1)//e)
        L=PolynomialRing(K,'z').fraction_field()
        z=L.gen()
        hs=lambda a:max(a.numerator().degree(),a.denominator().degree())
        for b in (z**2,1/z**2):
            x=z**e
            signal=[x*x,b,1/(z-1)]
            Y=[a**(p**i) for i,a in enumerate(signal)]
            # The maxima have disjoint locations except x and y at infinity.
            C=2*e+1+(2 if b==1/z**2 else 0)
            H=x**(p*p)+sum(u**(p**(2-i)) for i,u in enumerate(Y))
            assert hs(H)==C*p*p
            assert all(hs(u)<=p**i*C for i,u in enumerate(Y))
            sheets=[[a(w**j*z) for a in signal] for j in range(e)]
            centered=[]
            for row in sheets:
                out=[]
                for j,a in enumerate(row):
                    same=[r for r in sheets if r[:j]==row[:j]]
                    out.append(a-sum(r[j] for r in same)/K(len(same)))
                centered.append(tuple(out))
                assert all(hs(u)<=e*C for u in out)
            assert len(set(centered))==e
            charge=0
            levels=set()
            for i,row in enumerate(sheets):
                for j,other in enumerate(sheets):
                    if i==j: continue
                    l=next(k for k in range(3) if row[k]!=other[k])
                    levels.add(l)
                    d=row[l]-other[l]
                    assert d**(p**l)==Y[l](w**i*z)-Y[l](w**j*z)
                    ord0=d.numerator().valuation()-d.denominator().valuation()
                    ordinf=d.denominator().degree()-d.numerator().degree()
                    assert ord0!=0 and ordinf!=0
                    charge+=abs(ord0)+abs(ordinf)
                    assert hs(d)<=2*C
                    tests+=1
            assert levels=={1,2}
            assert 2*e*(e-1)<=charge<=4*e*C*(e-1)
        print('p',p,'tame cover',e,'first differences, pole and zero inertia cases')
    print(tests,'ordered conjugate pairs checked')


def arithmetic():
    for s,d,u,R,loss,r,t,arr,k,l,m,b,n,reg,mod,a,v,j in [
      (11,33,6999950000,928,13000,10**9,50000,
       [1,1,2,4,7,14,28,56,112,224,448],263,274,550,
       710000000,771,88*10**16,14*10**12,1950000,380000,180),
      (12,59,447968000000000000,2**39,8*10**12,64*10**15,32*10**12,
       [2**i for i in range(27,39)],248,260,530,
       4500000000,116,28*10**17,34*10**12,10500000,175000,450)]:
        assert u==7*r-t and u<2**d
        assert (s+2)*(R+4*(s-1)+4)<loss
        assert 198*t*10**12>100*((7*loss+2)*10**12+7*r)
        half=[(g+1)//2 for g in arr]
        assert max(sum(arr),2*sum(half))<=R
        def count(G,pts=False):
            return sum(((u+g-1)//g)**i*(comb(len(G),i) if pts else 1)
                       for i,g in enumerate(G,1))
        a1,a2,pt=count(arr),count(half),count(half*2,True)
        assert a1<2**k and a2<2**l and pt<2**m
        q=ZZ(2*pt).isqrt()+1
        print('length',s,'budgets',sum(arr),2*sum(half),'bit lengths',
              *(u.bit_length() for u in (a1,a2,pt,int(a2+q))))
        E=d*3**(s-1)
        cost=3*d+40
        for _ in range(2,s): cost=5*cost+256
        cost+=160*E+30
        assert cost==(3*d+40)*5**(s-2)+64*(5**(s-2)-1)+160*E+30<=b
        assert (k+10)*2*10**9+16*k+10<b*n and (k+10)*4*10**16+10<b*10**17
        assert E+10<=a and 4*10**9*j+4<a*v
        for desc,rb,gap in (('cutoff',b*(n+300),0),('interval',a*(v+300),j)):
            reg0,mod0=4*1001*comb(s+2,3)*rb+10,18*rb+9
            assert reg0+gap<reg and mod0+gap<mod
            print(desc,'log cost',cost if not gap else a,'indices',reg0,mod0)


if __name__=='__main__':
    arithmetic()
    thickening()
    for p in (11,13,17):
        two_reductions(p)
        connection(p)
    for p in (3,5,7):
        separable_error(p)
    covers()
    print('all local product controls passed')
