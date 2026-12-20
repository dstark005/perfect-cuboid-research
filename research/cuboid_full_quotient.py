"""Independent exact controls for the determinant after all multiples.
Run with Sage's Python. The large profiles use sums, never big matrices.
"""
from collections import defaultdict
from math import gcd,comb
from sage.all import ZZ, QQ, matrix, PolynomialRing, QuadraticField

def shape(n,c):
    return [(j,i) for j in range(n+1) for i in range(c+2*j+1)]

def wt(j,i):
    return min(j,i//2)

def check_prices():
    K=QuadraticField(7,'r')
    s=K.gen()
    beta=(40-3*s)/58
    ratio=(1+s)/3
    v0=(4-7*beta)/3
    assert 1-(6+3*ratio)*(2*beta-1)+(3*ratio**2-4)*v0==0
    assert 2*ratio*v0==2*beta-1
    print('beta',beta,'approx',float(beta),'ratio',ratio)
    for n in [10**6,10**7,10**8]:
        c=int((n*ratio).floor())
        b=beta+QQ(1)/n
        theta=2*b-1
        N=(n+1)*(c+n+1)
        J=n*(n+1)*(3*c+2*n+1)//6
        E=n*(n+1)*(n+2)//3
        V=(n+1)*(3*c*(c+1)+6*n*c+2*n*(2*n+1)+3*n)//6
        if n==10**6:
            assert sum(c+2*j+1 for j in range(n+1))==N
            assert sum(j*(c+j) for j in range(n+1))==J
            assert sum(j*(c+2*j+1) for j in range(n+1))==E+J
            assert sum((c+2*j)*(c+2*j+1)//2 for j in range(n+1))==V
        gaps=[]
        for v in [0,(4-7*b)/3]:
            main=E*(QQ(1)/2-2*theta-2*v)-J*(theta+2*v)+V*v
            assert main< -n*(n+1)
            gaps.append(float(-main/(n*(n+1))))
        print('n, c, columns',n,c,N,'normalized savings at endpoints',gaps)

    # Check the indexing, including supports with negative intercept.
    profiles=0
    for n in range(1,13):
        for c in range(-2*n,2*n+1):
            outer=shape(n,c)
            assert len({(2*n+i-2*j,wt(j,i)) for j,i in outer})==len(outer)
            for b in range(1,n+1):
                for m in range(max(0,c+2*(n-b)+1)):
                    inner=shape(n-b,c-m)
                    r=len(outer)-len(inner)
                    assert set(inner)<=set(outer)
                    rest=set(outer)-set(inner)
                    assert sum(i for j,i in rest)<=comb(r,2)
                    assert sum(wt(*v) for v in inner)<=sum(wt(*v) for v in outer)
                    profiles+=1
    print('support/subsupport comparisons',profiles)


# Work in p,z, where z=x/y. Use a nonzero translation to test the real minor.
R=PolynomialRing(ZZ,names=('p','z'))
p,z=R.gens()
P=17
gamma=-7

def coordinates(F,cols):
    G=F(P-p,z)
    assert {tuple(pair) for pair in G.dict()}<={(i,j) for j,i in cols}
    return [G[i,j] for j,i in cols]

def basis(cols):
    return matrix(ZZ,[coordinates(p**(i-2*wt(j,i))*z**(j-wt(j,i))*
                                  (z*p**2-gamma)**wt(j,i),cols) for j,i in cols])


def section(n,c,b,m,D,d):
    assert gcd(b,m)==1 and D%d==0 and gcd(gamma,D)==1
    cols=shape(n,c)
    mult=shape(n-b,c-m)
    f=(p**2*z-gamma)**b-d**b*(p-1)**m
    # Include a constant term for one graph and positive degrees for the rest.
    facts=list(f.change_ring(QQ).factor())
    assert len(facts)==1 and facts[0][1]==1
    assert max(i-2*j for i,j in f.dict())==m
    total=len(cols)
    k=len(mult)
    assert k>0
    r=total-k
    pi=11
    M=pi**2
    assert (d*D*b)%pi
    # p=1+N^b, N divisible by D and fixed modulo M.
    rows=[]
    for j in range(r):
        N=ZZ(D)*(pow(D,-1,M)+M*j)
        u=N**b+1
        x=gamma+d*N**m
        y=u**2
        assert (u**2*x-gamma*y)%D==0 and gcd(u,D*M)==1
        assert f(u,QQ(x)/y)==0 and u%M==2
        assert f.derivative(z)(u,QQ(x)/y).numerator()%pi
        rows.append((P-u,x,y))
    A=matrix(ZZ,[[x**j*y**(n-j)*t**i for j,i in cols] for t,x,y in rows])
    K=matrix(ZZ,[coordinates(f*z**j*(P-p)**i,cols) for j,i in mult])
    assert (A*K.transpose()).is_zero()
    assert K.elementary_divisors()==[1]*k
    T=basis(cols)
    Tm=basis(mult)
    assert abs(T.det())==abs(Tm.det())==1
    # The exact content of the adapted kernel picks up multiplier powers.
    F=(D*z)**b-d**b*(p-1)**m
    sub=f(p,(gamma+D*z)/p**2)*p**(2*b)
    assert sub==F*p**(2*b)
    Q=gcd(*(int(t) for t in (F*p**(2*b)).dict().values()))
    assert Q==d**b
    S=sum(wt(*j) for j in cols)
    E=sum(wt(*j) for j in mult)
    K1=Tm*K*T.inverse()*matrix.diagonal(ZZ,[D**wt(*v) for v in cols])
    norm=matrix.diagonal(QQ,[QQ(1)/(Q*D**wt(*v)) for v in mult])
    K2=(norm*K1).change_ring(ZZ)
    assert K2.elementary_divisors()==[1]*k
    # Verify a common complementary scalar from two orderings.
    gs=[]
    for inds in [list(range(total)),list(reversed(range(total)))]:
        piv=K.matrix_from_columns(inds).change_ring(QQ).pivots()
        I=[inds[j] for j in piv]
        J=[j for j in inds if j not in I]
        h=abs(K.matrix_from_columns(I).det())
        a=abs(A.matrix_from_columns(J).det())
        assert a and h and a%h==0
        gs.append(a//h)
    assert gs[0]==gs[1]
    assert gs[0]*Q**k*D**E % (D**S*M**comb(r,2))==0
    # Find a nontrivial weighted minor by tilting the two variables.
    u0,v0,t0=23,31,41
    fc=f(P-p,z).dict()
    raw={(j,i):abs(a)*u0**j*v0**(b-j)*t0**i for (i,j),a in fc.items()}
    gap=4*k
    for shift in range(0,len(raw)**2+1):
        tilt=2**((gap*gap).bit_length()*shift)
        sc={u:QQ(v)/tilt**(u[1]+(4*n+1)*u[0]) for u,v in raw.items()}
        order=sorted(sc,key=sc.get,reverse=True)
        v=order[0]
        if sc[v]>=gap*sc[order[1]]:
            break
    else:
        raise AssertionError('tilt')
    I=[cols.index((j+v[0],i+v[1])) for j,i in mult]
    det=abs(K.matrix_from_columns(I).det())
    assert 2*det>=abs(f(P-p,z)[v[1],v[0]])**k
    return k,r,E,Q,gs[0].nbits()


def terminal():
    # At full scale the congruence content separates by i-2j.
    d=45
    for b in range(1,6):
        f=sum((p*p*z-gamma)**j*d**(b-j)*p**((3*j+1)%4) for j in range(b+1))
        parts=defaultdict(lambda:R.zero())
        for (i,j),a in f.dict().items():
            parts[i-2*j]+=a*p**i*z**j
        assert sum(parts.values())==f
        for w,h in parts.items():
            sub=R(h(p,(gamma+d*z)/p**2)*p**(2*b))
            assert all(i==2*b+w and v%d**b==0 for (i,j),v in sub.dict().items())
    print('terminal grouping checked through degree five')


if __name__=='__main__':
    assert __debug__
    check_prices()
    cases=[(3,2,1,0,45,45),(4,1,1,3,45,3),(4,0,1,2,12,4),
           (3,3,2,1,45,9),(4,2,2,3,12,6),(4,3,2,1,45,1),
           (4,2,3,1,45,5),(4,1,3,2,12,12),(4,4,4,3,45,15)]
    for case in cases:
        print("n,c,b,m,D,d",case,"k,r,inner power,Q,scalar bits",section(*case))
    terminal()
    print("all full quotient controls passed")
