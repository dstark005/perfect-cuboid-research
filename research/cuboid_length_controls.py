"""Independent tests of the seven-length search. Sage's Python."""
from itertools import product
from pathlib import Path
from math import gcd, isqrt
from sage.all import ZZ,QQ,PolynomialRing,Zmod,GF,next_prime
from cuboid_length_lattice import (columns,forms,prod_mask,jets,relation,
                                    sqrt_series)
R=PolynomialRing(ZZ,names=('u','v'))
u,v=R.gens()

def prices():
    for s,b,n,W in [(11,1950000,11283,286),(12,10500000,2096,364)]:
        a=b*(n+300)
        assert b*n>=22000000260
        print('s,b,n',s,b,n,'index pair',4004*W*a+10,18*a+9)
    for s,b,n,W in [(11,1950000,12308,286),(12,10500000,2286,364)]:
        a=b*(n+300)
        assert b*n>=24000000260
        print('extended s,b,n',s,b,n,'index pair',4004*W*a+10,18*a+9)
    for h,t in [(5,600),(6,490),(7,410),(8,360),(9,320),(10,280),(16,170)]:
        n=len(list(columns(h)))
        margin=t*(2*n-2)-4*h*10001-2*n
        assert n==8*h*(h-1)+8 and margin>0 and 16*(t+4)<10000
        if h<=8: assert 32*h<=256 and 16*h<=128
        else: assert 32*h<=512 and 16*h<=256 and 29*(t+4)<10000
        print('degree, dim, gap, trial power per 10000',h,n,margin,t+4)
    for s,b,n,W,u,R,k,j,g in [
        (11,1950000,273000,286,6999950000,928,256,750,[1,1,1,1,1,1,1,3,28,164,715]),
        (12,10500000,48200,364,447968000000000000,2**39,243,1440,
         [1,1,1,85,28933,2270955,59764056,758723657,5785157779,30454438744,121450607261,391244822403])]:
        from math import comb,log2
        assert len(g)==s and min(g)>0 and sum(g)+s==R
        M=[((u+t-1)//t)**i for i,t in enumerate(g+[1]*s,1)]
        A=sum(M[:s])
        B=sum(comb(2*s,i)*m for i,m in enumerate(M,1))
        assert A<2**k and B<2**j and j<k+b
        assert (k+10)*2000000000+16*k+10<b*n
        assert (k+10)*40000000000000000+10<b*10**17
        print('high count',s,'bits A,B',log2(A),log2(B),'total exponent',b+k+1,
              'index pair',4004*W*b*(n+300)+10,18*b*(n+300)+9)
    # Onset arithmetic is done without constructing any tower.

def sign_product(A,cols,active):
    # Dictionary by parity mask. Multiply and reduce each repeated root.
    d={}
    radicals=forms(u,v)
    for a,(m,i,j) in zip(A,cols):
        d[m]=d.get(m,R(0))+a*u**i*v**j
    for j in reversed(active):
        bit=1<<j
        out={}
        for k,f in d.items():
            for l,g in d.items():
                if l<k or (k^l)&bit: continue
                w=k^l
                c=(-1 if k&bit else 1)*(1 if k==l else 2)
                out[w]=out.get(w,R(0))+c*f*g*prod_mask(radicals,k&l)
        d=out
    assert list(d)==[0] and d[0]
    return d[0]

def norm_controls():
    for h in [1,2,3,4,5]:
        cols=list(columns(h))
        A=[ZZ((j*j+5*j+7)%13-6) for j in range(len(cols))]
        F=sign_product(A,cols,list(range(6)))
        assert F.total_degree()<=32*h
        tested=0
        for p in (23,31,41):
            K=GF(p)
            for a,b in product(range(1,p),repeat=2):
                fs=forms(K(a),K(b))
                if not all(x and x.is_square() for x in fs): continue
                roots=[x.sqrt() for x in fs]
                bases=[c*K(a)**i*K(b)**j*prod_mask(roots,m)
                       for c,(m,i,j) in zip(A,cols)]
                val=K(1)
                for sigma in range(64):
                    val*=sum((-z if (sigma&m).bit_count()%2 else z)
                             for z,(m,i,j) in zip(bases,cols))
                assert val==K(F(a,b))
                tested+=1
        assert tested==25
        print('norm degree',F.total_degree(),'nonzero terms',len(F.dict()),'sign orbits',tested)

def archived(row):
    # Use only the known two faces. The third is checked and rejected.
    x,y,z,D=map(abs,map(int,row.split()[:4]))
    a,b=QQ(x*x)/z**2,QQ(y*y)/z**2
    f=isqrt(x*x+y*y)
    g=isqrt(x*x+z*z)
    assert f*f==x*x+y*y and g*g==x*x+z*z
    assert not (b+1).is_square() and gcd(x,y,z)==1
    roots=[QQ(j)/z for j in (x,y,f,g,0,D)]
    p=ZZ(19)
    while (x*y*z*f*g*D)%p==0: p=next_prime(p)
    h=2
    cols=[c for c in columns(h) if not c[0]&16]
    m=len(cols)
    assert m==18
    power=2
    while 2**(5*m)*D**(4*h)>=p**(power*(2*m-2)): power+=1
    Q=p**power
    # Use a synthetic rational graph through the point with a degree
    # strictly higher than the sign norm. The jet routine sees a disk.
    K=Zmod(Q**m)
    S=PolynomialRing(K,'T')
    s=ZZ(Zmod(Q)(a))
    X=s+S.gen()
    Y=(K(b)+2*(X-K(a))+(X-K(a))**33).truncate(m)
    rseries=[S(0) if j==4 else sqrt_series(t,p,m,power*m,ZZ(GF(p)(roots[j])))
             for j,t in enumerate(forms(X,Y))]
    C=jets(X,Y,rseries,cols)
    A=relation(C,Q)
    assert m*max(map(abs,A))*D**h < Q**m
    assert sum(w*a**i*b**j*prod_mask(roots,mask)
               for w,(mask,i,j) in zip(A,cols))==0
    F=sign_product(A,cols,[0,1,2,3,5])
    assert 0<F.total_degree()<=32 and F(a,b)==0
    U=PolynomialRing(QQ,'t')
    t=U.gen()
    vgraph=b+2*(t-a)+(t-a)**33
    f=F(t,vgraph)
    assert f and f(a)==0
    # A simple exact root isolation using the known coordinate as a check.
    assert (f%(t-a)).is_zero()
    print('two-face recovery',D,'prime',p,'power',power,'norm degree',F.total_degree(),
          'substitution degree',f.degree(),'third face rejected')

def disk_controls():
    count=0
    for p in (5,7,11,23):
        # u^2 + v^2 = 1. Count all good lifts by both methods.
        Q=p*p
        for swapped in (False,True):
            for a,b in product(range(p),repeat=2):
                if (a*a+b*b-1)%p or (b if swapped else a)==0: continue
                if swapped: a,b=b,a
                hits={(i,j) for i in range(a,Q,p) for j in range(b,Q,p)
                      if (i*i+j*j-1)%Q==0}
                got=set()
                for j in range(b,Q,p):
                    i=(a-(a*a+j*j-1)*pow(2*a,-1,Q))%Q
                    got.add((i,j))
                assert len(hits)==p and hits==got
                count+=p
    print('smooth lift comparisons with both choices of partial',count)

if __name__=='__main__':
    prices()
    disk_controls()
    norm_controls()
    for row in Path('cuboid_joint_controls_500000.txt').read_text().splitlines()[1:4]:
        archived(row)
    print('all seven length controls passed')
