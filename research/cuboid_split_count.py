"""Exact conic incidence and Lattes-map controls for Sage's Python."""
from itertools import product,combinations
from math import gcd,comb
from sage.all import ZZ,QQ,EllipticCurve,PolynomialRing,matrix,GF

def incidence():
    split=0
    counts={(i,j):0 for i,j in product((0,1),repeat=2)}
    R=PolynomialRing(QQ,'t')
    t=R.gen()
    for a,b,c,d in product(range(-5,6),repeat=4):
        if d==0 or a*d==b*c or gcd(a,b,c,d)!=1:
            continue
        A=c+d*t
        B=t*A
        C=-a-b*t
        assert a*A*A+b*A*B+c*A*C+d*B*C==0
        choices=[]
        for i,j in product((0,1),repeat=2):
            f=(B+i*A)*(C+j*A)
            if f.degree()!=3 or f.discriminant()==0:
                continue
            roots=[u for u,m in f.roots() if m==1]
            assert len(roots)==3
            k=f[3]
            assert all((k*u).denominator()==1 for u in roots)
            assert k*k*f==(k*t-k*roots[0])*(k*t-k*roots[1])*(k*t-k*roots[2])
            choices.append((i,j))
        if choices:
            split+=1
            continue
        i=[h for h in (0,1) if c==d*h]
        j=[h for h in (0,1) if b==d*h]
        assert len(i)==len(j)==1
        u,v=i[0],j[0]
        assert (B+u*A)*(C+v*A)==(1-2*u)*(1-2*v)*A*A
        counts[u,v]+=1
    assert all(counts.values())
    print('primitive models with split cubic',split,'tangent exceptions',counts)

def duplication():
    R=PolynomialRing(ZZ,'x')
    x=R.gen()
    checks=0
    for m in (5,6,7):
        E=EllipticCurve(QQ,[0,0,0,-m*m,0])
        P=E({5:(QQ(25)/4,QQ(75)/8),6:(12,36),7:(25,120)}[m])
        # Translate the abscissa by 3 so the x^2 and constant coefficients occur.
        f=(x-3)**3-m*m*(x-3)
        c,b,a=f[0],f[1],f[2]
        U,V=x,R(1)
        for j in range(1,4):
            F=U**3+a*U**2*V+b*U*V**2+c*V**3
            U,V=(U**4-2*b*U**2*V**2-8*c*U*V**3+(b*b-4*a*c)*V**4,4*V*F)
            assert U.degree()==4**j and V.degree()==4**j-1
            for r in (1,2,3):
                s=(r*P)[0]+3
                assert U(s)/V(s)==((2**j*r)*P)[0]+3
                checks+=1
            for q in (11,13):
                assert U.change_ring(GF(q)).gcd(V.change_ring(GF(q))).degree()==0
            if j<=2:
                D=4**j
                K=2
                n=(K+1)*D
                q=11
                vals=[1+q*i for i in range(n)]
                cols=[U**i*V**(K-i)*x**h for i in range(K+1) for h in range(D)]
                C=matrix(ZZ,[[f[i] for i in range(n)] for f in cols])
                assert C.det()%q!=0
                T=matrix(ZZ,[[f(z) for f in cols] for z in vals])
                val=T.det().valuation(q)
                assert val==comb(n,2)+sum(ZZ(v-u).valuation(q) for u,v in combinations(range(n),2))
                print('map degree',D,'m',m,'columns',n,'valuation',val)
    print('rational duplication controls',checks)
    # Numerical comparisons for the actual proposed powers.
    M=2**32
    D=4**28
    K=D*D
    n=D*(K+1)
    assert 200*(96*M*K+1)<n-1 and n<2**169
    assert 56*10*M<2**44
    print('large map degree',D,'columns',n,'only scalar estimates computed')

if __name__=='__main__':
    incidence()
    duplication()
    print('all split curve checks passed')
