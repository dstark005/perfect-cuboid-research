"""Exact arithmetic on the lifted determinant modulo a quadratic relation.
Run with Sage's Python. No search for cuboids or elliptic curve ranks."""
from fractions import Fraction as Q
from itertools import product
from math import gcd, factorial
from sage.all import ZZ, QQ, matrix, PolynomialRing


def margins():
    wide = [(j,i) for j in range(201) for i in range(280+2*j)]
    narrow = [(j,i) for j in range(3) for i in range(7+2*j)]
    for b,cols,want in [(200,wide,(96480,11001400,8294600,24460360,8294600)),
                        (2,narrow,(27,31,23,112,23))]:
        tab=(len(cols),sum(j for j,i in cols),sum(b-j for j,i in cols),
             sum(i for j,i in cols),sum(min(j,i//2) for j,i in cols))
        assert tab==want
        assert len({(2*b+i-2*j,min(j,i//2)) for j,i in cols})==len(cols)
        print('columns, X, Y, offset, modulus:',tab)
    assert factorial(27)<2**94 and 96480<2**17 and 96480*17==1640160
    assert (4-7*Q(558,1000))/3 < Q(31334,10**6)
    gaps=[]
    for v,w,c in product([0,Q(31334,10**6)],[0,Q(1,10**6)],[0,Q(1,2*10**6)]):
        # c=1/log2 H, w=1/ln ln H and v=log_H R.
        x=4*c+Q(268,1000)-2*v
        s=8*c-Q(116,1000)-2*v
        x2=x+128*w
        s2=8*c-Q(232,1000)+256*w
        def widegap(a,b,u):
            return -(1640160*c+2706800*a+8294600*b+24460360*(c+v+u))
        def lingap(a,b,u):
            return 66*u-(29*c+2*a+5*b+31*(v+u+c))
        g=[widegap(x,s,Q(64,10000)),widegap(x2,s2,Q(7,1000)),
           lingap(x,s,Q(2,100)),lingap(x2,s2,Q(7,1000)),
           Q(116,1000)-10*c-256*w-2*v,Q(279,1000)-5*c-Q(268,1000)-256*w,
           Q(232,1000)-5*c-Q(152,1000)-256*w]
        for k in range(8):
            r=27-k
            slope=r*(r-1)//2-112+k*(k-1)//2
            assert slope>0
            g.append(slope*Q(64,10000)-(10000*c+8*x+23*s+(112-k*(k-1)//2)*v))
        gaps.append(g)
    mins=[min(col) for col in zip(*gaps)]
    assert min(mins)>0
    print('minimum margins first, second, end-linear, second-linear, lattice, d, e')
    print(*(str(g) for g in mins[:7]))
    print('quadratic quotient minimum margins for k = 0 through 7')
    print(*(str(g) for g in mins[7:]))
    assert 203*Q(694,999)+Q(1,10)<160 and 164+2*6+1<=180


R=PolynomialRing(ZZ,'t')
t=R.gen()
cols=[(j,i) for j in range(3) for i in range(7+2*j)]
D,P,ell=15,77,7
p=P-t


def coeff(v):
    return [v[j][i] for j,i in cols]


def adapt():
    rows=[]
    for j,i in cols:
        h=min(j,i//2)
        row=[R(0) for _ in range(3)]
        for a in range(h+1):
            row[j-h+a]=(-1)**(h-a)*ZZ(h).binomial(a)*p**(i-2*h+2*a)
        rows.append(coeff(row))
    A=matrix(ZZ,rows)
    assert abs(A.det())==1
    return A.inverse().change_ring(ZZ)


def check(k,E,ainv):
    # Smooth rational quadratic sections with controlled content.
    # They are constructed local checks, not cuboids.
    if k==7:
        assert E==D**2
        f=[R(1),-2*p**2,p**4-D**2*p]
        def triple(q):
            n=31+105*q
            return P-n*n,1,n**4-D*n
    else:
        a=7-k if k else 8
        g=t**((a-1)//2) if a%2 else R(1)
        b=D*t**(a//2) if a%2==0 else R(0)
        f=[(b-1)**2-E*t*g**2,2*(b-1)*p**2,p**4]
        def triple(q):
            n=1+ell*q
            u=D**2//E*n*n
            return u,1-b(u)+D*n*g(u),(P-u)**2
    m=max(z.degree()-2*j for j,z in enumerate(f))
    assert max(0,7-m)==k
    # Coefficients after x p^2 = y + D z.
    transformed=[f[0]*p**4+f[1]*p**2+f[2],D*(f[1]*p**2+2*f[2]),D**2*f[2]]
    assert gcd(*(int(z.content()) for z in transformed))==E
    rank=27-k
    pts=[triple(a+1) for a in range(rank)]
    for u,x,y in pts:
        assert gcd(P-u,D)==gcd(y,ell)==1
        assert (x*(P-u)**2-y)%D==0
        assert f[0](u)*y*y+f[1](u)*x*y+f[2](u)*x*x==0
        assert (f[1](u)*y+2*f[2](u)*x)%ell!=0
    assert len({(int(u)%ell,int(x)*pow(int(y),-1,ell)%ell) for u,x,y in pts})==1
    A=matrix(ZZ,[[x**j*y**(2-j)*u**i for j,i in cols] for u,x,y in pts])
    K=matrix(ZZ,k,27,[v for a in range(k) for v in coeff([t**a*z for z in f])])
    assert (A*K.transpose()).is_zero()
    W=matrix.diagonal(ZZ,[D**min(j,i//2) for j,i in cols])
    assert W.det()==D**23
    # The normalized kernel rows are primitive together, not only separately.
    if k:
        assert K.elementary_divisors()==[1]*k
        K1=(K*ainv*W/E).change_ring(ZZ)
        assert K1.elementary_divisors()==[1]*k
    # Several complementary minors give the same scalar.
    perm=list(range(27))
    scalars=[]
    for shift in [0,4,11]:
        piv=[perm[(z+shift)%27] for z in range(27)]
        a=[piv[z] for z in K.matrix_from_columns(piv).change_ring(QQ).pivots()] if k else []
        b=[z for z in perm if z not in a]
        c=abs(K.matrix_from_columns(a).det()) if k else ZZ(1)
        v=abs(A.matrix_from_columns(b).det())
        assert v>0 and c>0 and v%c==0
        scalars.append(v//c)
    assert len(set(scalars))==1
    s=scalars[0]
    assert s*E**k % (D**23 * ell**(rank*(rank-1)//2))==0
    return s.nbits()


if __name__=='__main__':
    assert __debug__
    margins()
    ainv=adapt()
    checks=[]
    for k in range(8):
        for E in [1,9,25,225] if k<7 else [225]:
            checks.append(check(k,E,ainv))
    print('nonzero quotient checks',len(checks),'scalar bit range',min(checks),max(checks))
    print('all quotient grid controls passed')
